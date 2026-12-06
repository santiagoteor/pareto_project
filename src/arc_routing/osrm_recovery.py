"""Bounded OD-specific recovery, never a permission or connectivity inference."""
import copy,math
import requests
from .common import key,save
from .osrm import request,HOST_BINDINGS
class ODRequestRejected(ValueError):
 def __init__(self,attempts):self.attempts=attempts;super().__init__('OD request rejected after bounded recovery: '+str(attempts[-1].get('code')))
def error_body(exc):
 response=getattr(exc,'response',None)
 if response is not None:
  try:return response.status_code,response.json()
  except ValueError:return response.status_code,{'message':response.text[:2000]}
 if exc.args and isinstance(exc.args[0],dict):return 200,exc.args[0]
 return None,{}
def request_route(cache,host,mode,coords,params):
 attempts=[];variants=[dict(params)]
 nohint=dict(params);nohint.pop('hints',None);variants.append(nohint)
 for radius in (1.,5.):variants.append(dict(nohint,radiuses=';'.join([str(radius)]*len(coords))))
 seen=set()
 for q in variants:
  sig=key(q)
  if sig in seen:continue
  seen.add(sig);row={'host_dataset':HOST_BINDINGS.get(host,host),'mode':mode,'coordinates':coords,'parameters':q}
  try:
   body,hit=request(cache,host,'route',mode,coords,q)
  except (requests.HTTPError,ValueError) as exc:
   status,b=error_body(exc);code=b.get('code');row.update(http_status=status,code=code,message=b.get('message'),cache_hit=False)
   # 5xx,transport errors and unknown configuration errors are not dropped as bad OD.
   recoverable=code in ('NoRoute','NoSegment','InvalidHint','InvalidHints') or (code in ('InvalidValue','InvalidOptions') and 'hint' in str(b.get('message','')).lower())
   attempts.append(row);save(cache.parent/'http-audit'/(key(row)+'.json'),row)
   if not recoverable or (status is not None and status>=500):raise
   continue
  waypoints=body.get('waypoints',[])
  # Search radius may grow, but established service coordinates remain pinned.
  selected=coords if len(waypoints)==len(coords) else [coords[int(i)] for i in str(q['waypoints']).split(';')] if q.get('waypoints') else coords
  compatible=len(waypoints)==len(selected) and all(math.dist(w['location'],p)<=2e-6 for w,p in zip(waypoints,selected))
  row.update(http_status=200,code='Ok',cache_hit=hit,compatible_fixed_service_points=compatible,waypoints=[{'location':w['location'],'distance':w.get('distance')} for w in waypoints],response_sha256=key(body));attempts.append(row)
  save(cache.parent/'http-audit'/(key(row)+'.json'),row)
  if compatible:return body,hit,attempts
 raise ODRequestRejected(attempts)
