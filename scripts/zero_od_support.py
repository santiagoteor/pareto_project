"""Exact stationary service transfers; never a new physical road connection."""
from .common import key
from .catalogue import terminal

def stationary_support():
 return dict(unit_lengths_m={},ledger=[],**{k:0. for k in ('valid_linear_m','invalid_denominator_m','intersection_m','unknown_m','confirmed_m','contextual_m')})

def valid_joins(cat,order,ids):
 paths=[cat['paths'][pid] for pid in ids]
 for p in paths:
  if p.get('stationary_transfer'):
   r=p['body']['routes'][0]
   if p['distance_m']!=0 or p['duration_s']!=0 or len(set(map(tuple,r['geometry']['coordinates'])))!=1:return False
 live=[(i,p) for i,p in enumerate(paths) if not p.get('stationary_transfer')]
 # Service at consecutive co-located customers does not reset incoming direction.
 # Only the original nonzero incoming/outgoing witness authorizes the continuation.
 for (i,a),(j,b) in zip(live,live[1:]):
  stop=order[i]
  if not cat['transitions'].get(key([stop,terminal(a,True),terminal(b,False)]),{}).get('valid',False):return False
 return True
