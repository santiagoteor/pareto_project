"""Native GLIMS BR-CWS/ILS with directed OD alternatives and additive in-memory coefficients."""
import copy,importlib,types,time,math
from collections import Counter
import numpy as np
from .common import key
from .catalogue import terminal,continuation_valid,tour_continuations_valid
from framework import dominates
class MatrixView:
 """No persistent square network matrix; GLIMS may request temporary stop subarrays."""
 def __init__(self,n,values,indices=None):self.n=n;self.values=values;self.indices=list(range(n)) if indices is None else list(indices);self.shape=(len(self.indices),)*2
 def __getitem__(self,ij):
  i,j=ij
  if np.isscalar(i) and np.isscalar(j):
   u,v=self.indices[int(i)],self.indices[int(j)]
   return 0. if u==v else self.values.get((u,v),float('inf'))
  rr=np.arange(len(self.indices))[i];cc=np.arange(len(self.indices))[j]
  rr,cc=np.broadcast_arrays(rr,cc)
  return np.asarray([self[int(a),int(b)] for a,b in zip(rr.ravel(),cc.ravel())]).reshape(rr.shape)
 def __array__(self,dtype=None,copy=None):
  return np.asarray([[self[i,j] for j in range(len(self.indices))] for i in range(len(self.indices))],dtype=dtype)
def clone_module_functions(module,overrides):
 # Original function code objects; no source edits, monkeypatches or new heuristic.
 scope=dict(module.__dict__)
 for name,f in list(scope.items()):
  if isinstance(f,types.FunctionType) and f.__module__==module.__name__:
   g=types.FunctionType(f.__code__,scope,f.__name__,f.__defaults__,f.__closure__);g.__kwdefaults__=f.__kwdefaults__;scope[name]=g
 scope.update(overrides);return scope
