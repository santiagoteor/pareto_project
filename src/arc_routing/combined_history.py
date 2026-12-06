"""Opt-in additive objective using the unchanged validated episode semantics.

No production activation, statistical fit, imputation or geometric reassignment.
Only labels with identical open episode facts have equivalent future nodal cost.
"""
from dataclasses import replace
from math import isfinite, fsum
from .distance_reconciliation import distance_receipt
from .intersection_visits import Episode,CirculationEpisode,visit_counts
from .path_dp import FixedPlanDP
from .catalogue import last_moving
from .rate_integration import require_dimensions,NODE_UNITS,evaluate_components

def freeze(e):
    return (e.origin,e.inside,e.unknown,e.pending,e.entry,e.exit,e.first_pair,e.last_pair,
            tuple((k,tuple(v)) for k,v in sorted(e.waiting.items())),e.position,getattr(e,"partial_arms",None),getattr(e,"motion",None))

def thaw(s):
    e=Episode() if s[-1] is None else CirculationEpisode();(e.origin,e.inside,e.unknown,e.pending,e.entry,e.exit,e.first_pair,e.last_pair,w,e.position,partial_arms,motion)=s
    if motion is not None:e.motion=motion;e.partial_arms=partial_arms
    e.waiting={k:list(v) for k,v in w};return e

class VisitCost:
    def __init__(self,index,rates,*,exclude_origin):
        if not isinstance(exclude_origin,bool):raise ValueError('Explicit origin visit policy required')
        self.index=index;self.rates=rates;self.exclude_origin=exclude_origin;self.episode_type=getattr(index,"episode_type",Episode)
        required={u for _,ss in index.paths.values() for u in ss}
        for u in required:
            value=rates.get(u)
            if value is None or not isfinite(value) or value<0:raise ValueError('Missing/null/invalid intersection rate: '+u)
        self.cache={}
    def initial(self):return (freeze(self.episode_type(origin=True)),(),())
    def amount(self,uid,event):
        return self.rates[uid] if event and event['accepted'] and not(self.exclude_origin and event['origin_inside']) else 0.
    def feed(self,s,summary,uid=None):
        e=thaw(s);value=0.;pending=[]
        if summary.whole is not None:e.feed(summary.whole)
        else:
            e.feed(summary.head)
            if uid is not None:
                events=[e.finish(),*summary.interior]
                value+=sum(self.amount(uid,v) for v in events)
                pending.extend(uid for v in events if v and not v['accepted'])
            e=self.episode_type();e.feed(summary.tail)
        return freeze(e),value,tuple(pending)
    def step(self,state,pid):
        key=(state,pid)
        if key in self.cache:return self.cache[key]
        default,old,closed_pending=state;old=dict(old);ds,ss=self.index.paths[pid];new={};value=0.;pending=list(closed_pending)
        for uid in sorted(old.keys()|ss.keys()):
            new[uid],cost,missing=self.feed(old.get(uid,default),ss.get(uid,ds),uid);value+=cost;pending.extend(missing)
        default,_,_=self.feed(default,ds)
        # A closed unit identical to the common outside state has no future information.
        new={u:s for u,s in new.items() if s!=default}
        result=((default,tuple(new.items()),tuple(pending)),value);self.cache[key]=result;return result
    def pending(self,state):
        return state[2]+tuple(u for u,s in state[1] if (v:=thaw(s).finish(destination=True)) and not v["accepted"])
    def finish(self,state):
        return sum(self.amount(u,thaw(s).finish(destination=True)) for u,s in state[1])

def support_distance(path):
    """Use OSRM annotation arclength for combined spatial accounting only."""
    d=float(path['distance_m'])
    if 'ledger' not in path or 'body' not in path:
        return d  # legacy/synthetic partition fixtures
    route=path['body']['routes'][0]
    values=[float(v) for leg in route['legs'] for v in leg['annotation']['distance']]
    pieces=[float(p['osrm_m']) for p in path['ledger']]
    if any(not isfinite(v) or v<0 for v in values+pieces):
        raise ValueError('Invalid annotation or ledger distance')
    total=fsum(values)
    if abs(total-fsum(pieces))>1e-6:
        raise ValueError('Ledger does not reproduce OSRM annotations')
    if not isfinite(d) or abs(float(route['distance'])-d)>1e-6:
        raise ValueError('OSRM route distance differs from stored physical distance')
    return distance_receipt(route,fsum(pieces))['annotation_m']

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
        measured={};path_distance=support_distance(path)
        for r in intervals:
            a,b=r['start_m'],r['end_m']
            if not all(isfinite(x) for x in (a,b)) or not 0<=a<=b<=path_distance+1e-6:raise ValueError('Invalid support interval')
            if r['type'] not in ('corridor','intersection'):raise ValueError('Unknown partition type')
            if r['type']=='intersection':
                owners=r.get('units',[r.get('unit')])
                if not owners or len(set(owners))!=len(owners) or any(not isinstance(u,str) or not u for u in owners):raise ValueError('Explicit unique intersection identities required')
            if r['type']=='corridor':measured[r['unit']]=measured.get(r['unit'],0.)+b-a
        furthest=-float('inf')
        for r in sorted(intervals,key=lambda r:(r['start_m'],r['end_m'])):
            if min(furthest,r['end_m'])-r['start_m']>1e-6:
                raise ValueError('Overlapping corridor/intersection support; assignment decision required')
            furthest=max(furthest,r['end_m'])
        if set(measured)!=set(path['unit_lengths_m']) or any(abs(v-path['unit_lengths_m'][u])>1e-6 for u,v in measured.items()):
            raise ValueError('Partition evidence does not reproduce existing corridor lengths')

