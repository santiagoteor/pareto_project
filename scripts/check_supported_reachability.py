"""Focused optimistic supported-network reachability from the blocked service point."""
import collections,json,math
from pathlib import Path
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.spatial import load_context,delivered_classification
from src.arc_routing.common import read,save
from experiments.combined_rates_pilot import preflight
from pyproj import Transformer,Geod
cfg=read(PROJECT/'configs/combined-rates-pilot.json');_,bundles=preflight(cfg);b=bundles['driving'];ctx=load_context();aliases=b.payload['intersection_aliases'];cat=read(PROJECT/'outputs/arc/combined-pilot/combined-pilot-20261202/N8/B10/driving/catalogue-raw.json');startpath=next(p for p in cat['paths'].values() if p['origin']==1);seed=str(startpath['body']['routes'][0]['legs'][0]['annotation']['nodes'][1]);adj=collections.defaultdict(list);inverse=Transformer.from_crs(25831,4326,always_xy=True).transform;geod=Geod(ellps='WGS84');memo={};reasons={}
for (u,v),rows in ctx.ev.edges.items():
 if len({s['id'] for s in rows})!=1:continue
 s=rows[0];forward=any(str(a)==str(u) and str(z)==str(v) for a,z in zip(s['nodes'],s['nodes'][1:]));dirs=s.get('modal_directions',{}).get('driving') or [True,False]
 if forward in dirs:adj[u].append(v)
def supported(u,v):
 if (u,v) in memo:return memo[u,v]
 a,z=[inverse(*ctx.ev.coords[n]) for n in [u,v]];distance=abs(geod.inv(*a,*z)[2]);body={'waypoints':[{'location':a},{'location':z}]};pieces=ctx.ev.interval_ledger(body,0,0,1,u,v,distance,'reachability',0);ok=True;unknown=[]
 for p in pieces:
  if p['osrm_m']<=1e-8:continue
  q=delivered_classification(ctx,p,aliases,allow_proven_intersection_union=True)
  if q['kind']=='corridor':okpiece=b.payload['corridors'].get(q['unit'],{}).get('mean') is not None
  elif q['kind']=='intersection':okpiece=all(b.payload['intersections'].get(aliases.get(x,x),{}).get('mean') is not None for x in q.get('units',[q['unit']]))
  else:
   js={aliases.get(e['unit'],e['unit']) for e in p['evidence'] if e['status']!='rejected' and ctx.units[e['unit']]['type']=='intersection'}
   okpiece=q.get('rule')=='pending_intersection_or_boundary' and len(js)==1 and next(iter(js)) in b.payload['intersections']
  if not okpiece:ok=False;unknown.append({'rule':q.get('rule'),'segment':p.get('segment'),'metres':p['osrm_m']})
 memo[u,v]=ok;reasons[u,v]=unknown;return ok
queue=collections.deque([seed]);seen={seed};parent={};boundary=[]
while queue:
 u=queue.popleft()
 for v in adj[u]:
  if not supported(u,v):boundary.append({'u':u,'v':v,'unknown':reasons[u,v]});continue
  if v not in seen:seen.add(v);parent[v]=u;queue.append(v)
targets={}
for stop in range(9):
 if stop==1:continue
 p=next(p for p in cat['paths'].values() if p['destination']==stop);nodes=[str(n) for n in p['body']['routes'][0]['legs'][-1]['annotation']['nodes']];targets[stop]={'incoming_predecessor_reachable':nodes[-2] in seen,'incoming_nodes':nodes[-2:]}
result={'source_stop':1,'first_forward_node':seed,'reachable_nodes':len(seen),'target_tests':targets,'boundary':boundary,'scope':'existing physical support, directed modal metadata; access and turn constraints ignored and single-P candidates optimistically allowed. No claim of global road-network infeasibility or legal-route certification.','rates_changed':False,'queries':0};out=PROJECT/'outputs/development/combined-repair-v4';save(out/'REACHABILITY.json',result);print(json.dumps({'reachable_nodes':len(seen),'targets':targets,'boundary_reasons':dict(collections.Counter(x['rule'] for r in boundary for x in r['unknown']))}));
