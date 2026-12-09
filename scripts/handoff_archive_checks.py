"""Validate archived Pareto consistency using the existing dominance semantics.
Read-only: no DP, optimization, routing or physical recertification.
"""
import argparse,json,sys,bisect,itertools
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from bootstrap import activate
activate()
from src.reporting.final_analysis import read,verify_evidence
from framework import dominates,TOL

def prefix(vectors):
 a=sorted(set(vectors));cs=[v[0]for v in a];mins=list(itertools.accumulate((v[1]for v in a),min));return a,cs,mins

def dominated_vectors(vectors):
 a,cs,mins=prefix(vectors);out=[]
 for c,h in a:
  i=bisect.bisect_left(cs,c-TOL)-1;j=bisect.bisect_right(cs,c+TOL)-1
  if (i>=0 and mins[i]<=h+TOL) or (j>=0 and mins[j]<h-TOL):out.append((c,h))
 return out

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 if a.out.exists():raise FileExistsError('Never overwrite a completed check')
 evidence=R/'docs/scientific-final/evidence.json';verify_evidence(evidence);e=read(evidence);problems=[];records=[]
 for c in e['cells']:
  for method in ('A','B','C','weighted_sum','epsilon_constraint'):
   rows=c['fronts'][method];vectors=list(dict.fromkeys(tuple(x['objectives'])for x in rows));dominated=dominated_vectors(vectors)
   if dominated:problems.append(dict(case=c['case'],seed=c['seed'],method=method,dominated_vectors=dominated))
   records.append(dict(case=c['case'],seed=c['seed'],method=method,physical_references=len(rows),vectors=len(vectors),dominated_vectors=len(dominated)))
  original={tuple(p['objectives'])for k in ('weighted_sum','epsilon_constraint')for p in c['fronts'][k]};actual={tuple(p['objectives'])for p in c['fronts']['C']};_,cs,mins=prefix(actual)
  uncovered=[]
  for cost,h in original:
   i=bisect.bisect_right(cs,cost+TOL)-1
   if i<0 or mins[i]>h+TOL:uncovered.append((cost,h))
  if actual-original or uncovered:problems.append(dict(case=c['case'],seed=c['seed'],issue='C union has untraced or uncovered vectors',untraced=len(actual-original),uncovered=len(uncovered)))
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(dict(cases=len(e['cells']),records=records,problems=problems,semantics='prefix-minimum equivalent of unchanged framework.dominates; C nondominance, original method provenance and weak coverage; no coordinate rounding'),indent=2),encoding='utf-8');print('Cases:',len(e['cells']),'problems:',len(problems));return bool(problems)
if __name__=='__main__':raise SystemExit(main())
