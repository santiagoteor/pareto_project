"""Bounded physical detours through real OSM nodes; no added delivery/service."""
import copy,json,math,time
from pathlib import Path
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save,load_rules
from src.arc_routing.osrm import docker,request,HOST_BINDINGS
from src.arc_routing.catalogue import physical_id,continuations
from src.arc_routing.spatial import load_context,evaluate_path
from src.arc_routing.combined_pipeline import compile_catalogue
from experiments.combined_rates_pilot import preflight
from spatial import M

def compose(body):
 """Retain the OSRM trace and exact arc arrays; reject nonjoining via annotations."""
 result=copy.deepcopy(body);route=result['routes'][0];legs=route['legs'];annotations=copy.deepcopy(legs[0]['annotation'])
 for leg in legs[1:]:
  b=leg['annotation']
  if annotations['nodes'][-1]!=b['nodes'][0]:raise ValueError('Nonjoining OSRM node annotations at via')
  annotations['nodes']+=b['nodes'][1:]
  for key in ['distance','duration','weight']:
   if key in annotations and key in b:annotations[key]+=b[key]
 if len(annotations['nodes'])!=len(annotations['distance'])+1:raise ValueError('Invalid composed arc arrays')
 route['legs']=[dict(annotation=annotations,steps=[s for leg in legs for s in leg['steps']],distance=route['distance'],duration=route['duration'],weight=route['weight'])]
 cs=route['geometry']['coordinates'];route['geometry']['coordinates']=[p for i,p in enumerate(cs) if i==0 or p!=cs[i-1]]
 result['acquisition_waypoints']=result['waypoints'];result['waypoints']=[result['waypoints'][0],result['waypoints'][-1]]
 return result

def main():
 base=PROJECT/'outputs/development/combined-repair-v4/acquisition';previous=base/'alternatives';out=base/'via';out.mkdir(exist_ok=True)
 cfg=read(PROJECT/'configs/combined-rates-pilot.json');_,b=preflight(cfg);bundle=b['driving'];union=copy.deepcopy(read(previous/'catalogue-union-raw.json'));missing=read(previous/'SUPPORT.json')['missing_od_pairs'];context=load_context();_,_,rules,_=load_rules();rule=rules['driving'];fields={'combined_corridor_component':{u:r['mean'] for u,r in bundle.payload['corridors'].items() if r['mean'] is not None}}
 ds=read(base/'datasets.json')['economic_priority'];host='http://'+docker(['port',ds['container'],'5000/tcp']).splitlines()[0];HOST_BINDINGS[host]=ds['identity'];inverse=__import__('pyproj').Transformer.from_crs(25831,4326,always_xy=True).transform
 unresolved={}
 for r in read(previous/'SUPPORT.json')['unresolved_pieces']:unresolved.setdefault(r['path_id'],[]).append(r['piece'])
 original=set(union['paths']);pairs={(r['u'],r['v']):r for r in union['pairs']};attempts=[];start=time.perf_counter();choices=[]
 for u,v in missing:
  path=min((union['paths'][pid] for pid in pairs[u,v]['paths']),key=lambda p:(p['travel_cost_eur'],p['id']));piece=unresolved[path['id']][0];centre=tuple((a+b)/2 for a,b in zip(context.ev.coords[piece['u']],context.ev.coords[piece['v']]));sig=tuple(context.ev.segment_map[piece['segment']]['tags'].get(k) for k in ['layer','level','bridge','tunnel']);oldnodes={str(n) for leg in path['body']['routes'][0]['legs'] for n in leg['annotation']['nodes']};a,z=union['snaps'][u],union['snaps'][v];axy=M(*a['location']);zxy=M(*z['location']);candidates=[]
  for uid,unit in context.units.items():
   if unit['type']!='intersection' or tuple(unit['signature'])!=sig:continue
   for node in unit['nodes']:
    if node in oldnodes or node not in context.ev.coords:continue
    xy=context.ev.coords[node]
    if math.dist(xy,centre)>300:continue  # acquisition radius, NOT spatial matching tolerance
    detour=math.dist(axy,xy)+math.dist(xy,zxy);candidates.append((detour,uid,node,xy))
  # Three distinct existing physical groups; independent of all crash coefficients.
  selected=[];groups=set()
  aliases=bundle.payload['intersection_aliases']
  for detour,uid,node,xy in sorted(candidates):
   group=aliases[uid]
   if group in groups:continue
   groups.add(group);selected.append((node,xy,group))
   if len(selected)==3:break
  choices.append(dict(origin=u,destination=v,via_nodes=[n for n,xy,g in selected]))
  for node,xy,group in selected:
   coords=[a['location'],inverse(*xy),z['location']];body,hit=request(PROJECT/'cache/arc/combined-requests',host,'route','driving',coords,{'overview':'full','geometries':'geojson','annotations':'nodes,distance,duration,weight','steps':'true','continue_straight':'false','radiuses':'0.2;0.2;0.2'})
   try:
    one=compose(body);assert all(math.dist(w['location'],s['location'])<=2e-6 for w,s in zip(one['waypoints'],[a,z]));pid=physical_id(one)
   except (ValueError,AssertionError) as error:attempts.append(dict(origin=u,destination=v,via_node=node,rejected=str(error),cache_hit=hit));continue
   attempts.append(dict(origin=u,destination=v,via_node=node,physical_group=group,path_id=pid,cache_hit=hit))
   if pid not in union['paths']:
    pathfile=out/(pid+'.body.json');save(pathfile,one);support=evaluate_path(context,one,'driving',fields,delivered_support=True);r=one['routes'][0]
    union['paths'][pid]=dict(id=pid,origin=u,destination=v,body=one,body_file=str(pathfile),distance_m=r['distance'],duration_s=r['duration'],routing_weight=r['weight'],preferences=['economic_priority_via'],pushing_bike_m=0.,travel_cost_eur=r['distance']/1000*rule.cost_per_km+r['duration']/3600*rule.labor_per_hour,acquisition_provenance='existing economic OSRM dataset, real OSM via node; no service',**support)
   if pid not in pairs[u,v]['paths']:pairs[u,v]['paths'].append(pid)
  print('Via acquisitions',u,v,len(selected),flush=True)
 union['attempts']+=attempts;union['transitions'],http,hits=continuations(union['paths'],union['snaps'],'driving',PROJECT/'cache/arc/combined-requests',cfg['profiles']['driving'],union['transitions']);save(out/'catalogue-union-raw.json',union);cat,ix,part,report=compile_catalogue(union,context,bundle)
 for name,data in [('catalogue.json',cat),('partition.json',part),('SUPPORT.json',report),('ATTEMPTS.json',attempts),('CHOICES.json',choices)]:save(out/name,data)
 result=dict(complete=True,query_budget=3*len(missing),queries=len(attempts),new_paths=len(set(union['paths'])-original),union_paths=len(union['paths']),usable_paths=len(cat['paths']),missing_OD=report['missing_od_pairs'],seconds=time.perf_counter()-start,new_transition_requests=http,no_optimization=True,selection='at most three distinct physical groups within300mof first unresolved segment, sorted by geometric detour and IDs; no crash-rate ranking',limitation='bounded acquisition, not exhaustive path enumeration');save(out/'RESULT.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
