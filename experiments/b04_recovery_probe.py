"""Bounded acquisition/validation for B04; never runs optimization."""
import copy,json,ijson,re,requests,urllib.parse
from pathlib import Path
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save,sha,key
from src.arc_routing.spatial import load_context,evaluate_path
from src.arc_routing.access_approximation import AccessContext
from src.arc_routing.combined_pipeline import compile_catalogue
from src.arc_routing.catalogue import acquire,physical_id,continuations
from src.arc_routing.osrm_recovery import request_route,ODRequestRejected
from experiments.unified_resources import resources
from experiments.unified_preparation import witness
from experiments.scientific_campaign import bundle_for

PARENT=PROJECT/'outputs/arc/scientific-final-20261205-unified-r3'
OUT=PROJECT/'outputs/arc/scientific-final-20261205-b04-recovery'
DOC=PROJECT/'docs/others/scientific-campaign-final/b04-recovery'

def main():
 OUT.mkdir(parents=True,exist_ok=True);DOC.mkdir(parents=True,exist_ok=True)
 if (OUT/'WALKING_PROBE.json').exists():
  previous=read(OUT/'WALKING_PROBE.json')
  if previous.get('probe_schema')=='pinned-waypoint-v2':return previous
  save(OUT/'WALKING_PROBE.v1.json',previous)
 cfg=read(PROJECT/'configs/scientific-campaign-unified.json');registry=read(PARENT/'INPUT_REGISTRY.json');cell=next(c for c in registry if c['case']=='N50-B04-walking')
 failed=read(PARENT/'domains/N50-B04-walking/catalogue.json');inst=read(PARENT/'domains/N50-B04-walking/instance.json');snaps=failed['snaps'];base=load_context();bundle=bundle_for(cfg,'walking');hosts,fields,rule,datasets=resources(cfg,cell,base,bundle)
 # Capture the actual rejected response and the validated fixed-endpoint recovery.
 text=(PARENT/'logs/prepare_N50-B04-driving.stderr.log').read_text(encoding='utf-8');url=re.search(r'Bad Request for url: (\S+)',text).group(1);u=urllib.parse.urlsplit(url);params=dict(urllib.parse.parse_qsl(u.query));coords=[[float(z) for z in point.split(',')] for point in u.path.split('/')[-1].split(';')]
 body,hit,http=request_route(PROJECT/'cache/arc/combined-requests','http://'+u.netloc,'driving',coords,params);save(DOC/'HTTP400_RECOVERY.json',{'original_url':url,'attempts':http,'recovered_distance_m':body['routes'][0]['distance'],'recovered_duration_s':body['routes'][0]['duration'],'response_sha256':key(body),'fixed_endpoints_unchanged':True})
 mini=dict(inst,clients=[inst['clients'][30]],service_points={'walking':[snaps[0],snaps[31]]})
 rawfile=OUT/'walking-probe/direct-raw.json';rawfile.parent.mkdir(exist_ok=True,parents=True)
 if rawfile.exists():raw=read(rawfile)
 else:
  raw=acquire(mini,'walking',hosts,base,fields,PROJECT/'cache/arc/combined-requests',rule,cfg['profiles']['walking'],support_policy='final_rates');save(rawfile,raw)
 context=AccessContext(base,bundle,'walking');context.bind(raw);cat,index,part,report=compile_catalogue(raw,context,bundle,endpoint_rule='adaptive');save(OUT/'walking-probe/DIRECT_SUPPORT.json',report)
 valid=False;failure=None
 try:validation=witness(cat,mini,rule,bundle,index,part,cfg['search_limits']);valid=True
 except (ValueError,AssertionError) as e:failure=str(e);validation=None
 via_attempts=[]
 if not valid:
  pairs={(p['u'],p['v']) for p in failed['pairs']};vias=[i for i in range(1,51) if i!=31 and all(pair in pairs for pair in [(0,i),(i,31),(31,i),(i,0)])][:3]
  for via in vias:
   for name,host in hosts.items():
    for a,b in [(0,31),(31,0)]:
     coords=[snaps[a]['location'],snaps[via]['location'],snaps[b]['location']]
     try:
      body,hit,trace=request_route(PROJECT/'cache/arc/combined-requests',host,'walking',coords,{'overview':'full','geometries':'geojson','annotations':'nodes,distance,duration,weight','steps':'true','continue_straight':'false','waypoints':'0;2'})
      if len(body['routes'][0]['legs'])!=1:raise ValueError('OSRM did not provide a single-leg physical OD; no synthetic concatenation')
      r=body['routes'][0];pid=physical_id(body);support=evaluate_path(base,body,'walking',fields,delivered_support=True)
      x=dict(id=pid,origin=0 if a==0 else 1,destination=1 if b==31 else 0,body=body,distance_m=r['distance'],duration_s=r['duration'],travel_cost_eur=r['distance']/1000*rule.cost_per_km+r['duration']/3600*rule.labor_per_hour,pushing_bike_m=0.,preferences=[name+'-via-'+str(via)],acquisition_provenance={'via_existing_service_point':via,'no_delivery_or_service_at_via':True,'http_recovery':trace},**support)
      raw['paths'][pid]=x;pair=next((q for q in raw['pairs'] if (q['u'],q['v'])==(x['origin'],x['destination'])),None)
      if pair is None:pair=dict(u=x['origin'],v=x['destination'],paths=[]);raw['pairs'].append(pair)
      if pid not in pair['paths']:pair['paths'].append(pid)
      via_attempts.append({'via':via,'preference':name,'OD':[a,b],'path_id':pid,'distance_m':r['distance']})
     except (ODRequestRejected,ValueError) as e:via_attempts.append({'via':via,'preference':name,'OD':[a,b],'rejected':str(e)})
   raw['transitions'],_,_=continuations(raw['paths'],raw['snaps'],'walking',PROJECT/'cache/arc/combined-requests',cfg['profiles']['walking'],existing=raw['transitions'])
   context=AccessContext(base,bundle,'walking');context.bind(raw);cat,index,part,report=compile_catalogue(raw,context,bundle,endpoint_rule='adaptive')
   try:validation=witness(cat,mini,rule,bundle,index,part,cfg['search_limits']);valid=True;break
   except (ValueError,AssertionError) as e:failure=str(e)
  save(OUT/'walking-probe/VIA_RAW.json',raw);save(OUT/'walking-probe/VIA_SUPPORT.json',report)
 result={'probe_schema':'pinned-waypoint-v2','complete':True,'direct_or_bounded_via_recovered':valid,'validation':validation,'last_failure':failure,'original_customer':inst['clients'][30],'new_paths':len(raw['paths']),'via_attempts':via_attempts,'candidate_vias_maximum':3,'unchanged_customer_and_demand':True,'optimization_run':False}
 if valid:
  # Merge only physically acquired OD alternatives. The original catalogue remains untouched.
  previous=read(PARENT/'preparation/N50-B04-walking/catalogue-raw.json')
  for pid,p in raw['paths'].items():
   p=dict(p,origin=31 if p['origin']==1 else 0,destination=31 if p['destination']==1 else 0)
   if pid in previous['paths']:
    old=previous['paths'][pid]
    if abs(old['distance_m']-p['distance_m'])>.11 or abs(old['duration_s']-p['duration_s'])>.11:raise ValueError('Physical duplicate has inconsistent travel measurements')
   previous['paths'][pid]=p
   pair=next((q for q in previous['pairs'] if (q['u'],q['v'])==(p['origin'],p['destination'])),None)
   if pair is None:pair=dict(u=p['origin'],v=p['destination'],paths=[]);previous['pairs'].append(pair)
   if pid not in pair['paths']:pair['paths'].append(pid)
  previous['transitions'],_,_=continuations(previous['paths'],previous['snaps'],'walking',PROJECT/'cache/arc/combined-requests',cfg['profiles']['walking'],existing=previous['transitions'])
  dest=OUT/'preparation/N50-B04-walking/catalogue-raw.json';save(dest,previous);result['updated_raw_catalogue']=str(dest);result['sha256']=sha(dest)
 save(OUT/'WALKING_PROBE.json',result);save(DOC/'WALKING_PROBE.json',result);print(json.dumps(result),flush=True);return result
if __name__=='__main__':main()
