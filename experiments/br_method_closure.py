"""Controlled H1 / common-initialization study. Existing frozen domains only."""
import argparse,copy,datetime,json,os,subprocess,sys,time,hashlib,csv
from pathlib import Path
from bootstrap import PROJECT,CODE,activate
activate()
from src.arc_routing.common import read,save,sha,peak_rss
from experiments.br_comparison import load_case
from experiments.combined_rates_pilot import annotate,certify
from src.arc_routing.combined_history import CombinedFixedPlanDP
from src.arc_routing.dp_search import DPOracle
from src.arc_routing.certified_search import solve_certified
from src.arc_routing.pareto_archive import ParetoArchive
from src.arc_routing.path_dp import objective_front
from src.arc_routing.spatial import load_context
from framework import nondominated
from statistical_campaign import hypervolume
from evolution import igd_plus
ROOT=PROJECT/'outputs/arc/br-method-closure-20261204-r2'
AUDIT=PROJECT/'docs/others/br-method-closure-20261204'
OLD=PROJECT/'outputs/arc/br-comparison-20261204'
ARMS=('legacy_cold','h1_cold','h1_common')
SEEDS=(101,202,303,404,505)

def run_case(name,seed):
 out=ROOT/name/str(seed);out.mkdir(parents=True,exist_ok=True)
 if (out/'COMPLETE.json').exists():return read(out/'COMPLETE.json')
 started=time.perf_counter();gate=read(OLD/(name+'-GATE.json'));cfg,cat,inst,rule,costfn,index,part,bundle,domain,ref=load_case(name,config=gate['config'],endpoint_rule=gate['domain']['endpoint_rule'])
 assert domain==gate['domain']
 sourcehashes={str(p.relative_to(CODE)):sha(p) for d in ['src','experiments'] for p in (CODE/d).rglob('*.py')}
 identity=dict(domain=domain,seed=seed,instance_generation_seed='Frozen instance unchanged',runtime=str(CODE),sourcehashes=sourcehashes,budget=dict(max_iterations=100,patience=20,candidate_limit=12,distinct_plan_ceiling_per_method=2400,weighted_per_job=480,epsilon_per_job=800),cache='Fresh DP engine and Oracle per scalarization; common initial physical solutions only, no cached F(S) transfer',pool='Three BR-CWS construction starts alpha0/.5/1,12construction proposals plus existing ILS100/patience20 per guide; optimization seed; no archived optimization solutions')
 if (out/'IDENTITY.json').exists():assert read(out/'IDENTITY.json')==identity
 else:save(out/'IDENTITY.json',identity)
 save(out/'PREPARED.json',dict(seconds=time.perf_counter()-started,domain=domain))
 rates=bundle.corridor_rates({u for p in cat['paths'].values() for u in p['unit_lengths_m']})
 def engine():return CombinedFixedPlanDP(bundle,cat,inst,rule,visit_index=index,exclude_origin=False,partition=part,require_complete_visits=True,**cfg['search_limits'])
 e=engine();n=len(inst['clients']);cs=max(1.,2*n*max(p['travel_cost_eur'] for p in cat['paths'].values())+n*rule.service_min/60*rule.labor_per_hour)
 bound=max(e.history[pid]+sum((len(s.interior)+(1 if s.whole is not None else 2))*e.visits.rates[u] for u,s in index.paths[pid][1].items()) for pid in cat['paths']);hs=max(1.,2*n*bound)
 def journal(oracle,file):
  file.parent.mkdir(parents=True,exist_ok=True);seen=set()
  def keep(plan,labels,reused):
   if plan in seen:return
   seen.add(plan);t=time.perf_counter()
   with file.open('a',encoding='utf-8') as f:f.write(json.dumps(dict(plan=plan,reused_scalarization_independent_DP=reused,front=[dict(cost=l.cost,history=l.history,duration=l.duration,path_ids=l.paths) for l in objective_front(labels)]),separators=(',',':'),allow_nan=False)+'\n')
   oracle.stats['plan_journal_seconds']+=time.perf_counter()-t
  oracle.plan_observer=keep
 if not (out/'pool.json').exists():
  t=time.perf_counter();poolarchive=ParetoArchive();poolstats=[]
  for alpha in (0.,.5,1.):
   e.begin_job(float('inf'));o=DPOracle(cat,inst,rule,rates,alpha,None,cs,hs,engine=e)
   journal(o,out/'pool-journals'/(str(alpha)+'.jsonl'))
   solve_certified(o,seed,100,20,12,'BR-G0',preserve_local_diversity=True)
   for row in o.discovery_front:poolarchive.add(annotate(row))
   poolstats.append(dict(alpha=alpha,stats=dict(o.stats),engine=dict(e.stats)))
  pool=poolarchive.values();
  if len({json.dumps(r['plan']) for r in pool})<2:raise ValueError('Prospective pool has fewer than two retained plans; expansion blocked')
  construction=time.perf_counter()-t;t=time.perf_counter();validation=certify(pool,cat,inst,rule,bundle,costfn,index,part)
  save(out/'pool.json',dict(complete=True,domain=domain,seed=seed,front=pool,construction_seconds=construction,certification_seconds=time.perf_counter()-t,validation=validation,guides=poolstats,provenance='Prospective BR-CWS and DP; no retrospective best plans imported'))
 pooldata=read(out/'pool.json');assert pooldata['domain']==domain;pool=pooldata['front'];poolhash=sha(out/'pool.json');poolids={p['id'] for p in pool};poolcost=pooldata['construction_seconds']+pooldata['certification_seconds'];results=[]
 for arm in ARMS:
  for method,queries in [('weighted_sum',[(a,None) for a in cfg['weights']]),('epsilon_constraint',[(a,eps) for eps,a in cfg['fixed_epsilon_jobs']])]:
   for alpha,epsilon in queries:
    key=hashlib.sha256(json.dumps([arm,method,alpha,epsilon,seed]).encode()).hexdigest()[:16];file=out/arm/(key+'.json');file.parent.mkdir(exist_ok=True)
    if file.exists() and read(file).get('complete'):results.append(read(file)['summary']);continue
    t=time.perf_counter();e=engine();e.begin_job(float('inf'));o=DPOracle(cat,inst,rule,rates,alpha,epsilon,cs,hs,engine=e,plan_limit=480 if epsilon is None else 800)
    journal(o,out/'plan-fronts'/arm/(key+'.jsonl'));warm=pool if arm=='h1_common' else None
    result=solve_certified(o,seed,100,20,12,'BR-G0',preserve_local_diversity=arm!='legacy_cold',initial_solutions=warm)
    search=time.perf_counter()-t;t=time.perf_counter();front=ParetoArchive(annotate(r) for r in o.discovery_front).values();archive=time.perf_counter()-t
    novel=[r for r in front if not warm or r['id'] not in poolids];t=time.perf_counter();validation=certify(novel,cat,inst,rule,bundle,costfn,index,part) if novel else None;cert_seconds=time.perf_counter()-t
    found=epsilon is None or any(r['objectives'][1]<=epsilon+1e-8 for r in front)
    initial_met=epsilon is None or o.initial_incumbent['objectives'][1]<=epsilon+1e-8
    if warm and initial_met and not found:raise ValueError('Lost certified admissible initial witness')
    summary=dict(case=name,seed=seed,arm=arm,method=method,alpha=alpha,epsilon=epsilon,epsilon_target_met=found if epsilon is not None else None,initial_epsilon_admissible=initial_met,initial_objectives=o.initial_incumbent['objectives'],final_incumbent=o.final_incumbent,incumbent_improved=o.improves(o.preference(result),o.preference(dict(feasible=True,objectives=o.initial_incumbent['objectives']))),search_seconds=search,DP_seconds=o.stats['dp_seconds'],archive_seconds=archive,certification_seconds=cert_seconds,stats=dict(o.stats),engine_stats=dict(e.stats),cache_start_labels=e.stats.get('cache_start_labels'),reused_pool_rows=len(front)-len(novel),new_certified_rows=len(novel),pool_sha256=poolhash if warm else None)
    t=time.perf_counter();save(file,dict(complete=True,summary=summary,validation=validation,initial_pool_validation=pooldata['validation'] if warm else None,front=front,history=o.profile_history));summary['write_seconds']=time.perf_counter()-t;save(file.with_suffix('.timing.json'),summary)
    results.append(summary);save(out/'PROGRESS.json',dict(completed_jobs=len(results),last=[arm,method,alpha,epsilon]));print(name,seed,arm,method,alpha,epsilon,'met',found,flush=True)
 # Compact method fronts use actual discovery provenance, no cross-method incumbents.
 metrics=[];frozen=read(AUDIT/'METRIC_REFERENCES.json');bounds=frozen['bounds'][name];reference=frozen['reference_vectors'][name]
 for arm in ARMS:
  for method in ('weighted_sum','epsilon_constraint'):
   points=set();jobs=[]
   for f in (out/arm).glob('*.json'):
    if f.name.endswith('.timing.json'):continue
    x=read(f)
    if x['summary']['method']!=method:continue
    jobs.append(x['summary'])
    points.update(tuple(r['objectives']) for r in x['front'] if method=='weighted_sum' or r['objectives'][1]<=x['summary']['epsilon']+1e-8)
   v=[r['objectives'] for r in nondominated([dict(objectives=list(p)) for p in points])];norm=[dict(objectives=[(p[k]-bounds['lower'][k])/bounds['range'][k] for k in (0,1)]) for p in v]
   metrics.append(dict(case=name,seed=seed,arm=arm,method=method,vectors=v,HV=hypervolume(norm,[1.05,1.05]),IGD_plus=igd_plus(v,reference,bounds['range']),exact_recovered=sum(any(max(abs(a-b) for a,b in zip(p,q))<=1e-9 for p in v) for q in reference) if name=='B' else None,epsilon_targets_met=sum(j['epsilon_target_met'] is True for j in jobs),search_seconds=sum(j['search_seconds'] for j in jobs),certification_seconds=sum(j['certification_seconds'] for j in jobs),plans=sum(j['stats']['distinct_plans'] for j in jobs),pool_cost_charged_seconds=poolcost if arm=='h1_common' else 0,cache_policy='cold per job',common_initial_pool_sha256=poolhash if arm=='h1_common' else None))
 save(out/'METRICS.json',metrics);complete=dict(complete=True,case=name,seed=seed,jobs=len(results),wall_seconds=time.perf_counter()-started,peak_rss_bytes=peak_rss(),domain=domain,pool_sha256=poolhash);save(out/'COMPLETE.json',complete);return complete

