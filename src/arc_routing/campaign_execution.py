"""Approved campaign orchestration primitives; no new search operators.

Budgets count queries identically on cache hits and misses. Persistent certificate
identity intentionally excludes optimization seed/scalarization, not scientific inputs.
"""
import copy,dataclasses,json,time,gzip
from pathlib import Path
from bootstrap import PROJECT,CODE
from .common import read,save,sha,key,peak_rss
from .combined_history import CombinedFixedPlanDP
from .dp_search import DPOracle
from .certified_search import solve_certified
from .initialization import common_initialization
from .certification import annotate,certify
from .certified_store import CertifiedStore,certifier_identity
from .path_dp import objective_front
from .pareto_archive import ParetoArchive
from portable_runtime import file_lock


def scientific_identity(cfg,prepared,sources):
 cat,inst,rule,costfn,index,part,bundle=prepared
 return {'schema':'scientific-final-domain1','mode':cfg['mode'],'years':cfg['years'],
 'files':{k:v['sha256'] for k,v in cfg['prepared']['files'].items()},'index':cfg['prepared']['index_sha256'],
 'rules':dataclasses.asdict(rule),'endpoint_rule':index.endpoint_rule,'certifier':certifier_identity(),
 'sources':sources,'economic_source':sha(Path(costfn.__code__.co_filename)),'glims_dependency':sha(CODE/'resources/glims-dependency.json')}


def allocation(initial_count,total=2400,n=1):
 if not 0<=initial_count<=total:raise ValueError('Initialization exceeds approved complete-plan budget')
 q,r=divmod(total-initial_count,n)
 return [q+(i<r) for i in range(n)]


