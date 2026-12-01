"""Summarize sealed matched pilots without rerunning scientific evaluations."""
import csv,json,statistics
from collections import defaultdict
from bootstrap import activate,PROJECT
activate()
from experiments.path_dp_study import OUT

def main():
    rows=list(csv.DictReader((OUT/'analysis/COMPARISONS.csv').open(encoding='utf-8-sig')))
    paired=defaultdict(dict)
    for r in rows:paired[tuple(r[k] for k in ['size','area','mode','iterations','plan_limit_per_job','seeds'])][r['variant']]=r
    result=[]
    for key,arms in paired.items():
        for a,b in [('baseline','dp'),('baseline_adaptive','dp_adaptive'),('dp_single','dp')]:
            if a not in arms or b not in arms:continue
            x,y=arms[a],arms[b];hx,hy=map(float,[x['normalized_hypervolume'],y['normalized_hypervolume']])
            result.append(dict(size=key[0],area=key[1],mode=key[2],iterations=key[3],seed=key[-1],left=a,right=b,
                left_vectors=int(x['vectors']),right_vectors=int(y['vectors']),hv_change=hy-hx,
                left_igd=float(x['normalized_igd_plus']),right_igd=float(y['normalized_igd_plus']),
                left_seconds=float(x['seconds']),right_seconds=float(y['seconds']),
                left_peak_mb=float(x['peak_rss_mb']),right_peak_mb=float(y['peak_rss_mb']),
                left_epsilon=x['epsilon_targets_attained']+'/'+x['epsilon_targets'],right_epsilon=y['epsilon_targets_attained']+'/'+y['epsilon_targets']))
    root=OUT/'analysis'
    if result:
        with (root/'PAIRED.csv').open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(result[0]));w.writeheader();w.writerows(result)
    aggregates=[];groups=defaultdict(list)
    for r in result:groups[r['size'],r['iterations'],r['left'],r['right']].append(r)
    for key,items in groups.items():
        aggregates.append(dict(size=key[0],iterations=key[1],comparison=key[2]+' -> '+key[3],pairs=len(items),
          hv_improved=sum(r['hv_change']>1e-10 for r in items),hv_equal=sum(abs(r['hv_change'])<=1e-10 for r in items),hv_lower=sum(r['hv_change']< -1e-10 for r in items),
          median_hv_change=statistics.median(r['hv_change'] for r in items),
          median_time_ratio=statistics.median(r['right_seconds']/r['left_seconds'] for r in items),
          max_peak_mb=max(max(r['left_peak_mb'],r['right_peak_mb']) for r in items)))
    (root/'AGGREGATES.json').write_text(json.dumps(aggregates,indent=2),encoding='utf-8')
    print(json.dumps(aggregates,indent=2))
if __name__=='__main__':main()
