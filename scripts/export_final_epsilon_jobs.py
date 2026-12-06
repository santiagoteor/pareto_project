"""Summarize original independent epsilon jobs, never cross-credit discoveries."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.reporting.final_analysis import DEFAULT,read,save,table

def main():
 closure=read(DEFAULT/'source/CONSOLIDATED_COMPLETION.json');evidence=read(DEFAULT/'evidence.json');domains={d['case']:d for d in evidence['domains']};rows=[]
 for cell in closure['cases']:
  folder=(ROOT/cell['artifact']).parent;done=read(folder/'COMPLETE.json');ref=domains[cell['case']]['reference']
  for file in sorted((folder/'epsilon').glob('*.json')):
   x=read(file);best=x['best'];exact=None
   if cell['case'].startswith('N8-'):
    exact=min((p for p in ref['solutions'] if p['objectives'][1]<=x['epsilon']+1e-8),key=lambda p:(p['objectives'][0],p['objectives'][1]),default=None)
   rows.append(dict(case=cell['case'],seed=cell['seed'],job=file.stem,epsilon=x['epsilon'],attained=best is not None,admissible_witnesses=len(x['admissible']),exploratory_witnesses=len(x['exploration']),best_C=best['objectives'][0] if best else None,best_H=best['objectives'][1] if best else None,best_id=best['id'] if best else None,exact_admissible_C=exact['objectives'][0] if exact else None,exact_cost_gap=best['objectives'][0]-exact['objectives'][0] if best and exact else None,source=file.relative_to(ROOT).as_posix(),source_sha256=done['artifact_sha256']['epsilon\\'+file.name],provenance='independent original epsilon job; no cross-credit'))
 assert len(rows)==405
 save(DEFAULT/'EPSILON_JOB_EVIDENCE.json',rows);table(DEFAULT/'analysis/SUBPROBLEMAS_EPSILON.csv',rows)
 print(json.dumps(dict(jobs=len(rows),attained=sum(r['attained'] for r in rows),exact_N8=sum(r['exact_admissible_C'] is not None for r in rows))))
if __name__=='__main__':main()
