from math import fsum,isfinite

class RouteDistanceMismatch(ValueError):
    pass

def distance_receipt(route,ledger_m):
    values=[float(v) for leg in route['legs'] for v in leg['annotation']['distance']]
    d=float(route['distance'])
    if (not values and (d!=0 or ledger_m!=0)) or any(not isfinite(v) or v<0 for v in values+[d,ledger_m]):raise ValueError('Invalid OSRM distance')
    total=fsum(values)
    if abs(total-ledger_m)>1e-6:raise ValueError('Ledger does not reproduce OSRM annotations')
    tolerance=min(5.,max(1.,.01*d))
    if abs(total-d)>tolerance:raise RouteDistanceMismatch(f'OSRM annotation/route distance mismatch: annotation={total}, route={d}, tolerance={tolerance}')
    return dict(annotation_m=total,route_m=d,delta_m=total-d,tolerance_m=tolerance,policy='unified_osrm_distance_v2')
