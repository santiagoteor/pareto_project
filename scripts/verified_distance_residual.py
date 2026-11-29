import math

def verified_residual(body,annotated):
 r=body['routes'][0];coords=r['geometry']['coordinates'];ds=[d for l in r['legs'] for d in l['annotation']['distance']]
 if len(coords)!=len(ds)+1:raise ValueError('Unresolved geometry/annotation cardinality')
 for a,b,d in zip(coords,coords[1:],ds):
  x,y=map(math.radians,a);u,v=map(math.radians,b)
  measured=2*6372797.560856*math.asin(min(1.,math.sqrt(math.sin((v-y)/2)**2+math.cos(y)*math.cos(v)*math.sin((u-x)/2)**2)))
  if abs(measured-d)>1e-5:raise ValueError('Unresolved annotation/geometry interval mismatch')
 residual=r['distance']-annotated
 if residual<=0:raise ValueError('Unresolved nonpositive route/annotation discrepancy')
 return residual
