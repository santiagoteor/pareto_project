from pathlib import Path
import json,csv,hashlib,ijson,collections,math
R=Path(__file__).resolve().parents[3];O=Path(__file__).parent
rows=list(csv.DictReader((R/'docs/scientific-final/analysis/INVENTARIO_DEFINITIVO.csv').open(encoding='utf-8-sig'))); out=[];details=[]
for row in rows:
 folder=(R/row['source']).parent;sp=folder/'SUPPORT.json'; scope='final domain preparation'
 if not sp.exists():
  # Recovery lineage is explicit in the final equivalence receipt; report predecessor separately.
  scope='NO final SUPPORT receipt; predecessor evidence only'
  candidates=[R/'outputs/arc/scientific-final-20261205-b04-recovery/domains'/row['case']/'SUPPORT.json']
  sp=next((x for x in candidates if x.exists()),None)
 rep=json.loads(sp.read_text()) if sp else {}; rejected=rep.get('rejected_paths',[]); wanted={x['path_id'] for x in rejected}; prefs={};raw=None
 if wanted:
  candidates=[folder.parents[1]/'preparation'/row['case']/'catalogue-raw.json',R/'outputs/arc/scientific-final-20261205-b04-recovery/preparation'/row['case']/'catalogue-raw.json',R/'outputs/arc/scientific-final-20261205-unified-r3/preparation'/row['case']/'catalogue-raw.json',R/'outputs/arc/scientific-final-20261205/preparation'/('N'+row['size'])/row['area']/row['mode']/'catalogue-raw.json']
  raw=next((x for x in candidates if x.exists()),None)
  if raw:
   with raw.open('rb') as f:
    for pid,p in ijson.kvitems(f,'paths',use_float=True):
     if pid in wanted:prefs[pid]={'origin':p.get('origin'),'destination':p.get('destination'),'preferences':p.get('preferences',[]),'distance_m':p.get('distance_m')}
  for x in rejected:details.append(dict({'case':row['case']},**(x | prefs.get(x['path_id'],{}))))
 def is_zero(p):
  for z in p['preferences']:
   if z=='economic_priority':return True
   try:
    if float(z)==0:return True
   except (ValueError,TypeError):pass
  return False
 out.append(dict(case=row['case'],manifest=row['source'],support=str(sp.relative_to(R)) if sp else '',scope=scope,raw_paths=rep.get('raw_paths',''),usable_paths=rep.get('usable_paths',''),recorded_rejected=len(rejected) if rep else '',inherited=bool(rep.get('preserved_previously_validated_partitions')),full_historical_rejection_count='NOT_VERIFIED' if rep.get('preserved_previously_validated_partitions') or 'NO final' in scope else len(rejected),matched_rejected_ids=len(prefs),rejected_pi_zero=sum(is_zero(p) for p in prefs.values()) if len(prefs)==len(wanted) and rep and not rep.get('preserved_previously_validated_partitions') and 'NO final' not in scope else 'NOT_VERIFIED',rejected_economic_priority_confirmed=sum(is_zero(p) for p in prefs.values()) if rep else '',economic_count_complete=str(len(prefs)==len(wanted) and bool(rep) and not rep.get('preserved_previously_validated_partitions') and 'NO final' not in scope),raw_source=str(raw.relative_to(R)) if raw else '',final_paths=json.loads((folder/'MANIFEST.json').read_text()).get('paths')))
 print(row['case'],len(rejected),len(prefs),flush=True)
with (O/'PATH_REJECTIONS_27.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
(O/'PATH_REJECTION_DETAILS.json').write_text(json.dumps(details,indent=2),encoding='utf-8')