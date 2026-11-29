"""One late-improving sentinel; diagnostic only, official fronts unchanged."""
from bootstrap import activate,PROJECT
activate()
import contextlib,time
from experiments.arc_extension import hydrate
from src.arc_routing.common import read,save,load_rules
from src.arc_routing.search import Oracle,solve_native,nondominated
P=PROJECT;folder=P/'outputs/arc/definitive/20261128T125420Z/N8/B04/walking/2023-2025-gamma_poisson-walking';out=P/'outputs/arc/continuation-sentinel-20261129';out.mkdir(exist_ok=False)
spec={'selection':'First lexicographic completed case with acceptance at cap40','field':'2023-2025-gamma_poisson-walking','alpha':.75,'seed':101,'old_cap':40,'diagnostic_cap':80,'patience':20,'scientific_configuration_changed':False};save(out/'PREDECLARED.json',spec)
case=folder.parent;root=case.parents[2];cat=hydrate(case/'catalogue.json');instance=read(case.parent/'instance.json');provenance=read(root/'fields_provenance.json');fit=read(provenance[spec['field']]['file']);rates=dict(zip(fit['unit_ids'],fit['rates']));reference=read(folder/'convergence.json')['reference'];_,_,rules,cost=load_rules();o=Oracle(cat,instance,rules['walking'],rates,.75,None,*[v/1.01 for v in reference]);t=time.perf_counter()
with (out/'native.log').open('w',encoding='utf-8') as f,contextlib.redirect_stdout(f):res=solve_native(o,101,80,20)
old=next(j for j in read(folder/'search_jobs.json') if j['alpha']==.75 and j['epsilon'] is None and j['seed']==101);before=[e['detail']['best_cost_km'] for e in old['improvement_history'] if e['stage']=='m3_ils_iteration'];after=[e['detail']['best_cost_km'] for e in o.profile_history if e['stage']=='m3_ils_iteration'];prefix=len(after)>=40 and all(abs(a-b)<1e-9 for a,b in zip(before,after[:40]));original=read(folder/'front.json');union=nondominated([*original,*o.evaluated.values()]);newdom=sum(any(__import__('framework').dominates(r['objectives'],s['objectives']) for r in union) for s in original)
for r in union:
 for tour in r['tours']:
  distance=sum(cat['paths'][pid]['distance_m'] for pid in tour['path_ids'])/1000
  _,_,c=cost(distance_km=distance,total_duration_min=tour['duration_min'],route_count=1,route_start_time_per_route_min=rules['walking'].preparation_min,cost_per_km=rules['walking'].cost_per_km,labor_cost_per_hour=rules['walking'].labor_per_hour)
  assert abs(c-tour['cost_eur'])<1e-8
save(out/'HISTORY.json',o.profile_history);save(out/'DIAGNOSTIC_UNION.json',union);save(out/'RESULT.json',{'matched_first40_best_scores':prefix,'old_best_score':before[-1],'new_best_score':after[-1],'iterations_completed':res[2],'last_accepted_iteration':max((e['detail']['iteration'] for e in o.profile_history if e['stage']=='m3_ils_iteration' and e['detail']['accepted']),default=0),'original_front_solutions_dominated_in_diagnostic':newdom,'seconds':time.perf_counter()-t,'official_results_modified':False});print(read(out/'RESULT.json'))