class Execution:
 def __init__(self,cfg,prepared,sources):
  self.cfg=cfg;self.prepared=prepared;self.cat,self.inst,self.rule,self.costfn,self.index,self.part,self.bundle=prepared
  self.rates=self.bundle.corridor_rates({u for p in self.cat['paths'].values() for u in p['unit_lengths_m']})
  self.domain=scientific_identity(cfg,prepared,sources);self.cache=PROJECT/'cache/arc/scientific-final/certificates'/(key(self.domain)+'.sqlite')
  n=len(self.inst['clients']);self.cs=max(1.,2*n*max(p['travel_cost_eur'] for p in self.cat['paths'].values())+n*self.rule.service_min/60*self.rule.labor_per_hour)
  e=self.engine();bound=max(e.history[pid]+sum((len(s.interior)+(1 if s.whole is not None else 2))*e.visits.rates[u] for u,s in self.index.paths[pid][1].items()) for pid in self.cat['paths']);self.hs=max(1.,2*n*bound)
 def engine(self):return CombinedFixedPlanDP(self.bundle,self.cat,self.inst,self.rule,visit_index=self.index,exclude_origin=False,partition=self.part,require_complete_visits=True,**self.cfg['search_limits'])
 def validator(self,rows):return certify(rows,self.cat,self.inst,self.rule,self.bundle,self.costfn,self.index,self.part)
 def oracle(self,engine,alpha,epsilon,charged,allowance,journal,consulted):
  engine.begin_job(float('inf'));o=DPOracle(self.cat,self.inst,self.rule,self.rates,alpha,epsilon,self.cs,self.hs,engine=engine,plan_limit=len(charged)+allowance)
  o.budget_plans=set(charged);stats=o.stats;seen=set();journal=journal.with_suffix(journal.suffix+'.gz');journal.parent.mkdir(parents=True,exist_ok=True)
  if journal.exists():journal.rename(journal.with_name(journal.stem+f'.interrupted-{time.time_ns()}.jsonl'))
  def keep(plan,labels,reused):
   consulted.add(plan)
   if plan in seen:return
   seen.add(plan);t=time.perf_counter()
   with gzip.GzipFile(filename=journal,mode='ab',compresslevel=1,mtime=0) as f:f.write((json.dumps({'plan':plan,'reused_scalarization_independent_DP':reused,'front':[{'cost':l.cost,'history':l.history,'duration':l.duration,'path_ids':l.paths} for l in objective_front(labels)]},separators=(',',':'),allow_nan=False)+'\n').encode('utf-8'))
   stats['plan_journal_seconds']+=time.perf_counter()-t
  o.plan_observer=keep
  return o
 def initialize(self,out,seed,store):
  file=out/'initialization.json'
  if file.exists():
   x=read(file);return x,{tuple(tuple(t) for t in s) for s in x['consulted_plans']}
  consulted=set();engine=self.engine();ceiling=self.cfg['method_plan_budget']
  def factory(alpha):return self.oracle(engine,alpha,None,set(consulted),ceiling-len(consulted),out/'pool-journals'/(str(alpha)+'.jsonl'),consulted)
  store.origin={'seed':seed,'stage':'initialization'};before=dict(store.stats);rows,x=common_initialization(factory,seed,self.cfg['iterations'],self.cfg['patience'],self.cfg['candidate_limit'],annotate,require_multiple_plans=False)
  if len(consulted)>ceiling:raise ValueError('Initialization budget invariant failed')
  t=time.perf_counter();x['solutions']=store.certify(rows,self.validator);x['certification_storage_seconds']=time.perf_counter()-t
  x.update(consulted_plans=[list(s) for s in sorted(consulted)],charged_initialization_plans=len(consulted),cache_delta={k:v-before.get(k,0) for k,v in store.stats.items()},budget_policy=self.cfg['budget_policy'])
  save(file,x);return x,consulted
 def search(self,out,tag,alpha,epsilon,seed,poolrefs,charged,allowance,store):
  file=out/'jobs'/(tag+'.json')
  if file.exists() and read(file).get('complete'):
   x=read(file);list(store.rows(x['solutions']));return x
  t=time.perf_counter();pool=list(store.rows(poolrefs));retrieval=time.perf_counter()-t
  consulted=set();e=self.engine();o=self.oracle(e,alpha,epsilon,charged,allowance,out/'plan-fronts'/(tag+'.jsonl'),consulted)
  t=time.perf_counter();solve_certified(o,seed,self.cfg['iterations'],self.cfg['patience'],self.cfg['candidate_limit'],'BR-G0',preserve_local_diversity=True,initial_solutions=pool);search=time.perf_counter()-t
  # No copied discoveries are fetched from the persistent store: only these
  # actually discovered rows and the approved initial pool may enter this job.
  store.origin={'seed':seed,'stage':tag};before=dict(store.stats);t=time.perf_counter();refs=store.certify((annotate(r) for r in o.discovery_front),self.validator);cert=time.perf_counter()-t
  newly_charged=len(o.budget_plans-set(charged));assert newly_charged<=allowance
  x={'complete':True,'tag':tag,'alpha':alpha,'epsilon':epsilon,'seed':seed,'solutions':refs,'history':o.profile_history,
   'initial_incumbent':o.initial_incumbent,'final_incumbent':o.final_incumbent,'charged_initialization_plans':len(charged),'new_budget_units':newly_charged,'allocated_new_plans':allowance,
   'consulted_plans':[list(s) for s in sorted(consulted)],'stats':dict(o.stats),'engine_stats':dict(e.stats),
   'timing':{'pool_retrieval_seconds':retrieval,'search_seconds_including_DP':search,'DP_seconds_nested':o.stats['dp_seconds'],'certification_storage_seconds':cert},
   'certificate_cache':{k:v-before.get(k,0) for k,v in store.stats.items()},'search_states_shared':False,'DP_between_jobs':'cold','certificate_cache_order':tag,'cumulative_process_peak_rss_bytes':peak_rss(),'certificate_storage_bytes':store.path.stat().st_size}
  t=time.perf_counter();save(file,x);save(file.with_suffix('.timing'),{'write_seconds':time.perf_counter()-t});return x


