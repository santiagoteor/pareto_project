"""Approved combined-indicator preparation; no statistical fitting or imputation."""
from collections import Counter
import copy
from .common import key
from .rate_interface import RateBundle
from .rate_integration import NODE_UNITS,require_dimensions
from .intersection_visits import PathVisitIndex
from .combined_history import CombinedFixedPlanDP,VisitCost,require_partition,evaluate_combined,support_distance
from .dp_search import BudgetedBaseline
from .spatial import delivered_classification
from math import fsum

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

def compile_catalogue(cat,context,bundle,*,endpoint_rule="adaptive"):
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
    index=PathVisitIndex(ev,visit_policy='circulation',endpoint_rule=endpoint_rule);index.intersection_aliases=aliases
    active={};intervals={};rejected=[];provisional=[];recoveries=[];unresolved=[]
    def owner(uid):return aliases.get(uid,uid)
    def grouped_piece(piece):
        evidence={};priority={'lineage':4,'context_accepted':3,'candidate':2,'rejected':0}
        for record in piece['evidence']:
            uid=owner(record['unit']);new=dict(record,unit=uid)
            if uid not in evidence or priority.get(record['status'],1)>priority.get(evidence[uid]['status'],1):evidence[uid]=new
        return dict(piece,evidence=list(evidence.values()))
    for pid,path in cat['paths'].items():
        try:
            ledger=path['ledger'];part=[];metres=0.;unknown=0.;resolved_ledger=[];local_recoveries=[]
            for piece in ledger:
                m=piece['osrm_m'];a=delivered_classification(context,piece,aliases,allow_proven_intersection_union=True)
                resolved_piece=piece
                if 'resolved_evidence' in a:
                    resolved_piece=dict(piece,evidence=a['resolved_evidence'],state='accepted',approved_spatial_approximation=a.get('approved_approximation',False),unit=None if a.get('units') else a['resolved_evidence'][0]['unit'])
                    local_recoveries.append(dict(path_id=pid,metres=m,unit=a['unit'],rule=a['rule'],proof=a['provenance'],interval=piece.get('interval'),edge_start_m=piece.get('edge_start_m'),edge_end_m=piece.get('edge_end_m')))
                resolved_ledger.append(resolved_piece)
                if a['kind']=='unknown' and a.get('rule')=='pending_intersection_or_boundary':
                    candidates={owner(e['unit']) for e in piece['evidence'] if e['status']!='rejected' and context.ev.units[e['unit']]['type']=='intersection'}
                    if len(candidates)==1:
                        # Candidate support is NOT a confirmed visit. The unchanged
                        # gate composer must resolve the complete episode later.
                        a=dict(kind='intersection',unit=next(iter(candidates)),certainty='pending_full_tour_certification')
                        provisional.append(dict(path_id=pid,metres=m,unit=a['unit']))
                if a['kind'] in ('corridor','intersection') and m>0:
                    uid=owner(a['unit']) if a['kind']=='intersection' else a['unit']
                    part.append(dict(start_m=metres,end_m=metres+m,type=a['kind'],unit=uid,evidence_rule=a.get('rule'),support_kind='contextual' if a.get('additional') or any(e['status']=='context_accepted' for e in resolved_piece['evidence']) else 'confirmed',**({'units':a['units']} if a.get('units') else {})))
                elif m>1e-8:
                    unknown+=m;unresolved.append(dict(path_id=pid,metres=m,rule=a.get('rule'),piece=piece))
                metres+=m
            recoveries.extend(local_recoveries)
            if unknown>1e-6:raise ValueError('unresolved spatial support: '+str(unknown)+' m')
            receipt=dict(source='existing cached path ledger',assignment_policy='exclusive U2 travel intervals; verified original lineage priority; proven intersection union counted once; unresolved evidence retained',paths={pid:part})
            lengths={}
            for r in part:
                if r['type']=='corridor':lengths.setdefault(r['unit'],[]).append(r['end_m']-r['start_m'])
            compiled=dict(path,unit_lengths_m={u:fsum(v) for u,v in lengths.items()},raw_unit_lengths_m=path['unit_lengths_m'],raw_ledger=ledger,ledger=resolved_ledger)
            compiled['valid_linear_m']=fsum(compiled['unit_lengths_m'].values())
            compiled['intersection_m']=fsum(r['end_m']-r['start_m'] for r in part if r['type']=='intersection')
            compiled['unknown_m']=0.
            compiled['invalid_denominator_m']=0.
            compiled['confirmed_m']=fsum(r['end_m']-r['start_m'] for r in part if r['type']=='corridor' and r['support_kind']=='confirmed')
            compiled['contextual_m']=fsum(r['end_m']-r['start_m'] for r in part if r['type']=='corridor' and r['support_kind']=='contextual')
            require_partition({'paths':{pid:compiled}},receipt)
            bundle.corridor_rates(compiled['unit_lengths_m'])
            for r in part:
                if r['type']=='intersection':
                    for uid in r.get('units',[r['unit']]):
                        rate=bundle.payload.get('intersections',{}).get(uid)
                        if not rate or rate['mean'] is None:raise ValueError('missing intersection rate: '+uid)
            active[pid]=compiled;intervals[pid]=part;index.add(pid,[grouped_piece(piece) for piece in resolved_ledger])
        except (ValueError,KeyError) as e:
            rejected.append(dict(path_id=pid,distance_m=path['distance_m'],reason=str(e)))
    pairs=[dict(pair,paths=[pid for pid in pair['paths'] if pid in active]) for pair in cat['pairs']]
    missing=[(pair['u'],pair['v']) for pair in pairs if not pair['paths']]
    receipt=dict(source='cached ledger '+key(intervals),assignment_policy='exclusive U2 travel intervals; verified original lineage priority; proven intersection union counted once; unresolved evidence retained',paths=intervals)
    usable=dict(cat,paths=active,pairs=[pair for pair in pairs if pair['paths']])
    report=dict(raw_paths=len(cat['paths']),usable_paths=len(active),rejected_paths=rejected,missing_od_pairs=missing,
        rejected_candidate_distance_m=sum(x['distance_m'] for x in rejected),
        raw_candidate_distance_m=sum(x['distance_m'] for x in cat['paths'].values()),
        provisional_intersection_pieces=provisional,verified_lineage_recoveries=recoveries,unresolved_pieces=unresolved,scope='candidate-path sums, not travelled solution distances or optimization impact; provisional intersection identities require full-tour gate confirmation')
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
        if row.get('unsupported_arc'):return row
        from .intersection_visits import visit_counts
        counts=visit_counts(self.engine.visit_index.evaluate(row['path_ids']),exclude_origin=self.engine.visits.exclude_origin)
        linear=sum(self.engine.history[pid] for pid in row['path_ids'])
        node=sum(n*self.engine.visits.rates[u] for u,n in counts['accepted'].items())
        supported=sum(sum(self.cat['paths'][pid]['unit_lengths_m'].values())+sum(r['end_m']-r['start_m'] for r in self.engine.partition['paths'][pid] if r['type']=='intersection') for pid in row['path_ids'])
        distance=sum(support_distance(self.cat['paths'][pid]) for pid in row['path_ids'])
        c=dict(combined_objective=linear+node,linear_partial=linear,nodal_partial=node,pending_visits=counts['pending'],accepted_visits=counts['accepted'],historical_objective_complete=not counts['pending'] and abs(distance-supported)<=1e-6)
        row.update(historical_partial=c['combined_objective'],historical_combined=c['combined_objective'],
            historical_linear=c['linear_partial'],historical_nodal=c['nodal_partial'],
            pending_visits=c['pending_visits'],accepted_visits=c['accepted_visits'])
        row['feasible']=row['feasible'] and c['historical_objective_complete']
        return row
    def one_route(self,r):return self.certify_tour(super().one_route(r))