def evaluate_combined(bundle,catalogue,tours,*,visit_index,exclude_origin,partition):
    require_dimensions(bundle);require_partition(catalogue,partition)
    if bundle.payload.get('intersection_units')!=NODE_UNITS:raise ValueError('Explicit annual intersection units required')
    if bundle.payload.get('intersection_aliases') and getattr(visit_index,'intersection_aliases',None)!=bundle.payload['intersection_aliases']:raise ValueError('Physical-group rate/visit identity mismatch')
    # Validate all referenced intersection rates, including unresolved episodes.
    cost=VisitCost(visit_index,bundle.intersection_rates(),exclude_origin=exclude_origin)
    paths=[catalogue['paths'][pid] for tour in tours for pid in tour]
    result=evaluate_components(bundle,[dict(p,distance_m=support_distance(p)) for p in paths])
    result['routing_travel_m']=sum(p['distance_m'] for p in paths)
    counts={};pending={};node=0.
    for tour in tours:
        c=visit_counts(visit_index.evaluate(tour),exclude_origin=exclude_origin)
        for u,n in c['accepted'].items():counts[u]=counts.get(u,0)+n;node+=n*cost.rates[u]
        for u,n in c['pending'].items():pending[u]=pending.get(u,0)+n
    intersection_m=sum(r['end_m']-r['start_m'] for tour in tours for pid in tour for r in partition['paths'][pid] if r['type']=='intersection')
    result['intersection_supported_m']=intersection_m
    result['unsupported_m']=max(0.,result['travel_m']-result['supported_m']-intersection_m)
    result['combined_spatial_coverage']=(result['supported_m']+intersection_m)/result['travel_m'] if result['travel_m'] else None
    result['historical_objective_complete']=not pending and result['unsupported_m']<=1e-6
    result.update(nodal_partial=node,accepted_visits=counts,pending_visits=pending,
        combined_objective=result['linear_partial']+node,combined_units=NODE_UNITS,
        scope='experimental additive supported indicator; pending visits and unsupported distance remain separate',
        origin_excluded=exclude_origin)
    return result

class CombinedFixedPlanDP(FixedPlanDP):
    def __init__(self,bundle,catalogue,instance,rule,*,visit_index,exclude_origin,partition,require_complete_visits=False,**kw):
        require_dimensions(bundle);require_partition(catalogue,partition)
        if bundle.payload.get('intersection_units')!=NODE_UNITS:raise ValueError('Explicit annual intersection units required')
        if bundle.payload.get('intersection_aliases') and getattr(visit_index,'intersection_aliases',None)!=bundle.payload['intersection_aliases']:raise ValueError('Physical-group rate/visit identity mismatch')
        if set(catalogue['paths'])-set(visit_index.paths):raise ValueError('Missing path visit summary')
        self.visits=VisitCost(visit_index,bundle.intersection_rates(),exclude_origin=exclude_origin)
        self.bundle=bundle;self.visit_index=visit_index;self.partition=partition;self.require_complete_visits=require_complete_visits
        super().__init__(catalogue,instance,rule,bundle.corridor_rates({u for p in catalogue['paths'].values() for u in p['unit_lengths_m']}),**kw)
    def initial_label(self,cost,duration,order=()):
        return replace(super().initial_label(cost,duration,order),boundary=self.visits.initial())
    def extend_label(self,old,pid,duration,order,extra_cost=0.):
        state,delta=self.visits.step(old.boundary,pid)
        return replace(super().extend_label(old,pid,duration,order,extra_cost),history=old.history+self.history[pid]+delta,boundary=state)
    def finish_label(self,label):
        if self.require_complete_visits and self.visits.pending(label.boundary):
            self.stats['unresolved_visit_tour_rejections']+=1;return None
        return replace(label,history=label.history+self.visits.finish(label.boundary),boundary=None)
    def continuation_key(self,pid,label):return (last_moving(self.cat,label),label.boundary)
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
