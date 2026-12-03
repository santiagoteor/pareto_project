"""Transfer only existing U2 rules; no accident relocation, new tolerances or model fits."""
from collections import defaultdict
import numpy as np
from pyproj import Transformer,Geod
from .common import *
from .distance_reconciliation import distance_receipt
def load_context():
 from context_history import CorridorContext
 cfg,methods,_,_=load_rules();hist=DATA/'outputs/harmonized-history'
 return CorridorContext(hist/'support',DATA/cfg['history_root'],methods['context_history'])
def delivered_classification(context,p,intersection_aliases=None,*,allow_proven_intersection_union=False):
 """Unique original physical lineage; legacy/context/proximity rules unchanged."""
 original=context.classify(p)
 if original['kind']!='unknown' or p.get('source_area') or p.get('segment') is None:return original
 ev=context.ev;segment=getattr(ev,'segment_map',{}).get(p['segment'])
 if segment is None:return original
 sources={r['id'] for r in getattr(ev,'edges',{}).get((p['u'],p['v']),[])}
 if sources!={p['segment']}:return original
 sig=tuple(segment['tags'].get(k) for k in ('layer','level','bridge','tunnel'))
 aliases=intersection_aliases or {};proofs=[]
 for e in p['evidence']:
  if e['status']!='lineage':continue
  unit=context.units[e['unit']]
  if tuple(unit['signature'])!=sig:continue
  if unit['type']=='corridor':
   if original.get('rule')=='pending_intersection_or_boundary':continue
   if p['segment'] not in unit.get('reference_segments',[]) or unit.get('duplicate_axis'):continue
   rule='unique_original_corridor_reference_lineage'
  elif unit['type']=='intersection':
   if not set(map(str,unit['nodes']))&set(map(str,segment['nodes'])):continue
   rule='unique_incident_intersection_lineage'
  else:continue
  uid=aliases.get(e['unit'],e['unit']);proofs.append((unit['type'],uid,e['unit'],rule))
 owners={(kind,uid) for kind,uid,_,_ in proofs}
 if len(owners)!=1:
  # Both incident physical intersections can be known without choosing either.
  # Their footprint union has one travel length; visits retain separate gates.
  if not allow_proven_intersection_union or len(owners)<2 or any(k!='intersection' for k,u in owners):return original
  if any(e['status']!='rejected' and e['unit'] not in {u for k,o,u,r in proofs} for e in p['evidence']):return original
  selected=[{'unit':u,'status':'lineage'} for k,owner,u,r in proofs]
  return dict(kind='intersection',unit=None,units=sorted(u for k,u in owners),rule='proven_incident_intersection_union',resolved_evidence=selected,
              provenance={'segment':p['segment'],'way':segment['way'],'literal_signature':list(sig),'original_units':[e['unit'] for e in selected],'original_rule':original.get('rule'),'visit_gate_required':True})
 kind,uid,_,rule=proofs[0]
 selected=[{'unit':u,'status':'lineage'} for k,owner,u,r in proofs]
 return dict(kind=kind,unit=uid,rule=rule,resolved_evidence=selected,
             provenance={'segment':p['segment'],'way':segment['way'],'literal_signature':list(sig),
                         'original_units':[e['unit'] for e in selected],
                         'discarded_geometric_candidates':[e for e in p['evidence'] if e not in selected],
                         'original_rule':original.get('rule')})

def model_fields(models,periods,modes):
 # Reuse only sealed fits. Missing/rejected models remain exclusions, never replacements.
 from experiments.run import sealed
 from statistical_data import population,counts
 data=None;fields={};exclusions=[];provenance={}
 roots=[PROJECT/'cache/fitting']
 for period in periods:
  years=[int(v) for v in period.split('-')];years=list(range(years[0],years[-1]+1))
  for mode in modes:
   for model in models:
    label=f'{period}-{model}-{mode}';candidates=[]
    for root in roots:
     for p in root.glob('*/'+label+'/model.json'):
      if sealed(p.parent):candidates.append(p)
    # Verify actual saved years/model, not just a directory label.
    good=[p for p in candidates if read(p).get('admissible') and read(p).get('years')==years and read(p).get('model')==model and 'rates' in read(p)]
    if good:
     identities={key(dict(unit_ids=read(p)['unit_ids'],rates=read(p)['rates'])) for p in good}
     if len(identities)!=1:raise ValueError('Conflicting compatible fitted fields: '+label)
     f=read(good[0]);fields[label]=dict(zip(f['unit_ids'],f['rates']));provenance[label]={'file':str(good[0]),'sha256':sha(good[0]),'units':f.get('route_units')}
    elif model=='observed':
     if data is None:data=population()
     fields[label]=dict(zip(data['ids'],(counts(data,mode,years)/np.asarray(data['lengths'])/len(years)).tolist()))
     provenance[label]={'source':'existing population/counts function; no fitting','years':years}
    else:exclusions.append({'field':label,'reason':'No unique sealed admissible compatible fit found; no new statistical fitting authorized by this pilot'})
 return fields,exclusions,provenance
