"""Independent exhaustive available-path reference at two predeclared fixed orders."""
import csv,itertools,time,math
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save,key,load_rules,sha
P=PROJECT;BASE=P/'outputs/arc/definitive/20261128T125420Z';OUT=P/'outputs/arc/alignment-20261130/fixed-order-exact';OUT.mkdir(exist_ok=True)
spec=dict(cases=[['B10','driving'],['B08','cycling']],selection='N8 observed2024-2025 minimum-cost common-portfolio fixed customer orders; declared before enumeration',scope='Exact physical-path choice for these fixed one-tour orders ONLY; not joint customer-order or global road-network exactness',cap=1000000)
if (OUT/'PREDECLARED.json').exists():assert read(OUT/'PREDECLARED.json')==spec
else:save(OUT/'PREDECLARED.json',spec)
rr=list(csv.DictReader((P/'outputs/arc/alignment-20261130/article/REPRESENTATIVE_TRADEOFFS.csv').open()));_,_,rules,costfn=load_rules();results=[]
for b,m in spec['cases']:
 import json
 d=OUT/(b+'-'+m);d.mkdir(exist_ok=True)
 if (d/'COMPLETE.json').exists():results.append(read(d/'RESULT.json'));continue
 start=time.perf_counter();r=next(x for x in rr if x['neighborhood']==b and x['mode']==m and x['selection']=='minimum_cost');order=json.loads(r['plan'])[0];cat=read(BASE/f'N8/{b}/{m}/catalogue.json');field='2024-2025-observed-'+m;fitted=read(read(BASE/'fields_provenance.json')[field]['file']);rates=dict(zip(fitted['unit_ids'],fitted['rates']));rule=rules[m];pairs={(x['u'],x['v']):x['paths'] for x in cat['pairs']};chain=[0,*order,0];choices=[pairs[a,z] for a,z in zip(chain,chain[1:])];assert math.prod(map(len,choices))<=spec['cap'];term={}
 for pid,p in cat['paths'].items():
  body=read(p['body_file'])['routes'][0];ns=body['legs'][0]['annotation']['nodes'];cs=body['geometry']['coordinates'];term[pid]=[key(dict(nodes=ns[-2:],coords=cs[-2:])),key(dict(nodes=ns[:2],coords=cs[:2]))]
 values=[];rejected=0;error=0
 for ids in itertools.product(*choices):
  paths=[cat['paths'][x] for x in ids]
  if not all(cat['transitions'].get(key([s,term[a][0],term[z][1]]),{}).get('valid',False) for s,a,z in zip(order,ids,ids[1:])):rejected+=1;continue
  duration=rule.preparation_min+len(order)*rule.service_min+sum(p['duration_s'] for p in paths)/60
  if duration>rule.maximum_duration_min+1e-8:rejected+=1;continue
  km=sum(p['distance_m'] for p in paths)/1000;cost=km*rule.cost_per_km+(duration-rule.preparation_min)/60*rule.labor_per_hour;_,_,check=costfn(distance_km=km,total_duration_min=duration,route_count=1,route_start_time_per_route_min=rule.preparation_min,cost_per_km=rule.cost_per_km,labor_cost_per_hour=rule.labor_per_hour);error=max(error,abs(cost-check));h=sum(l/1000*rates[u] for p in paths for u,l in p['unit_lengths_m'].items());values.append((cost,h))
 front=[];best=float('inf')
 for c,h in sorted(set(values)):
  if h<best-1e-9:front.append([c,h]);best=h
 pooled=read(P/f'outputs/arc/submission-evidence-20261129/comparisons/N8-{b}-{m}-2024-2025/FRONTS.json')[field]
 covered=sum(any(v['objectives'][0]<=c+1e-9 and v['objectives'][1]<=h+1e-9 for v in pooled) for c,h in front)
 result=dict(neighborhood=b,mode=m,order=order,capacity=rule.capacity,deliveries=8,total_demand=60,path_combinations=math.prod(map(len,choices)),feasible_combinations=len(values),rejected=rejected,exact_fixed_order_vectors=len(front),reference_vectors_equal_or_dominated_by_common_front=covered,front=front,seconds=time.perf_counter()-start,maximum_cost_replay_error=error,scope=spec['scope'],catalogue_sha256=sha(BASE/f'N8/{b}/{m}/catalogue.json'))
 assert error<1e-8,'Independent GLIMS monetary replay failed'
 save(d/'RESULT.json',result);save(d/'COMPLETE.json',dict(script_sha256=sha(Path(__file__))));results.append(result)
save(OUT/'RESULTS.json',results);print(results)
