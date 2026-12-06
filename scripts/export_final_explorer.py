"""Export definitive archived fronts and real routes, one lazy chunk per case/seed."""
import base64,gzip,json,sqlite3,sys,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.reporting.final_analysis import read,save,digest,DEFAULT

def slim(row):
 return {k:v for k,v in row.items() if k in ('id','physical','objectives','distance_m','duration_min','historical_linear','historical_nodal','coverage','unknown_m','tours','route_unavailable')}
def slim_tours(row):
 row=slim(row);row['tours']=[{k:v for k,v in t.items() if k in ('order','paths','load')} for t in row.get('tours',[])]
 return row

def main():
 data=read(DEFAULT/'evidence.json');out=ROOT/'research-explorer/final';out.mkdir(exist_ok=True)
 index=dict(definition=data['definition'],scope='Definitive campaign; acquired-domain fronts',cases=[],domains=[dict(case=d['case'],epsilon=d['epsilon'],reference_kind='exact' if d['case'].startswith('N8-') else 'preliminary') for d in data['domains']]);sources={};current_case=None
 for cell in data['cells']:
  case=cell['case'];seed=cell['seed'];key=case+'-'+str(seed)
  if current_case!=case:
   domain=next(d for d in data['domains'] if d['case']==case);manifest=ROOT/domain['source'];catfile=manifest.parent/'catalogue.json';instfile=manifest.parent/'instance.json';cat=read(catfile);inst=read(instfile);current_case=case
   sources[catfile.relative_to(ROOT).as_posix()]=digest(catfile)
   sources[instfile.relative_to(ROOT).as_posix()]=digest(instfile)
  done=read(ROOT/cell['source']);fronts=dict(cell['fronts'])
  if case.startswith('N8-'):fronts['exact']=domain['reference']['solutions']
  payload=dict(fronts=[],paths={},instances={},roads=[])
  existing=out/(key+'.js')
  if existing.exists():
   old=existing.read_text(encoding='utf-8');packed=re.search(r"atob\('([^']+)'\)",old).group(1);payload=json.loads(gzip.decompress(base64.b64decode(packed)))
   refs={r['id']:r for rr in fronts.values() for r in rr}
   for f in payload['fronts']:
    f['points']=[dict(slim_tours(p),physical=refs[p['id']]['physical']) for p in f['points']]
   for inst in payload['instances'].values():inst['depot']['name']='Vanapedal — Estació de França' if '-B04-' in case else 'Ecopol — Mercat del Ninot'
   packed=base64.b64encode(gzip.compress(json.dumps(payload,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(),mtime=0)).decode()
   existing.write_text("window.finalChunkReady=(async()=>{const b=Uint8Array.from(atob('"+packed+"'),c=>c.charCodeAt(0));window.FINAL_ROUTES['"+key+"']=JSON.parse(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text());})();",encoding='utf-8')
   index['cases'].append(dict(key=key,case=case,seed=seed,front_counts={k:len(v) for k,v in fronts.items()},vector_counts={**{r['strategy']:r['objective_vectors_at_1e_minus_9'] for r in cell['report']['rows']},**({'exact':cell['report']['validation'][0]['exact_vectors']} if cell['report']['validation'] else {})},source=cell['source'],source_sha256=cell['source_sha256'],chunk='final/'+key+'.js'));print(key+' reused',flush=True);continue
  snaps=cat['snaps'];ik=case
  payload['instances'][ik]=dict(depot=dict(location=snaps[0]['location'],postal=snaps[0].get('postal',snaps[0]['location']),name='Vanapedal — Estació de França' if '-B04-' in case else 'Ecopol — Mercat del Ninot'),clients=[dict(id=i,location=snaps[i]['location'],postal=snaps[i].get('postal',snaps[i]['location']),snap_m=snaps[i].get('distance_m'),address=c.get('address','Cliente '+str(i)),demand=c['Demand']) for i,c in enumerate(inst['clients'],1)])
  caches={};points_by_method={};physical_cache={}
  try:
   for method,refs in fronts.items():
    dbpath=domain['reference']['cache'] if method=='exact' else done['cache']
    if dbpath not in caches:caches[dbpath]=sqlite3.connect(Path(dbpath).resolve().as_uri()+'?mode=ro',uri=True)
    points=[]
    for ref in refs:
     physical_key=(dbpath,ref['physical'])
     if physical_key not in physical_cache:
      found=caches[dbpath].execute('SELECT row_json FROM solutions WHERE physical=?',(ref['physical'],)).fetchone()
      if found is None:raise ValueError('Missing physical witness '+ref['physical'])
      physical_cache[physical_key]=slim(json.loads(found[0]))
     row=dict(physical_cache[physical_key]);row.update(ref.get('claims_variant',{}))
     if max(abs(a-b) for a,b in zip(row['objectives'],ref['objectives']))>1e-8:raise ValueError('Geometry/objective witness mismatch')
     row.update(id=ref['id'],physical=ref['physical'],objectives=ref['objectives'],tours=[dict(t,paths=t['path_ids']) for t in row['tours']])
     for t in row['tours']:
      if len(t['path_ids'])!=len(t['order'])+1:raise ValueError('Incomplete tour geometry chain')
      for pid in t['path_ids']:
       if pid not in payload['paths']:
        geom=cat['paths'][pid]['body']['routes'][0]['geometry'];payload['paths'][pid]=dict(coordinates=geom['coordinates'])
     points.append(slim_tours(row))
    points_by_method[method]=refs
    reps=[]
    if points:
     cost=min(points,key=lambda r:(r['objectives'][0],r['objectives'][1],r['id']));hist=min(points,key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']));lo=[min(p['objectives'][k] for p in points) for k in (0,1)];span=[max(p['objectives'][k] for p in points)-lo[k] for k in (0,1)]
     compromise=min(points,key=lambda p:(sum(((p['objectives'][k]-lo[k])/span[k] if span[k] else 0)**2 for k in (0,1)),p['id']))
     reps=[dict(id=p['id'],role=role) for p,role in [(cost,'minimum_cost'),(compromise,'intermediate'),(hist,'minimum_index')]]
    size,area,mode=case.split('-');payload['fronts'].append(dict(key=key+'/'+method,kind='combined/final/'+method,size=int(size[1:]),area=area,mode=mode,instance_key=ik,field='SPF–EB 2024–2025 · '+method,points=points,representatives=reps,counts=dict(archived=len(points),nondominated=len(points),distinct_vectors=len({tuple(round(v,9) for v in p['objectives']) for p in points})),definitive=True))
  finally:
   for db in caches.values():db.close()
  packed=base64.b64encode(gzip.compress(json.dumps(payload,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(),mtime=0)).decode()
  chunk="window.finalChunkReady=(async()=>{const b=Uint8Array.from(atob('"+packed+"'),c=>c.charCodeAt(0));window.FINAL_ROUTES['"+key+"']=JSON.parse(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text());})();"
  (out/(key+'.js')).write_text(chunk,encoding='utf-8')
  index['cases'].append(dict(key=key,case=case,seed=seed,front_counts={k:len(v) for k,v in points_by_method.items()},vector_counts={**{r['strategy']:r['objective_vectors_at_1e_minus_9'] for r in cell['report']['rows']},**({'exact':cell['report']['validation'][0]['exact_vectors']} if cell['report']['validation'] else {})},source=cell['source'],source_sha256=cell['source_sha256'],chunk='final/'+key+'.js'))
  print(key,flush=True)
 indexpacked=base64.b64encode(gzip.compress(json.dumps(index,ensure_ascii=False,separators=(',',':')).encode(),mtime=0)).decode()
 (out/'index.js').write_text("window.finalIndexReady=(async()=>{const b=Uint8Array.from(atob('"+indexpacked+"'),c=>c.charCodeAt(0));window.FINAL_INDEX=JSON.parse(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text());})();",encoding='utf-8')
 save(out/'MANIFEST.json',dict(evidence_sha256=digest(DEFAULT/'evidence.json'),sources=sources,chunks={p.name:digest(p) for p in sorted(out.glob('*.js'))},geometry='archived OSRM only',compromise='minimum squared Euclidean distance to front-specific normalized ideal, ties by ID',acquisitions=0,optimizations=0))
if __name__=='__main__':main()
