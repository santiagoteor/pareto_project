"""Exact objective-vector path selection on a fixed acquired multigraph.

No geometry, spatial assignment, network requests or statistical fitting here.
Pruning compares only identical continuation states and never relaxes duration.
Equivalent/resource-dominated physical witnesses may be compressed; exactness
concerns attainable objective vectors, not enumeration of every tied geometry.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import isfinite
from time import time
from .catalogue import continuation_valid

class EvaluationLimit(RuntimeError):pass
class DeadlineReached(EvaluationLimit):pass
class LabelLimit(EvaluationLimit):pass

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
        if any(x.cost<=label.cost and x.history<=label.history for x in result):continue
        result.append(label);seen.add(value)
    return result

class FixedPlanDP:
    def __init__(self,catalogue,instance,rule,rates,*,deadline=None,max_labels=200000,max_generated=2000000):
        self.cat=catalogue;self.instance=instance;self.rule=rule;self.n=len(instance['clients'])
        self.deadline=deadline;self.max_labels=max_labels;self.max_generated=max_generated
        self.stats=Counter();self.tour_cache={};self.plan_cache={};self.turn_cache={}
        self.options={(p['u'],p['v']):tuple(p['paths']) for p in catalogue['pairs']}
        self.history={pid:sum(length/1000*rates[u] for u,length in p['unit_lengths_m'].items()) for pid,p in catalogue['paths'].items()}
        self.load={i+1:float(c['Demand']) for i,c in enumerate(instance['clients'])}
        for pid,p in catalogue['paths'].items():
            if not all(isfinite(x) and x>=0 for x in [p['travel_cost_eur'],p['duration_s'],self.history[pid]]):
                raise ValueError('Path coefficients must be finite and nonnegative')
    def initial_label(self,cost,duration,order=()):
        return Label(cost,0.,duration,order=order)
    def extend_label(self,old,pid,duration,order,extra_cost=0.):
        return Label(old.cost+self.cat['paths'][pid]['travel_cost_eur']+extra_cost,
                     old.history+self.history[pid],duration,old.paths+(pid,),order)
    def finish_label(self,label):return label
    def continuation_key(self,pid,label):return pid
    def check(self):
        if self.deadline is not None and time()>=self.deadline:raise DeadlineReached('Experimental deadline reached; no approximate front returned')
    def compatible(self,stop,incoming,outgoing):
        k=(stop,incoming,outgoing)
        if k not in self.turn_cache:
            self.turn_cache[k]=continuation_valid(self.cat,stop,incoming,outgoing);self.stats['continuation_checks']+=1
        else:self.stats['continuation_cache_hits']+=1
        return self.turn_cache[k]
    def insert(self,bucket,label):
        self.stats['labels_generated']+=1
        if self.stats['labels_generated']%256==0:self.check()
        if self.stats['labels_generated']>self.max_generated:raise LabelLimit('Generated-label guard reached; evaluation uncompleted, not truncated')
        for old in bucket:
            if (old.cost,old.history,old.duration)==(label.cost,label.history,label.duration) or resource_dominates(old,label):
                self.stats['labels_pruned']+=1;return False
        keep=[x for x in bucket if not resource_dominates(label,x)]
        self.stats['labels_pruned']+=len(bucket)-len(keep);keep.append(label);bucket[:]=keep
        self.stats['maximum_bucket_labels']=max(self.stats['maximum_bucket_labels'],len(bucket))
        if len(bucket)>self.max_labels:raise LabelLimit('Active-label guard reached; evaluation uncompleted, not truncated')
        return True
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
                incoming=labels[0].paths[-1] if labels[0].paths else None
                for pid in self.options.get((u,v),()):
                    if incoming is not None and not self.compatible(u,incoming,pid):continue
                    path=self.cat['paths'][pid]
                    for old in labels:
                        duration=old.duration+path['duration_s']/60
                        if duration>self.rule.maximum_duration_min+1e-8:self.stats['duration_rejections']+=1;continue
                        label=self.extend_label(old,pid,duration,order)
                        self.insert(next_states[self.continuation_key(pid,label)],label)
            states=next_states
            if sum(map(len,states.values()))>self.max_labels:raise LabelLimit('Layer guard reached; evaluation uncompleted')
        result=[]
        for labels in states.values():
            for label in labels:
                finished=self.finish_label(label)
                if finished is not None:self.insert(result,finished)
        self.tour_cache[order]=result;return result
    def plan_front(self,plan):
        self.check();plan=tuple(sorted(tuple(r) for r in plan if r));self.stats['plan_requests']+=1
        flat=[i for r in plan for i in r]
        if Counter(flat)!=Counter(range(1,self.n+1)):raise ValueError('Complete plan must serve every customer exactly once')
        if plan in self.plan_cache:self.stats['plan_cache_hits']+=1;return self.plan_cache[plan]
        front=[Label(0.,0.,0.)]
        for order in plan:
            routes=self.fixed_tour(order);next_front=[]
            for a in front:
                for b in routes:
                    self.insert(next_front,Label(a.cost+b.cost,a.history+b.history,a.duration+b.duration,a.paths+b.paths,parts=a.parts+(b,)))
            front=next_front
            if not front:break
        self.plan_cache[plan]=front;return front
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
