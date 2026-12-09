"""Precompute provenance for displayed C samples from existing archived method membership."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
def main():
 e=json.loads((ROOT/'docs/scientific-final/evidence.json').read_text(encoding='utf-8-sig'));agg=json.loads((ROOT/'research-explorer/aggregates.json').read_text(encoding='utf-8'));cells={(c['case'],c['seed']):c for c in e['cells']};lookup={};unresolved=[]
 grouped={}
 for r in agg['curves']:
  if r['method']=='C':grouped.setdefault((r['case'],r['seed']),[]).append(r)
 for key,rs in grouped.items():
  cell=cells[key];ids={p['id']:p['physical'] for p in cell['fronts']['C']};members={m:{p['physical'] for p in cell['fronts'][m]} for m in ['weighted_sum','epsilon_constraint']}
  for r in rs:
   physical=ids.get(r['id']);methods=[m for m,ss in members.items() if physical in ss]
   if methods:lookup['|'.join(map(str,[*key,r['id']]))]=methods
   else:unresolved.append(dict(case=key[0],seed=key[1],id=r['id']))
 from publication_review_figures import strict_points
 b={c['case']+'|'+str(c['seed']):[p['id'] for p in strict_points(c['fronts']['B'])]for c in e['cells']}
 p=ROOT/'research-explorer/front-guides.template.js';(ROOT/'research-explorer/front-guides.js').write_text(p.read_text(encoding='utf-8-sig').replace('/*__MEMBERSHIP__*/',json.dumps(lookup,separators=(',',':'))).replace('/*__B_FRONTS__*/',json.dumps(b,separators=(',',':'))),encoding='utf-8')
 out=ROOT/'docs/b-presentation-final-20261208';(out/'GUIDE_PROVENANCE.json').write_text(json.dumps(dict(C_samples_with_known_method=len(lookup),unresolved=unresolved,rule='Explicit physical identity in archived method fronts; no membership inferred from objectives',evidence_sha256=hashlib.sha256((ROOT/'docs/scientific-final/evidence.json').read_bytes()).hexdigest()),indent=2),encoding='utf-8');print('Guide membership:',len(lookup),'unresolved:',len(unresolved))
if __name__=='__main__':main()
