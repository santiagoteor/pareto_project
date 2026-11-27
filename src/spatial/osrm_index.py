"""Persistent profile-scoped OSRM annotation-interval to U2 index.

OSRM annotations expose original node references, NOT universal internal edge IDs.
Every key includes profile/dataset/support identity, direction, annotated distance
and snapped endpoints when partial. Unseen intervals use the canonical mapper.
"""
import hashlib,json,sqlite3,time
from collections import Counter,OrderedDict
from portable_runtime import Path,scientific_mapper_sha
from spatial import HistoricalEvaluator
from isolation import sha

def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)
def fingerprint(value):return hashlib.sha256(canonical(value).encode()).hexdigest()

def support_binding(support):
    files=['units.geojson','relations.json','segments.geojson','visit_rules.json']
    return {name:sha(support/name) for name in files if (support/name).exists()}

def match_class(piece):
    if piece['state']=='zero_distance':return 'zero_distance'
    if piece['state']=='accepted':
        status=next(e['status'] for e in piece['evidence'] if e['unit']==piece['unit'])
        return 'contextual' if status=='context_accepted' else 'confirmed'
    if piece['state']=='pending':return 'ambiguous'
    if piece['state']=='unmatched_physical' and piece.get('reason')=='multiple_or_missing_original_edges':
        return 'unmatched' # refined to ambiguous in stored provenance if sources multiple
    return 'unmatched'

class IntervalIndex:
    def __init__(self,path,memory_entries=4096,read_only=False):
        self.path=Path(path);self.memory_entries=memory_entries;self.memory=OrderedDict();self.stats=Counter();self.read_only=read_only
        self.db=sqlite3.connect('file:'+self.path.as_posix()+'?mode=ro',uri=True) if read_only else sqlite3.connect(self.path)
        if not read_only:
            self.db.execute('CREATE TABLE IF NOT EXISTS namespaces (namespace TEXT PRIMARY KEY, metadata TEXT NOT NULL)')
            self.db.execute('CREATE TABLE IF NOT EXISTS intervals (namespace TEXT NOT NULL, key TEXT NOT NULL, signature TEXT NOT NULL, payload TEXT NOT NULL, provenance TEXT NOT NULL, PRIMARY KEY(namespace,key))')
            self.db.commit()
    def namespace(self,metadata):
        ns=fingerprint(metadata);text=canonical(metadata)
        row=self.db.execute('SELECT metadata FROM namespaces WHERE namespace=?',(ns,)).fetchone()
        if row and row[0]!=text:raise RuntimeError('Namespace collision')
        if not row and not self.read_only:self.db.execute('INSERT INTO namespaces VALUES (?,?)',(ns,text));self.db.commit()
        return ns
    def _remember(self,key,value):
        self.memory[key]=value;self.memory.move_to_end(key)
        while len(self.memory)>self.memory_entries:self.memory.popitem(last=False)
    def get(self,namespace,signature):
        text=canonical(signature);key=fingerprint(signature);full=(namespace,key)
        if full in self.memory:
            self.stats['memory_hits']+=1;self.memory.move_to_end(full);stored,payload=self.memory[full]
            if stored!=text:raise RuntimeError('Interval signature collision')
            return payload
        row=self.db.execute('SELECT signature,payload FROM intervals WHERE namespace=? AND key=?',(namespace,key)).fetchone()
        if row:
            if row[0]!=text:raise RuntimeError('Interval signature collision')
            self.stats['disk_hits']+=1;payload=json.loads(row[1]);self._remember(full,(text,payload));return payload
        self.stats['misses']+=1;return None
    def put(self,namespace,signature,payload,provenance):
        if self.read_only:return
        text=canonical(signature);key=fingerprint(signature)
        self.db.execute('INSERT OR IGNORE INTO intervals VALUES (?,?,?,?,?)',(namespace,key,text,canonical(payload),canonical(provenance)))
        self.stats['computed_intervals']+=1;self._remember((namespace,key),(text,payload))
    def flush(self):
        if not self.read_only:self.db.commit()
    def summary(self):
        return dict(stats=dict(self.stats),intervals=self.db.execute('SELECT COUNT(*) FROM intervals').fetchone()[0],
                    namespaces=self.db.execute('SELECT COUNT(*) FROM namespaces').fetchone()[0],memory_entries=len(self.memory))
    def close(self):self.flush();self.db.close()