def fronts(rows):return ParetoArchive(rows).values()
def economic(rows,tolerance=1e-9):
 if not rows:raise ValueError('No certified economic reference')
 low=min(r['objectives'][0] for r in rows)
 return min((r for r in rows if r['objectives'][0]<=low+tolerance),key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']))


def seal(out,report):
 report['artifact_sha256']={str(f.relative_to(out)):sha(f) for f in out.rglob('*') if f.is_file() and (f.suffix in ('.json','.gz') or f.name.endswith('.timing')) and f.name!='COMPLETE.json'}
 save(out/'COMPLETE.json',report)
 return report

def execute_cell(cfg,out,seed,prepared,sources,*,preliminary=False):
 out=Path(out);out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();ex=Execution(cfg,prepared,sources)
 identity={'domain':ex.domain,'config':cfg,'seed':seed,'preliminary':preliminary}
 with file_lock(out/'RUN.lock',native=True):
  if (out/'IDENTITY.json').exists() and read(out/'IDENTITY.json')!=identity:raise ValueError('Execution identity changed')
  save(out/'IDENTITY.json',identity);save(out/'resolved-config.json',cfg)
  if (out/'COMPLETE.json').exists():
   complete=read(out/'COMPLETE.json')
   for relative,digest in complete.get('artifact_sha256',{}).items():
    if sha(out/relative)!=digest:raise ValueError('Completed output integrity mismatch: '+relative)
   return complete
  with file_lock(ex.cache.with_suffix('.lock'),blocking=True,native=True),CertifiedStore(ex.cache,ex.domain,origin={'seed':seed,'stage':'initialization'}) as store:
   cache_rows_start=store.db.execute('SELECT count(*) FROM solutions').fetchone()[0]
   init,charged=ex.initialize(out,seed,store);budget=cfg['method_plan_budget'];remaining=allocation(len(charged),budget)[0]
   A=ex.search(out,'A-cost',0.,None,seed,init['solutions'],charged,remaining,store);anchor=economic(A['solutions']);save(out/'A.json',anchor)
   if preliminary:
    lowH=ex.search(out,'preliminary-H',1.,None,seed,init['solutions'],charged,remaining,store)
    allrefs=fronts(A['solutions']+lowH['solutions']+init['solutions']);cost=economic(allrefs);historical=min(allrefs,key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']))
    report={'complete':True,'economic':cost,'historical':historical,'seed':seed,'scope':'preliminary feasible endpoints, not global optima','cache':str(ex.cache),'cache_domain':ex.domain,'wall_seconds':time.perf_counter()-start,'peak_rss_bytes':peak_rss()}
    return seal(out,report)
   Bfile=out/'B.json'
   if Bfile.exists():B=read(Bfile)
   else:
    t=time.perf_counter();a=store.get(anchor['physical']);plan=tuple(tuple(r) for r in a['plan']);engine=ex.engine();labels=engine.plan_front(plan)
    assembly=DPOracle(ex.cat,ex.inst,ex.rule,ex.rates,0.,engine=engine);rows=[annotate(assembly.assemble(plan,[engine.materialize_tour(t) for t in label.parts])) for label in labels]
    dp=time.perf_counter()-t;store.origin={'seed':seed,'stage':'B-fixed'};before=dict(store.stats);t=time.perf_counter();br=store.certify(rows,ex.validator);cert=time.perf_counter()-t
    if not any(all(b<=v+1e-8 for b,v in zip(r['objectives'],anchor['objectives'])) for r in br):raise ValueError('A is neither represented nor dominated by B')
    B={'complete':True,'fixed_plan':a['plan'],'solutions':br,'DP_seconds':dp,'certification_storage_seconds':cert,'complete_plan_queries':1,'fixed_plan_exact':True,'engine_stats':dict(engine.stats),'certificate_cache':{k:v-before.get(k,0) for k,v in store.stats.items()}};save(Bfile,B)
   weighted=[];epsrows=[];jobs=[]
   for k,(alpha,quota) in enumerate(zip(cfg['weights'],allocation(len(charged),budget,len(cfg['weights'])))):
    x=ex.search(out,f'C-weighted-{k}',alpha,None,seed,init['solutions'],charged,quota,store);jobs.append(x);weighted+=x['solutions']
   for k,((epsilon,alpha),quota) in enumerate(zip(cfg['fixed_epsilon_jobs'],allocation(len(charged),budget,len(cfg['fixed_epsilon_jobs'])))):
    x=ex.search(out,f'C-epsilon-{k}',alpha,epsilon,seed,init['solutions'],charged,quota,store);jobs.append(x)
    admissible=[r for r in x['solutions'] if r['objectives'][1]<=epsilon+1e-8];epsrows+=admissible
    save(out/'epsilon'/f'{k}.json',{'epsilon':epsilon,'admissible':admissible,'exploration':x['solutions'],'best':economic(admissible) if admissible else None})
   w=fronts(weighted);e=fronts(epsrows);union=fronts(w+e);save(out/'fronts/weighted.json',w);save(out/'fronts/epsilon.json',e);save(out/'fronts/C.json',union)
   for method,group in [('weighted',[x for x in jobs if x['tag'].startswith('C-weighted')]),('epsilon',[x for x in jobs if x['tag'].startswith('C-epsilon')])]:
    used=len(charged)+sum(x['new_budget_units'] for x in group)
    if used>budget:raise ValueError('Method complete-plan budget exceeded')
    save(out/'budget'/(method+'.json'),{'initialization':len(charged),'charged_units':used,'ceiling':budget,'global_unique_including_initialization':len(charged|{tuple(tuple(t) for t in s) for x in group for s in x['consulted_plans']}),'cache_hits_counted_identically':True})
   report={'complete':True,'seed':seed,'A':anchor,'B':len(B['solutions']),'C':len(union),'weighted':len(w),'epsilon':len(e),'cache':str(ex.cache),'cache_domain':ex.domain,'cache_rows_at_start':cache_rows_start,'cache_rows_at_end':store.db.execute('SELECT count(*) FROM solutions').fetchone()[0],'wall_seconds':time.perf_counter()-start,'peak_rss_bytes':peak_rss(),'initialization_seconds':init['construction_seconds']+init['certification_storage_seconds'],'optimization_states_imported':False}
   return seal(out,report)
