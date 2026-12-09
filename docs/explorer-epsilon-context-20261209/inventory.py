"""Read archived compressed publication exports only; no optimizer or certification."""
from pathlib import Path
import re,base64,gzip,json,csv,collections
ROOT=Path(__file__).resolve().parents[2];WEB=ROOT/'research-explorer/reporting/publication'
def load(name):
 return json.loads(gzip.decompress(base64.b64decode(re.search(r'atob\("([^"]+)"',(WEB/(name+'.js')).read_text(encoding='utf-8')).group(1))))
def nd(points):
 pairs=sorted({tuple(p['objectives']) for p in points});best=float('inf');out=[]
 for c,h in pairs:
  if h<best:out.append((c,h));best=h
 return out
def main():
 rows=[]
 for size in [8,20,50]:
  for mode in ['driving','cycling','walking']:
   case=f'N{size}-B10-{mode}';domain=load(case+'-domain')
   for seed in [101,202,303,404,505]:
    d=load(case+'-'+str(seed));pts=d['points'];front=[pts[i] for i in d['fronts']['epsilon_constraint']];nv=nd(front)
    rows.append(dict(case=case,seed=seed,own_physical=len(front),own_nondominated_vectors=len(nv),sparse=len(nv)<=1,domain_reference_vectors=len(nd(domain['front'])),domain_scope=domain['scope'],source=f'research-explorer/reporting/publication/{case}-{seed}.js'))
 path=Path(__file__).parent
 with (path/'INVENTORY.csv').open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 d=load('N50-B10-driving-101');domain=load('N50-B10-driving-domain');p=next(p for p in domain['front']if abs(p['objectives'][0]-63.93985)<1e-8 and abs(p['objectives'][1]-259.347147)<1e-6)
 summary=dict(cases=len(rows),sparse_counts=dict(collections.Counter('zero' if r['own_nondominated_vectors']==0 else 'one' if r['own_nondominated_vectors']==1 else 'multiple' for r in rows)),target=p,epsilon=d['epsilon']['epsilon'],target_admissible=[p['objectives'][1]<=e for e in d['epsilon']['epsilon']],compatibility_evidence='scripts/publication_results.py verifies certificate-store metadata identity against COMPLETE.cache_domain and each archived certification before export. Existing domain payloads retain provenance; no recertification or altered exports.')
 (path/'SUMMARY.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary))
if __name__=='__main__':main()
