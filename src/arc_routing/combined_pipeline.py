"""Approved combined-indicator preparation; no statistical fitting or imputation."""
from collections import Counter
import copy
from .common import key
from .rate_interface import RateBundle
from .rate_integration import NODE_UNITS,require_dimensions
from .intersection_visits import PathVisitIndex
from .combined_history import CombinedFixedPlanDP,VisitCost,require_partition,evaluate_combined
from .dp_search import BudgetedBaseline

def merge_rate_bundles(corridor,node,*,mode,years,allow_test_fixture=False,intersection_groups=None):
    c=RateBundle.parse(corridor,mode=mode,years=years,allow_test_fixture=allow_test_fixture)
    n=RateBundle.parse(node,mode=mode,years=years,allow_test_fixture=allow_test_fixture)
    require_dimensions(c)
    if node.get('intersection_units')!=NODE_UNITS or node.get('units')!=NODE_UNITS:
        raise ValueError('Intersection bundle must use annual event units')
    if corridor['status']!=node['status']:raise ValueError('Statistical delivery status mismatch')
    node_records=n.payload.get('intersections',{});aliases={}
    if node.get('representation')=='eb_nb2_physical_intersection' and intersection_groups is None:
        raise ValueError('Physical-intersection rates require delivered J-to-physical mapping; never parse provenance text')
    if intersection_groups is not None:
        aliases=dict(intersection_groups);canonical={}
        for uid,record in node_records.items():
            owner=aliases.get(uid)
            if not isinstance(owner,str) or not owner:raise ValueError('Missing physical identity for '+uid)
            if owner in canonical and (canonical[owner]['mean'],canonical[owner]['kind'])!=(record['mean'],record['kind']):
                raise ValueError('Inconsistent rates within delivered physical intersection '+owner)
            canonical[owner]=dict(record)
        node_records=canonical
    payload=dict(c.payload,intersections=node_records,intersection_units=NODE_UNITS,
        intersection_aliases=aliases,intersection_source_records=n.payload.get('intersections',{}),
        component_sources={'corridors':c.payload['source'],'intersections':n.payload['source']},
        source=c.payload['source']+'; '+n.payload['source'])
    return RateBundle.parse(payload,mode=mode,years=years,allow_test_fixture=allow_test_fixture)

def compile_catalogue(cat,context,bundle):
    """Use unchanged U2 classification; retain raw paths and explicit rejection rows.

    Paths without fully partitioned support are not certified complete. They remain
    in the raw catalogue and diagnostics; alternative paths can still serve the OD.
    Visit uncertainty is resolved at full-tour closure, not by rejecting open OD ends.
    """
    aliases=bundle.payload.get('intersection_aliases',{});ev=copy.copy(context.ev)
    ev.units=dict(context.ev.units)
    for physical in set(aliases.values()):
        members=[u for u,g in aliases.items() if g==physical]
        if any(u not in context.ev.units for u in members):raise ValueError('Delivered group references unknown U2 unit')
        signatures={tuple(context.ev.units[u]['signature']) for u in members}
        if len(signatures)!=1:raise ValueError('Physical intersection cannot mix literal levels')
        ev.units[physical]=dict(id=physical,type='intersection',nodes=sorted({n for u in members for n in context.ev.units[u]['nodes']}),signature=list(next(iter(signatures))),original_units=members)
    index=PathVisitIndex(ev,visit_policy='circulation');index.intersection_aliases=aliases
    active={};intervals={};rejected=[];provisional=[]
    def owner(uid):return aliases.get(uid,uid)
    def grouped_piece(piece):
        evidence={};priority={'lineage':4,'context_accepted':3,'candidate':2,'rejected':0}
        for record in piece['evidence']:
            uid=owner(record['unit']);new=dict(record,unit=uid)
            if uid not in evidence or priority.get(record['status'],1)>priority.get(evidence[uid]['status'],1):evidence[uid]=new
        return dict(piece,evidence=list(evidence.values()))
    for pid,path in cat['paths'].items():
        try:
            ledger=path['ledger'];part=[];metres=0.;unknown=0.
            for piece in ledger:
                m=piece['osrm_m'];a=context.classify(piece)
                if a['kind']=='unknown' and a.get('rule')=='pending_intersection_or_boundary':
                    candidates={owner(e['unit']) for e in piece['evidence'] if e['status']!='rejected' and context.ev.units[e['unit']]['type']=='intersection'}
                    if len(candidates)==1:
                        # Candidate support is NOT a confirmed visit. The unchanged
                        # gate composer must resolve the complete episode later.
                        a=dict(kind='intersection',unit=next(iter(candidates)),certainty='pending_full_tour_certification')
                        provisional.append(dict(path_id=pid,metres=m,unit=a['unit']))
                if a['kind'] in ('corridor','intersection') and m>0:
                    uid=owner(a['unit']) if a['kind']=='intersection' else a['unit']
                    part.append(dict(start_m=metres,end_m=metres+m,type=a['kind'],unit=uid))
                elif m>1e-8:unknown+=m
                metres+=m
            if unknown>1e-6:raise ValueError('unresolved spatial support: '+str(unknown)+' m')
            receipt=dict(source='existing cached path ledger',assignment_policy='unchanged U2/context classifier; exclusive travel intervals',paths={pid:part})
            require_partition({'paths':{pid:path}},receipt)
            bundle.corridor_rates(path['unit_lengths_m'])
            for r in part:
                if r['type']=='intersection':
                    rate=bundle.payload.get('intersections',{}).get(r['unit'])
                    if not rate or rate['mean'] is None:raise ValueError('missing intersection rate: '+r['unit'])
            active[pid]=path;intervals[pid]=part;index.add(pid,[grouped_piece(piece) for piece in ledger])
        except (ValueError,KeyError) as e:
            rejected.append(dict(path_id=pid,distance_m=path['distance_m'],reason=str(e)))
    pairs=[dict(pair,paths=[pid for pid in pair['paths'] if pid in active]) for pair in cat['pairs']]
    missing=[(pair['u'],pair['v']) for pair in pairs if not pair['paths']]
    receipt=dict(source='cached ledger '+key(intervals),assignment_policy='unchanged U2/context classifier; exclusive travel intervals',paths=intervals)
    usable=dict(cat,paths=active,pairs=[pair for pair in pairs if pair['paths']])
    report=dict(raw_paths=len(cat['paths']),usable_paths=len(active),rejected_paths=rejected,missing_od_pairs=missing,
        rejected_candidate_distance_m=sum(x['distance_m'] for x in rejected),
        raw_candidate_distance_m=sum(x['distance_m'] for x in cat['paths'].values()),
        provisional_intersection_pieces=provisional,scope='candidate-path sums, not travelled solution distances or optimization impact; provisional intersection identities require full-tour gate confirmation')
    return usable,index,receipt,report