def report():
 rows=[]
 for f in ROOT.glob('*/*/METRICS.json'):rows+=read(f)
 save(AUDIT/'RESULTS.json',rows)
 if rows:
  with (AUDIT/'RESULTS.csv').open('w',newline='',encoding='utf-8-sig') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 save(AUDIT/'PROGRESS.json',dict(completed_cases=len(list(ROOT.glob('*/*/COMPLETE.json'))),method_cells=len(rows),updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))

def coordinate():
 plan=[(c,101) for c in ('A','B')]+[(c,s) for s in SEEDS[1:] for c in ('A','B')]+[('C',101)]
 for c,s in plan:
  if (ROOT/c/str(s)/'COMPLETE.json').exists():continue
  # Conditional expansion requires successful certified A/B101 closure.
  if s!=101 or c=='C':
   if not all((ROOT/k/'101'/'COMPLETE.json').exists() for k in ('A','B')):raise ValueError('A/B pilot gate incomplete')
  logs=ROOT/'logs';logs.mkdir(parents=True,exist_ok=True)
  with (logs/f'{c}-{s}.log').open('a') as log:
   child=subprocess.run([sys.executable,'-B','-m','experiments.br_method_closure','--stage','case','--case',c,'--seed',str(s)],cwd=CODE,env=dict(os.environ,PARETO_PROJECT_ROOT=str(PROJECT),PYTHONPATH=str(CODE),PYTHONHASHSEED='101'),stdout=log,stderr=subprocess.STDOUT)
  report()
  if child.returncode:save(AUDIT/'BLOCKED.json',dict(case=c,seed=s,returncode=child.returncode));raise RuntimeError('Controlled case failed; previous results preserved')
 save(AUDIT/'COMPLETE.json',dict(complete=True,cases=11,jobs=264,updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));report()

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['case','coordinate','report'],required=True);ap.add_argument('--case',choices=['A','B','C']);ap.add_argument('--seed',type=int,choices=SEEDS,default=101);a=ap.parse_args()
 if a.stage=='case':run_case(a.case,a.seed)
 elif a.stage=='coordinate':coordinate()
 else:report()
