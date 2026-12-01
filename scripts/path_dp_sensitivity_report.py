"""Read retained fronts and visited plans to qualify sensitivity findings."""
import csv,json
from collections import defaultdict
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save
from experiments.path_dp_study import OUT

def main():
    rows=list(csv.DictReader((OUT/'analysis/COMPARISONS.csv').open(encoding='utf-8-sig')))
    groups=defaultdict(dict)
    for r in rows:groups[r['size'],r['area'],r['mode'],r['seeds'],r['variant']][r['iterations']]=r
    iterations=[]
    for key,arms in groups.items():
        if '40' not in arms or '100' not in arms:continue
        a,b=arms['40'],arms['100']
        iterations.append(dict(size=key[0],area=key[1],mode=key[2],seed=key[3],variant=key[4],HV_40=float(a['normalized_hypervolume']),HV_100=float(b['normalized_hypervolume']),delta=float(b['normalized_hypervolume'])-float(a['normalized_hypervolume']),vectors_40=a['vectors'],vectors_100=b['vectors']))
    regressions=[]
    for r in csv.DictReader((OUT/'analysis/PAIRED.csv').open(encoding='utf-8-sig')):
        if r['left']!='dp_single' or float(r['hv_change'])>=-1e-10:continue
        root=OUT/f"N{r['size']}-{r['area']}-{r['mode']}-dp-i40-b200-s{r['seed']}"
        single=OUT/f"N{r['size']}-{r['area']}-{r['mode']}-dp_single-i40-b200-s{r['seed']}"
        front=read(root/'front.json');visited={tuple(sorted(tuple(t) for t in plan)) for f in root.glob('job-*.json') if not f.name.endswith('PARTIAL.json') for plan in read(f).get('unique_plans',[])}
        uncovered=[]
        for point in read(single/'front.json'):
            if any(all(a<=b+1e-8 for a,b in zip(p['objectives'],point['objectives'])) for p in front):continue
            plan=tuple(sorted(tuple(t) for t in point['plan']))
            uncovered.append(dict(id=point['id'],objectives=point['objectives'],plan=point['plan'],plan_visited_in_multigraph_search=plan in visited))
        regressions.append(dict(area=r['area'],mode=r['mode'],seed=r['seed'],HV_change=float(r['hv_change']),uncovered_single_path_witnesses=uncovered,
          interpretation='A larger acquired path domain does not guarantee a better bounded heuristic sequence search. Check retained visited-plan evidence; do not infer inferior finite-domain optimum.'))
    save(OUT/'analysis/ITERATION_SENSITIVITY.json',iterations);save(OUT/'analysis/SINGLE_PATH_COUNTEREXAMPLES.json',regressions)
    summary={v:dict(pairs=sum(r['variant']==v for r in iterations),improved=sum(r['variant']==v and r['delta']>1e-10 for r in iterations),equal=sum(r['variant']==v and abs(r['delta'])<=1e-10 for r in iterations),lower=sum(r['variant']==v and r['delta']< -1e-10 for r in iterations)) for v in ['baseline','dp']}
    save(OUT/'analysis/SENSITIVITY_SUMMARY.json',summary)
    print(json.dumps(dict(iterations=summary,single_path_counterexamples=[dict(area=r['area'],mode=r['mode'],seed=r['seed'],uncovered=len(r['uncovered_single_path_witnesses']),previously_visited=sum(p['plan_visited_in_multigraph_search'] for p in r['uncovered_single_path_witnesses'])) for r in regressions]),indent=2))
if __name__=='__main__':main()
