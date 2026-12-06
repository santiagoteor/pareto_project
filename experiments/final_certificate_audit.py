"""Verify sealed outputs and stored replay certificates, never re-run optimization or GIS."""
import json,sqlite3,copy,math
from pathlib import Path
from src.arc_routing.common import read,save,sha,key
from src.arc_routing.certified_store import physical_identity,claims
from src.arc_routing.numeric_policy import equivalent

def verify(project,document,parents,root):
 project=Path(project);document=Path(document);combined=read(document/'CONSOLIDATED_COMPLETION.json');assert combined['complete'];databases={};checked={};refs=0;cells=0;references={'exact':0,'preliminary':0}
 def check(folder):
  nonlocal refs
  done=read(folder/'COMPLETE.json');cache=Path(done['cache'])
  if cache not in databases:
   db=sqlite3.connect('file:'+cache.as_posix()+'?mode=ro',uri=True);metadata=db.execute('SELECT domain,payload FROM metadata WHERE id=1').fetchone();assert key(json.loads(metadata[1]))==metadata[0];databases[cache]=db;checked[cache]={}
  db=databases[cache]
  for file in [folder/'COMPLETE.json',*sorted((folder/'jobs').glob('*.json')),folder/'initialization.json',folder/'B.json']:
   if not file.exists():continue
   def walk(x):
    nonlocal refs
    if isinstance(x,list):
     for v in x:walk(v)
    elif isinstance(x,dict):
     if all(k in x for k in ('physical','id','objectives','feasible')):
      token=key(x)
      if token in checked[cache]:return
      result=db.execute('SELECT claims,row_json,certificate FROM solutions WHERE physical=?',(x['physical'],)).fetchone();assert result is not None
      sig,raw,cert=result;row=json.loads(raw);receipt=json.loads(cert);assert key(claims(row))==sig;assert physical_identity(row)==x['physical'];assert receipt['validated_solutions']==1
      batch=receipt['batch_certificate'];assert batch['validated_solutions']>0 and batch['cost_error']<1e-8 and batch['historical_error']<1e-8;assert batch['complete_deliveries'] and batch['capacity_duration_continuity'] and batch['physical_paths_preserved']
      if x.get('claims_variant'):assert equivalent(x['claims_variant'],claims(row));row.update(copy.deepcopy(x['claims_variant']))
      assert row['id']==x['id'] and row['objectives']==x['objectives'];assert x['feasible'] and all(math.isfinite(v) for v in x['objectives']);checked[cache][token]=True;refs+=1;return
     for v in x.values():walk(v)
   walk(read(file))
 for cell in combined['cases']:
  f=project/cell['artifact'];assert sha(f)==cell['sha256'];done=read(f)
  for rel,h in done.get('artifact_sha256',{}).items():assert sha(f.parent/rel)==h
  check(f.parent);cells+=1
 for domain in combined['domains']:
  tag=domain['case'];f=project/domain['artifact'];assert sha(f)==domain['sha256'];cfg=read(f)['config']
  for v in cfg['prepared']['files'].values():assert sha(project/v['path'])==v['sha256']
  ref=next((base/'references'/tag for base in reversed([*parents,root]) if (base/'references'/tag/'COMPLETE.json').exists()),None);assert ref is not None;done=read(ref/'COMPLETE.json')
  for rel,h in done.get('artifact_sha256',{}).items():assert sha(ref/rel)==h
  check(ref);references['exact' if tag.startswith('N8-') else 'preliminary']+=1
 for db in databases.values():db.close()
 report={'complete':True,'domains':len(combined['domains']),'ABC_comparisons':cells,'references':references,'distinct_certificate_appearances_checked':refs,'certificate_databases':len(databases),'scope':'Sealed-artifact hashes, physical/claims signatures, stored independent replay receipts and compatible numeric variants; no new optimization or physical reevaluation','original_results_preserved':True}
 assert report['domains']==27 and cells==135 and references=={'exact':9,'preliminary':18};save(document/'FINAL_CERTIFICATE_AUDIT.json',report);return report
