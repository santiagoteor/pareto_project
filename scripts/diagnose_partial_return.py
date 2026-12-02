import argparse,json
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save,load_rules
from src.arc_routing.spatial import load_context
from src.arc_routing.access_approximation import AccessContext
from src.arc_routing.combined_pipeline import compile_catalogue
from src.arc_routing.combined_history import CombinedFixedPlanDP
from src.arc_routing.catalogue import continuation_valid
from experiments.combined_rates_pilot import preflight
ap=argparse.ArgumentParser();ap.add_argument('--label',required=True);ap.add_argument('--area',default='B04');ap.add_argument('--mode',default='walking');ap.add_argument('--customer',type=int,default=7);a=ap.parse_args();cfg=read(PROJECT/'configs/combined-rates-access-pilot.json');_,b=preflight(cfg);base=load_context();source=PROJECT/f'outputs/arc/combined-pilot/combined-pilot-20261202-access-v1/N8/{a.area}/{a.mode}/catalogue-raw.json';source=source if source.exists() else PROJECT/f'outputs/arc/combined-pilot/combined-pilot-20261202-eligible-recovery-v1/N8/{a.area}/{a.mode}/catalogue-raw.json';raw=read(source);ctx=AccessContext(base,b[a.mode],a.mode).bind(raw);cat,idx,part,report=compile_catalogue(raw,ctx,b[a.mode]);instance=read(PROJECT/f'outputs/arc/combined-pilot/combined-pilot-20261202-eligible-v2/audit/{a.area}/instance.json');_,_,rules,_=load_rules();e=CombinedFixedPlanDP(b[a.mode],cat,instance,rules[a.mode],visit_index=idx,exclude_origin=False,partition=part,require_complete_visits=True,**cfg['search_limits']);out=PROJECT/'outputs/overnight-20261202/diagnosis'/a.label
rows=[]
for u in e.options.get((0,a.customer),[]):
 for v in e.options.get((a.customer,0),[]):
  if not continuation_valid(cat,a.customer,u,v):continue
  state=e.visits.initial();node=0.
  for pid in [u,v]:state,delta=e.visits.step(state,pid);node+=delta
  node+=e.visits.finish(state)
  rows.append(dict(paths=[u,v],distances=[cat['paths'][pid]['distance_m'] for pid in [u,v]],visits=idx.evaluate([u,v]),incremental_pending=e.visits.pending(state),incremental_nodal=node))
rows.sort(key=lambda r:(sum(r['distances']),r['paths']));labels=e.fixed_tour((a.customer,));result=dict(label=a.label,customer=instance['clients'][a.customer-1],supported_paths=len(cat['paths']),compatible_returns=len(rows),feasible_fixed_tour_labels=len(labels),returns=rows);save(out/'REPORT.json',result);save(out/'SUPPORT.json',report)
if rows:save(out/'SELECTED_LEDGER.json',dict(paths=[dict(id=pid,ledger=cat['paths'][pid]['ledger']) for pid in rows[0]['paths']]))
print(json.dumps(dict(label=a.label,compatible_returns=len(rows),feasible_labels=len(labels),shortest=rows[:1]),default=list),flush=True)