class IndexedHistoricalEvaluator(HistoricalEvaluator):
    def __init__(self,support,history,index,mode,profile_binding,reference=None):
        if mode not in ('driving','cycling','walking'):raise ValueError('Explicit mode namespace required')
        if reference is None:super().__init__(support,history)
        else:self.__dict__.update(reference.__dict__);self._visits_cache={}
        self.index=index;self.mode=mode
        self.namespace=index.namespace(dict(mode=mode,profile=profile_binding,support=support_binding(support),
            mapper_code_sha256=scientific_mapper_sha(Path(__file__).with_name('spatial.py')),index_code_sha256=scientific_mapper_sha(Path(__file__)),
            interpretation='observable directed annotation interval, not OSRM internal edge ID',mapper_contract='canonical-interval-partial-endpoints'))
    def interval_ledger(self,body,leg_i,i,interval_count,u,v,d,route_id,key):
        signature=dict(u=str(u),v=str(v),distance_m=float(d),
            start_location=body['waypoints'][leg_i]['location'] if i==0 else None,
            end_location=body['waypoints'][leg_i+1]['location'] if i==interval_count-1 else None)
        payload=self.index.get(self.namespace,signature)
        if payload is None:
            computed=super().interval_ledger(body,leg_i,i,interval_count,u,v,d,route_id,key)
            payload=[{k:v for k,v in p.items() if k not in ('route','interval')} for p in computed]
            sources={s['id']:s for s in self.edges.get((u,v),[])}
            provenance=dict(mode=self.mode,u=u,v=v,geometry_direction='u_to_v',
                metric_coordinates=[self.coords.get(u),self.coords.get(v)],
                physical_sources=[dict(id=s['id'],way=s['way'],way_version=s.get('way_version'),tags=s['tags'],
                    literal_level_signature=[s['tags'].get(k) for k in ('layer','level','bridge','tunnel')],
                    modal_access=s.get('modal_access'),modal_directions=s.get('modal_directions')) for s in sources.values()],
                classes=['ambiguous' if p['state']=='unmatched_physical' and len(sources)>1 else match_class(p) for p in computed],
                exposure_equivalence=False,source_lookup_count=len(sources))
            self.index.put(self.namespace,signature,payload,provenance)
        # New dictionaries per traversal: repeated links never share route identity.
        return [dict(route=route_id,interval=key,**{**p,'evidence':[dict(e) for e in p['evidence']]}) for p in payload]
    def geometry_ledger(self,body,route_id):
        result=super().geometry_ledger(body,route_id);self.index.flush();return result
    def visits(self,ledger):
        result=super().visits(ledger)
        while len(self._visits_cache)>64:self._visits_cache.pop(next(iter(self._visits_cache)))
        return result

def evaluator_for_mode(support,history,mode,index,profiles,reference=None):
    """Active index backend; canonical mapper is reused only for cache misses."""
    return IndexedHistoricalEvaluator(support,history,index,mode,profiles[mode],reference)

def open_configured_index(run,cfg,root,glims):
    """Seed a new writable index, never mutate a sealed historical database."""
    import shutil
    from spatial import read
    decision=read((root/cfg['index_decision']).resolve())
    if decision['selected_backend']!='osrm_index' or decision['regression_differences']!=0:raise RuntimeError('Index has not passed regression')
    profiles=read((root/cfg['index_profile_manifest']).resolve())
    for profile in profiles.values():
        for name,h in profile['file_sha256'].items():
            if sha(glims/name)!=h:raise RuntimeError('OSRM processed data changed; rebuild profile binding')
    target=run/'osrm_u2.sqlite';seed=(root/cfg['index_seed']).resolve()
    if not target.exists():shutil.copy2(seed,target)
    return IntervalIndex(target),profiles
