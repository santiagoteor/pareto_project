"""Bounded recovery of blocked N8 modes; never repeat completed parent cases."""
import copy,json,math,os,time,traceback
from pathlib import Path
from bootstrap import PROJECT,CODE,activate
activate()
from src.arc_routing.common import read,save,load_rules,sha,key
from src.arc_routing.osrm import docker,request,HOST_BINDINGS
from src.arc_routing.catalogue import physical_id,continuations
from src.arc_routing.spatial import load_context,evaluate_path
from src.arc_routing.combined_pipeline import compile_catalogue
from experiments.combined_rates_pilot import preflight,prepare,compute
from portable_runtime import file_lock
PARENT=PROJECT/'outputs/arc/combined-pilot/combined-pilot-20261202-eligible-v2'
OUT=PROJECT/'outputs/arc/combined-pilot/combined-pilot-20261202-eligible-recovery-v1'
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 with file_lock(OUT/'DRIVER.lock',native=True):return run()
def run():
 cfg=read(CODE/'configs/combined-rates-pilot-eligible.json');receipt,b=preflight(cfg);assert receipt['ready'];context=load_context();_,_,rules,_=load_rules();ds=read(PARENT/'DATASETS.json')
 save(OUT/'SOURCES.json',dict(runtime=str(CODE),source={str(f.relative_to(CODE)):sha(f) for f in [Path(__file__),CODE/'experiments/combined_rates_pilot.py',*sorted((CODE/'src/arc_routing').glob('*.py'))]},parent=str(PARENT),rule='same instances/rates/costs/budgets; acquire only alternatives from existing approved OSRM datasets; never import optimization results'))
 for area in cfg['neighborhoods']:
  inst=PARENT/f'audit/{area}/instance.json'
  if not inst.exists():continue
  for mode in cfg['modes']:
   parent=PARENT/f'N8/{area}/{mode}';case=OUT/f'N8/{area}/{mode}'
   if (parent/'COMPLETE.json').exists() or (case/'COMPLETE.json').exists():continue
   case.mkdir(parents=True,exist_ok=True);save(OUT/'DRIVER.json',dict(pid=os.getpid(),status='recovering',area=area,mode=mode))
   try:
    rawfile=case/'catalogue-raw.json';union=read(rawfile) if rawfile.exists() else copy.deepcopy(read(parent/'catalogue-raw.json'));before=set(union['paths']);pairs={(r['u'],r['v']):r for r in union['pairs']};fields={'combined_corridor_component':{u:r['mean'] for u,r in b[mode].payload['corridors'].items() if r['mean'] is not None}};attempts=read(case/'ACQUISITION.json') if (case/'ACQUISITION.json').exists() else [];rule=rules[mode]
    def acquire_pairs(ods):
     for pref,record in ds[mode].items():
      host='http://'+docker(['port',record['container'],'5000/tcp']).splitlines()[0];HOST_BINDINGS[host]=record['identity']
      for u,v in ods:
       if any(r.get('preference')==pref and r.get('u')==u and r.get('v')==v for r in attempts):continue
       try:
        a,z=union['snaps'][u],union['snaps'][v];body,hit=request(PROJECT/'cache/arc/combined-requests',host,'route',mode,[a['location'],z['location']],{'overview':'full','geometries':'geojson','annotations':'nodes,distance,duration,weight','steps':'true','continue_straight':'false','radiuses':'0.2;0.2','alternatives':'true'})
        if any(math.dist(w['location'],q['location'])>2e-6 for w,q in zip(body['waypoints'],[a,z])):raise ValueError('Alternative changed frozen service snap')
        for r in body['routes']:
         one=dict(body,routes=[r]);pid=physical_id(one)
         if pid not in union['paths']:
          support=evaluate_path(context,one,mode,fields,delivered_support=True);pathfile=case/'bodies'/(pid+'.json');save(pathfile,one)
          union['paths'][pid]=dict(id=pid,origin=u,destination=v,body=one,body_file=str(pathfile),distance_m=r['distance'],duration_s=r['duration'],routing_weight=r['weight'],preferences=[pref],pushing_bike_m=sum(s['distance'] for l in r['legs'] for s in l['steps'] if s.get('mode')=='pushing bike'),travel_cost_eur=r['distance']/1000*rule.cost_per_km+r['duration']/3600*rule.labor_per_hour,acquisition_provenance='bounded OSRM alternatives; unchanged preference datasets and service snaps',**support)
         if pid not in pairs[u,v]['paths']:pairs[u,v]['paths'].append(pid)
        attempts.append(dict(preference=pref,u=u,v=v,routes=len(body['routes']),cache_hit=hit))
       except Exception as error:attempts.append(dict(preference=pref,u=u,v=v,error=repr(error)))
      save(rawfile,union);save(case/'ACQUISITION.json',attempts)
    # First64queries per blocked mode: depot pairs only. No full288query sweep unless this gate passes.
    acquire_pairs([(u,v) for i in range(1,9) for u,v in [(0,i),(i,0)]])
    cat,ix,part,report=compile_catalogue(union,context,b[mode]);save(case/'SUPPORT.json',report)
    missing_depot=[(u,v) for i in range(1,9) for u,v in [(0,i),(i,0)] if not any(r['u']==u and r['v']==v for r in cat['pairs'])]
    print('RECOVERY',area,mode,'paths',len(union['paths']),'admitted',len(cat['paths']),'missing_depot',missing_depot,flush=True)
    if missing_depot:save(case/'BLOCKED.json',dict(error='Bounded alternative acquisition still lacks supported depot connections',missing_depot=missing_depot,new_paths=len(set(union['paths'])-before),requests=len(attempts),scope='acquired domain only; no global infeasibility claim'));continue
    acquire_pairs([(u,v) for u in range(1,9) for v in range(1,9) if u!=v])
    union['transitions'],_,_=continuations(union['paths'],union['snaps'],mode,PROJECT/'cache/arc/combined-requests',cfg['profiles'][mode],union['transitions']);save(rawfile,union)
    local=copy.deepcopy(cfg);local['allow_sparse_supported_domain']=True;local['versioned_instances']={f'N8/{area}':dict(path=str(inst.relative_to(PROJECT)),sha256=sha(inst))};save(case/'resolved-config.json',local)
    prepared=prepare(local,OUT,8,area,mode,b[mode]);print('OPTIMIZATION',area,mode,flush=True);result=compute(local,prepared,b[mode]);print('COMPLETE',area,mode,json.dumps(result),flush=True)
   except Exception as e:save(case/'BLOCKED.json',dict(error=repr(e),traceback=traceback.format_exc()));print('BLOCKED',area,mode,repr(e),flush=True)
 save(OUT/'DRIVER.json',dict(pid=os.getpid(),status='finished'));return 0
if __name__=='__main__':raise SystemExit(main())
