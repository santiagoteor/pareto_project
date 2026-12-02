"""Certify via-node movements without an intermediate stopping waypoint."""
from pathlib import Path
import json,copy,math
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save
from src.arc_routing.osrm import docker,request,HOST_BINDINGS
from src.arc_routing.spatial import load_context
from src.arc_routing.combined_pipeline import compile_catalogue
from experiments.combined_rates_pilot import preflight
from pyproj import Transformer
base=PROJECT/'outputs/development/combined-repair-v4/acquisition';out=base/'via';old=read(base/'alternatives/catalogue-union-raw.json');raw=read(out/'catalogue-union-raw.json');context=load_context();ds=read(base/'datasets.json')['economic_priority'];host='http://'+docker(['port',ds['container'],'5000/tcp']).splitlines()[0];HOST_BINDINGS[host]=ds['identity'];inverse=Transformer.from_crs(25831,4326,always_xy=True).transform
attempts=read(out/'ATTEMPTS.json');new=set(raw['paths'])-set(old['paths']);results=[];accepted=set()
for pid in sorted(new):
 p=raw['paths'][pid];node=str(next(a['via_node'] for a in attempts if a.get('path_id')==pid));nodes=[str(n) for n in p['body']['routes'][0]['legs'][0]['annotation']['nodes']];proofs=[]
 for i in [i for i,n in enumerate(nodes) if n==node and 0<i<len(nodes)-1]:
  a,b,c=nodes[i-1:i+2]
  if a==c or any(n not in context.ev.coords for n in [a,b,c]):proofs.append({'valid':False,'reason':'uncertified_Uturn_or_missing_node'});continue
  xy=context.ev.coords[b];coords=[]
  for n in [a,c]:
   z=context.ev.coords[n];length=math.dist(xy,z);f=min(3.,.45*length)/length;coords.append(inverse(xy[0]+f*(z[0]-xy[0]),xy[1]+f*(z[1]-xy[1])))
  witness,hit=request(PROJECT/'cache/arc/combined-requests',host,'route','driving',coords,{'overview':'full','geometries':'geojson','annotations':'nodes,distance,duration,weight','steps':'true','continue_straight':'false'})
  actual=[str(n) for n in witness['routes'][0]['legs'][0]['annotation']['nodes']];valid=actual==[a,b,c] and witness['routes'][0]['distance']<=10.
  proofs.append({'valid':valid,'expected':[a,b,c],'actual':actual,'distance_m':witness['routes'][0]['distance'],'cache_hit':hit})
 valid=bool(proofs) and all(x['valid'] for x in proofs);results.append({'path_id':pid,'via_node':node,'certified':valid,'movement_witnesses':proofs})
 if valid:accepted.add(pid)
verified=copy.deepcopy(raw);verified['paths']={pid:p for pid,p in raw['paths'].items() if pid not in new or pid in accepted};verified['pairs']=[dict(r,paths=[pid for pid in r['paths'] if pid in verified['paths']]) for r in raw['pairs']];cfg=read(PROJECT/'configs/combined-rates-pilot.json');_,bundles=preflight(cfg);cat,ix,part,report=compile_catalogue(verified,context,bundles['driving'])
for name,data in [('TURN_CERTIFICATES.json',results),('catalogue-verified-union-raw.json',verified),('SUPPORT-VERIFIED.json',report),('catalogue-verified.json',cat),('partition-verified.json',part)]:save(out/name,data)
print(json.dumps({'new_via_candidates':len(new),'turn_certified':len(accepted),'strictly_supported_paths':len(cat['paths']),'missing_OD':report['missing_od_pairs']}))
