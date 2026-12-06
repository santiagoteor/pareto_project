"""Transactional physical rows and certificates, never optimizer discoveries.

One database per complete domain/certifier identity. Hits verify the candidate's
claimed objectives/resources before reuse. SQLite transactions survive interrupted
jobs; only atomic job manifests make a search complete. No DP cache is shared.
"""
import json, sqlite3
from collections import Counter
from copy import deepcopy
from pathlib import Path
from time import perf_counter
from .common import key, sha
from .numeric_policy import equivalent


def certifier_identity():
    root=Path(__file__).parent
    names=('certification.py','certified_store.py','combined_history.py',
           'intersection_visits.py','catalogue.py','rate_interface.py','rate_integration.py','spatial.py','combined_pipeline.py')
    return {n:sha(root/n) for n in names if (root/n).exists()}


def physical_identity(row):
    tours=[{'order':t['order'],'path_ids':t['path_ids']} for t in row['tours']]
    if [list(t['order']) for t in tours]!=[list(r) for r in row['plan']]:
        raise ValueError('Physical tour order does not match claimed customer plan')
    if [pid for t in tours for pid in t['path_ids']]!=row['path_ids']:
        raise ValueError('Physical paths do not match claimed flattened traversal')
    if not row['feasible']:raise ValueError('Cannot certify an infeasible search row')
    return key({'plan':row['plan'],'tours':tours})


def claims(row):
    # Include every search-computed resource and tour field; never accept a hit
    # solely from objective equality or an unchecked caller-provided row ID.
    return {n:row[n] for n in ('id','plan','tours','path_ids','objectives','feasible',
            'distance_m','duration_min','travel_duration_s') if n in row}


class CertifiedStore:
    def __init__(self,path,domain,*,origin=None):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        self.domain=key(domain);self.stats=Counter();self.origin=origin
        self.db=sqlite3.connect(self.path,timeout=60)
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.execute('CREATE TABLE IF NOT EXISTS metadata (id INTEGER PRIMARY KEY CHECK(id=1), domain TEXT NOT NULL, payload TEXT NOT NULL)')
        if origin is not None:self.db.execute('CREATE TABLE IF NOT EXISTS origins (physical TEXT PRIMARY KEY, seed TEXT, stage TEXT NOT NULL)')
        self.db.execute('CREATE TABLE IF NOT EXISTS solutions (physical TEXT PRIMARY KEY, source_id TEXT NOT NULL, claims TEXT NOT NULL, row_json TEXT NOT NULL, certificate TEXT NOT NULL)')
        old=self.db.execute('SELECT domain FROM metadata WHERE id=1').fetchone()
        if old is not None and old[0]!=self.domain:
            self.db.close();raise ValueError('Certificate domain/certifier mismatch')
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO metadata VALUES (1,?,?)',(self.domain,json.dumps(domain,sort_keys=True,allow_nan=False)))

    def close(self):
        self.db.close()

    def __enter__(self):return self
    def __exit__(self,*args):self.close()

    def certify(self,rows,validator):
        """Certify unique physical rows and return ordered compact appearances.

        Full replay is retained for every novel final-per-job archive witness.
        At most 64 new rows are copied/replayed/committed together.
        Certification is not delayed until a cross-method global front: doing so
        could hide errors of dominated intermediate witnesses.
        """
        refs=[];started=perf_counter();pending={}
        def flush():
            if not pending:return
            rows=[entry[2] for entry in pending.values()];t=perf_counter()
            certificate=validator(rows)
            self.stats['replay_seconds']+=perf_counter()-t
            if certificate.get('validated_solutions')!=len(rows):raise ValueError('Missing successful replay certificate')
            batch=key([entry[1] for entry in pending.values()])
            # The batch max-error bounds apply conservatively to every member;
            # never claim a separately measured per-row error.
            receipt=dict(validated_solutions=1,batch_sha256=batch,batch_certificate=certificate)
            with self.db:
                for identity,(source_id,signature,row) in pending.items():
                    raw=json.dumps(row,ensure_ascii=False,separators=(',',':'),allow_nan=False)
                    self.db.execute('INSERT INTO solutions VALUES (?,?,?,?,?)',(identity,source_id,signature,raw,json.dumps(receipt,allow_nan=False)))
                    if self.origin is not None:self.db.execute('INSERT OR IGNORE INTO origins VALUES (?,?,?)',(identity,str(self.origin.get('seed')),self.origin['stage']))
                    self.stats['new_certifications']+=1;self.stats['unique_row_bytes']+=len(raw.encode('utf-8'))
            pending.clear()
        for source in rows:
            identity=physical_identity(source);signature=key(claims(source))
            lookup_started=perf_counter()
            found=self.db.execute('SELECT claims,row_json FROM solutions WHERE physical=?',(identity,)).fetchone()
            if found and self.origin is not None:
                origin=self.db.execute('SELECT seed,stage FROM origins WHERE physical=?',(identity,)).fetchone()
                if origin:
                    old_seed,old_stage=origin;new_seed=str(self.origin.get('seed'));new_stage=self.origin['stage']
                    self.stats['reuse_other_seed']+=int(old_seed!=new_seed)
                    self.stats['reuse_other_stage']+=int(old_stage!=new_stage)
                    self.stats['reuse_other_strategy']+=int(old_stage.split('-')[0]!=new_stage.split('-')[0])
                    self.stats['reuse_other_scalarization']+=int(old_stage.startswith('C-') and new_stage.startswith('C-') and old_stage!=new_stage)
                    self.stats['reuse_reference_origin']+=int(old_seed=='42' or old_stage=='exact-reference')
                else:self.stats['reuse_origin_unavailable']+=1
            self.stats['cache_lookup_seconds']+=perf_counter()-lookup_started
            previous=found[0] if found else pending[identity][1] if identity in pending else None
            variant=None
            if previous is not None:
                if signature!=previous:
                    oldrow=json.loads(found[1]) if found else pending[identity][2]
                    if not equivalent(claims(source),claims(oldrow)):raise ValueError('Same physical solution has inconsistent claimed objectives/resources')
                    # Equivalent floats never waive independent operational/epsilon checks.
                    receipt=validator([deepcopy(source)])
                    if receipt.get('validated_solutions')!=1:raise ValueError('Missing numeric-variant replay')
                    variant=claims(source);self.stats['numeric_equivalent_replays']+=1
                self.stats['certificate_hits']+=1
            else:
                pending[identity]=(source['id'],signature,deepcopy(source))
            refs.append({'physical':identity,'id':source['id'],'objectives':source['objectives'],'feasible':source['feasible'],**({'claims_variant':variant} if variant is not None else {})})
            if len(pending)>=64:flush()
        flush()
        self.stats['total_seconds']+=perf_counter()-started
        return refs

    def get(self,identity):
        found=self.db.execute('SELECT row_json FROM solutions WHERE physical=?',(identity,)).fetchone()
        if found is None:raise ValueError('Missing certified physical solution '+identity)
        return json.loads(found[0])

    def rows(self,refs):
        for ref in refs:
            row=self.get(ref['physical'])
            if ref.get('claims_variant') is not None:
                if not equivalent(claims(row),ref['claims_variant']):raise ValueError('Invalid numeric claim variant')
                row.update(deepcopy(ref['claims_variant']))
            if row['id']!=ref['id'] or row['objectives']!=ref['objectives']:
                raise ValueError('Corrupt certificate reference')
            yield row

    def integrity(self):
        if self.db.execute('PRAGMA quick_check').fetchone()[0]!='ok':raise ValueError('Certificate database integrity failure')
        return self.db.execute('SELECT count(*) FROM solutions').fetchone()[0]
