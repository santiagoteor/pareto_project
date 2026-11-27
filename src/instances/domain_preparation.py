"""Reuse registered complete-tour acquisition for newly sampled instance sizes."""
import json,os,shutil
from pathlib import Path
from bootstrap import DATA
from experiments.run import atomic,sealed,sha

def prepare(cfg,instances,root):
 from regression import setup,HERE
 from evaluator import HistoricalOracle,PathCatalogue,fingerprint
 from framework import Domain
 from extension_run import orders,cached_http,register,coefficient
 settings,methods,rules,cost=setup(HERE/'config.json');options=json.loads((HERE/'extension.json').read_text(encoding='utf-8-sig'));hist=DATA/'outputs/harmonized-history'
 root.mkdir(parents=True,exist_ok=True)
 for b,record in instances.items():
  ip=Path(record['file']);instance=json.loads(ip.read_text(encoding='utf-8-sig'));n=cfg['size'];dest=root/'instances'/f'N{n}-{b}.json';dest.parent.mkdir(exist_ok=True)
  if not dest.exists():shutil.copyfile(ip,dest)
  for mode in cfg['modes']:
   archived=(DATA/'cases'/f'N{n}-{b}-{mode}'/'SUCCESS.json').exists() or (DATA/f'biobjective/runs/extension-007/N{n}-{b}-{mode}'/'SUCCESS.json').exists() or (n==8 and not (DATA/'RESOURCE_MANIFEST.json').exists())
   if record['source']!='seeded official eligible pool' and archived:continue
   folder=root/f'N{n}-{b}-{mode}'
   if sealed(folder):continue
   folder.mkdir(exist_ok=True)
   if max(c['Demand'] for c in instance['clients'])>rules[mode].capacity:raise ValueError(f'{b}/{mode}: indivisible demand exceeds unchanged capacity')
   profiles=json.loads((DATA/settings['profiles']).read_text(encoding='utf-8-sig'));ih=sha(ip);identity=fingerprint(dict(mode=mode,profile=profiles[mode],instance=ih))
   oracle=HistoricalOracle(hist/'support',DATA/settings['history_root'],hist/'events_enriched.json',methods['context_history'],hist/'osrm_u2.sqlite',profiles,memoize_visits=True)
   try:
    d=Domain(instance['scenario_id'],mode,PathCatalogue(),oracle,instance['clients'],ih,rules[mode],settings['tolerances'],cost,identity)
    coords=[(instance['depot']['lon'],instance['depot']['lat'])]+[(c['Longitude'],c['Latitude']) for c in instance['clients']];host=options['profiles'][mode]
    table,_,_=cached_http(folder/'table.http.json',host+'/table/v1/'+mode+'/'+';'.join(f'{x:.6f},{y:.6f}' for x,y in coords),dict(annotations='distance,duration'))
    if any(v is None for row in table['durations'] for v in row):raise ValueError(f'{b}/{mode}: routing table not connected')
    snaps=[r['location'] for r in table['sources']];selected,plans=orders(instance,table,rules[mode].capacity,options);by_order={};attempts=[]
    for order in selected:
     stem=fingerprint(list(order))[:18];raw=folder/(stem+'.raw.json');recordfile=folder/(stem+'.tour.json');xy=[snaps[i] for i in [0]+list(order)+[0]]
     try:
      body,_,_=cached_http(raw,host+'/route/v1/'+mode+'/'+';'.join(f'{x:.6f},{y:.6f}' for x,y in xy),dict(overview='full',geometries='geojson',annotations='nodes,distance,duration',steps='true',alternatives='false',continue_straight='false'))
      atomic(recordfile,dict(summary=dict(mode=mode,scenario_id=d.scenario,instance_sha256=ih),routes=[dict(order=list(order),raw_file=raw.name)]))
      by_order[tuple(order)]=d.add(register(d,order,body,raw,recordfile,xy));attempts.append(dict(order=order,status='accepted'))
     except ValueError as e:attempts.append(dict(order=order,status='rejected',reason=str(e)))
    if any((i,) not in by_order for i in range(1,n+1)):raise ValueError('Registered singleton service missing; no invented repair or zero-history imputation')
    d.source_plans=[tuple(by_order[(i,)] for i in range(1,n+1))]+[tuple(by_order[tuple(o)] for o in p) for p in plans if all(tuple(o) in by_order for o in p)]
    # Existing finite-domain construction; all accepted tours retain full route contracts.
    atomic(folder/'tour_coefficients.json',[coefficient(d,i) for i in range(len(d.tours))]);atomic(folder/'domain.json',dict(scenario=d.scenario,instance_sha256=ih,catalogue=d.catalogue.manifest(),source_plans=[list(p) for p in d.source_plans]));atomic(folder/'acquisition.json',dict(attempts=attempts,selection=options['selection'],pushing_bike_loaded_feasibility='not accredited'))
    atomic(folder/'SUCCESS.json',dict(success=True,outputs_sha256={str(p.relative_to(folder)):sha(p) for p in folder.rglob('*') if p.is_file() and p.name!='SUCCESS.json'}))
   finally:oracle.close()
