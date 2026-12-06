"""Distinct directed OD paths and precomputed stop-continuation witnesses."""
from collections import defaultdict
import math
from .common import *
from .osrm import request,route
from .osrm_recovery import request_route,ODRequestRejected
from .spatial import evaluate_path
from .distance_reconciliation import RouteDistanceMismatch, distance_receipt
def physical_id(body):
 r=body['routes'][0]
 return key({'geometry':r['geometry'],'nodes':[l['annotation']['nodes'] for l in r['legs']]})
def terminal(path,incoming):
 r=path['body']['routes'][0];coords=r['geometry']['coordinates'];nodes=r['legs'][0]['annotation']['nodes']
 return key({'nodes':nodes[-2:] if incoming else nodes[:2],'coords':coords[-2:] if incoming else coords[:2]})
def anchor(path,incoming,metres=3.):
 from pyproj import Geod
 g=Geod(ellps='WGS84');cs=path['body']['routes'][0]['geometry']['coordinates'];cs=list(reversed(cs)) if incoming else cs
 origin=cs[0]
 for q in cs[1:]:
  bearing,_,d=g.inv(*origin,*q)
  if d>0.1:
   lon,lat,_=g.fwd(*origin,bearing,min(metres,d*.45));return [lon,lat]
 raise ValueError('No nonzero terminal segment')
