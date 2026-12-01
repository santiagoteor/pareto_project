"""Reporting only; never alters objectives, dominance, routes or missing support."""
from math import isfinite

COMPATIBILITY=('scenario','mode','years','representation','units','support_version')
def interpretation(row,reference):
    if any(k not in row or k not in reference or row[k]!=reference[k] for k in COMPATIBILITY):
        raise ValueError('Incompatible historical fields or missing comparison identity')
    c,h,c0,h0=[float(v) for v in [row['cost_eur'],row['historical_partial'],reference['cost_eur'],reference['historical_partial']]]
    if any(not isfinite(v) or v<0 for v in [c,h,c0,h0]):raise ValueError('Invalid objective')
    km=row.get('distance_m');km=km/1000 if km is not None else None
    return dict(cost_premium_eur=c-c0,cost_premium_pct=100*(c-c0)/c0 if c0 else None,
        historical_reduction=h0-h,historical_reduction_pct=100*(h0-h)/h0 if h0 else None,
        historical_relative_100=100*h/h0 if h0 else None,
        historical_per_travel_km=h/km if km else None,
        zero_reference_cost=c0==0,zero_reference_history=h0==0,
        normalization_scope='Partial observed/supplied H over total travel, not exposure-normalized risk',
        coverage=row.get('coverage'),unsupported_m=row.get('unsupported_m'),provenance=row.get('provenance'))

def representatives(rows):
    """Reuse the validated Explorer selection and scientific tie tolerance."""
    from scripts.export_route_explorer import representatives as select
    by_id={r['id']:r for r in rows}
    if len(by_id)!=len(rows):raise ValueError('Duplicate physical solution identity')
    source=[dict(r,objectives=[r['cost_eur'],r['historical_partial']]) for r in rows]
    return [dict(by_id[r['id']],representative_role=r['role']) for r in select(source)]
