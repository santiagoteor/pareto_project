"""Separate arc-based pilot. Never resumes any registered-tour campaign."""
import argparse,contextlib,csv,json,os,sys,time,tracemalloc
from pathlib import Path
from datetime import datetime,timezone
from bootstrap import activate,PROJECT,DATA
activate()
from src.arc_routing.common import read,save,sha,key,load_rules
from src.arc_routing.spatial import load_context,model_fields,transfer
from src.arc_routing.osrm import dataset,docker
from src.arc_routing.catalogue import acquire
from src.arc_routing.search import Oracle,solve_native,nondominated
def csvout(p,rows):
 if not rows:return
 keys=sorted(set().union(*(r.keys() for r in rows)));p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,keys);w.writeheader()
  for r in rows:w.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,(dict,list,tuple)) else v for k,v in r.items()})
def plot(path,rows,front,title):
 xs=[r['objectives'][0] for r in rows];ys=[r['objectives'][1] for r in rows]
 if not xs:return
 lo=[min(xs),min(ys)];hi=[max(xs),max(ys)]
 for i in (0,1):
  d=max(hi[i]-lo[i],abs(hi[i])*.04,.001);lo[i]-=.12*d;hi[i]+=.12*d
 def xy(v):return 90+(v[0]-lo[0])/(hi[0]-lo[0])*700,500-(v[1]-lo[1])/(hi[1]-lo[1])*400
 import html
 s=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="620">','<rect width="900" height="620" fill="white"/>','<g font-family="sans-serif" font-size="14">',f'<text x="40" y="28">{html.escape(title)}</text>']
 for i in range(6):
  x=90+700*i/5;y=500-400*i/5
  s += [f'<path d="M{x},100V500 M90,{y}H790" stroke="#ddd" fill="none"/>',f'<text x="{x}" y="525" text-anchor="middle">{lo[0]+(hi[0]-lo[0])*i/5:.4g}</text>',f'<text x="78" y="{y+4}" text-anchor="end">{lo[1]+(hi[1]-lo[1])*i/5:.4g}</text>']
 for data,color,radius in [(rows,'#999',3),(front,'#c62828',5)]:
  for r in data:
   x,y=xy(r['objectives']);s.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"/>')
 s+=['<text x="380" y="565">Operating cost (EUR)</text>','<text transform="translate(20,390) rotate(-90)">Partial historical index</text>','<text x="90" y="600">Grey: retained feasible solutions; red: nondominated. No interpolated fronts.</text>','</g></svg>'];path.write_text('\n'.join(s),encoding='utf-8')
def final_validate(row,cat,rule,cost,context,events,years,mode,rates):
 from context_history import EventGroups
 from statistical_data import GROUP
 eg=EventGroups([e for e in events if e['year'] in years]);nodal=0.;confirmed=pending=0;unit_m={};seen_events=set()
 for tour in row['tours']:
  legs=[cat['paths'][pid] for pid in tour['path_ids']]
  assert tour['feasible']
  km=sum(p['distance_m'] for p in legs)/1000
  _,_,c=cost(distance_km=km,total_duration_min=tour['duration_min'],route_count=1,route_start_time_per_route_min=rule.preparation_min,cost_per_km=rule.cost_per_km,labor_cost_per_hour=rule.labor_per_hour)
  if abs(c-tour['cost_eur'])>1e-8:raise ValueError('GLIMS final cost mismatch')
  ledger=[];interval=0
  for p in legs:
   old=None
   for piece in p['ledger']:
    if piece['interval']!=old:interval+=1;old=piece['interval']
    ledger.append(dict(piece,route=row['id'],interval=interval))
   for u,l in p['unit_lengths_m'].items():unit_m[u]=unit_m.get(u,0.)+l
  visits=context.ev.visits(ledger)
  for v in visits:
   if v['accepted']:
    confirmed+=1;ids=eg.confirmed[v['unit']]&eg.groups[GROUP[mode]];nodal+=len(ids)/len(years);seen_events.update(ids)
   else:pending+=1
 expected_h=sum(length/1000*rates[u] for u,length in unit_m.items())
 if abs(expected_h-row['objectives'][1])>1e-8:raise ValueError('Independent selected-path historical aggregation mismatch')
 row['historical_objective_validated']=True
 row.update(nodal_component=nodal,confirmed_intersection_visits=confirmed,pending_intersection_visits=pending,distinct_nodal_event_count=len(seen_events),physical_paths_preserved=True,glims_cost_validated=True,loaded_cargo_bike_feasibility='not accredited' if mode=='cycling' else 'not applicable',legal_access_certified=False)
 return row
