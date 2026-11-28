"""Predeclared arc readiness study; new outputs and resumable stage receipts only."""
import argparse,contextlib,time,copy,sys
from pathlib import Path
from datetime import datetime,timezone
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save,sha,key,load_rules,peak_rss
from src.arc_routing.search import Oracle,solve_native,nondominated
from src.arc_routing.spatial import load_context,transfer
from experiments.arc_pilot import optimize,csvout

def hydrate(path):
 cat=read(path)
 for p in cat['paths'].values():
  p['body']=read(p['body_file']);p['ledger']=read(p['support_file'])['ledger']
 return cat

def persistent(cat):return dict(cat,paths={pid:{k:v for k,v in p.items() if k not in ('body','ledger')} for pid,p in cat['paths'].items()})

def setup_case(spec):
 run=PROJECT/spec['run'];mode=spec['field'].rsplit('-',1)[1];cat=hydrate(run/(mode+'_catalogue.json'));instance=read(run/'instance.json');prov=read(run/'fields_provenance.json');f=read(prov[spec['field']]['file']);rates=dict(zip(f['unit_ids'],f['rates']));cfg=read(run/'config.json');search=copy.deepcopy(cfg['pilot'] if len(instance['clients'])==8 else cfg['benchmark']);curve=read(run/spec['field']/'convergence.json');search['scales']=[x/1.01 for x in curve['reference']];search['reference']=curve['reference'];search['epsilon_values']=sorted({j['epsilon'] for j in read(run/spec['field']/'search_jobs.json') if j['epsilon'] is not None});return run,mode,cat,instance,rates,cfg,search,prov

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--config',default='configs/arc-readiness-study.json');ap.add_argument('--resume');a=ap.parse_args();cfg=read(PROJECT/a.config)
 out=Path(a.resume) if a.resume else PROJECT/'outputs/arc/refinement'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');out.mkdir(parents=True,exist_ok=bool(a.resume));print('Output directory:',out,flush=True)
 sources={str(p.relative_to(PROJECT)):sha(p) for p in [Path(__file__),PROJECT/a.config,PROJECT/'experiments/arc_pilot.py',*list((PROJECT/'src/arc_routing').glob('*.py'))]}
 if (out/'sources.json').exists():
  assert read(out/'sources.json')==sources,'Resume source changed; preserve original and create a new study'
 else:
  save(out/'sources.json',sources);save(out/'config.json',cfg)
 state=read(out/'CHECKPOINT.json') if (out/'CHECKPOINT.json').exists() else {'completed':[],'status':'running'}
 def done(name,info):
  state['completed'].append(name);state['last_result']=info;save(out/'CHECKPOINT.json',state);save(PROJECT/'docs/ARC_EXTENSION_PROGRESS.json',dict(state,output=str(out),definitive_started=False));print(name,info,flush=True)
 from statistical_data import population
 context=load_context();data=population();_,_,rules,cost=load_rules()
 for idx,spec in enumerate(cfg['paired']):
  run,mode,cat,instance,rates,base,search,prov=setup_case(spec)
  for enabled in (False,True):
   name=f'paired-{idx}-'+('substitution' if enabled else 'guide');folder=out/name
   if name in state['completed']:continue
   folder.mkdir(exist_ok=True);sc=dict(search,path_substitution=enabled);years=list(range(int(spec['field'][:4]),int(spec['field'][5:9])+1));t=time.perf_counter()
   result=optimize(cat,instance,rules[mode],rates,sc,folder,mode,context,data['events'],years,cost);save(folder/'result.json',dict(result,case=spec,search_config=sc,wall_seconds=time.perf_counter()-t));context.ev._visits_cache.clear();done(name,result)
 name='continuation'
 if name not in state['completed']:
  spec=cfg[name];run,mode,cat,instance,rates,base,search,prov=setup_case(spec);folder=out/name;folder.mkdir(exist_ok=True);o=Oracle(cat,instance,rules[mode],rates,spec['alpha'],spec['epsilon'],*search['scales']);discoveries=[];started=time.perf_counter()
  def observe(row):
   if row['feasible']:discoveries.append({'seconds':time.perf_counter()-started,'id':row['id'],'objectives':row['objectives'],'path_proposals':o.stats['path_proposals']})
  o.observer=observe
  with (folder/'native.log').open('w',encoding='utf-8') as f,contextlib.redirect_stdout(f):res=solve_native(o,spec['seed'],spec['iterations'])
  history=[e for e in o.profile_history if e['stage']=='m3_ils_iteration'];save(folder/'history.json',o.profile_history);save(folder/'discoveries.json',discoveries);save(folder/'front.json',nondominated(list(o.evaluated.values())))
  result={'seconds':time.perf_counter()-started,'stats':dict(o.stats),'native_stats':res[2],'predeclared_case':spec,'per_cap_best':{str(n):min((e['detail']['best_cost_km'] for e in history if e['detail']['iteration']<=n),default=None) for n in spec['report_caps']},'last_accepted_iteration':max((e['detail']['iteration'] for e in history if e['detail']['accepted']),default=0),'limitation':'One representative case; no global convergence certificate'};save(folder/'result.json',result);done(name,result)
 spec=cfg['acquisition'];run,mode,original,instance,rates,base,search,prov=setup_case(spec);union=copy.deepcopy(original);union['attempts']=list(original['attempts']);trans,meta=transfer(context,PROJECT/'cache/arc/transfer');context._arc_transfer_identity=trans['identity']
 from src.arc_routing.osrm import dataset,docker
 from src.arc_routing.catalogue import acquire,continuations
 fields={}
 for label,p in prov.items():
  if label.endswith('-'+mode):
   f=read(p['file']);fields[label]=dict(zip(f['unit_ids'],f['rates']))
 for variant in spec['variants']:
  name='acquire-'+variant['name'];folder=out/name
  if name not in state['completed']:
   folder.mkdir(exist_ok=True);settings=dict(base,unknown_guard_seconds_per_km=variant['guard']);t=time.perf_counter();host,receipt=dataset(mode,variant['name'],variant['alpha'],fields[variant['selector']],trans,settings,rules[mode])
   save(folder/'dataset.json',receipt)
   try:cat=acquire(instance,mode,{variant['name']:host},context,fields,PROJECT/'cache/arc/http',rules[mode],base['profiles'][mode],base['neighborhood'])
   finally:docker(['stop',receipt['container']])
   save(folder/'catalogue.json',persistent(cat));new=set(cat['paths'])-set(original['paths']);result={'new_paths_vs_original':len(new),'acquired_paths':len(cat['paths']),'new_ids':sorted(new),'seconds':time.perf_counter()-t,'variant':variant,'http_requests':cat['http_requests'],'cache_hits':cat['http_cache_hits']};save(folder/'result.json',result);done(name,result)
  cat=hydrate(folder/'catalogue.json');union['paths'].update(cat['paths']);union['transitions'].update(cat['transitions']);pairs={(p['u'],p['v']):p for p in union['pairs']}
  for pair in cat['pairs']:
   dest=pairs[pair['u'],pair['v']]
   for pid in pair['paths']:
    if pid not in dest['paths']:dest['paths'].append(pid)
 name='union-continuations'
 if name not in state['completed']:
  union['transitions'],http,hits=continuations(union['paths'],union['snaps'],mode,PROJECT/'cache/arc/http',base['profiles'][mode],union['transitions']);save(out/'union_catalogue.json',persistent(union));done(name,{'paths':len(union['paths']),'original_paths':len(original['paths']),'new_transition_requests':http,'transition_cache_hits':hits})
 else:union=hydrate(out/'union_catalogue.json')
 # Same union is evaluated for both fields; normalization and epsilon targets are
 # frozen from each original pilot. A shared prospective reference bounds BOTH pools.
 for label in (spec['field'],'2024-2025-gamma_poisson-'+mode):
  _,_,_,_,rrates,_,sc,_=setup_case(dict(run=spec['run'],field=label));n=len(instance['clients']);common_ref=[1.01*(2*n*max(p['travel_cost_eur'] for p in union['paths'].values())+rules[mode].service_min/60*rules[mode].labor_per_hour*n+1),1.01*(2*n*max(sum(l/1000*rrates[u] for u,l in p['unit_lengths_m'].items()) for p in union['paths'].values())+1)];sc.update(path_substitution=True,reference=common_ref)
  for pool,cat in [('original',original),('union',union)]:
   name='sensitivity-'+label+'-'+pool;folder=out/name
   if name in state['completed']:continue
   folder.mkdir(exist_ok=True);years=list(range(int(label[:4]),int(label[5:9])+1));result=optimize(cat,instance,rules[mode],rrates,sc,folder,mode,context,data['events'],years,cost);save(folder/'result.json',dict(result,search_config=sc));context.ev._visits_cache.clear();done(name,result)
 assert all(sha(PROJECT/k)==v for k,v in sources.items()),'Study source changed while running'
 state.update(status='focused study complete',python_peak_rss_bytes=peak_rss());save(out/'COMPLETE.json',state);save(out/'CHECKPOINT.json',state);save(PROJECT/'docs/ARC_EXTENSION_PROGRESS.json',dict(state,output=str(out),definitive_started=False));print('Completed:',out,flush=True)
if __name__=='__main__':main()
