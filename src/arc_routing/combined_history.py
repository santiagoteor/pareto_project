"""Opt-in additive objective using the unchanged validated episode semantics.

No production activation, statistical fit, imputation or geometric reassignment.
Only labels with identical open episode facts have equivalent future nodal cost.
"""
from dataclasses import replace
from math import isfinite
from .intersection_visits import Episode,visit_counts
from .path_dp import FixedPlanDP
from .rate_integration import require_dimensions,NODE_UNITS,evaluate_components

def freeze(e):
    return (e.origin,e.inside,e.unknown,e.pending,e.entry,e.exit,e.first_pair,e.last_pair,
            tuple((k,tuple(v)) for k,v in sorted(e.waiting.items())),e.position)

def thaw(s):
    e=Episode();(e.origin,e.inside,e.unknown,e.pending,e.entry,e.exit,e.first_pair,e.last_pair,w,e.position)=s
    e.waiting={k:list(v) for k,v in w};return e

class VisitCost:
    def __init__(self,index,rates,*,exclude_origin):
        if not isinstance(exclude_origin,bool):raise ValueError('Explicit origin visit policy required')
        self.index=index;self.rates=rates;self.exclude_origin=exclude_origin
        required={u for _,ss in index.paths.values() for u in ss}
        for u in required:
            value=rates.get(u)
            if value is None or not isfinite(value) or value<0:raise ValueError('Missing/null/invalid intersection rate: '+u)
        self.cache={}
    def initial(self):return (freeze(Episode(origin=True)),())
    def amount(self,uid,event):
        return self.rates[uid] if event and event['accepted'] and not(self.exclude_origin and event['origin_inside']) else 0.
    def feed(self,s,summary,uid=None):
        e=thaw(s);value=0.
        if summary.whole is not None:e.feed(summary.whole)
        else:
            e.feed(summary.head)
            if uid is not None:
                value+=self.amount(uid,e.finish())
                value+=sum(self.amount(uid,v) for v in summary.interior)
            e=Episode();e.feed(summary.tail)
        return freeze(e),value
    def step(self,state,pid):
        key=(state,pid)
        if key in self.cache:return self.cache[key]
        default,old=state;old=dict(old);ds,ss=self.index.paths[pid];new={};value=0.
        for uid in sorted(old.keys()|ss.keys()):
            new[uid],cost=self.feed(old.get(uid,default),ss.get(uid,ds),uid);value+=cost
        default,_=self.feed(default,ds)
        result=((default,tuple(new.items())),value);self.cache[key]=result;return result
    def finish(self,state):
        return sum(self.amount(u,thaw(s).finish(destination=True)) for u,s in state[1])

def require_partition(catalogue,receipt):
    """An explicit assignment-policy receipt is required; totals cannot prove disjointness.

    Receipt maps every path to interval-level corridor and intersection membership.
    Coordinates are arclength metres on that path, not map proximity.
    """
    if not receipt or not receipt.get('source') or not receipt.get('assignment_policy'):
        raise ValueError('Explicit corridor/intersection assignment-policy receipt required')
    for pid,path in catalogue['paths'].items():
        intervals=receipt.get('paths',{}).get(pid)
        if intervals is None:raise ValueError('Missing partition evidence for '+pid)
        measured={}
        for r in intervals:
            a,b=r['start_m'],r['end_m']
            if not all(isfinite(x) for x in (a,b)) or not 0<=a<=b<=path['distance_m']+1e-6:raise ValueError('Invalid support interval')
            if r['type'] not in ('corridor','intersection'):raise ValueError('Unknown partition type')
            if r['type']=='corridor':measured[r['unit']]=measured.get(r['unit'],0.)+b-a
        for i,r in enumerate(intervals):
            for other in intervals[i+1:]:
                if min(r['end_m'],other['end_m'])-max(r['start_m'],other['start_m'])>1e-6:
                    raise ValueError('Overlapping corridor/intersection support; assignment decision required')
        if set(measured)!=set(path['unit_lengths_m']) or any(abs(v-path['unit_lengths_m'][u])>1e-6 for u,v in measured.items()):
            raise ValueError('Partition evidence does not reproduce existing corridor lengths')

