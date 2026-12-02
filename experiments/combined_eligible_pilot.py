"""Authorized deterministic N8 eligibility amendment; isolated, resumable pilot."""
import copy,csv,hashlib,json,os,time,traceback
from pathlib import Path
from bootstrap import PROJECT,CODE,DATA,activate
activate()
from src.arc_routing.common import read,save,sha,key,load_rules
from src.arc_routing.spatial import load_context,transfer
from src.arc_routing.osrm import dataset,request
from src.arc_routing.catalogue import acquire
from src.arc_routing.combined_pipeline import compile_catalogue
from experiments.combined_rates_pilot import preflight,frozen_instance,prepare,compute
from portable_runtime import file_lock
RUN='combined-pilot-20261202-eligible-v2'
OUT=PROJECT/'outputs/arc/combined-pilot'/RUN

def audit(file,row):
 rows=read(file) if file.exists() else [];rows.append(row);save(file,rows)

def main():
 OUT.mkdir(parents=True,exist_ok=True)
 with file_lock(OUT/'DRIVER.lock',native=True):return execute()

def execute():
 start=time.time();cfg=read(CODE/'configs/combined-rates-pilot-eligible.json');status,bundles=preflight(cfg)
 if not status['ready']:raise ValueError(status)
 save(OUT/'DRIVER.json',dict(pid=os.getpid(),status='preparing',runtime=str(CODE),run_id=RUN))
 sources={str(f.relative_to(CODE)):sha(f) for f in [Path(__file__),CODE/'experiments/combined_rates_pilot.py',*sorted((CODE/'src/arc_routing').glob('*.py'))]}
 identity=key(dict(config=cfg,sources=sources,rates={m:b.payload for m,b in bundles.items()}))
 if (OUT/'IDENTITY.json').exists() and read(OUT/'IDENTITY.json')['identity']!=identity:raise ValueError('Frozen runtime identity changed')
 save(OUT/'IDENTITY.json',dict(identity=identity,sources=sources,config=cfg))
 context=load_context();tr,trmeta=transfer(context,PROJECT/'cache/arc/combined-transfer',delivered_support=True);context._arc_transfer_identity=tr['identity'];_,_,rules,_=load_rules()
 hosts={};fields={};dataset_records=read(PROJECT/'outputs/arc/combined-pilot/combined-pilot-20261202-eligible-v1/DATASETS.json')
 from src.arc_routing.osrm import docker,HOST_BINDINGS
 for mode in cfg['modes']:
  hosts[mode]={};fields[mode]={'combined_corridor_component':{u:r['mean'] for u,r in bundles[mode].payload['corridors'].items() if r['mean'] is not None}}
  for pref in cfg['acquisition_preferences']:
   name=pref['name'];record=dataset_records[mode][name];folder=Path(record['folder']);ready=read(folder/'READY.json')
   assert ready['binding']==record['binding'] and sha(folder/'profile.lua')==record['profile_sha256'] and sha(folder/'weights.lua')==record['weights_sha256']
   assert record['binding']['transfer']==tr['identity'] and record['binding']['alpha']==pref['alpha']
   host='http://'+docker(['port',record['container'],'5000/tcp']).splitlines()[0];HOST_BINDINGS[host]=record['identity'];hosts[mode][name]=host
 print('REUSED all12 validated datasets; no new preprocessing',flush=True)
 save(OUT/'DATASETS.json',dataset_records)
 service_file=DATA/'outputs/harmonized-generation/full/service_points.csv';service=list(csv.DictReader(service_file.open(encoding='utf-8-sig')))
 def snap(point,mode,scenario,identifier):
  old=next((r for r in service if r['scenario_id']==scenario and r['mode']==mode and r['point_id']==identifier),None)
  if old:return dict(postal=list(point),location=[float(old['snap_lon']),float(old['snap_lat'])],distance_m=float(old['postal_snap_distance_m']),source=str(service_file),source_sha256=sha(service_file))
  body,_=request(PROJECT/'cache/arc/combined-requests',cfg['profiles'][mode],'nearest',mode,[point],{'number':1});w=body['waypoints'][0]
  return dict(postal=list(point),location=w['location'],distance_m=w['distance'],source='versioned deterministic official-address reserve; existing OSRM nearest',profile=cfg['profiles'][mode])
 for area in cfg['neighborhoods']:
  ad=OUT/'audit'/area;ad.mkdir(parents=True,exist_ok=True);instfile=ad/'instance.json';accepted_file=ad/'ACCEPTED.json'
  if not instfile.exists():
   original,originalfile=frozen_instance(8,area,'driving');save(ad/'ORIGINAL_PROVENANCE.json',dict(path=str(originalfile),sha256=sha(originalfile)));save(ad/'original-instance.json',original)
   pool=PROJECT/f'research/harmonized-instances/inventory/eligible_{area}.csv'
   rows=list(csv.DictReader(pool.open(encoding='utf-8-sig')));excluded={c['address_id'] for c in original['clients']}
   reserves=sorted([r for r in rows if r['address_id'] not in excluded],key=lambda r:(hashlib.sha256(('N8-eligibility-20261202|'+area+'|'+r['address_id']).encode()).hexdigest(),r['address_id']))[:64]
   candidates=original['clients']+[dict(r,Longitude=float(r['lon']),Latitude=float(r['lat']),customer_id='RESERVE-'+r['address_id']) for r in reserves]
   save(ad/'SELECTION_RULE.json',dict(original_sha256=sha(originalfile),pool=str(pool),pool_sha256=sha(pool),reserve_order='SHA256(N8-eligibility-20261202|area|address_id), then address_id',max_reserves=64,criteria='Common instance: original-first then deterministic reserves; select certified independent service under first available primary profile, driving priority; test every mode independently, retain sparse supported OD arcs only; no rate magnitude/cost/outcome selection; joint-mode attempt preserved in eligible-v1',demand_policy='Original eight slot demands conserved in acceptance order',candidate_ids=[c['address_id'] for c in candidates]))
   accepted=read(accepted_file) if accepted_file.exists() else [];tested={r['address_id'] for r in read(ad/'CANDIDATES.json')} if (ad/'CANDIDATES.json').exists() else set()
   for candidate in candidates:
    if len(accepted)==8:break
    if candidate['address_id'] in tested:continue
    proposal=copy.deepcopy(original);proposal['clients']=copy.deepcopy(accepted)+[copy.deepcopy(candidate)];proposal['scenario_id']=RUN+'-'+area;proposal['service_points']={}
    for i,c in enumerate(proposal['clients']):c['Demand']=original['clients'][i]['Demand']
    attempt=ad/'candidates'/candidate['address_id'];attempt.mkdir(parents=True,exist_ok=True)
    success=True;reasons=[]
    for mode in ['driving']:
     try:
      ids=[original['depot']['id']]+[c['customer_id'] for c in proposal['clients']];coords=[(original['depot']['lon'],original['depot']['lat'])]+[(c['Longitude'],c['Latitude']) for c in proposal['clients']]
      proposal['service_points'][mode]=[snap(q,mode,original['scenario_id'],identifier) for q,identifier in zip(coords,ids)]
      rawfile=attempt/(mode+'-raw.json')
      if rawfile.exists():raw=read(rawfile)
      else:
       raw=acquire(proposal,mode,hosts[mode],context,fields[mode],PROJECT/'cache/arc/combined-requests',rules[mode],cfg['profiles'][mode],neighborhood=area,support_policy='final_rates');save(rawfile,raw)
      cat,ix,part,report=compile_catalogue(raw,context,bundles[mode]);save(attempt/(mode+'-SUPPORT.json'),report)
      from src.arc_routing.combined_history import CombinedFixedPlanDP
      e=CombinedFixedPlanDP(bundles[mode],cat,proposal,rules[mode],visit_index=ix,exclude_origin=False,partition=part,require_complete_visits=True,**cfg['search_limits'])
      if not e.fixed_tour((len(proposal['clients']),)):success=False;reasons.append(dict(mode=mode,reason='No certified capacity/duration/continuation/historical independent tour'));break
     except Exception as e:success=False;reasons.append(dict(mode=mode,error=repr(e)));break
    audit(ad/'CANDIDATES.json',dict(address_id=candidate['address_id'],accepted=success,slot=len(accepted)+1,reasons=reasons));print('ELIGIBILITY',area,candidate['address_id'],success,'accepted',len(accepted)+int(success),reasons,flush=True)
    if success:
     accepted=proposal['clients'];save(accepted_file,accepted)
     if len(accepted)==8:
      proposal['total_packages']=sum(c['Demand'] for c in accepted);assert proposal['total_packages']==60
      proposal['scenario_id']=RUN+'-'+area;proposal['eligibility_audit']=str(ad);save(instfile,proposal)
      for mode in cfg['modes']:
       case=OUT/f'N8/{area}/{mode}';case.mkdir(parents=True,exist_ok=True)
       if (attempt/(mode+'-raw.json')).exists():raw=read(attempt/(mode+'-raw.json'))
       else:
        coords=[(original['depot']['lon'],original['depot']['lat'])]+[(c['Longitude'],c['Latitude']) for c in proposal['clients']];ids=[original['depot']['id']]+[c['customer_id'] for c in proposal['clients']]
        proposal['service_points'][mode]=[snap(q,mode,original['scenario_id'],identifier) for q,identifier in zip(coords,ids)]
        raw=acquire(proposal,mode,hosts[mode],context,fields[mode],PROJECT/'cache/arc/combined-requests',rules[mode],cfg['profiles'][mode],neighborhood=area,support_policy='final_rates')
       save(case/'catalogue-raw.json',raw);save(case/'datasets.json',dataset_records[mode]);save(case/'transfer.json',trmeta)
      save(instfile,proposal)
   if not instfile.exists():save(ad/'BLOCKED.json',dict(reason='Bounded64reserve eligibility exhausted',accepted=len(accepted)));continue
  localcfg=copy.deepcopy(cfg);localcfg['allow_sparse_supported_domain']=True;localcfg['versioned_instances']={f'N8/{area}':dict(path=str(instfile.relative_to(PROJECT)),sha256=sha(instfile))};localcfg.pop('prepared_catalogues',None);save(ad/'resolved-config.json',localcfg)
  for mode in cfg['modes']:
   case=OUT/f'N8/{area}/{mode}'
   if (case/'COMPLETE.json').exists():continue
   save(OUT/'DRIVER.json',dict(pid=os.getpid(),status='running',area=area,mode=mode,runtime=str(CODE),run_id=RUN))
   try:
    prepared=prepare(localcfg,OUT,8,area,mode,bundles[mode]);print('OPTIMIZATION',area,mode,flush=True)
    if not (OUT/'SMOKE.json').exists():save(OUT/'SMOKE.json',compute(localcfg,prepared,bundles[mode],smoke=True))
    result=compute(localcfg,prepared,bundles[mode]);print('COMPLETE',area,mode,json.dumps(result),flush=True)
   except Exception as e:save(case/'BLOCKED.json',dict(error=repr(e),traceback=traceback.format_exc()));print('BLOCKED',area,mode,repr(e),flush=True)
   save(OUT/'PROGRESS.json',dict(completed=[str(f.relative_to(OUT)) for f in OUT.glob('N8/*/*/COMPLETE.json')],blocked=[str(f.relative_to(OUT)) for f in OUT.glob('N8/*/*/BLOCKED.json')]))
 save(OUT/'DRIVER.json',dict(pid=os.getpid(),status='finished',seconds=time.time()-start,run_id=RUN));return 0
if __name__=='__main__':raise SystemExit(main())