def acquire(instance,mode,hosts,context,fields,cache,rule,baseline,neighborhood=None,*,support_policy="legacy",pairs_filter=None):
 if support_policy not in ("legacy","final_rates"):raise ValueError("Unknown support eligibility policy")
 coords=[(instance['depot']['lon'],instance['depot']['lat'])]+[(c['Longitude'],c['Latitude']) for c in instance['clients']]
 snaps=[];http=hits=0
 # Reuse frozen service coordinates, not a new nearest-road selection.
 if instance.get('service_points',{}).get(mode):
  snaps=instance['service_points'][mode]
  if len(snaps)!=len(coords) or any(math.dist(s['postal'],c)>1e-10 for s,c in zip(snaps,coords)):raise ValueError('Versioned service points do not match instance')
 elif len(instance['clients'])==8:
  import csv
  source=DATA/'outputs/harmonized-generation/full/service_points.csv'
  rows={r['point_id']:r for r in csv.DictReader(source.open(encoding='utf-8-sig')) if r['scenario_id']==instance['scenario_id'] and r['mode']==mode}
  identifiers=[instance['depot']['id']]+[c['customer_id'] for c in instance['clients']]
  for coord,identifier in zip(coords,identifiers):
   r=rows[identifier];snaps.append({'postal':coord,'location':[float(r['snap_lon']),float(r['snap_lat'])],'distance_m':float(r['postal_snap_distance_m']),'source':str(source),'source_sha256':sha(source)})
 else:
  source=DATA/f"biobjective/runs/extension-007/N{len(instance['clients'])}-{neighborhood}-{mode}/table.http.json"
  body=read(source)['payload']
  for coord,w in zip(coords,body['sources']):snaps.append({'postal':coord,'location':w['location'],'distance_m':w['distance'],'source':str(source),'source_sha256':sha(source)})
 paths={};pairs=defaultdict(list);attempts=[];duplicate_checks=0
 for pref,host in hosts.items():
  hints=[]
  for snap in snaps:
   near,hit=request(cache,host,'nearest',mode,[snap['location']],{'number':1});http+=not hit;hits+=hit
   if math.dist(near['waypoints'][0]['location'],snap['location'])>2e-6:raise ValueError('Frozen service point unavailable on weighted profile')
   hints.append(near['waypoints'][0]['hint'])
  for i,a in enumerate(snaps):
   for j,b in enumerate(snaps):
    if i==j or (pairs_filter is not None and (i,j) not in pairs_filter):continue
    if a['location']==b['location']:
     pid=key({'stationary_service_pair':[mode,i,j,a['location']]})
     if pid not in paths:
      body={'routes':[{'distance':0.,'duration':0.,'weight':0.,'geometry':{'type':'LineString','coordinates':[a['location'],b['location']]},'legs':[{'distance':0.,'duration':0.,'annotation':{'nodes':[],'distance':[],'duration':[]},'steps':[]}]}]}
      paths[pid]=dict(id=pid,origin=i,destination=j,body=body,distance_m=0.,duration_s=0.,travel_cost_eur=0.,stationary_transfer=True,preferences=[pref],ledger=[],unit_lengths_m={},valid_linear_m=0.,invalid_denominator_m=0.,intersection_m=0.,unknown_m=0.,confirmed_m=0.,contextual_m=0.,pushing_bike_m=0.)
      pairs[i,j].append(pid)
     continue
    try:
     body,hit,recovery=request_route(cache,host,mode,[a['location'],b['location']],{'overview':'full','geometries':'geojson','annotations':'nodes,distance,duration,weight','steps':'true','continue_straight':'false','hints':hints[i]+';'+hints[j],'radiuses':'0.2;0.2'})
    except ODRequestRejected as exc:
     attempts.append({'preference':pref,'origin':i,'destination':j,'rejected':True,'reason':str(exc),'http_recovery':exc.attempts});http+=sum(not a.get('cache_hit',False) for a in exc.attempts);hits+=sum(bool(a.get('cache_hit')) for a in exc.attempts);continue
    http+=sum(not a.get('cache_hit',False) for a in recovery);hits+=sum(bool(a.get('cache_hit')) for a in recovery)
    if len(recovery)>1:attempts.append({'preference':pref,'origin':i,'destination':j,'recovered_request':True,'http_recovery':recovery})
    if any(math.dist(w['location'],s['location'])>2e-6 for w,s in zip(body['waypoints'],[a,b])):raise ValueError('Weighted profile changed service snap beyond established submeter contract')
    r=body['routes'][0];physical=physical_id(body);pid=physical
    if pid in paths and (paths[pid]['origin'],paths[pid]['destination'])!=(i,j):
     source=paths[pid]
     if snaps[i]['location']!=snaps[source['origin']]['location'] or snaps[j]['location']!=snaps[source['destination']]['location']:raise ValueError('Identical geometry at noncoincident frozen service points requires review')
     from .logical_paths import logical_id
     pid=logical_id(physical,i,j)
     if pid not in paths:paths[pid]=dict(source,id=pid,origin=i,destination=j,physical_path_id=physical,logical_alias_of=physical,preferences=[])

    try:
     distance_receipt(r,math.fsum(float(v) for leg in r['legs'] for v in leg['annotation']['distance']))
    except RouteDistanceMismatch as exc:
     attempts.append({'preference':pref,'origin':i,'destination':j,'path_id':pid,'cache_hit':hit,'rejected':True,'reason':str(exc),'response_sha256':key(body)})
     continue
    if pid in paths:
     duplicate_checks+=1
     if abs(paths[pid]['distance_m']-r['distance'])>.11 or abs(paths[pid]['duration_s']-r['duration'])>.11:raise ValueError('Same physical path acquired different distance/duration across weights')
     paths[pid]['preferences'].append(pref)
    else:
     support_key=key({'physical':physical,'annotation_distances':[l['annotation']['distance'] for l in r['legs']],'mapping':context._arc_transfer_identity,'eligible_fields':sorted(set.intersection(*(set(v) for v in fields.values())))})
     if support_policy=='final_rates':support_key=key({'physical_support':support_key,'eligibility':'delivered final rates'})
     support_file=cache.parent/'spatial'/(support_key+'.json')
     support=read(support_file) if support_file.exists() else evaluate_path(context,body,mode,fields,delivered_support=support_policy=="final_rates")
     if not support_file.exists():save(support_file,support)
     body_key=key({'physical_geometry':physical,'mode':mode,'distance':r['distance'],'duration':r['duration'],'annotation_durations':[l['annotation']['duration'] for l in r['legs']]})
     body_file=cache.parent/'paths'/(body_key+'.json')
     if not body_file.exists():save(body_file,body)
     pushing=sum(s['distance'] for l in r['legs'] for s in l['steps'] if s.get('mode')=='pushing bike')
     paths[pid]={'id':pid,'physical_path_id':physical,'body_file':str(body_file),'support_file':str(support_file),'origin':i,'destination':j,'body':body,'distance_m':r['distance'],'duration_s':r['duration'],'routing_weight':r['weight'],'preferences':[pref],'pushing_bike_m':pushing,'travel_cost_eur':r['distance']/1000*rule.cost_per_km+r['duration']/3600*rule.labor_per_hour,**support}
    if pid not in pairs[(i,j)]:pairs[(i,j)].append(pid)
    attempts.append({'preference':pref,'origin':i,'destination':j,'path_id':pid,'cache_hit':hit})
 transition,more_http,more_hits=continuations(paths,snaps,mode,cache,baseline)
 http+=more_http;hits+=more_hits
 result={'paths':paths,'pairs':[{'u':i,'v':j,'paths':ids} for (i,j),ids in pairs.items()],'snaps':snaps,'transitions':transition,'attempts':attempts,'http_requests':http,'http_cache_hits':hits,'identical_path_duration_checks':duplicate_checks}
 from .logical_paths import validate_bindings
 validate_bindings(result)
 return result