class Oracle:
 def __init__(self,catalogue,instance,rule,rates,alpha,epsilon=None,cscale=1,hscale=1,path_substitution=True):
  self.cat=catalogue;self.instance=instance;self.rule=rule;self.rates=rates;self.alpha=alpha;self.epsilon=epsilon;self.cscale=cscale;self.hscale=hscale;self.n=len(instance['clients']);self.stats=Counter();self.cache={};self.route_cache={};self.evaluated={};self.chosen={};self.arcscore={};self.times={}
  self.path_substitution=path_substitution;self.alternatives={(p['u'],p['v']):p['paths'] for p in catalogue['pairs']};self.path_history={pid:sum(l/1000*rates[k] for k,l in p['unit_lengths_m'].items()) for pid,p in catalogue['paths'].items()};self.terminals={pid:(terminal(p,True),terminal(p,False)) for pid,p in catalogue['paths'].items()};self.profile_history=[];self.discovery_front=[]
  for pair in catalogue['pairs']:
   u,v=pair['u'],pair['v'];choices=[]
   for pid in pair['paths']:
    p=catalogue['paths'][pid];h=sum(l/1000*rates[k] for k,l in p['unit_lengths_m'].items())
    c=p['travel_cost_eur']+(rule.service_min/60*rule.labor_per_hour if v else 0)
    score=(1-alpha)*c/cscale+alpha*h/hscale
    choices.append((score,c,h,pid))
   score,c,h,pid=min(choices);self.chosen[u,v]=(pid,c,h);self.arcscore[u,v]=score;self.times[u,v]=catalogue['paths'][pid]['duration_s']/60
 def one_route(self,r):
  k=tuple(r)
  if k not in self.route_cache:
   chain=[0,*r,0]
   if any((u,v) not in self.chosen for u,v in zip(chain,chain[1:])):
    self.route_cache[k]=dict(order=list(r),path_ids=[],cost_eur=float('inf'),historical_partial=float('inf'),duration_min=float('inf'),load=sum(float(self.instance['clients'][i-1]['Demand']) for i in r),feasible=False,continuations_valid=False,unsupported_arc=True)
    return self.route_cache[k]
   legs=[self.cat['paths'][self.chosen[u,v][0]] for u,v in zip(chain,chain[1:])]
   c=sum(self.chosen[u,v][1] for u,v in zip(chain,chain[1:]));h=sum(self.chosen[u,v][2] for u,v in zip(chain,chain[1:]));duration=self.rule.preparation_min+self.rule.service_min*len(r)+sum(p['duration_s'] for p in legs)/60
   load=sum(float(self.instance['clients'][i-1]['Demand']) for i in r)
   joins=[tour_continuations_valid(self.cat,r,[a['id'] for a in legs])]
   self.route_cache[k]={'order':list(r),'path_ids':[p['id'] for p in legs],'cost_eur':c,'historical_partial':h,'duration_min':duration,'load':load,'feasible':load<=self.rule.capacity and duration<=self.rule.maximum_duration_min+1e-8 and all(joins),'continuations_valid':all(joins)}
  else:self.stats['route_cache_hits']+=1
  return self.route_cache[k]
 def assemble(self,plan,rr):
  if len(plan)!=len(rr) or [list(r) for r in plan]!=[list(t['order']) for t in rr]:raise ValueError('Assembled tours differ from the complete logistical plan')
  full=Counter(i for r in plan for i in r)==Counter(range(1,self.n+1))
  ids=[pid for r in rr for pid in r['path_ids']];paths=[self.cat['paths'][pid] for pid in ids]
  row={'id':key([list(plan),ids]),'plan':[list(r) for r in plan],'tours':rr,'path_ids':ids,'objectives':[sum(r['cost_eur'] for r in rr),sum(r['historical_partial'] for r in rr)],'feasible':full and all(r['feasible'] for r in rr),'distance_m':sum(p['distance_m'] for p in paths),'duration_min':sum(r['duration_min'] for r in rr),'travel_duration_s':sum(p['duration_s'] for p in paths),'historical_objective_is_partial':True,'unsupported_is_zero':False,'full_route_historical_index':None}
  for name in ('valid_linear_m','unknown_m','intersection_m','invalid_denominator_m','confirmed_m','contextual_m','pushing_bike_m'):row[name]=sum(p[name] for p in paths)
  row['coverage']=row['valid_linear_m']/row['distance_m'] if row['distance_m'] else None
  return row
 def record(self,row):
  if not row['feasible']:return
  self.stats['operationally_feasible_path_evaluations']+=1
  v=row['objectives']
  # Discard only payloads with an already retained componentwise-no-worse
  # witness and a strict > scientific-tolerance improvement. This conservative
  # condition preserves all nondominated discoveries and search decisions.
  def strict(a,b):return all(x<=y for x,y in zip(a,b)) and any(x<y-1e-9 for x,y in zip(a,b))
  if any(strict(r['objectives'],v) for r in self.discovery_front):
   self.stats['dominated_path_payloads_not_retained']+=1;return
  self.discovery_front=[r for r in self.discovery_front if not strict(v,r['objectives']) and r['id']!=row['id']]+[row]
  self.evaluated[row['id']]=row
  if getattr(self,'observer',None):self.observer(row)
 def preference(self,row):
  if not row['feasible']:return (float('inf'),float('inf'),float('inf'))
  c,h=row['objectives']
  if self.epsilon is not None:return (max(0.,h-self.epsilon-1e-8),c,h)
  return ((1-self.alpha)*c/self.cscale+self.alpha*h/self.hscale,c,h)
 @staticmethod
 def improves(a,b):
  for x,y in zip(a,b):
   if x<y-1e-10:return True
   if x>y+1e-10:return False
  return False
 def substitute(self,row):
  # Best improvement over one physical OD path at a time. Customer order,
  # deliveries and tour partition never change here. No GIS/HTTP/DB in moves.
  seen={tuple(row['path_ids'])}
  while True:
   best=row;best_key=self.preference(row)
   for ti,tour in enumerate(row['tours']):
    chain=[0,*tour['order'],0]
    for li,(u,v) in enumerate(zip(chain,chain[1:])):
     old=self.cat['paths'][tour['path_ids'][li]]
     for pid in self.alternatives[u,v]:
      if pid==old['id']:continue
      self.stats['path_proposals']+=1;p=self.cat['paths'][pid]
      rr=list(row['tours']);t=dict(tour);t['path_ids']=list(tour['path_ids']);t['path_ids'][li]=pid
      t['cost_eur']+=p['travel_cost_eur']-old['travel_cost_eur']
      t['historical_partial']+=self.path_history[pid]-self.path_history[old['id']]
      t['duration_min']+=(p['duration_s']-old['duration_s'])/60
      joins=tour_continuations_valid(self.cat,t['order'],t['path_ids'])
      t['continuations_valid']=joins
      t['feasible']=t['load']<=self.rule.capacity and t['duration_min']<=self.rule.maximum_duration_min+1e-8 and joins
      if hasattr(self,'certify_tour'):t=self.certify_tour(t)
      rr[ti]=t
      # Require complete operational feasibility, not merely shared endpoints.
      if not all(r['feasible'] for r in rr):continue
      candidate=self.assemble(row['plan'],rr);self.record(candidate)
      pref=self.preference(candidate)
      if tuple(candidate['path_ids']) not in seen and self.improves(pref,best_key):best,best_key=candidate,pref
   if best is row:return row
   row=best;seen.add(tuple(row['path_ids']));self.stats['path_moves_accepted']+=1
 def evaluate(self,routes):
  plan=tuple(sorted(tuple(r) for r in routes if r));self.stats['requests']+=1
  flat=[i for r in plan for i in r]
  if len(flat)!=len(set(flat)) or any(i<1 or i>self.n for i in flat):raise ValueError('Duplicate or invalid customer identity')
  if plan not in self.cache:
   self.stats['distinct_plans']+=1
   row=self.assemble(plan,[self.one_route(r) for r in plan]);self.record(row)
   if self.path_substitution and len(flat)==self.n and not any(t.get('unsupported_arc') for t in row['tours']):row=self.substitute(row)
   self.cache[plan]=row
  else:self.stats['solution_cache_hits']+=1
  row=self.cache[plan]
  if getattr(self,'observer',None):self.observer(row)
  return row
 def score(self,matrix,routes):
  full=Counter(i for r in routes for i in r)==Counter(range(1,self.n+1))
  if not full:
   return sum(matrix[u,v] for r in routes if r for u,v in zip([0,*r],[*r,0]))
  row=self.evaluate(routes)
  if not row['feasible']:return 1e12
  c,h=row['objectives']
  if self.epsilon is not None:
   if not self.path_substitution:return c/self.cscale+1e6*max(0,h-self.epsilon)/self.hscale
   # Operational feasibility first; every epsilon-feasible score is below1.
   return 2+max(0,h-self.epsilon)/self.hscale if h>self.epsilon+1e-8 else c/(self.cscale+c)
  return (1-self.alpha)*c/self.cscale+self.alpha*h/self.hscale