def transfer(context,cache,*,delivered_support=False):
 from spatial import M
 from pyproj import Transformer
 reverse=Transformer.from_crs(25831,4326,always_xy=True).transform
 support=context.ev.spatial_run
 binding={str(p.name):sha(p) for p in support.iterdir() if p.is_file() and p.suffix in ('.json','.geojson')}
 binding['adapter_sha256']=sha(Path(__file__))
 binding['method_options']=context.options
 if delivered_support:binding['support_eligibility']='delivered statistical rates, not legacy denominator flag'
 binding['mapper']=sha(PROJECT/'src/spatial/spatial.py');binding['context']=sha(PROJECT/'src/spatial/context_history.py')
 identity=key(binding);dest=cache/(identity+'.json')
 if dest.exists():return read(dest),{'cache_hit':True,'file':str(dest),'sha256':sha(dest)}
 geod=Geod(ellps='WGS84');rows={};collisions=defaultdict(set)
 for u,v in context.ev.edges:
  a=reverse(*context.ev.coords[u]);b=reverse(*context.ev.coords[v]);distance=abs(geod.inv(*a,*b)[2])
  if distance<=1e-5:continue
  body={'waypoints':[{'location':a},{'location':b}]}
  ledger=context.ev.interval_ledger(body,0,0,1,u,v,distance,'transfer',0)
  fractions=defaultdict(float);node_fractions=defaultdict(float);intersections=0.;unknown=0.
  for piece in ledger:
   c=delivered_classification(context,piece) if delivered_support else context.classify(piece)
   if c['kind']=='corridor' and (delivered_support or context.units[c['unit']]['denominator_valid']):
    fractions[c['unit']]+=piece['osrm_m']/distance
   elif c['kind']=='intersection':
    intersections+=piece['osrm_m']/distance;node_fractions[c['unit']]+=piece['osrm_m']/distance
   else:unknown+=piece['osrm_m']/distance
  coordkey=','.join(f'{q:.7f}' for q in (*a,*b));nodekey=u+'|'+v
  collisions[coordkey].add(nodekey)
  rows[nodekey]={'u':u,'v':v,'coordinate_key':coordkey,'fractions':dict(fractions),'intersection_fraction':intersections,'intersection_fractions':dict(node_fractions),'distance_m':distance,'unknown_fraction':unknown,'physical_sources':[s['id'] for s in context.ev.edges[(u,v)]],'literal_levels':[{k:s['tags'].get(k) for k in ('layer','level','bridge','tunnel')} for s in context.ev.edges[(u,v)]]}
 result={'identity':identity,'binding':binding,'edges':rows,'ambiguous_coordinate_keys':[k for k,v in collisions.items() if len(v)>1]}
 save(dest,result);return result,{'cache_hit':False,'file':str(dest),'sha256':sha(dest)}
def evaluate_path(context,body,mode,rates,*,delivered_support=False):
 # Mapper is run exactly once per distinct acquisition path, never inside search.
 ledger=context.ev.geometry_ledger(body,key(body));units=defaultdict(float)
 unknown=invalid=intersection=confirmed=contextual=0.
 for p in ledger:
  c=delivered_classification(context,p) if delivered_support else context.classify(p);d=p['osrm_m']
  if c['kind']=='corridor':
   u=c['unit']
   if (delivered_support or context.units[u]['denominator_valid']) and all(u in f and f[u] is not None for f in rates.values()):units[u]+=d
   else:invalid+=d
   if c.get('additional') or any(e.get('status')=='context_accepted' for e in p['evidence']):contextual+=d
   else:confirmed+=d
  elif c['kind']=='intersection':intersection+=d
  else:unknown+=d
 total=sum(p['osrm_m'] for p in ledger)
 receipt=distance_receipt(body['routes'][0],total)
 return {'distance_reconciliation':receipt,'unit_lengths_m':dict(units),'valid_linear_m':sum(units.values()),'invalid_denominator_m':invalid,'intersection_m':intersection,'unknown_m':unknown,'confirmed_m':confirmed,'contextual_m':contextual,'ledger':ledger}
