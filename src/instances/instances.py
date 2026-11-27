"""Reproducible official-address sampling; no outcome-based selection."""
import csv,json,hashlib,math
from bootstrap import PROJECT,DATA
from sampling import seed,sample,packages
from experiments.run import sha,atomic

def generate(n,barrio,settings):
 if isinstance(n,bool) or not isinstance(n,int) or n<1:raise ValueError('Positive integer customer count required')
 h=(PROJECT/'research/harmonized-instances') if (PROJECT/'research/harmonized-instances').exists() else DATA/'harmonized-instances';b=barrio.removeprefix('B');frozen=h/f'instances/BCN-H60-B{b}-N8-20261118.json'
 if settings.get('source','validated_if_available')=='validated_if_available' and n in (8,20,50):
  p=frozen if n==8 else DATA/f'biobjective/runs/extension-007/instances/N{n}-B{b}.json'
  value=json.loads(p.read_text(encoding='utf-8'));return value,p
 pool=h/f'inventory/eligible_B{b}.csv'
 with pool.open(encoding='utf-8-sig',newline='') as f:rows=sorted(csv.DictReader(f),key=lambda r:r['address_id'])
 if n>len(rows):raise ValueError(f'N{n} exceeds the {len(rows)} eligible unique official addresses in B{b}')
 master=settings.get('seed',20261118);total=settings.get('total_packages')
 if total is None:total=round(float(settings.get('packages_per_customer',7.5))*n)
 if not isinstance(total,int) or total<n:raise ValueError('Demand requires integer total_packages >= customers')
 ds=seed(master,'GLOBAL',f'root|packages|N{n}');ls=seed(master,b,f'root|addresses|N{n}');qs=packages(n,total,ds);chosen=sample(rows,n,ls);clients=[]
 for i,(r,q) in enumerate(zip(chosen,qs),1):clients.append(dict(r,customer_id=f'BCN-B{b}-N{n}-C{i:04}',Demand=q,Longitude=float(r['lon']),Latitude=float(r['lat'])))
 old=json.loads(frozen.read_text(encoding='utf-8'));result=dict(scenario_id=f'BCN-ROOT-B{b}-N{n}',barrio_code=b,barrio_name=old['barrio_name'],clients=clients,depot=old['depot'],total_packages=total,demand_observed=False,location_seed_sha256=ls,demand_seed_sha256=ds,source_sha256={str(pool.relative_to(PROJECT)):sha(pool)},sampling='Existing SHA256 counter RNG; uniform without replacement; one-plus-multinomial',service_points='Postal addresses; snapping/connectivity/loaded cargo-bike accessibility not yet certified')
 assert len({r['address_id'] for r in clients})==n and sum(r['Demand'] for r in clients)==total
 return result,None

def save_instances(cfg,out):
 result={};n=cfg['size']
 for b in cfg['neighborhoods']:
  value,source=generate(n,b,cfg['demand']);p=out/'instances'/f'N{n}-{b}.json'
  if p.exists():
   if json.loads(p.read_text(encoding='utf-8-sig'))!=value:raise ValueError('Instance changed during resume')
  elif source:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(source.read_bytes())
  else:atomic(p,value)
  result[b]=dict(file=str(p),sha256=sha(p),customers=n,packages=sum(int(c['Demand']) for c in value['clients']),source=str(source) if source else 'seeded official eligible pool',routing_contracts='validated archived domains' if source else 'requires domain preparation')
 atomic(out/'instances/manifest.json',result);return result
