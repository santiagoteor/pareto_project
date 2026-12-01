"""Pure RateBundle adapters: no fits, geometry queries, routing or database I/O.

Acquisition coefficients are routing preferences, never travel times or costs.
Nodal evaluation composes each full tour using the validated boundary index.
It is a separate experimental diagnostic, not part of DP scalar pruning.
"""
from collections import Counter
from math import isfinite
from .intersection_visits import visit_counts

CORRIDOR_UNITS='assigned-events/km/year'
NODE_UNITS='assigned-events/year'
CORRIDOR_LABELS={CORRIDOR_UNITS,'estimated-assigned-events/km/year'}

def require_dimensions(bundle):
    if bundle.payload['units'] not in CORRIDOR_LABELS:
        raise ValueError('This adapter requires corridor assigned-events/km/year; KDE needs its own dimensional adapter')

def acquisition_weights(bundle,transfer,*,predictor=None):
    """Use existing directed transfer and exclusions. Optional Mario callback only.

    predictor(row) returns a corridor-rate record for the unsupported fraction,
    not an additive path count. It must preserve per-record source and units.
    No callback is supplied by this project and missing is never a zero rate.
    Acquisition provisionally keeps the unsupported routing-impedance guard;
    unlike evaluate_components, it does not certify a historical objective.
    """
    require_dimensions(bundle)
    records=bundle.payload.get('corridors',{})
    rates={u:float(r['mean']) for u,r in records.items() if r['mean'] is not None}
    positive=sorted(r for r in rates.values() if r>0)
    scale=positive[len(positive)//2] if positive else 1.
    bad=set(transfer['ambiguous_coordinate_keys']);values={};provenance={};skipped=Counter()
    rows=list(transfer['edges'].values());keys=Counter(row['coordinate_key'] for row in rows)
    for row in rows:
        k=row['coordinate_key']
        if k in bad or len(set(row['physical_sources']))!=1 or keys[k]!=1:
            skipped['ambiguous_lineage_or_coordinate']+=1;continue
        fractions=row['fractions']
        if any(not isfinite(f) or f<0 for f in fractions.values()) or sum(fractions.values())>1+1e-8:
            raise ValueError('Invalid transfer fractions')
        known=sum(f for u,f in fractions.items() if u in rates)
        h=sum(f*rates[u] for u,f in fractions.items() if u in rates)
        missing=max(0.,1-known);predicted=None
        if missing and predictor is not None:
            predicted=predictor(row)
            if predicted is not None:
                value=predicted.get('mean')
                if predicted.get('units') not in CORRIDOR_LABELS or predicted.get('kind')!='predicted' or not predicted.get('provenance') or not isinstance(value,(int,float)) or not isfinite(value) or value<0:
                    raise ValueError('Invalid future SPF callback record')
                h+=missing*value;missing=0.
        values[k]=(h/scale,missing)
        provenance[k]=dict(records={u:records[u] for u in fractions if u in records},prediction=predicted,
            literal_levels=row.get('literal_levels'),physical_sources=row['physical_sources'],known_fraction=known,
            residual_unsupported_fraction=missing)
    return dict(values=values,normalization=scale,provenance=provenance,skipped=dict(skipped),
        source=bundle.payload['source'],status=bundle.payload['status'],units=CORRIDOR_UNITS)

def evaluate_components(bundle,paths,*,visit_index=None,tours=None):
    """Strict supplied-rate evaluation; legacy partial-index code is unchanged."""
    paths=list(paths)
    required={u for path in paths for u in path['unit_lengths_m']}
    rates=bundle.corridor_rates(required)
    coefficient_units=bundle.payload['units']
    if coefficient_units in CORRIDOR_LABELS:route_units=NODE_UNITS
    elif coefficient_units=='estimated-assigned-events/km^2/year':route_units='estimated-assigned-events/km/year'
    else:raise ValueError('Unregistered coefficient dimensions')
    length=known=unknown=linear=0.;kinds=Counter();unit_lengths=Counter()
    for path in paths:
        d=float(path['distance_m']);mapped=sum(path['unit_lengths_m'].values())
        if d<0 or mapped>d+1e-6 or any(v<0 or not isfinite(v) for v in path['unit_lengths_m'].values()):
            raise ValueError('Invalid/disjoint path support lengths')
        length+=d;unknown+=max(0.,d-mapped)
        for u,m in path['unit_lengths_m'].items():
            r=bundle.payload.get('corridors',{}).get(u);unit_lengths[u]+=m
            known+=m;linear+=m/1000*rates[u];kinds[r['kind']]+=m
    result=dict(linear_partial=linear,linear_units=route_units,coefficient_units=coefficient_units,travel_m=length,supported_m=known,
        unsupported_m=unknown,coverage=known/length if length else None,support_by_kind_m=dict(kinds),
        corridor_lengths_m=dict(unit_lengths),nodal_partial=None,nodal_units=NODE_UNITS,nodal_status='not_evaluated',
        source=bundle.payload['source'],coefficient_status=bundle.payload['status'],combined_objective=None)
    if visit_index is not None:
        if tours is None:raise ValueError('Tour boundaries required for origin policy')
        if bundle.payload.get('intersection_units')!=NODE_UNITS:raise ValueError('Explicit nodal dimensions required')
        accepted=Counter();pending=Counter()
        for keys in tours:
            c=visit_counts(visit_index.evaluate(keys));accepted.update(c['accepted']);pending.update(c['pending'])
        node=0.;missing=Counter()
        for u,n in accepted.items():
            r=bundle.payload.get('intersections',{}).get(u)
            if r is None or r['mean'] is None:raise ValueError('No valid intersection coefficient for '+u+'; no zero/mean fallback')
            node+=n*r['mean']
        result.update(nodal_partial=node,nodal_status='experimental_separate_component_D2_pending',
            accepted_visits=dict(accepted),pending_visits=dict(pending),visits_without_coefficient=dict(missing))
    return result

def build_dp(bundle,catalogue,instance,rule,**kwargs):
    """Existing DP consumes the imported corridor field; no nodal activation."""
    from .path_dp import FixedPlanDP
    require_dimensions(bundle)
    required={u for p in catalogue['paths'].values() for u in p['unit_lengths_m']}
    return FixedPlanDP(catalogue,instance,rule,bundle.corridor_rates(required),**kwargs)

def reevaluate_portfolio(bundle,catalogue,solutions,*,visit_index=None):
    """Identical physical portfolio, costs retained; no search or path replacement."""
    result=[]
    for solution in solutions:
        tours=[t['path_ids'] for t in solution['tours']]
        paths=[catalogue['paths'][pid] for tour in tours for pid in tour]
        cost=solution['cost_eur'] if 'cost_eur' in solution else solution['objectives'][0]
        try:components=evaluate_components(bundle,paths,visit_index=visit_index,tours=tours)
        except ValueError as exc:raise ValueError('Cannot reevaluate solution '+str(solution['id'])+': '+str(exc)) from exc
        result.append(dict(solution_id=solution['id'],cost_eur=cost,components=components))
    return result
