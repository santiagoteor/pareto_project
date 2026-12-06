"""Approved bounded street-context/access approximation, isolated from strict U2."""
from collections import Counter,defaultdict
from shapely.geometry import LineString,Point
from shapely.ops import substring,transform
from src.spatial.spatial import M
import copy
from shapely.strtree import STRtree
from .spatial import delivered_classification
from src.spatial.support import street
from src.spatial.correspondence import parallel_metrics

class AccessContext:
 def __init__(self,base,bundle,mode,tolerance_m=50.,short_fragment_m=50.):
  self.base=base;self.ev=copy.copy(base.ev);self.units=base.units;self.axes=base.axes;self.options=base.options
  self.bundle=bundle;self.mode=mode;self.tolerance=tolerance_m;self.short=short_fragment_m;self.cache={};self.approximations={};self.failures=Counter()
  self.geometries={}
  self.junctions=[u for u in self.units.values() if u["type"]=="intersection"]
  self.j_tree=STRtree([u["geom"] for u in self.junctions])
  self.corridors=[u for u in self.units.values() if u['type']=='corridor' and u['id'] in self.axes and not u.get('duplicate_axis') and bundle.payload.get('corridors',{}).get(u['id'],{}).get('mean') is not None]
  self.axis_tree=STRtree([self.axes[u['id']] for u in self.corridors])
 def bind(self,cat):
  for path in cat['paths'].values():
   line=transform(M,LineString(path['body']['routes'][0]['geometry']['coordinates']));total=sum(p['osrm_m'] for p in path['ledger']);at=0.
   for p in path['ledger']:
    self.geometries[(p.get('route'),p['interval'],p['u'],p['v'],p['osrm_m'])]=substring(line,at/total*line.length,(at+p['osrm_m'])/total*line.length) if total else line
    at+=p['osrm_m']
  return self
 def classify(self,p):
  k=(p.get('route'),p.get('segment'),p.get('u'),p.get('v'),p.get('edge_start_m'),p.get('edge_end_m'),p['state'],p.get('unit'),tuple((e['unit'],e['status']) for e in p['evidence']))
  if k not in self.cache:self.cache[k]=self.resolve(p)
  return self.cache[k]
 def resolve(self,p):
  original=delivered_classification(self.base,p,self.bundle.payload.get('intersection_aliases',{}),allow_proven_intersection_union=True)
  if original['kind']!='unknown':
   if original['kind']!='corridor' or self.bundle.payload.get('corridors',{}).get(original['unit'],{}).get('mean') is not None:return original
   original=dict(kind='unknown',unit=None,rule='missing_rate_at_original_corridor')
  s=self.ev.segment_map.get(p.get('segment'));a=p.get('edge_start_m');z=p.get('edge_end_m')
  tags=s['tags'] if s else {};sig=tuple(tags.get(k) for k in ('layer','level','bridge','tunnel'))
  if tags.get('access') in ('no','private') or tags.get('highway') in ('construction','proposed') or tags.get('building') or (self.mode=='walking' and tags.get('foot')=='no') or (self.mode=='cycling' and tags.get('bicycle')=='no'):return original
  if self.mode=='cycling' and tags.get('highway')=='steps' and tags.get('ramp:bicycle')!='yes':return original
  if self.mode=='walking' and tags.get('highway') in ('motorway','motorway_link'):return original
  part=substring(LineString([self.ev.coords[p['u']],self.ev.coords[p['v']]]),a,z) if s and a is not None and z is not None else self.geometries.get((p.get('route'),p['interval'],p['u'],p['v'],p['osrm_m']))
  if part is None:return original
  if part.geom_type!='LineString' or part.length<1e-8:return original
  midpoint=part.interpolate(.5,normalized=True);aliases=self.bundle.payload.get('intersection_aliases',{})
  # Actual OSM travel within an existing footprint, not a new geometric crossing.
  js=[]
  for e in p['evidence']:
   u=self.units[e['unit']]
   if u['type']=='intersection' and tuple(u['signature'])==sig and u['geom'].buffer(.25).covers(midpoint):
    owner=aliases.get(u['id'],u['id']);r=self.bundle.payload['intersections'].get(owner)
    if r and r['mean'] is not None:js.append(u['id'])
  if not js:
   # Explicit approximation to an adjacent physical intersection for short
   # crossing pieces; no physical edge is constructed or rerouted.
   hits=[]
   if p['osrm_m']<=self.short:
    for ix in self.j_tree.query(part.buffer(self.tolerance)):
     u=self.junctions[int(ix)]
     if tuple(u['signature'])!=sig:continue
     distance=midpoint.distance(u['geom']);owner=aliases.get(u['id'],u['id']);r=self.bundle.payload['intersections'].get(owner)
     if r and r['mean'] is not None and distance<=self.tolerance:hits.append((distance,owner,u['id']))
   hits.sort()
   if hits and (len({x[1] for x in hits if x[0]<hits[0][0]+1.})==1):
    # Prefer nodal projection only at crossings/near a true footprint, not along
    # an entire parallel sidewalk beside an unrelated junction.
    if hits[0][0]<=8. or tags.get('crossing') or tags.get('footway')=='crossing' or tags.get('cycleway')=='crossing':js=[x[2] for x in hits if x[1]==hits[0][1] and x[0]<=hits[0][0]+1.]
  if js:
   owners=sorted({aliases.get(u,u) for u in js})
   # Keep physical groups distinct; union length is exclusive, visits composed once.
   return self.proof(p,'intersection',owners[0] if len(owners)==1 else None,js,'approved_existing_intersection_footprint',min(midpoint.distance(self.units[j]['geom']) for j in js),units=owners if len(owners)>1 else None)
  named=street(tags['name']) if tags.get('name') else None
  options=[]
  evidence={e['unit'] for e in p['evidence'] if e['status']!='rejected' and self.units[e['unit']]['type']=='corridor'}
  for ix in self.axis_tree.query(part.buffer(self.tolerance)):
   u=self.corridors[int(ix)]
   if tuple(u['signature'])!=sig and not (p['osrm_m']<=self.short and (tags.get('service')=='parking_aisle' or (self.mode=='walking' and tags.get('highway') in ('footway','steps','path')))):continue
   axis=self.axes[u['id']];metrics=parallel_metrics(part,axis)
   if metrics is None or metrics['maximum_vertex_distance_m']>self.tolerance:continue
   same_name=named is not None and named==u['name_key']
   contextual=u['id'] in evidence
   if named and not same_name and p['osrm_m']>self.short:continue
   # Long parallel installations need an explicit street identity. Short existing
   # crossings/access pieces can use their existing adjacent-corridor evidence.
   if not same_name and not contextual and metrics['absolute_cosine']<.85 and p['osrm_m']>self.short:continue
   if not contextual and metrics['absolute_cosine']<.85 and p['osrm_m']>self.short:continue
   if not u['geom'].buffer(self.tolerance).covers(midpoint):continue
   options.append((0 if same_name else 1 if contextual else 2,midpoint.distance(axis),u['id'],metrics))
  options.sort(key=lambda x:(x[0],x[1],x[2]))
  if not options:return original
  # Nearest supported street is an APPROXIMATION, including near ties; stable
  # identifier breaks exact geometric ties without choosing a low historical rate.
  _,distance,uid,metrics=options[0]
  return self.proof(p,'corridor',uid,[uid],'approved_bounded_adjacent_street_snap',metrics['maximum_vertex_distance_m'])
 def proof(self,p,kind,uid,original_units,rule,distance,units=None):
  record=dict(segment=p.get('segment'),source_direction=[p['u'],p['v']],start_m=p.get('edge_start_m'),end_m=p.get('edge_end_m'),metres=p['osrm_m'],kind=kind,unit=uid,units=units,rule=rule,maximum_snap_m=distance,mode=self.mode,mode_specific_rate=True,physical_distance_added_m=0.,physical_time_added_s=0.,physical_path_unchanged=True,rate_reference_signature=self.units[uid]['signature'] if uid in self.units else None,access_evidence='existing modal OSRM path on original accessible OSM installation; statistical projection adds no physical cross-street edge',literal_signature=[self.ev.segment_map.get(p.get('segment'),{}).get('tags',{}).get(k) for k in ('layer','level','bridge','tunnel')])
  self.approximations[str((p.get('segment'),p['u'],p['v'],p.get('edge_start_m'),p.get('edge_end_m'),uid,units))]=record
  result=dict(approved_approximation=True,kind=kind,unit=uid,rule=rule,additional=True,resolved_evidence=[dict(unit=u,status='context_accepted') for u in original_units],provenance=record)
  if units:result['units']=units
  return result
