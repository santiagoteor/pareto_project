"""Prepare a versioned reference INPUT bundle; never includes optimization outputs."""
import json,hashlib,zipfile,sqlite3,sys,dataclasses
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
from bootstrap import activate,DATA
activate()
from portable_runtime import Path as RecordedPath
from regression import setup
from experiments.run import sha

def main():
 output=P/'exports/reference-inputs-v1.zip';output.parent.mkdir(exist_ok=True);members={};sources={};objects={}
 with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  def raw(name,data,source='derived input metadata'):
   if name in members:return
   z.writestr(name,data);members[name]=hashlib.sha256(data).hexdigest();sources[name]=source
  def file(name,p):raw(name,p.read_bytes(),str(p.relative_to(P)) if p.is_relative_to(P) else 'validated archived input')
  def obj(path):
   p=RecordedPath(path);h=sha(p);name='objects/'+h+'/'+p.name;file(name,p);return '@data/'+name
  # Preserve bytes for profile/support identity, while keeping SQL as reconstructible records.
  for p in (DATA/'outputs/harmonized-history/support').iterdir():
   if p.is_file():file('outputs/harmonized-history/support/'+p.name,p)
  file('outputs/harmonized-history/events_enriched.json',DATA/'outputs/harmonized-history/events_enriched.json')
  file('outputs/sant-antoni-osrm-u2-index/profile_manifest.json',DATA/'outputs/sant-antoni-osrm-u2-index/profile_manifest.json')
  for p in (DATA/'biobjective/runs/extension-007/history').iterdir():
   if p.is_file():file('biobjective/runs/extension-007/history/'+p.name,p)
  for name in ['config.json','statistical.json']:file('biobjective/'+name,DATA/'biobjective'/name)
  for name in ['observed-pareto.json','collection.json']:file('config/'+name,DATA/'config'/name)
  h=P/'research/harmonized-instances'
  for p in (h/'inventory').glob('eligible_B*.csv'):file('harmonized-instances/inventory/'+p.name,p)
  for p in (h/'instances').glob('*.json'):file('harmonized-instances/instances/'+p.name,p)
  for name in ['config.json']:file('harmonized-instances/'+name,h/name)
  for p in (h/'sources').glob('*.metadata.json'):file('provenance/'+p.name,p)
  file('harmonized-instances/sources/nomenclature.csv',h/'sources/nomenclature.csv')
  receipt=json.loads((P/'research/migration/PORTABLE.json').read_text());raw('portability.json',json.dumps(dict(namespace_ast_equivalence=receipt['namespace_ast_equivalence'],physical_cache_aliases={})).encode())
  _,_,rules,_=setup(DATA/'biobjective/config.json');raw('economic.json',json.dumps(dict(rules={m:dataclasses.asdict(v) for m,v in rules.items()},source='Unchanged original GLIMS economic/rule parameters; versioned validated input facts')).encode())
  for n in [8,20,50]:
   for b in ['B10','B04','B08']:
    ip=h/f'instances/BCN-H60-{b}-N8-20261118.json' if n==8 else DATA/f'biobjective/runs/extension-007/instances/N{n}-{b}.json'
    file(f'cases/instances/N{n}-{b}.json',ip)
    if n!=8:file(f'biobjective/runs/extension-007/instances/N{n}-{b}.json',ip)
    for mode in ['driving','cycling','walking']:
     base=RecordedPath(receipt['physical_cache_aliases'][b+'|'+mode]) if n==8 else DATA/f'biobjective/runs/extension-007/N{n}-{b}-{mode}'
     meta=json.loads((base/'domain.json').read_text());coeff=json.loads((base/('coefficients.json' if n==8 else 'tour_coefficients.json')).read_text())
     for row in meta['catalogue'].values():
      row['sources']=[obj(p) for p in row['sources']]
      for evidence in row['order_sources']:evidence['path']=obj(evidence['path'])
     meta['instance_sha256']=sha(ip);prefix=f'cases/N{n}-{b}-{mode}/';a=json.dumps(meta).encode();c=json.dumps(coeff).encode();raw(prefix+'domain.json',a);raw(prefix+'tour_coefficients.json',c);raw(prefix+'SUCCESS.json',json.dumps(dict(success=True,outputs_sha256={'domain.json':hashlib.sha256(a).hexdigest(),'tour_coefficients.json':hashlib.sha256(c).hexdigest()})).encode())
  with sqlite3.connect('file:'+(DATA/'outputs/harmonized-history/osrm_u2.sqlite').as_posix()+'?mode=ro',uri=True) as db:
   for table in ['namespaces','intervals']:
    rows=[json.dumps(row,ensure_ascii=True) for row in db.execute('SELECT * FROM '+table)];raw('index/'+table+'.jsonl',('\n'.join(rows)+'\n').encode(),'Validated spatial association records; fresh SQLite is constructed at setup')
  raw('RESOURCE_MANIFEST.json',json.dumps(dict(version='reference-inputs-v1',files=members,source_provenance=sources,contains_optimization_results=False,contains_fitted_models=False,scope='Validated prepared inputs, complete-tour contracts and spatial association records; not raw-to-U2 automatic reconstruction',licenses=dict(municipal='CC-BY-4.0',osm='ODbL; OpenStreetMap contributors')),indent=2).encode())
 record=dict(file=str(output),bytes=output.stat().st_size,sha256=sha(output),members=len(members));(P/'resources/reference-inputs.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
