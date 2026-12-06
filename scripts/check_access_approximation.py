import json,time
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.spatial import load_context
from src.arc_routing.common import read,save,load_rules
from src.arc_routing.access_approximation import AccessContext
from src.arc_routing.combined_pipeline import compile_catalogue
from src.arc_routing.combined_history import CombinedFixedPlanDP
from experiments.combined_rates_pilot import preflight
cfg=read(PROJECT/'configs/combined-rates-pilot-eligible.json');_,bundles=preflight(cfg);base=load_context();_,_,rules,_=load_rules()
out=PROJECT/'outputs/development/approved-access-v1';out.mkdir(parents=True,exist_ok=True)
for area in ['B10','B04','B08']:
 for mode in ['cycling','walking']:
  start=time.perf_counter();source=PROJECT/f'outputs/arc/combined-pilot/combined-pilot-20261202-eligible-recovery-v1/N8/{area}/{mode}/catalogue-raw.json';raw=read(source);ctx=AccessContext(base,bundles[mode],mode).bind(raw);cat,idx,part,rep=compile_catalogue(raw,ctx,bundles[mode]);inst=read(PROJECT/f'outputs/arc/combined-pilot/combined-pilot-20261202-eligible-v2/audit/{area}/instance.json')
  e=CombinedFixedPlanDP(bundles[mode],cat,inst,rules[mode],visit_index=idx,exclude_origin=False,partition=part,require_complete_visits=True,**cfg['search_limits']);eligible=[i for i in range(1,9) if e.fixed_tour((i,))]
  folder=out/area/mode
  save(folder/'SUPPORT.json',rep);save(folder/'catalogue.json',cat);save(folder/'partition.json',part);save(folder/'APPROXIMATIONS.json',list(ctx.approximations.values()))
  print(json.dumps(dict(area=area,mode=mode,paths=len(cat['paths']),missing_OD=len(rep['missing_od_pairs']),eligible=eligible,seconds=time.perf_counter()-start,unresolved_rules=dict(__import__('collections').Counter(p['rule'] for p in rep['unresolved_pieces'])))),flush=True)
