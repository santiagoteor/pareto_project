"""Replay only the 89 archived smoke paths; no OSRM requests or optimization."""
import json,collections,hashlib,math,time
from pathlib import Path
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.spatial import load_context
from src.arc_routing.combined_pipeline import compile_catalogue
from src.arc_routing.combined_history import support_distance,require_partition,evaluate_combined,VisitCost
from src.arc_routing.catalogue import continuation_valid
from experiments.combined_rates_pilot import preflight

def main():
 start=time.perf_counter();out=PROJECT/'outputs/development/combined-repair-v4';out.mkdir(parents=True,exist_ok=True)
 folder=PROJECT/'outputs/arc/combined-pilot/combined-pilot-20261202/N8/B10/driving';rawbytes=(folder/'catalogue-raw.json').read_bytes();raw=json.loads(rawbytes);before=json.loads((folder/'SUPPORT.json').read_text(encoding='utf-8'));cfg=json.loads((PROJECT/'configs/combined-rates-pilot.json').read_text(encoding='utf-8'));receipt,b=preflight(cfg);assert receipt['ready']
 context=load_context();cat,index,part,after=compile_catalogue(raw,context,b['driving']);require_partition(cat,part)
 def summary(rows):
  sums=collections.defaultdict(lambda:dict(pieces=0,metres=0.))
  for r in rows:sums[r['rule']]['pieces']+=1;sums[r['rule']]['metres']+=r['metres']
  return dict(sums)
 rounding=[support_distance(p)-p['distance_m'] for p in raw['paths'].values()]
 errors=[]
 for pid,p in cat['paths'].items():
  expected=math.fsum(r['end_m']-r['start_m'] for r in part['paths'][pid]);errors.append(abs(expected-support_distance(p)))
  assert all(p[k]==raw['paths'][pid][k] for k in ['distance_m','duration_s','travel_cost_eur','body'])
  for uid,m in p['unit_lengths_m'].items():assert abs(m-math.fsum(r['end_m']-r['start_m'] for r in part['paths'][pid] if r['type']=='corridor' and r['unit']==uid))<1e-6
  b['driving'].corridor_rates(p['unit_lengths_m'])
 # Complete closed physical walks are validation only, not eight-customer solutions.
 closed=[]
 for a in cat['pairs']:
  if a['u']!=0:continue
  for z in cat['pairs']:
   if z['u']!=a['v'] or z['v']!=0:continue
   for p in a['paths']:
    for q in z['paths']:
     if not continuation_valid(cat,a['v'],p,q):continue
     evaluation=evaluate_combined(b['driving'],cat,[[p,q]],visit_index=index,exclude_origin=False,partition=part)
     vc=VisitCost(index,b['driving'].intersection_rates(),exclude_origin=False);state=vc.initial();nodal=0.
     for pid in [p,q]:state,delta=vc.step(state,pid);nodal+=delta
     nodal+=vc.finish(state);assert abs(nodal-evaluation['nodal_partial'])<1e-8
     repeated=evaluate_combined(b['driving'],cat,[[p,q],[p,q]],visit_index=index,exclude_origin=False,partition=part);assert abs(repeated['combined_objective']-2*evaluation['combined_objective'])<1e-8
     closed.append(dict(paths=[p,q],objective_complete=evaluation['historical_objective_complete'],pending=evaluation['pending_visits'],streaming_and_full_tour_agree=True,independent_repeated_tours_conserve=True))
 counts={i:{'in':sum(p['v']==i for p in cat['pairs']),'out':sum(p['u']==i for p in cat['pairs'])} for i in range(9)}
 report=dict(raw_paths=len(raw['paths']),before=dict(usable=before['usable_paths'],missing_OD=len(before['missing_od_pairs'])),after=dict(usable=after['usable_paths'],rejected=len(after['rejected_paths']),missing_OD=len(after['missing_od_pairs']),missing_pairs=after['missing_od_pairs']),recoveries=summary(after['verified_lineage_recoveries']),unresolved=summary(after['unresolved_pieces']),max_rounding_m=max(map(abs,rounding)),max_partition_error_m=max(errors,default=0),cost_duration_geometry_unchanged=True,raw_catalogue_unchanged=hashlib.sha256(rawbytes).hexdigest()==hashlib.sha256((folder/'catalogue-raw.json').read_bytes()).hexdigest(),final_lengths_derived_from_partition=True,closed_walk_validations=closed,stop_connectivity=counts,scope='same89paths; closed walks are validation, not full eight-customer solutions',seconds=time.perf_counter()-start)
 for name,value in [('REPORT.json',report),('SUPPORT.json',after),('catalogue.json',cat),('partition.json',part)]: (out/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in report.items() if k not in ['closed_walk_validations','stop_connectivity']},ensure_ascii=True));print('closed_walks',len(closed),'stop_connectivity',counts)
if __name__=='__main__':main()