def apply_combined_guides(oracle,engine):
    """Cached isolated-path guide only; complete solutions use boundary composition."""
    h={}
    for pid in oracle.cat['paths']:
        state,closed=engine.visits.step(engine.visits.initial(),pid)
        h[pid]=engine.history[pid]+closed+engine.visits.finish(state)
    oracle.path_history=h
    for pair,pids in oracle.alternatives.items():
        choices=[]
        for pid in pids:
            path=oracle.cat['paths'][pid];c=path['travel_cost_eur']+(oracle.rule.service_min/60*oracle.rule.labor_per_hour if pair[1] else 0)
            choices.append(((1-oracle.alpha)*c/oracle.cscale+oracle.alpha*h[pid]/oracle.hscale,c,h[pid],pid))
        score,c,history,pid=min(choices);oracle.chosen[pair]=(pid,c,history);oracle.arcscore[pair]=score
    return oracle

class CombinedGuideOracle(BudgetedBaseline):
    """Existing guided/substitution baseline, certified with combined tour semantics."""
    def __init__(self,*args,engine,**kwargs):
        super().__init__(*args,**kwargs);self.engine=engine;apply_combined_guides(self,engine)
    def certify_tour(self,tour):
        row=dict(tour)
        from .intersection_visits import visit_counts
        counts=visit_counts(self.engine.visit_index.evaluate(row['path_ids']),exclude_origin=self.engine.visits.exclude_origin)
        linear=sum(self.engine.history[pid] for pid in row['path_ids'])
        node=sum(n*self.engine.visits.rates[u] for u,n in counts['accepted'].items())
        supported=sum(sum(self.cat['paths'][pid]['unit_lengths_m'].values())+sum(r['end_m']-r['start_m'] for r in self.engine.partition['paths'][pid] if r['type']=='intersection') for pid in row['path_ids'])
        distance=sum(self.cat['paths'][pid]['distance_m'] for pid in row['path_ids'])
        c=dict(combined_objective=linear+node,linear_partial=linear,nodal_partial=node,pending_visits=counts['pending'],accepted_visits=counts['accepted'],historical_objective_complete=not counts['pending'] and abs(distance-supported)<=1e-6)
        row.update(historical_partial=c['combined_objective'],historical_combined=c['combined_objective'],
            historical_linear=c['linear_partial'],historical_nodal=c['nodal_partial'],
            pending_visits=c['pending_visits'],accepted_visits=c['accepted_visits'])
        row['feasible']=row['feasible'] and c['historical_objective_complete']
        return row
    def one_route(self,r):return self.certify_tour(super().one_route(r))
