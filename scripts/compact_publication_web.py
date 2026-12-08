"""Lossless presentation encoding: intern repeated archived point objects, never sample metrics."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def compact(path):
 s=path.read_text(encoding='utf-8');key=s.split('window.PUBLICATION_SELECTIONS[',1)[1].split(']=',1)[0];payload=s.split(']=',1)[1].rstrip(';');d=json.loads(payload);points=[];known={}
 def intern(p):
  k=json.dumps(p,sort_keys=True,separators=(',',':'))
  if k not in known:known[k]=len(points);points.append(p)
  return known[k]
 for k in ['initial','reference']:d[k]=[intern(p) for p in d[k]]
 d['fronts']={k:[intern(p) for p in ps] for k,ps in d['fronts'].items()}
 for j in d['jobs']:
  for k in ['retained','front']:j[k]=[intern(p) for p in j[k]]
 d['points']=points
 prefix='window.PUBLICATION_SELECTIONS=window.PUBLICATION_SELECTIONS||{};(()=>{const d='
 suffix=';const p=d.points;for(const k of ["initial","reference"])d[k]=d[k].map(i=>p[i]);for(const k in d.fronts)d.fronts[k]=d.fronts[k].map(i=>p[i]);for(const j of d.jobs)for(const k of ["retained","front"])j[k]=j[k].map(i=>p[i]);delete d.points;window.PUBLICATION_SELECTIONS['+key+']=d;})();'
 path.write_text(prefix+json.dumps(d,ensure_ascii=False,separators=(',',':'))+suffix,encoding='utf-8')
 return len(s.encode('utf-8')),path.stat().st_size
if __name__=='__main__':
 before=after=0
 for p in (ROOT/'research-explorer/reporting/publication').glob('*.js'):
  if '-domain' in p.name or p.name=='index.js' or 'const d=' in p.read_text(encoding='utf-8')[:100]:continue
  a,b=compact(p);before+=a;after+=b
 print(json.dumps(dict(bytes_before=before,bytes_after=after,lossless_point_interning=True)))
