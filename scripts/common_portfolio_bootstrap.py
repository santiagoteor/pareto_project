from pathlib import Path
"""Rescore common portfolios using existing 200 cached fields; never refit."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import csv,json,hashlib
import numpy as np
from bootstrap import activate,PROJECT
activate()
from statistical_data import population
from statistical import pareto
from src.arc_routing.common import read,save,sha,key
P=PROJECT;BASE=P/'outputs/arc/definitive/20261128T125420Z';OUT=P/'outputs/arc/alignment-20261130/common-bootstrap';OUT.mkdir(exist_ok=True)
spec=dict(cases=['N8/'+b+'/cycling/2024-2025-observed-cycling' for b in ['B04','B08','B10']],draws=200,selection='All three N8 cycling areas, primary observed field; same previously retained common portfolios',no_refitting=True,no_reoptimization=True)
if (OUT/'PREDECLARED.json').exists():assert read(OUT/'PREDECLARED.json')==spec
else:save(OUT/'PREDECLARED.json',spec)
data=population();sources=dict(model=sha(P/'src/science/historical_models.py'),population=sha(P/'src/science/statistical_data.py'),procedure=sha(P/'src/science/statistical_campaign.py'),population_payload=key(data));cfg=read(BASE/'config.json')['robustness'];context=dict(model='observed',mode='cycling',years=[2024,2025],seed=cfg['bootstrap_seed'],source=sources,runtime=None,bandwidth=None);cacheid=hashlib.sha256(json.dumps(context,sort_keys=True).encode()).hexdigest()[:20];cache=P/'cache/arc/uncertainty'/cacheid
assert all((cache/f'B{b}.json').exists() for b in range(200)),'Missing saved fields; no fitting fallback authorized'
ix={u:i for i,u in enumerate(data['ids'])};rates=[];hashes={}
for b in range(200):
 f=cache/f'B{b}.json';r=read(f);assert r['sha256']==hashlib.sha256(json.dumps(r['result'],sort_keys=True).encode()).hexdigest();assert r['result']['estimable'];rates.append(r['result']['rates']);hashes[f.name]=sha(f)
rates=np.array(rates);summary=[]
for area in ['B04','B08','B10']:
 d=OUT/area;d.mkdir(exist_ok=True)
 if (d/'COMPLETE.json').exists():summary.append(read(d/'SUMMARY.json'));continue
 folder=BASE/f'N8/{area}/cycling';cat=read(folder/'catalogue.json');pool={}
 for f in folder.iterdir():
  if f.name.startswith('2024-2025-') and (f/'COMPLETE.json').exists():
   for r in read(f/'evaluated.json'):
    if r['feasible']:pool.setdefault(r['id'],r)
 pool=list(pool.values());units=sorted({u for r in pool for pid in r['path_ids'] for u in cat['paths'][pid]['unit_lengths_m']});ui={u:i for i,u in enumerate(units)};A=np.zeros((len(pool),len(units)))
 for j,r in enumerate(pool):
  for pid in r['path_ids']:
   for u,l in cat['paths'][pid]['unit_lengths_m'].items():A[j,ui[u]]+=l/1000
 C=np.array([r['objectives'][0] for r in pool]);ids=[r['id'] for r in pool];fitted=read(read(BASE/'fields_provenance.json')['2024-2025-observed-cycling']['file']);base_rates=dict(zip(fitted['unit_ids'],fitted['rates']));H=A@np.array([base_rates[u] for u in units]);front=pareto(C,H);target=min(front,key=lambda j:(H[j],C[j],ids[j]));family={j for j in range(len(pool)) if abs(C[j]-C[target])<=1e-9 and abs(H[j]-H[target])<=1e-9};draws=[]
 original=[r for r in read(folder/'2024-2025-observed-cycling/evaluated.json') if r['feasible']];saved=read(folder/'2024-2025-observed-cycling/robustness/bootstrap.json');lookup={r['id']:i for i,r in enumerate(original)};sample=[j for j,r in enumerate(pool) if r['id'] in lookup][:10];maxerror=0
 for b in range(200):
  h=A@rates[b,[ix[u] for u in units]];ff=set(pareto(C,h));survive=bool(ff&family);draws.append(dict(draw=b,estimable=True,minimum_index_family_efficient=survive,efficient_physical_solutions=len(ff)))
  for j in sample:maxerror=max(maxerror,abs(float(h[j])-saved[b]['indices'][lookup[ids[j]]]))
 assert maxerror<1e-8,'Cache linkage failed against saved original draw scores'
 result=dict(area=area,size=8,mode='cycling',field='2024-2025-observed-cycling',common_portfolio=len(pool),draws=200,minimum_index_family_size=len(family),efficient_draws=sum(x['minimum_index_family_efficient'] for x in draws),fraction=sum(x['minimum_index_family_efficient'] for x in draws)/200,original_draw_linkage_max_error=maxerror,scope='Fixed retained common portfolio; conditional within-year resampling; no global or safety probability')
 save(d/'DRAWS.json',draws);save(d/'SUMMARY.json',result);save(d/'COMPLETE.json',dict(script_sha256=sha(Path(__file__)),catalogue_sha256=sha(folder/'catalogue.json'),pool_identity=key(ids),cached_field_identity=cacheid));summary.append(result)
save(OUT/'RESULTS.json',summary);save(OUT/'CACHED_FIELDS.json',dict(cache=str(cache),hashes=hashes,context=context));print(summary)
