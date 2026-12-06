"""Exact objective-vector path selection on a fixed acquired multigraph.

No geometry, spatial assignment, network requests or statistical fitting here.
Pruning compares only identical continuation states and never relaxes duration.
Equivalent/resource-dominated physical witnesses may be compressed; exactness
concerns attainable objective vectors, not enumeration of every tied geometry.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import isfinite
from time import time,perf_counter
from functools import wraps
from .catalogue import continuation_valid,last_moving

class EvaluationLimit(RuntimeError):pass
class DeadlineReached(EvaluationLimit):pass
class LabelLimit(EvaluationLimit):pass

def evaluation_scope(fn):
    """Generated-work protection belongs to one complete evaluation, not its engine lifetime."""
    @wraps(fn)
    def run(self,*args,**kwargs):
        outer=self._evaluation_depth==0
        if outer:
            self._evaluation_generated=0
            self.stats['evaluations_started']+=1
            if fn.__name__=='plan_front':
                cache=self.trim_completed_caches(self.cache_label_budget)
                self.stats['between_evaluation_entries_evicted']+=cache['cache_entries_evicted']
                self.stats['maximum_retained_cache_labels']=max(self.stats['maximum_retained_cache_labels'],cache['cache_start_labels'])
        self._evaluation_depth+=1
        try:return fn(self,*args,**kwargs)
        finally:
            self._evaluation_depth-=1
            if outer:
                self.stats['last_evaluation_generated']=self._evaluation_generated
                self.stats['maximum_evaluation_generated']=max(self.stats['maximum_evaluation_generated'],self._evaluation_generated)
    return run

@dataclass(frozen=True,slots=True)
class Label:
    cost:float
    history:float
    duration:float
    paths:tuple=()
    order:tuple=()
    parts:tuple=()
    boundary:tuple|None=None

def resource_dominates(a,b):
    # Conservative: never use positive tolerance to claim no-worse resources.
    return (a.cost<=b.cost and a.history<=b.history and a.duration<=b.duration
            and (a.cost<b.cost or a.history<b.history or a.duration<b.duration))

def objective_front(labels):
    """One witness per identical (C,H), no interpolation or rounded dedup."""
    result=[];seen=set()
    for label in sorted(labels,key=lambda x:(x.cost,x.history,x.duration,x.paths)):
        value=(label.cost,label.history)
        if value in seen:continue
        # Sorted C/H makes the last retained H the exact prefix minimum.
        if result and result[-1].history<=label.history:continue
        result.append(label);seen.add(value)
    return result

class FixedPlanDP:
    def __init__(self,catalogue,instance,rule,rates,*,deadline=None,max_labels=200000,max_generated=2000000):
        self.cat=catalogue;self.instance=instance;self.rule=rule;self.n=len(instance['clients'])
        self.deadline=deadline;self.max_labels=max_labels;self.max_generated=max_generated
        self._evaluation_depth=0;self._evaluation_generated=0;self.cache_label_budget=200000
        self.stats=Counter();self.tour_cache={};self.plan_cache={};self.turn_cache={};self.combination_cache={};self.tour_row_cache={}
        self.options={(p['u'],p['v']):tuple(p['paths']) for p in catalogue['pairs']}
        self.history={pid:sum(length/1000*rates[u] for u,length in p['unit_lengths_m'].items()) for pid,p in catalogue['paths'].items()}
        self.load={i+1:float(c['Demand']) for i,c in enumerate(instance['clients'])}
        for pid,p in catalogue['paths'].items():
            if not all(isfinite(x) and x>=0 for x in [p['travel_cost_eur'],p['duration_s'],self.history[pid]]):
                raise ValueError('Path coefficients must be finite and nonnegative')
    def begin_job(self,deadline,cache_label_budget=200000):
        """Keep exact completed fronts only; reset job statistics, not scientific state."""
        cache=self.trim_completed_caches(cache_label_budget)
        self.stats.clear();self.deadline=deadline;self.cache_label_budget=cache_label_budget
        self._evaluation_generated=0
        self.stats.update(cache)
    def trim_completed_caches(self,cache_label_budget):
        """Evict whole completed entries between evaluations; never truncate labels."""
        # Count shared front lists once; remove whole entries, never labels.
        caches=(self.plan_cache,self.combination_cache,self.tour_cache)
        refs=Counter(id(v) for cache in caches for v in cache.values())
        sizes={id(v):len(v) for cache in caches for v in cache.values()}
        retained=sum(sizes.values());before=retained;removed=0
        for cache in caches:
            for k in list(cache):
                if retained<=cache_label_budget:break
                v=cache.pop(k);identity=id(v);refs[identity]-=1;removed+=1
                if not refs[identity]:retained-=sizes[identity]
            if retained<=cache_label_budget:break
        if removed:
            # Materialized rows may retain labels from evicted fronts.
            self.tour_row_cache.clear()
        return dict(cache_start_labels=retained,cache_before_labels=before,
                          cache_start_tours=len(self.tour_cache),cache_start_plans=len(self.plan_cache),
                          cache_evictions=int(bool(removed)),cache_entries_evicted=removed)
    def initial_label(self,cost,duration,order=()):
        return Label(cost,0.,duration,order=order)
    def extend_label(self,old,pid,duration,order,extra_cost=0.):
        return Label(old.cost+self.cat['paths'][pid]['travel_cost_eur']+extra_cost,
                     old.history+self.history[pid],duration,old.paths+(pid,),order)
    def finish_label(self,label):return label
    def continuation_key(self,pid,label):return last_moving(self.cat,label)
    def check(self):
        if self.deadline is not None and time()>=self.deadline:raise DeadlineReached('Experimental deadline reached; no approximate front returned')
    def compatible(self,stop,incoming,outgoing):
        k=(stop,incoming,outgoing)
        if k not in self.turn_cache:
            self.turn_cache[k]=continuation_valid(self.cat,stop,incoming,outgoing);self.stats['continuation_checks']+=1
        else:self.stats['continuation_cache_hits']+=1
        return self.turn_cache[k]
    def generated(self):
        self.stats['labels_generated']+=1
        self._evaluation_generated+=1
        if self._evaluation_generated%256==0:self.check()
        if self._evaluation_generated>self.max_generated:raise LabelLimit('Generated-label guard reached within one evaluation; evaluation uncompleted, not truncated')
    def insert(self,bucket,label):
        self.generated()
        for old in bucket:
            if (old.cost,old.history,old.duration)==(label.cost,label.history,label.duration) or resource_dominates(old,label):
                self.stats['labels_pruned']+=1;return False
        keep=[x for x in bucket if not resource_dominates(label,x)]
        self.stats['labels_pruned']+=len(bucket)-len(keep);keep.append(label);bucket[:]=keep
        self.stats['maximum_bucket_labels']=max(self.stats['maximum_bucket_labels'],len(bucket))
        if len(bucket)>self.max_labels:raise LabelLimit('Active-label guard reached; evaluation uncompleted, not truncated')
        return True
    @evaluation_scope
    def fixed_tour(self,order):
        self.check();order=tuple(order);self.stats['tour_requests']+=1
        if order in self.tour_cache:self.stats['tour_cache_hits']+=1;return self.tour_cache[order]
        if not order or len(order)!=len(set(order)) or any(i not in self.load for i in order):raise ValueError('Invalid fixed tour')
        if sum(self.load[i] for i in order)>self.rule.capacity:self.tour_cache[order]=[];return []
        service=self.rule.service_min*len(order)
        initial=self.initial_label(service/60*self.rule.labor_per_hour,self.rule.preparation_min+service,order)
        states={None:[initial]};chain=(0,*order,0)
        for u,v in zip(chain,chain[1:]):
            self.check();next_states=defaultdict(list)
            for state_key,labels in states.items():
                incoming=last_moving(self.cat,labels[0])
                for pid in self.options.get((u,v),()):
                    if incoming is not None and not self.compatible(u,incoming,pid):continue
                    path=self.cat['paths'][pid]
                    for old in labels:
                        duration=old.duration+path['duration_s']/60
                        if duration>self.rule.maximum_duration_min+1e-8:self.stats['duration_rejections']+=1;continue
                        label=self.extend_label(old,pid,duration,order)
                        self.insert(next_states[self.continuation_key(pid,label)],label)
            states=next_states
            self.stats['maximum_live_layer_labels']=max(self.stats['maximum_live_layer_labels'],sum(map(len,states.values())))
            if sum(map(len,states.values()))>self.max_labels:raise LabelLimit('Layer guard reached; evaluation uncompleted')
        result=[]
        for labels in states.values():
            for label in labels:
                finished=self.finish_label(label)
                if finished is not None:self.insert(result,finished)
        self.tour_cache[order]=result;return result
    @evaluation_scope
    def plan_front(self,plan):
        self.check();plan=tuple(sorted(tuple(r) for r in plan if r));self.stats['plan_requests']+=1
        flat=[i for r in plan for i in r]
        if Counter(flat)!=Counter(range(1,self.n+1)):raise ValueError('Complete plan must serve every customer exactly once')
        if plan in self.plan_cache:self.stats['plan_cache_hits']+=1;return self.plan_cache[plan]
        front=[Label(0.,0.,0.)];prefix=()
        for order in plan:
            prefix=prefix+(order,)
            if prefix in self.combination_cache:
                front=self.combination_cache[prefix];self.stats['combination_cache_hits']+=1;continue
            started=perf_counter();routes=self.fixed_tour(order)
            self.stats['tour_dp_seconds']+=perf_counter()-started
            started=perf_counter();next_front=[]
            for a in front:
                for b in routes:
                    self.generated()
                    next_front.append(Label(a.cost+b.cost,a.history+b.history,a.duration+b.duration,a.paths+b.paths,parts=a.parts+(b,)))
                    if len(next_front)>=4096:next_front=objective_front(next_front)
            # Every constituent tour already obeys its own duration limit.
            # There is no fleet-wide sum-duration constraint. Exact C/H pruning
            # here preserves every attainable nondominated F(S) objective vector.
            front=objective_front(next_front)
            self.stats['maximum_combination_front_labels']=max(self.stats['maximum_combination_front_labels'],len(front))
            if len(front)>self.max_labels:raise LabelLimit('Active-label guard reached; evaluation uncompleted, not truncated')
            self.combination_cache[prefix]=front
            self.stats['combination_seconds']+=perf_counter()-started
            if not front:break
        self.plan_cache[plan]=front;return front
    def materialize_tour(self,label):
        if label not in self.tour_row_cache:self.tour_row_cache[label]=self.tour_row(label)
        else:self.stats['tour_materialization_cache_hits']+=1
        return self.tour_row_cache[label]
    def tour_row(self,label):
        return dict(order=list(label.order),path_ids=list(label.paths),cost_eur=label.cost,historical_partial=label.history,
          duration_min=label.duration,load=sum(self.load[i] for i in label.order),feasible=True,continuations_valid=True)
    @staticmethod
    def select(labels,alpha,epsilon=None,cscale=1.,hscale=1.):
        if not labels:return None
        if cscale<=0 or hscale<=0:raise ValueError('Positive objective scales required')
        def pref(x):
            if epsilon is not None:return (max(0.,x.history-epsilon-1e-8),x.cost,x.history,x.duration,x.paths)
            return ((1-alpha)*x.cost/cscale+alpha*x.history/hscale,x.cost,x.history,x.duration,x.paths)
        return min(labels,key=pref)

def epsilon_guide(epsilon,minimum_h,cost_endpoint_h):
    if cost_endpoint_h<=minimum_h+1e-12:return .5
    return min(.9,max(.1,.1+.8*(cost_endpoint_h-epsilon)/(cost_endpoint_h-minimum_h)))