def native_modules():
 import sys
 from portable_runtime import GLIMS
 if str(GLIMS) not in sys.path:sys.path.insert(0,str(GLIMS))
 from glims.routing import cws,ils
 return cws,ils
def solve_native(oracle,seed,iterations,patience=None):
 cws,ils=native_modules()
 n=oracle.n
 cs=clone_module_functions(cws,{})
 def br(*args,**kw):
  kw.setdefault('biased_randomization',True);kw.setdefault('rng',np.random.default_rng(seed))
  return cs['clarke_wright_savings'](*args,**kw)
 scope=clone_module_functions(ils,{'clarke_wright_savings':br,'calculate_routes_matrix_cost':oracle.score})
 # The native duration validator explicitly requires this small temporary square
 # stop array. It is not the durable network/path representation.
 matrix=MatrixView(n+1,oracle.arcscore);times=np.asarray(MatrixView(n+1,oracle.times))
 def profile(event):
  record=copy.deepcopy(event)
  record['arc_monitor']={'requests':oracle.stats['requests'],'path_proposals':oracle.stats['path_proposals'],'retained_discoveries':len(oracle.evaluated),'current_front_objectives':[r['objectives'] for r in oracle.discovery_front]}
  oracle.profile_history.append(record)
 result=scope['iterated_local_search'](matrix,n,oracle.rule.capacity,[float(c['Demand']) for c in oracle.instance['clients']],duration_matrix=times,max_route_duration_min=oracle.rule.maximum_duration_min,route_start_time_per_route_min=oracle.rule.preparation_min,max_iterations=iterations,max_iterations_without_improvement=iterations if patience is None else patience,random_seed=seed,show_progress=False,return_stats=True,profiling_callback=profile)
 oracle.evaluate(result[1]);return result
def nondominated(rows):return [r for r in rows if r['feasible'] and not any(s['feasible'] and dominates(s['objectives'],r['objectives']) for s in rows)]
