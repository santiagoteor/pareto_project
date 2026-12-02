"""One bounded alternatives request per unresolved OD and approved preference."""
import copy,json,time,math
from pathlib import Path
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save,load_rules,key
from src.arc_routing.osrm import docker,request,HOST_BINDINGS
from src.arc_routing.catalogue import physical_id,continuations
from src.arc_routing.spatial import load_context,evaluate_path
from src.arc_routing.combined_pipeline import compile_catalogue
from experiments.combined_rates_pilot import preflight

def main():
 base=PROJECT/'outputs/development/combined-repair-v4/acquisition';out=base/'alternatives';out.mkdir(exist_ok=True)
 cfg=read(PROJECT/'configs/combined-rates-pilot.json');_,b=preflight(cfg);bundle=b['driving'];union=copy.deepcopy(read(base/'catalogue-union-raw.json'));missing=read(base/'SUPPORT.json')['missing_od_pairs'];context=load_context();_,_,rules,_=load_rules();rule=rules['driving'];fields={'combined_corridor_component':{u:r['mean'] for u,r in bundle.payload['corridors'].items() if r['mean'] is not None}}
 original=set(union['paths']);pairs={(r['u'],r['v']):r for r in union['pairs']};attempts=[];start=time.perf_counter()
 for pref,ds in read(base/'datasets.json').items():
  host='http://'+docker(['port',ds['container'],'5000/tcp']).splitlines()[0];HOST_BINDINGS[host]=ds['identity']
  for u,v in missing:
   a,z=union['snaps'][u],union['snaps'][v];body,hit=request(PROJECT/'cache/arc/combined-requests',host,'route','driving',[a['location'],z['location']],{'overview':'full','geometries':'geojson','annotations':'nodes,distance,duration,weight','steps':'true','continue_straight':'false','radiuses':'0.2;0.2','alternatives':'true'})
   assert all(math.dist(w['location'],s['location'])<=2e-6 for w,s in zip(body['waypoints'],[a,z]))
   for rank,r in enumerate(body['routes']):
    one=dict(body,routes=[r]);pid=physical_id(one);attempts.append(dict(preference=pref,origin=u,destination=v,alternative_rank=rank,path_id=pid,cache_hit=hit))
    if pid in union['paths']:
     assert abs(union['paths'][pid]['distance_m']-r['distance'])<=.11 and abs(union['paths'][pid]['duration_s']-r['duration'])<=.11
    else:
     pathfile=out/(pid+'.body.json');save(pathfile,one);support=evaluate_path(context,one,'driving',fields,delivered_support=True)
     union['paths'][pid]=dict(id=pid,origin=u,destination=v,body=one,body_file=str(pathfile),distance_m=r['distance'],duration_s=r['duration'],routing_weight=r['weight'],preferences=[pref],pushing_bike_m=0.,travel_cost_eur=r['distance']/1000*rule.cost_per_km+r['duration']/3600*rule.labor_per_hour,acquisition_provenance='OSRM alternatives on existing approved preference dataset',**support)
    if pid not in pairs[u,v]['paths']:pairs[u,v]['paths'].append(pid)
  print('Alternatives preference complete:',pref,flush=True)
 union['attempts']+=attempts;union['transitions'],http,hits=continuations(union['paths'],union['snaps'],'driving',PROJECT/'cache/arc/combined-requests',cfg['profiles']['driving'],union['transitions']);save(out/'catalogue-union-raw.json',union);cat,ix,part,report=compile_catalogue(union,context,bundle)
 for name,data in [('catalogue.json',cat),('partition.json',part),('SUPPORT.json',report),('ATTEMPTS.json',attempts)]:save(out/name,data)
 result=dict(complete=True,query_budget=len(missing)*len(cfg['acquisition_preferences']),new_paths=len(set(union['paths'])-original),union_paths=len(union['paths']),usable_paths=len(cat['paths']),missing_OD=report['missing_od_pairs'],seconds=time.perf_counter()-start,new_transition_requests=http,no_optimization=True,limitation='OSRM alternatives is not an exhaustive feasible-path enumeration');save(out/'RESULT.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
