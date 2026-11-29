"""Shared-retained-portfolio representation diagnostic; no new routes or fits."""
from bootstrap import activate,PROJECT
activate()
import json,time
import numpy as np
from src.arc_routing.common import read,save,sha
from statistical import pareto
from extension_projection import distinct_vectors
from experiments.arc_pilot import csvout
P=PROJECT;root=P/'outputs/arc/definitive/20261128T125420Z';folder=root/'N8/B04/cycling';out=P/'outputs/arc/article-progress-20261129/common-portfolio';out.mkdir(exist_ok=True)
def main():
 if (out/'COMPARISON.csv').exists():raise FileExistsError('Frozen diagnostic already exists; preserve it and select a new output location')
 cat=read(folder/'catalogue.json');prov=read(root/'fields_provenance.json');labels=[k for k in prov if k.startswith('2024-2025-') and k.endswith('-cycling')];pool={};sources=[]
 for label in labels:
  source=folder/label/'evaluated.json'
  if not (folder/label/'COMPLETE.json').exists():continue
  for r in read(source):
   if r['feasible']:pool.setdefault(r['id'],{'id':r['id'],'path_ids':r['path_ids'],'cost':r['objectives'][0],'plan':r['plan']})
  sources.append({'file':str(source),'sha256':sha(source)})
 rows=list(pool.values());cost=np.array([r['cost'] for r in rows]);errors=[]
 for r in rows:
  expected=sum(cat['paths'][pid]['travel_cost_eur'] for pid in r['path_ids'])+8.
  errors.append(abs(expected-r['cost']))
 assert max(errors)<1e-8,'Changed monetary values across representations'
 result=[];fronts={};plotdata={"cost":cost.tolist(),"fields":{},"front_indices":{}}
 for label in labels:
  fit=read(prov[label]['file']);rates=dict(zip(fit['unit_ids'],fit['rates']));hp={pid:sum(l/1000*rates[u] for u,l in p['unit_lengths_m'].items()) for pid,p in cat['paths'].items()};h=np.array([sum(hp[pid] for pid in r['path_ids']) for r in rows]);selected=pareto(cost,h);plotdata["fields"][label]=h.tolist();plotdata["front_indices"][label]=selected
  for i in selected:
   assert not np.any((cost<=cost[i]+1e-9)&(h<=h[i]+1e-9)&((cost<cost[i]-1e-9)|(h<h[i]-1e-9)))
  front=[{'id':rows[i]['id'],'objectives':[float(cost[i]),float(h[i])]} for i in selected];fronts[label]=front
  original=read(folder/label/'front.json');result.append({'field':label,'shared_portfolio_solutions':len(rows),'original_vectors':len(distinct_vectors(original)),'shared_portfolio_vectors':len(distinct_vectors(front)),'physical_front_solutions':len(front),'units':fit.get('route_units',fit.get('units'))})
 save(out/'PLOT_DATA.json',plotdata);csvout(out/'COMPARISON.csv',result);save(out/'FRONTS.json',fronts);save(out/'SOURCE.json',{'sources':sources,'catalogue_sha256':sha(folder/'catalogue.json'),'max_monetary_replay_error_eur':max(errors),'scope':'Finite union of retained feasible discoveries, not exhaustive routes or global optimum','new_routes':0,'refits':0});print(result)
if __name__=='__main__':main()
