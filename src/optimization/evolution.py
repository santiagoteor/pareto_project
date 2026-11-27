"""Independent NSGA-II on registered complete tours; no BR/ILS initialization.

Permutation chromosomes prioritize tours. Greedy disjoint decoding and remaining
registered singleton tours preserve exact service. No new OD paths are composed.
"""
import math,time
import numpy as np

class BudgetStop(Exception):pass

class Budget:
 def __init__(self,evaluations,seconds=None,used=0,elapsed=0.):
  if not math.isfinite(evaluations) or evaluations<1 or int(evaluations)!=evaluations or (seconds is not None and (not math.isfinite(seconds) or seconds<=0)):raise ValueError('Finite positive budgets required')
  self.maximum=int(evaluations);self.seconds=seconds;self.used=used;self.started=time.perf_counter();self.elapsed_before=elapsed
 def elapsed(self):return self.elapsed_before+time.perf_counter()-self.started
 def check(self):
  if self.used>=self.maximum:raise BudgetStop('evaluation-budget')
  if self.seconds is not None and self.elapsed()>=self.seconds:raise BudgetStop('wall-budget')
 def charge(self):self.check();self.used+=1
 def pair(self,c,h):self.charge();return c,h

def dominates(a,b):return all(x<=y+1e-9 for x,y in zip(a,b)) and any(x<y-1e-9 for x,y in zip(a,b))

def ranks_crowding(values):
 n=len(values);remaining=set(range(n));ranks={};crowding={};rank=0
 while remaining:
  front=[i for i in sorted(remaining) if not any(dominates(values[j],values[i]) for j in remaining)]
  for i in front:ranks[i]=rank;crowding[i]=0.
  for k in (0,1):
   ordered=sorted(front,key=lambda i:(values[i][k],i));lo=values[ordered[0]][k];hi=values[ordered[-1]][k]
   if hi<=lo:continue
   crowding[ordered[0]]=crowding[ordered[-1]]=math.inf
   for p in range(1,len(ordered)-1):crowding[ordered[p]]+=(values[ordered[p+1]][k]-values[ordered[p-1]][k])/(hi-lo)
  remaining.difference_update(front);rank+=1
 return ranks,crowding

def decode(priority,domain):
 m=len(domain.tours)
 if len(priority)!=m or set(priority)!=set(range(m)):raise ValueError('Chromosome must be a tour permutation')
 covered=0;chosen=[]
 for i in priority:
  mask=domain.tours[i].mask
  if not mask or mask>>len(domain.clients):raise ValueError('Invalid customer mask')
  if not covered&mask:chosen.append(int(i));covered|=mask
 if covered!=(1<<len(domain.clients))-1:raise ValueError('Registered singleton cover missing; cannot invent repair')
 return tuple(sorted(chosen))

def order_crossover(a,b,rng):
 n=len(a)
 if n<2:return list(a)
 lo,hi=sorted(int(v) for v in rng.choice(n+1,2,replace=False));child=[None]*n;child[lo:hi]=a[lo:hi]
 remaining=[v for v in b if v not in set(a[lo:hi])];positions=list(range(hi,n))+list(range(lo))
 for p,v in zip(positions,remaining):child[p]=v
 return child

def nsga2(domain,seed,budget,population=24,state=None,on_checkpoint=lambda state:None):
 if population<2:raise ValueError('Population must be at least2')
 singletons={t.mask for t in domain.tours if t.mask and not(t.mask&(t.mask-1))}
 if singletons!={1<<i for i in range(len(domain.clients))}:raise ValueError('NSGA decoder requires registered singleton service for every customer')
 rng=np.random.default_rng(seed)
 s=state or dict(population=[],offspring=[],generation=0,phase='initialize',seed=seed)
 s.pop('stop_reason',None)
 if s.get('rng'):rng.bit_generator.state=s['rng']
 def publish():s['rng']=rng.bit_generator.state;s['budget_used']=budget.used;s['elapsed_seconds']=budget.elapsed();on_checkpoint(s)
 def evaluate(chromosome):
  plan=decode(chromosome,domain);result=domain.evaluate(plan)
  return dict(chromosome=chromosome,plan=list(plan),objectives=[result['cost']['total_eur'],result['linear_observed_index']])
 # Domain wrapper is responsible for charging the common objective-vector budget.
 try:
  while True:
   budget.check()
   if s['phase']=='initialize':
    chromosome=[int(i) for i in rng.permutation(len(domain.tours))]
    s['population'].append(evaluate(chromosome))
    if len(s['population'])==population:s['phase']='offspring'
   else:
    p=s['population'];rank,crowd=ranks_crowding([r['objectives'] for r in p])
    def tournament():
     a,b=(int(i) for i in rng.integers(len(p),size=2));return p[min((a,b),key=lambda i:(rank[i],-crowd[i],i))]['chromosome']
    child=order_crossover(tournament(),tournament(),rng)
    if len(child)>1 and rng.random()<.2:
     a,b=(int(i) for i in rng.choice(len(child),2,replace=False));child[a],child[b]=child[b],child[a]
    s['offspring'].append(evaluate(child))
    if len(s['offspring'])==population:
     combined=p+s['offspring'];rank,crowd=ranks_crowding([r['objectives'] for r in combined]);selected=sorted(range(len(combined)),key=lambda i:(rank[i],-crowd[i],i))[:population]
     s['population']=[combined[i] for i in selected];s['offspring']=[];s['generation']+=1
   publish()
 except BudgetStop as e:s['stop_reason']=str(e);publish();return s

def igd_plus(front,reference,scales):
 if not front or not reference:return None
 return sum(min(math.sqrt(sum((max(a[k]-r[k],0.)/scales[k])**2 for k in (0,1))) for a in front) for r in reference)/len(reference)
