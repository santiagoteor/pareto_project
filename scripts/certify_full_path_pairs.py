"""Isolated exact full-OD witnesses for a failed short stop certificate."""
import json,time,subprocess,requests
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import key,read,save,sha

def signature(leg):
 return key(dict(nodes=leg['annotation']['nodes'],distances=leg['annotation']['distance'],durations=leg['annotation']['duration'],distance=leg['distance'],duration=leg['duration'],step_geometry=[c for s in leg['steps'] for c in s['geometry']['coordinates']]))

def certify(cat,stop,out,container='pareto-arc-555adf1d0acdd3fcfb'):
 out=Path(out);out.mkdir(parents=True,exist_ok=True);started=time.perf_counter()
 image=subprocess.check_output(['docker','inspect',container,'--format','{{.Image}}'],text=True).strip()
 ports=subprocess.run(['docker','port',container,'5000/tcp'],capture_output=True,text=True)
 if ports.returncode or not ports.stdout.strip():
  subprocess.run(['docker','start',container],check=True,capture_output=True);ports=subprocess.run(['docker','port',container,'5000/tcp'],capture_output=True,text=True,check=True)
 host='http://'+ports.stdout.strip().splitlines()[0]
 for attempt in range(30):
  try:
   requests.get(host+'/nearest/v1/driving/2.154321,41.387860',timeout=2).raise_for_status();break
  except requests.RequestException:time.sleep(1)
 else:raise RuntimeError('Isolated certificate service unavailable')
 incoming={};outgoing={} 
 for pid,p in cat['paths'].items():
  if p['destination']!=stop and p['origin']!=stop:continue
  body=p.get('body') or read(p['body_file']);leg=body['routes'][0]['legs'][0]
  if p['destination']==stop:incoming.setdefault(p['origin'],{}).setdefault(signature(leg),[]).append(pid)
  if p['origin']==stop:outgoing.setdefault(p['destination'],{}).setdefault(signature(leg),[]).append(pid)
 certs=dict(cat.get('path_transitions',{}));attempts=[]
 for u,ins in sorted(incoming.items()):
  for v,outs in sorted(outgoing.items()):
   if u==v and u!=0:continue
   coords=[cat['snaps'][i]['location'] for i in [u,stop,v]]
   identity=key(dict(container=container,image=image,coords=coords,continue_straight=False));f=out/(identity+'.json');hit=f.exists()
   if hit:body=read(f)
   else:
    url=host+'/route/v1/driving/'+';'.join(f'{x:.7f},{y:.7f}' for x,y in coords)
    r=requests.get(url,params=dict(overview='full',geometries='geojson',annotations='nodes,distance,duration,weight',steps='true',continue_straight='false'),timeout=45);r.raise_for_status();body=r.json();save(f,body)
   legs=body.get('routes',[{}])[0].get('legs',[]) if body.get('code')=='Ok' else []
   aa=ins.get(signature(legs[0]),[]) if len(legs)==2 else [];bb=outs.get(signature(legs[1]),[]) if len(legs)==2 else []
   # All service locations are fixed; every complete selected leg, its annotation
   # distances/durations and step geometry must match, not only adjacent nodes.
   same_stops=len(body.get('waypoints',[]))==3 and all(w['location']==c for w,c in zip(body['waypoints'],coords))
   count=0
   if same_stops:
    for a in aa:
     for b in bb:
      certs[key([stop,a,b])]=dict(valid=True,kind='exact_full_path_pair',stop=stop,incoming=a,outgoing=b,witness=str(f),witness_sha256=sha(f),container=container,image=image,service_points_unchanged=True,all_leg_signatures_identical=True);count+=1
   attempts.append(dict(origin=u,stop=stop,destination=v,cache_hit=hit,exact_pairs=count,service_points_identical=same_stops,body_sha256=sha(f)))
 cat['path_transitions']=certs
 save(out/'CERTIFICATION.json',dict(queries=sum(not x['cache_hit'] for x in attempts),attempts=attempts,certified_pairs=len(certs),seconds=time.perf_counter()-started,selected_paths_changed=False,rule='Exact complete leg nodes, geometry, annotation durations/distances, scalar leg distances/durations and all fixed service locations; no new path or relaxed short-witness tolerance'))
 return cat