def evaluate_combined(bundle,catalogue,tours,*,visit_index,exclude_origin,partition):
    require_dimensions(bundle);require_partition(catalogue,partition)
    if bundle.payload.get('intersection_units')!=NODE_UNITS:raise ValueError('Explicit annual intersection units required')
    # Validate all referenced intersection rates, including unresolved episodes.
    cost=VisitCost(visit_index,bundle.intersection_rates(),exclude_origin=exclude_origin)
    paths=[catalogue['paths'][pid] for tour in tours for pid in tour]
    result=evaluate_components(bundle,paths)
    counts={};pending={};node=0.
    for tour in tours:
        c=visit_counts(visit_index.evaluate(tour),exclude_origin=exclude_origin)
        for u,n in c['accepted'].items():counts[u]=counts.get(u,0)+n;node+=n*cost.rates[u]
        for u,n in c['pending'].items():pending[u]=pending.get(u,0)+n
    result.update(nodal_partial=node,accepted_visits=counts,pending_visits=pending,
        combined_objective=result['linear_partial']+node,combined_units=NODE_UNITS,
        scope='experimental additive supported indicator; pending visits and unsupported distance remain separate',
        origin_excluded=exclude_origin)
    return result

class CombinedFixedPlanDP(FixedPlanDP):
    def __init__(self,bundle,catalogue,instance,rule,*,visit_index,exclude_origin,partition,**kw):
        require_dimensions(bundle);require_partition(catalogue,partition)
        if bundle.payload.get('intersection_units')!=NODE_UNITS:raise ValueError('Explicit annual intersection units required')
        if set(catalogue['paths'])-set(visit_index.paths):raise ValueError('Missing path visit summary')
        self.visits=VisitCost(visit_index,bundle.intersection_rates(),exclude_origin=exclude_origin)
        self.bundle=bundle;self.visit_index=visit_index;self.partition=partition
        super().__init__(catalogue,instance,rule,bundle.corridor_rates({u for p in catalogue['paths'].values() for u in p['unit_lengths_m']}),**kw)
    def initial_label(self,cost,duration,order=()):
        return replace(super().initial_label(cost,duration,order),boundary=self.visits.initial())
    def extend_label(self,old,pid,duration,order,extra_cost=0.):
        state,delta=self.visits.step(old.boundary,pid)
        return replace(super().extend_label(old,pid,duration,order,extra_cost),history=old.history+self.history[pid]+delta,boundary=state)
    def finish_label(self,label):return replace(label,history=label.history+self.visits.finish(label.boundary),boundary=None)
    def continuation_key(self,pid,label):return (pid,label.boundary)
    def insert(self,bucket,label):
        # Also protects the last layer, where all paths are aggregated.
        equal=[x for x in bucket if x.boundary==label.boundary]
        inserted=super().insert(equal,label)
        bucket[:]=[x for x in bucket if x.boundary!=label.boundary]+equal
        return inserted
    def tour_row(self,label):
        row=super().tour_row(label)
        counts=visit_counts(self.visit_index.evaluate(label.paths),exclude_origin=self.visits.exclude_origin)
        linear=sum(self.history[pid] for pid in label.paths)
        node=sum(n*self.visits.rates[u] for u,n in counts['accepted'].items())
        evidence=dict(linear_partial=linear,nodal_partial=node,combined_objective=linear+node,
                      accepted_visits=counts['accepted'],pending_visits=counts['pending'])
        if abs(evidence['combined_objective']-label.history)>1e-8:raise ValueError('Combined DP/certification disagreement')
        row.update(historical_linear=evidence['linear_partial'],historical_nodal=evidence['nodal_partial'],
                   historical_combined=label.history,accepted_visits=evidence['accepted_visits'],pending_visits=evidence['pending_visits'])
        return row

def acquisition_path_scores(bundle,catalogue,*,visit_index,exclude_origin,partition):
    """Exact isolated-path preferences, NOT additive OSRM segment weights.

    Boundary-sensitive tolls cannot be flattened onto CSV edges without an approved
    entry/origin policy and lossless state mapping. No live OSRM dataset is modified.
    """
    return {pid:evaluate_combined(bundle,catalogue,[[pid]],visit_index=visit_index,
        exclude_origin=exclude_origin,partition=partition) for pid in catalogue['paths']}