def continuations(paths,snaps,mode,cache,baseline,existing=None):
 transition=dict(existing or {});http=hits=0;groups=defaultdict(lambda:{'in':{},'out':{}})
 for p in paths.values():
  if p.get('stationary_transfer'):continue
  groups[p['destination']]['in'].setdefault(terminal(p,True),p)
  groups[p['origin']]['out'].setdefault(terminal(p,False),p)
 # Stops at the same frozen profile location share physical turn witnesses, not service identity.
 for stop in list(groups):
  same=[j for j in groups if snaps[j]['location']==snaps[stop]['location']]
  for j in same:
   for direction in ('in','out'):groups[stop][direction].update(groups[j][direction])
 for stop,g in groups.items():
  if stop==0:continue # tours are independently prepared; no fleet/shift coupling
  for tin,inc in g['in'].items():
   for tout,out in g['out'].items():
    if key([stop,tin,tout]) in transition:continue
    a=anchor(inc,True);b=anchor(out,False);s=snaps[stop]['location']
    try:
     body,hit,recovery=request_route(cache,baseline,mode,[a,s,b],{'overview':'full','geometries':'geojson','annotations':'nodes,distance,duration,weight','steps':'true','continue_straight':'false'})
    except ODRequestRejected as exc:
     transition[key([stop,tin,tout])]={'valid':False,'reason':str(exc),'http_recovery':exc.attempts};http+=sum(not a.get('cache_hit',False) for a in exc.attempts);hits+=sum(bool(a.get('cache_hit')) for a in exc.attempts);continue
    http+=sum(not a.get('cache_hit',False) for a in recovery);hits+=sum(bool(a.get('cache_hit')) for a in recovery)
    legs=body['routes'][0]['legs'];expected=[inc['body']['routes'][0]['legs'][0]['annotation']['nodes'][-2:],out['body']['routes'][0]['legs'][0]['annotation']['nodes'][:2]]
    actual=[l['annotation']['nodes'] for l in legs]
    # Exact directed node-pair evidence, no nearest-corridor inference.
    okay=len(legs)==2 and all(v==e for v,e in zip(actual,expected)) and body['routes'][0]['distance']<10.
    transition[key([stop,tin,tout])]={'valid':okay,'expected_nodes':expected,'witness_nodes':actual,'witness_distance_m':body['routes'][0]['distance'],'witness_body_sha256':key(body),'scope':'OSRM profile-continuation witness, not legal/cargo-bike certification'}
 return transition,http,hits


def continuation_valid(cat, stop, incoming, outgoing):
 """Legacy witness or an exact full-path-pair certificate; never a proximity rule."""
 a,b=cat['paths'][incoming],cat['paths'][outgoing]
 if a.get('stationary_transfer') or b.get('stationary_transfer'):
  # This is only an identity connection. Full-tour validation and DP retain the last moving incoming path.
  return all(p['distance_m']==p['duration_s']==p['travel_cost_eur']==0 and p['body']['routes'][0]['geometry']['coordinates'][0]==p['body']['routes'][0]['geometry']['coordinates'][-1] for p in (a,b) if p.get('stationary_transfer')) and a['body']['routes'][0]['geometry']['coordinates'][-1]==b['body']['routes'][0]['geometry']['coordinates'][0]
 for p in (a,b):
  if p.get('stationary_transfer') and any(p[k]!=0 for k in ('distance_m','duration_s','travel_cost_eur')):return False
 if cat['transitions'].get(key([stop,terminal(a,True),terminal(b,False)]),{}).get('valid',False):return True
 cert=cat.get('path_transitions',{}).get(key([stop,incoming,outgoing]),{})
 return cert.get('valid',False) and cert.get('kind')=='exact_full_path_pair'


def last_moving(cat,label):
 return next((pid for pid in reversed(label.paths) if not cat['paths'][pid].get('stationary_transfer')),None)

def tour_continuations_valid(cat,order,path_ids):
 if len(path_ids)!=len(order)+1:return False
 incoming=None
 for stop,pid in zip((0,*order),path_ids):
  path=cat['paths'][pid]
  if path.get('stationary_transfer'):
   if path['distance_m']!=0 or path['duration_s']!=0 or path['travel_cost_eur']!=0:return False
   if incoming is not None and not continuation_valid(cat,stop,incoming,pid):return False
   continue
  if incoming is not None and not continuation_valid(cat,stop,incoming,pid):return False
  incoming=pid
 return True
