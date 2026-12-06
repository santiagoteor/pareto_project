"""Bounded acquisition repair using unchanged four approved OSRM preferences."""
import copy,json,time
from pathlib import Path
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save,load_rules,sha
from src.arc_routing.spatial import load_context,transfer
from src.arc_routing.osrm import dataset
from src.arc_routing.catalogue import acquire,continuations
from src.arc_routing.combined_pipeline import compile_catalogue
from experiments.combined_rates_pilot import preflight,frozen_instance

def main():
 out=PROJECT/'outputs/development/combined-repair-v4/acquisition';out.mkdir(parents=True,exist_ok=True)
 cfg=read(PROJECT/'configs/combined-rates-pilot.json');status,bundles=preflight(cfg);assert status['ready'];assert read(PROJECT/'outputs/arc/combined-pilot/combined-pilot-20261202/DRIVER.json')['status']=='blocked'
 original_path=PROJECT/'outputs/arc/combined-pilot/combined-pilot-20261202/N8/B10/driving/catalogue-raw.json';original=read(original_path);original_hash=sha(original_path);instance,_=frozen_instance(8,'B10','driving');context=load_context();_,_,rules,_=load_rules();rule=rules['driving'];bundle=bundles['driving'];start=time.perf_counter()
 print('Corrected transfer: original lineage, unchanged geometry/rates/tolerances',flush=True)
 tr,meta=transfer(context,PROJECT/'cache/arc/combined-transfer',delivered_support=True);context._arc_transfer_identity=tr['identity'];save(out/'transfer.json',meta)
 hosts={};datasets={}
 for pref in cfg['acquisition_preferences']:
  print('Preparing/reusing',pref['name'],pref['alpha'],flush=True)
  hosts[pref['name']],datasets[pref['name']]=dataset('driving',pref['name'],pref['alpha'],{},tr,dict(cfg,unknown_guard_seconds_per_km=pref['guard']),rule,rate_bundle=bundle,historical_objective='combined')
 save(out/'datasets.json',datasets);fields={'combined_corridor_component':{u:r['mean'] for u,r in bundle.payload['corridors'].items() if r['mean'] is not None}}
 file=out/'catalogue-additional-raw.json'
 if file.exists():fresh=read(file)
 else:
  fresh=acquire(instance,'driving',hosts,context,fields,PROJECT/'cache/arc/combined-requests',rule,cfg['profiles']['driving'],neighborhood='B10',support_policy='final_rates');save(file,fresh)
 union=copy.deepcopy(original)
 for pid,path in fresh['paths'].items():
  if pid in union['paths']:
   assert abs(path['distance_m']-union['paths'][pid]['distance_m'])<=.11 and abs(path['duration_s']-union['paths'][pid]['duration_s'])<=.11
  else:union['paths'][pid]=path
 pairs={(p['u'],p['v']):p for p in union['pairs']}
 for pair in fresh['pairs']:
  for pid in pair['paths']:
   if pid not in pairs[pair['u'],pair['v']]['paths']:pairs[pair['u'],pair['v']]['paths'].append(pid)
 union['attempts']+=fresh['attempts'];union['transitions'].update(fresh['transitions']);union['transitions'],http,hits=continuations(union['paths'],union['snaps'],'driving',PROJECT/'cache/arc/combined-requests',cfg['profiles']['driving'],union['transitions'])
 save(out/'catalogue-union-raw.json',union);cat,ix,part,report=compile_catalogue(union,context,bundle);save(out/'SUPPORT.json',report);save(out/'catalogue.json',cat);save(out/'partition.json',part)
 summary={'complete':True,'original_paths':len(original['paths']),'new_paths':len(set(fresh['paths'])-set(original['paths'])),'union_paths':len(union['paths']),'usable_paths':len(cat['paths']),'missing_OD':report['missing_od_pairs'],'seconds':time.perf_counter()-start,'preferences':cfg['acquisition_preferences'],'original_hash_unchanged':sha(original_path)==original_hash,'union_transition_requests':http,'union_transition_hits':hits,'no_optimization':True}
 save(out/'RESULT.json',summary);print(json.dumps(summary),flush=True)
if __name__=='__main__':main()