def optimize(cat,instance,rule,rates,cfg,out,mode,context,events,years,cost):
 from statistical_campaign import hypervolume
 import numpy as np
 n=len(instance['clients']);allrows={};jobs=[];curves=[];counter=0;start=time.perf_counter()
 cscale=max(p['travel_cost_eur'] for p in cat['paths'].values())*2*n+rule.service_min/60*rule.labor_per_hour*n+1
 hscale=max(sum(l/1000*rates[u] for u,l in p['unit_lengths_m'].items()) for p in cat['paths'].values())*2*n+1
 cscale,hscale=cfg.get('scales',[cscale,hscale])
 ref=cfg.get('reference',[cscale*1.01,hscale*1.01])
 archive=[]
 def observe(row):
  nonlocal counter,archive
  counter+=1
  novel=row['id'] not in allrows
  if novel:
   allrows[row['id']]=row
   if row['feasible'] and not any(__import__('framework').dominates(r['objectives'],row['objectives']) for r in archive):
    archive=[r for r in archive if not __import__('framework').dominates(row['objectives'],r['objectives'])]+[row]
  if counter%25==0 or (novel and row in archive):
   curves.append({'seconds':time.perf_counter()-start,'evaluation_calls':counter,'unique_solutions':len(allrows),'feasible_solutions':sum(r['feasible'] for r in allrows.values()),'vectors':len(__import__('extension_projection').distinct_vectors(archive)),'hypervolume':hypervolume(archive,ref)})
 def job(alpha,epsilon=None):
  nonlocal counter
  for seed in cfg['seeds']:
   oracle=Oracle(cat,instance,rule,rates,alpha,epsilon,cscale,hscale,path_substitution=cfg.get('path_substitution',True))
   oracle.observer=observe
   t=time.perf_counter()
   with (out/'native_glims.log').open('a',encoding='utf-8') as f,contextlib.redirect_stdout(f):
    returned=solve_native(oracle,seed,cfg['iterations'],cfg.get('patience'))
   returned_row=oracle.evaluate(returned[1])
   # Evaluation counter is updated by the in-memory full-candidate observer.
   for r in oracle.evaluated.values():allrows.setdefault(r['id'],r)
   front=nondominated(list(allrows.values()))
   curves.append({'seconds':time.perf_counter()-start,'evaluation_calls':counter,'unique_solutions':len(allrows),'feasible_solutions':sum(r['feasible'] for r in allrows.values()),'vectors':len(__import__('extension_projection').distinct_vectors(front)),'hypervolume':hypervolume(front,ref)})
   jobs.append({'method':('epsilon_feasibility_first_ils' if cfg.get('path_substitution',True) else 'epsilon_penalty_ils') if epsilon is not None else 'weighted_sum','alpha':alpha,'epsilon':epsilon,'seed':seed,'seconds':time.perf_counter()-t,'native_iterations_completed':returned[2],'native_stagnation_at_return':returned[3],'improvement_history':oracle.profile_history,'stats':dict(oracle.stats),'feasible_distinct':sum(r['feasible'] for r in oracle.evaluated.values()),'returned_id':returned_row['id'],'returned_feasible':returned_row['feasible'],'returned_epsilon_feasible':(returned_row['feasible'] and returned_row['objectives'][1]<=epsilon+1e-8) if epsilon is not None else None,'epsilon_feasible_discovered':sum(r['feasible'] and r['objectives'][1]<=epsilon+1e-8 for r in oracle.evaluated.values()) if epsilon is not None else None})
 for alpha in cfg['weights']:job(alpha)
 front=nondominated(list(allrows.values()))
 if front:
  lo=min(r['objectives'][1] for r in front);hi=max(r['objectives'][1] for r in front)
  if hi-lo>1e-10:
   for epsilon in cfg.get('epsilon_values',np.linspace(lo,hi,cfg['epsilon_targets'])):
    for alpha in cfg['epsilon_guides']:job(alpha,float(epsilon))
 frontier=nondominated(list(allrows.values()))
 for r in frontier:final_validate(r,cat,rule,cost,context,events,years,mode,rates)
 elapsed=time.perf_counter()-start
 validation_overhead=elapsed-sum(j['seconds'] for j in jobs)
 save(out/'evaluated.json',list(allrows.values()));save(out/'front.json',frontier);save(out/'search_jobs.json',jobs);save(out/'convergence.json',{'reference':ref,'definition':'1.01*(2N*maximum acquired OD coefficient + constant service cost + 1); prospective within case','curves':curves,'sampling':'every 25 full-candidate evaluations, nondominated discovery and solve endpoints; full unique population retained'})
 from experiments.report_arc import step_plot
 step_plot(out/'discovery.svg',curves)
 csvout(out/'job_iterations.csv',[dict(method=j['method'],alpha=j['alpha'],epsilon=j['epsilon'],seed=j['seed'],**e['detail']) for j in jobs for e in j['improvement_history'] if e['stage']=='m3_ils_iteration'])
 csvout(out/'solutions.csv',[dict(id=r['id'],cost_eur=r['objectives'][0],historical_partial=r['objectives'][1],distance_m=r['distance_m'],duration_min=r['duration_min'],valid_linear_m=r['valid_linear_m'],unknown_m=r['unknown_m'],coverage=r['coverage'],feasible=r['feasible'],plan=r['plan'],path_ids=r['path_ids']) for r in allrows.values()])
 plot(out/'pareto.svg',[r for r in allrows.values() if r['feasible']],frontier,out.name)
 return {'native_jobs_reaching_iteration_cap':sum(j.get('native_iterations_completed')==cfg['iterations'] for j in jobs),'native_jobs_improving_at_cap':sum(any(e['stage']=='m3_ils_iteration' and e['detail']['iteration']==cfg['iterations'] and e['detail']['accepted'] for e in j.get('improvement_history',[])) for j in jobs),'portfolio_scope':'All native full-plan evaluations plus conservatively retained nondominated path discoveries; dominated trial payloads may be omitted without changing search','optimization_seconds':elapsed,'native_calls_seconds':sum(j['seconds'] for j in jobs),'other_validation_archive_report_seconds':validation_overhead,'evaluated_calls':counter,'unique_evaluated_solutions':len(allrows),'feasible_distinct_solutions':sum(r['feasible'] for r in allrows.values()),'nondominated_solutions':len(frontier),'nondominated_vectors':len(__import__('extension_projection').distinct_vectors(frontier)),'historical_range':[min(r['objectives'][1] for r in frontier),max(r['objectives'][1] for r in frontier)] if frontier else None,'cost_range':[min(r['objectives'][0] for r in frontier),max(r['objectives'][0] for r in frontier)] if frontier else None,'front_coverage':[r['coverage'] for r in frontier],'final_canonical_validations':len(frontier),'jobs':len(jobs)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',default='configs/arc-pilot.json');p.add_argument('--size',type=int,choices=(8,20),default=8);p.add_argument('--run-id');p.add_argument('--modes',nargs='+');a=p.parse_args()
 cfg=read(PROJECT/a.config);modes=a.modes or cfg['modes']
 if a.size==20:modes=cfg['benchmark_modes']
 run=a.run_id or datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_arc-pilot'
 out=PROJECT/f'outputs/arc/N{a.size}'/run
 if out.exists():raise ValueError('Never overwrite an existing run: '+str(out))
 if a.size==20:
  receipts=list((PROJECT/'outputs/arc/N8').glob('*/COMPLETE.json'))
  if not any(read(q).get('passed') for q in receipts):raise ValueError('N20 requires an actual successful N8 arc pilot receipt')
 out.mkdir(parents=True)
 initial_sources={str(q.relative_to(PROJECT)):sha(q) for q in [Path(__file__),*list((PROJECT/'src/arc_routing').glob('*.py'))]}
 save(out/'source_start.json',initial_sources)
 import zipfile
 with zipfile.ZipFile(out/'sources.zip','w',zipfile.ZIP_DEFLATED) as z:
  for name in initial_sources:z.write(PROJECT/name,name)
  z.write(PROJECT/a.config,'config.json')
 save(out/'execution.json',{'size':a.size,'effective_modes':modes,'neighborhood':cfg['neighborhood'],'argv':sys.argv,'budget_key':'pilot' if a.size==8 else 'benchmark','old_optimization_results_imported':False})
 print('Output directory:',out,flush=True);save(out/'config.json',cfg)
 save(PROJECT/'docs/ARC_ROUTING_PROGRESS.json',{'status':'running','output':str(out),'size':a.size,'stage':'preprocessing','old_campaigns_resumed':False})
 config,methods,rules,cost=load_rules();from instances import generate
 instance,source=generate(a.size,cfg['neighborhood'],{'source':'validated_if_available'})
 save(out/'instance.json',instance)
 fields,exclusions,fit_provenance=model_fields(cfg['models'],cfg['periods'],modes)
 save(out/'fields_provenance.json',fit_provenance);save(out/'excluded_models.json',exclusions)
 t=time.perf_counter();context=load_context();trans,transmeta=transfer(context,PROJECT/'cache/arc/transfer')
 from statistical_data import population
 data=population();save(out/'transfer.json',transmeta);context._arc_transfer_identity=trans['identity']
 summary=[];catalogue_meta=[];tracemalloc.start()
 for mode in modes:
  stage=time.perf_counter();baseline=cfg['profiles'][mode];selected={k:v for k,v in fields.items() if k.endswith('-'+mode)}
  if not selected:raise ValueError('No admissible fields for '+mode)
  base=fields[cfg['selector_period']+'-observed-'+mode]
  hosts={};datasets={}
  for pref,alpha in cfg['path_preferences'].items():
   host,meta=dataset(mode,pref,alpha,base,trans,cfg,rules[mode]);hosts[pref]=host;datasets[pref]=meta
   print('Ready',mode,pref,flush=True)
  try:cat=acquire(instance,mode,hosts,context,selected,PROJECT/'cache/arc/http',rules[mode],baseline,cfg['neighborhood'])
  finally:
   for meta in datasets.values():docker(['stop',meta['container']])
  pre=time.perf_counter()-stage
  # One geometry/ledger per distinct path, shared by every historical field.
  persistent=dict(cat,paths={pid:{k:v for k,v in path.items() if k not in ('body','ledger')} for pid,path in cat['paths'].items()})
  save(out/(mode+'_catalogue.json'),persistent)
  save(out/(mode+'_datasets.json'),datasets)
  counts={'mode':mode,'directed_pairs':len(cat['pairs']),'distinct_od_paths':len(cat['paths']),'path_counts':dict(__import__('collections').Counter(len(p['paths']) for p in cat['pairs'])),'preprocessing_seconds':pre,'http_requests':cat['http_requests'],'http_cache_hits':cat['http_cache_hits'],'continuations':len(cat['transitions']),'verified_continuations':sum(v['valid'] for v in cat['transitions'].values()),'identical_path_duration_checks':cat['identical_path_duration_checks']}
  catalogue_meta.append(counts)
  for label,rates in selected.items():
   folder=out/label;folder.mkdir()
   searchcfg=cfg['pilot'] if a.size==8 else cfg['benchmark']
   years=[int(label[:4]),int(label[5:9])];years=list(range(years[0],years[1]+1))
   result=optimize(cat,instance,rules[mode],rates,searchcfg,folder,mode,context,data['events'],years,cost)
   result['historical_units']=fit_provenance[label].get('units')
   context.ev._visits_cache.clear()
   summary.append(dict(field=label,mode=mode,**result));save(out/'summary.json',summary);print(label,result['nondominated_vectors'],'vectors',flush=True)
   if not result['final_canonical_validations']:raise ValueError('No physically validated feasible solution in '+label+'; N20 gate remains closed')
  save(out/'catalogue_summary.json',catalogue_meta)
  save(PROJECT/'docs/ARC_ROUTING_PROGRESS.json',{'status':'running','output':str(out),'size':a.size,'completed_modes':[r['mode'] for r in catalogue_meta],'completed_fields':[r['field'] for r in summary]})
 peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
 from src.arc_routing.common import peak_rss
 import inspect
 from glims.routing import cws,ils
 sources={str(Path(m.__file__)):sha(Path(m.__file__)) for m in [cws,ils]}
 save(out/'provenance.json',{'glims_sources':sources,'instance_source':str(source),'instance_sha256':sha(source),'source_files':{str(q.relative_to(PROJECT)):sha(q) for q in (PROJECT/'src/arc_routing').glob('*.py')},'fit_sources':fit_provenance,'preference_selector':'fixed observed 2024-2025; shared path sets across every compared field','source_commit_is_not_an_old_campaign_commit':True})
 receipt={'passed':True,'size':a.size,'cases':len(summary),'python_tracemalloc_peak_bytes':peak,'python_peak_rss_bytes':peak_rss(),'preprocessing_total_seconds':sum(r['preprocessing_seconds'] for r in catalogue_meta),'setup_seconds':time.perf_counter()-t-sum(r['optimization_seconds'] for r in summary)-sum(r['preprocessing_seconds'] for r in catalogue_meta),'optimization_seconds':sum(r['optimization_seconds'] for r in summary),'method':'Native GLIMS BR-CWS/ILS, finite directed OD alternatives; no predefined complete-tour domain'}
 assert all(sha(PROJECT/k)==v for k,v in initial_sources.items()),'Pilot source changed while running'
 save(out/'COMPLETE.json',receipt);csvout(out/'summary.csv',summary);save(PROJECT/'docs/ARC_ROUTING_PROGRESS.json',{'status':'complete','output':str(out),**receipt});print(json.dumps(receipt),flush=True)
if __name__=='__main__':
 try:main()
 except BaseException as e:
  import traceback
  p=PROJECT/'docs/ARC_ROUTING_PROGRESS.json'
  state=read(p) if p.exists() else {}
  if state.get('status')=='running':
   state.update(status='failed; artifacts preserved',error=str(e),traceback=traceback.format_exc());save(p,state)
   if state.get('output'):save(Path(state['output'])/'FAILED.json',state)
  raise
