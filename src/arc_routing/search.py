"""Native GLIMS BR-CWS/ILS with directed OD alternatives and additive in-memory coefficients."""
import copy,importlib,types,time,math
from collections import Counter
import numpy as np
from .common import key
from .catalogue import terminal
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
 def __init__(self,catalogue,instance,rule,rates,alpha,epsilon=None,cscale=1,hscale=1):
  self.cat=catalogue;self.instance=instance;self.rule=rule;self.rates=rates;self.alpha=alpha;self.epsilon=epsilon;self.cscale=cscale;self.hscale=hscale;self.n=len(instance['clients']);self.stats=Counter();self.cache={};self.route_cache={};self.evaluated={};self.chosen={};self.arcscore={};self.times={}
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
   chain=[0,*r,0];legs=[self.cat['paths'][self.chosen[u,v][0]] for u,v in zip(chain,chain[1:])]
   c=sum(self.chosen[u,v][1] for u,v in zip(chain,chain[1:]));h=sum(self.chosen[u,v][2] for u,v in zip(chain,chain[1:]));duration=self.rule.preparation_min+self.rule.service_min*len(r)+sum(p['duration_s'] for p in legs)/60
   load=sum(float(self.instance['clients'][i-1]['Demand']) for i in r)
   joins=[self.cat['transitions'][key([stop,terminal(a,True),terminal(b,False)])]['valid'] for stop,a,b in zip(r,legs,legs[1:])]
   self.route_cache[k]={'order':list(r),'path_ids':[p['id'] for p in legs],'cost_eur':c,'historical_partial':h,'duration_min':duration,'load':load,'feasible':load<=self.rule.capacity and duration<=self.rule.maximum_duration_min+1e-8 and all(joins),'continuations_valid':all(joins)}
  else:self.stats['route_cache_hits']+=1
  return self.route_cache[k]
 def evaluate(self,routes):
  plan=tuple(sorted(tuple(r) for r in routes if r));self.stats['requests']+=1
  flat=[i for r in plan for i in r]
  if len(flat)!=len(set(flat)) or any(i<1 or i>self.n for i in flat):raise ValueError('Duplicate or invalid customer identity')
  if plan not in self.cache:
   self.stats['distinct_plans']+=1
   rr=[self.one_route(r) for r in plan];full=Counter(i for r in plan for i in r)==Counter(range(1,self.n+1))
   ids=[pid for r in rr for pid in r['path_ids']];paths=[self.cat['paths'][pid] for pid in ids]
   row={'id':key([list(plan),ids]),'plan':[list(r) for r in plan],'tours':rr,'path_ids':ids,'objectives':[sum(r['cost_eur'] for r in rr),sum(r['historical_partial'] for r in rr)],'feasible':full and all(r['feasible'] for r in rr),'distance_m':sum(p['distance_m'] for p in paths),'duration_min':sum(r['duration_min'] for r in rr),'travel_duration_s':sum(p['duration_s'] for p in paths),'valid_linear_m':sum(p['valid_linear_m'] for p in paths),'unknown_m':sum(p['unknown_m'] for p in paths),'intersection_m':sum(p['intersection_m'] for p in paths),'invalid_denominator_m':sum(p['invalid_denominator_m'] for p in paths),'confirmed_m':sum(p['confirmed_m'] for p in paths),'contextual_m':sum(p['contextual_m'] for p in paths),'pushing_bike_m':sum(p['pushing_bike_m'] for p in paths),'historical_objective_is_partial':True,'unsupported_is_zero':False,'full_route_historical_index':None}
   row['coverage']=row['valid_linear_m']/row['distance_m'] if row['distance_m'] else None
   self.cache[plan]=row
   if full:self.evaluated[row['id']]=row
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
   return c/self.cscale+1e6*max(0,h-self.epsilon)/self.hscale
  return (1-self.alpha)*c/self.cscale+self.alpha*h/self.hscale
def native_modules():
 import sys
 from portable_runtime import GLIMS
 if str(GLIMS) not in sys.path:sys.path.insert(0,str(GLIMS))
 from glims.routing import cws,ils
 return cws,ils
def solve_native(oracle,seed,iterations):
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
 result=scope['iterated_local_search'](matrix,n,oracle.rule.capacity,[float(c['Demand']) for c in oracle.instance['clients']],duration_matrix=times,max_route_duration_min=oracle.rule.maximum_duration_min,route_start_time_per_route_min=oracle.rule.preparation_min,max_iterations=iterations,max_iterations_without_improvement=iterations,random_seed=seed,show_progress=False)
 oracle.evaluate(result[1]);return result
def nondominated(rows):return [r for r in rows if r['feasible'] and not any(s['feasible'] and dominates(s['objectives'],r['objectives']) for s in rows)]
