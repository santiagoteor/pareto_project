"""Sequential resumable definitive arc experiment; never imports search checkpoints."""
import argparse,contextlib,copy,gc,time,sys,zipfile
from pathlib import Path
from datetime import datetime,timezone
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save,sha,key,load_rules,peak_rss
from src.arc_routing.spatial import load_context,model_fields,transfer
from src.arc_routing.catalogue import acquire,continuations
from src.arc_routing.osrm import dataset,docker
from experiments.arc_extension import hydrate,persistent
from experiments.arc_pilot import optimize,csvout
LAST_OUT=None

def wait_pressure():
 # Sequential execution and ordinary OS/virtual-memory management. Never kill a
 # worker for exceeding an estimate; wait only during genuinely critical pressure.
 from portable_runtime import available_memory
 while available_memory()<256*1024**2:
  print('Temporary critical memory pressure; waiting30s, checkpoint preserved',flush=True);time.sleep(30)

def main():
 global LAST_OUT
 ap=argparse.ArgumentParser();ap.add_argument('--config',default='configs/arc-definitive.json');ap.add_argument('--resume');a=ap.parse_args();cfg=read(PROJECT/a.config)
 if cfg.get('schema')=='vehicles-parallel-campaign-1':raise RuntimeError('Prepared RateBundle campaign is gated by D1-D3; do not use the legacy runner')
 gate=read(PROJECT/cfg['readiness_receipt']);assert gate['passed'],'Definitive gate not passed'
 out=Path(a.resume) if a.resume else PROJECT/'outputs/arc/definitive'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');out.mkdir(parents=True,exist_ok=bool(a.resume));print('Output directory:',out,flush=True);LAST_OUT=out
 files=[Path(__file__),PROJECT/'experiments/arc_pilot.py',PROJECT/'experiments/report_arc.py',PROJECT/'experiments/arc_extension.py',PROJECT/'experiments/arc_robustness.py',PROJECT/a.config,*list((PROJECT/'src/arc_routing').glob('*.py'))];sources={str(p.relative_to(PROJECT)):sha(p) for p in files}
 if (out/'sources.json').exists():assert read(out/'sources.json')==sources,'Source/config changed since start'
 else:
  save(out/'sources.json',sources);save(out/'config.json',cfg)
  with zipfile.ZipFile(out/'sources.zip','w',zipfile.ZIP_DEFLATED) as z:
   for f in files:z.write(f,str(f.relative_to(PROJECT)))
 if (out/'COMPLETE.json').exists():
  print('Verified completed campaign:',out,flush=True);return
 state=read(out/'CHECKPOINT.json') if (out/'CHECKPOINT.json').exists() else {'completed':[],'status':'running'};summary=read(out/'summary.json') if (out/'summary.json').exists() else [];state['status']='running';save(out/'CHECKPOINT.json',state);save(PROJECT/'docs/ARC_EXTENSION_PROGRESS.json',dict(state,output=str(out),definitive_started=True))
 def checkpoint(name,info):
  state['completed'].append(name);state['last']=name;state['python_peak_rss_bytes']=peak_rss();save(out/'CHECKPOINT.json',state);save(out/'summary.json',summary);csvout(out/'summary.csv',summary)
  lines=['# Arc experiment results (partial until COMPLETE.json)', '', 'Exploratory fronts conditioned on partial spatial support; no exact global certificate. Nodal contributions remain separate. Missing support is not zero.', '', '| N | Neighborhood | Mode | Field | Vectors | Cost range EUR | Partial H range | Front support range |', '|---:|---|---|---|---:|---|---|---|']
  for row in summary:
   def interval(v):return 'unavailable' if not v else f'{min(v):.6g}?{max(v):.6g}'
   lines.append(f"|{row['size']}|{row['neighborhood']}|{row['mode']}|{row['field']}|{row['nondominated_vectors']}|{interval(row['cost_range'])}|{interval(row.get('historical_range'))}|{interval(row['front_coverage'])}|")
  lines+=['', 'Blocked cases: '+', '.join(state.get('blocked_cases',{})), 'Budgets are bounded; inspect per-job cap diagnostics and histories before interpreting convergence.']
  (out/'summary.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
  save(PROJECT/'docs/ARC_EXTENSION_PROGRESS.json',dict(state,output=str(out),definitive_started=True));print(name,info,flush=True)
 _,_,rules,cost=load_rules();context=load_context();trans,tmeta=transfer(context,PROJECT/'cache/arc/transfer');context._arc_transfer_identity=trans['identity']
 fields,excluded,provenance=model_fields(cfg['models'],cfg['periods'],cfg['modes']);save(out/'excluded_models.json',excluded);save(out/'fields_provenance.json',provenance);save(out/'transfer.json',tmeta)
 from statistical_data import population
 from instances import generate
 data=population();input_identity={'transfer':trans['identity'],'fields':provenance,'population':key(data)}
 if (out/'input_identity.json').exists():assert read(out/'input_identity.json')==input_identity,'Scientific inputs changed since start'
 else:save(out/'input_identity.json',input_identity)
 for n in cfg['sizes']:
  for barrio in cfg['neighborhoods']:
   instance,source=generate(n,barrio,{'source':'validated_if_available'});base=out/f'N{n}'/barrio;base.mkdir(parents=True,exist_ok=True)
   instance_file=base/'instance.json'
   if instance_file.exists():assert read(instance_file)==instance,'Frozen instance changed'
   else:save(instance_file,instance)
   save(base/'instance_provenance.json',{'source':str(source),'sha256':sha(source),'customers':n,'packages':sum(c['Demand'] for c in instance['clients'])})
   for mode in cfg['modes']:
    wait_pressure();folder=base/mode;folder.mkdir(exist_ok=True);stage=f'N{n}/{barrio}/{mode}/acquisition';catfile=folder/'catalogue.json';selected={k:v for k,v in fields.items() if k.endswith('-'+mode)}
    if n!=8:
     from bootstrap import DATA
     source_table=DATA/f'biobjective/runs/extension-007/N{n}-{barrio}-{mode}/table.http.json'
     snaps=read(source_table)['payload']['sources'];groups={}
     for i,w in enumerate(snaps):groups.setdefault(tuple(w['location']),[]).append(i)
     duplicates=[{'location':xy,'indices':ii,'customers':[instance['clients'][i-1].get('customer_id',i) if i else 'depot' for i in ii]} for xy,ii in groups.items() if len(ii)>1]
     if duplicates:
      evidence={'size':n,'neighborhood':barrio,'mode':mode,'reason':'Coincident archived service points require zero-length OD/continuation semantics, not implemented or silently merged','source':str(source_table),'source_sha256':sha(source_table),'duplicate_groups':duplicates,'instances_modified':False}
      save(folder/'BLOCKED.json',evidence);state.setdefault('blocked_cases',{})[f'N{n}/{barrio}/{mode}']=evidence;save(out/'CHECKPOINT.json',state);print('BLOCKED',evidence,flush=True);continue
    if stage not in state['completed']:
     started=time.perf_counter();cat=None;receipts={}
     for pref in cfg['acquisition_preferences']:
      selector=pref['selector'].format(mode=mode)
      if selector not in fields:
       receipts[pref['name']]={'excluded':'No admissible selector fit','field':selector};continue
      settings=dict(cfg,unknown_guard_seconds_per_km=pref['guard']);host,receipt=dataset(mode,pref['name'],pref['alpha'],fields[selector],trans,settings,rules[mode]);receipts[pref['name']]=receipt
      try:part=acquire(instance,mode,{pref['name']:host},context,selected,PROJECT/'cache/arc/http',rules[mode],cfg['profiles'][mode],barrio)
      finally:docker(['stop',receipt['container']])
      if cat is None:cat=part
      else:
       for pid,p in part['paths'].items():
        if pid in cat['paths']:
         q=cat['paths'][pid];assert abs(p['distance_m']-q['distance_m'])<=.11 and abs(p['duration_s']-q['duration_s'])<=.11,'Same physical identity changed distance/duration'
       cat['paths'].update(part['paths']);cat['transitions'].update(part['transitions']);pairs={(p['u'],p['v']):p for p in cat['pairs']}
       for p in part['pairs']:
        for pid in p['paths']:
         if pid not in pairs[p['u'],p['v']]['paths']:pairs[p['u'],p['v']]['paths'].append(pid)
     assert cat is not None
     cat['transitions'],http,hits=continuations(cat['paths'],cat['snaps'],mode,PROJECT/'cache/arc/http',cfg['profiles'][mode],cat['transitions']);save(catfile,persistent(cat));save(folder/'datasets.json',receipts);result={'seconds':time.perf_counter()-started,'paths':len(cat['paths']),'directed_pairs':len(cat['pairs']),'additional_continuation_queries':http,'additional_continuation_hits':hits,'shared_across_fields':True};save(folder/'preprocessing.json',result);checkpoint(stage,result)
    else:cat=hydrate(catfile)
    for label,rates in selected.items():
     wait_pressure();dest=folder/label;dest.mkdir(exist_ok=True);stage=f'N{n}/{barrio}/{mode}/{label}/search';years=list(range(int(label[:4]),int(label[5:9])+1))
     if stage not in state['completed'] and (dest/'COMPLETE.json').exists():
      receipt=read(dest/'COMPLETE.json');assert receipt['source_identity']==key(sources),'Unjournaled stage has different sources'
      if not any(r.get('size')==n and r.get('neighborhood')==barrio and r.get('field')==label for r in summary):summary.append(dict(size=n,neighborhood=barrio,mode=mode,field=label,**{k:v for k,v in receipt.items() if k not in ('field','source_identity')}))
      checkpoint(stage,{'adopted_complete_unjournaled_stage':True})
     if stage not in state['completed']:
      result=optimize(cat,instance,rules[mode],rates,cfg['search'],dest,mode,context,data['events'],years,cost);save(dest/'COMPLETE.json',dict(result,field=label,source_identity=key(sources)));summary.append(dict(size=n,neighborhood=barrio,mode=mode,field=label,**result));checkpoint(stage,result);context.ev._visits_cache.clear();gc.collect()
     stage=f'N{n}/{barrio}/{mode}/{label}/robustness'
     if stage not in state['completed']:
      from experiments.arc_robustness import run_robustness
      started=time.perf_counter();run_robustness(cat,instance,label,provenance[label],dest,dest/'robustness',data,cfg['robustness']);checkpoint(stage,{'seconds':time.perf_counter()-started});gc.collect()
    del cat;gc.collect()
 assert all(sha(PROJECT/k)==v for k,v in sources.items()),'Sources changed while running'
 state['status']='completed with explicitly blocked cases' if state.get('blocked_cases') else 'complete';save(out/'COMPLETE.json',state);save(out/'CHECKPOINT.json',state);save(PROJECT/'docs/ARC_EXTENSION_PROGRESS.json',dict(state,output=str(out),definitive_started=True));print('Completed:',out,flush=True)
if __name__=='__main__':
 try:main()
 except BaseException as error:
  if LAST_OUT is not None:
   cp=LAST_OUT/'CHECKPOINT.json';state=read(cp) if cp.exists() else {'completed':[]};state.update(status='interrupted' if isinstance(error,KeyboardInterrupt) else 'failed; completed stages preserved',error=str(error));save(cp,state);save(LAST_OUT/('FAILURE-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.json'),state);save(PROJECT/'docs/ARC_EXTENSION_PROGRESS.json',dict(state,output=str(LAST_OUT),definitive_started=True))
  raise
