"""Post-hoc cross-check of Mario Table S25 from immutable E1 fronts; no search."""
from pathlib import Path
import csv,json,statistics,collections
R=Path(__file__).resolve().parents[3];O=Path(__file__).parent
with (R/'docs/scientific-final/evidence.json').open('rb') as f:cells=json.load(f)['cells']
def best(front,cap):
 ok=[x for x in front if x['objectives'][0]<=cap+1e-8]
 return min(ok,key=lambda x:(x['objectives'][1],x['objectives'][0],x['id'])) if ok else None
def summarize(rows):
 grouped=collections.defaultdict(list)
 for r in rows:grouped[r['case']].append(r['difference_pp'])
 ds=[statistics.median(v) for v in grouped.values()];return dict(runs=len(rows),median_runs_pp=statistics.median(r['difference_pp'] for r in rows),median_domains_pp=statistics.median(ds),domain_better=sum(x>1e-7 for x in ds),domain_equal=sum(abs(x)<=1e-7 for x in ds),domain_worse=sum(x< -1e-7 for x in ds))
allrows=[];summary={}
for method,premium in [('C',.01),('C',.05),('C',.10),('weighted_sum',.05),('epsilon_constraint',.05)]:
 rows=[]
 for c in cells:
  a=c['fronts']['A'][0]['objectives'];b=best(c['fronts']['B'],a[0]*(1+premium));v=best(c['fronts'][method],a[0]*(1+premium))
  if b and v:rows.append(dict(case=c['case'],seed=c['seed'],variant=method,premium=premium,difference_pp=100*(b['objectives'][1]-v['objectives'][1])/a[1]))
 summary[f'{method}-{premium}']=summarize(rows);allrows.extend(rows)
by=collections.defaultdict(list)
for c in cells:by[c['case']].append(c)
for variant in ['common_cheapest_A','common_median_H_A']:
 rows=[]
 for case,cc in by.items():
  if variant=='common_cheapest_A':anchor=min(cc,key=lambda c:(c['fronts']['A'][0]['objectives'][0],c['fronts']['A'][0]['objectives'][1],c['seed']))
  else:anchor=sorted(cc,key=lambda c:(c['fronts']['A'][0]['objectives'][1],c['fronts']['A'][0]['objectives'][0],c['seed']))[2]
  a=anchor['fronts']['A'][0]['objectives'];b=best(anchor['fronts']['B'],a[0]*1.05)
  for c in cc:
   v=best(c['fronts']['C'],a[0]*1.05)
   if b and v:rows.append(dict(case=case,seed=c['seed'],variant=variant,premium=.05,difference_pp=100*(b['objectives'][1]-v['objectives'][1])/a[1],anchor_seed=anchor['seed']))
 summary[variant]=summarize(rows);allrows.extend(rows)
(O/'S25_CROSSCHECK.json').write_text(json.dumps({'selection':'min H subject to C<=cap+1e-8; ties by C,id; common reference A chosen as documented in script; diagnostic signs use 1e-7 pp','summary':summary},indent=2),encoding='utf-8')
with (O/'S25_CROSSCHECK.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=['case','seed','variant','premium','difference_pp','anchor_seed']);w.writeheader();w.writerows(allrows)
print(json.dumps(summary,indent=2))