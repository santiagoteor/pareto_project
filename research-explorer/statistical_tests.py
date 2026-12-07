"""Reproducible descriptive paired tests on the five optimization seeds.
Not population inference: seeds are computational replicates; scenarios are not sampled iid.
"""
import csv,json,math,statistics
from pathlib import Path
from collections import defaultdict
from itertools import product
ROOT=Path(__file__).resolve().parent
rows=json.loads((ROOT/'aggregates.json').read_text(encoding='utf-8'))['rows']
seeds={101,202,303,404,505};budgets={0,.01,.05,.10}
assert len(rows)==540 and len({(r['case'],r['seed'],r['budget']) for r in rows})==540
assert len({r['case'] for r in rows})==27
assert {r['seed'] for r in rows}==seeds
assert {r['budget'] for r in rows}==budgets
for r in rows:
 assert all(math.isfinite(r[k]) for k in ('A_cost','A_H'))
 for m in 'BC':
  if r[m+'_cost'] is not None:
   assert r[m+'_cost']<=r['A_cost']*(1+r['budget'])+1e-8
   assert math.isclose(r[m+'_reduction_pct'],100*(r['A_H']-r[m+'_H'])/r['A_H'],rel_tol=1e-11,abs_tol=1e-10)
 for m in 'BC':
  other=next(x for x in rows if x['case']==r['case'] and x['seed']==r['seed'] and x['budget']==max(b for b in budgets if b<=r['budget']))
  assert other[m+'_H']==r[m+'_H']
# Increasing the budget must not worsen the best H of the same archived strategy.
for case in {r['case'] for r in rows}:
 for seed in seeds:
  a=sorted((r for r in rows if r['case']==case and r['seed']==seed),key=lambda x:x['budget'])
  for m in 'BC':
   h=[r[m+'_H'] for r in a]
   assert all(y is None or x is None or y<=x+1e-9 for x,y in zip(h,h[1:]))

def median(a):return statistics.median(a) if a else None
def sign_p(values):
 """Two-sided exact sign test; zeros excluded, ties not invented."""
 pos=sum(v>1e-10 for v in values);neg=sum(v<-1e-10 for v in values);n=pos+neg
 if n==0:return 1.,0,pos,neg
 from math import comb
 p=min(1.,2*sum(comb(n,k) for k in range(min(pos,neg)+1))/2**n)
 return p,n,pos,neg
results=[]
for b in sorted(budgets):
 for case in sorted({r['case'] for r in rows}):
  a=sorted((r for r in rows if r['case']==case and r['budget']==b),key=lambda x:x['seed'])
  for comparison,col in [('B versus A','B_reduction_pct'),('C versus A','C_reduction_pct'),('C versus B','C_minus_B_pp')]:
   values=[r[col] for r in a if r[col] is not None];p,n,pos,neg=sign_p(values)
   results.append({'scenario':case,'budget_pct':b*100,'contrast':comparison,'n_paired':len(values),'median_pp':median(values),'min_pp':min(values) if values else None,'max_pp':max(values) if values else None,'positive':pos,'negative':neg,'n_nonzero':n,'p_exact_sign':p,'p_holm':None})
# Holm family per budget, 27 scenarios x 3 prespecified comparisons = 81.
for b in budgets:
 family=[r for r in results if r['budget_pct']==b*100];sorted_family=sorted(family,key=lambda r:r['p_exact_sign']);prev=0.
 for i,r in enumerate(sorted_family):
  prev=max(prev,min(1.,r['p_exact_sign']*(len(family)-i)));r['p_holm']=prev
with (ROOT/'paired_sign_tests.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=results[0].keys());w.writeheader();w.writerows(results)
a=[r for r in rows if r['budget']==.05]
summary={'n_scenarios':27,'n_seeds_per_scenario':5,'n_paired_runs':135,'n_budget_rows':540,'budget_5pct':{'B_median_pct':median([r['B_reduction_pct'] for r in a]),'C_median_pct':median([r['C_reduction_pct'] for r in a]),'paired_C_minus_B_median_pp':median([r['C_minus_B_pp'] for r in a])},'sign_test_family':'81 comparisons per budget; exploratory only, no population inference','p_min_two_sided_five_nonzero_seeds':.0625,'significant_holm_005':sum(r['p_holm']<.05 for r in results)}
(ROOT/'STATISTICAL_SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS: 540 budget rows, 27 scenarios, 135 paired seeds, monotonic budgets, 324 exploratory tests, Holm adjustment')
print(json.dumps(summary,ensure_ascii=False,indent=2))
