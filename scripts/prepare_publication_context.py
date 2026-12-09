"""Precompute optional visual context; full scientific sets and metrics remain in the derived archive."""
from pathlib import Path
import json,gzip,base64,hashlib,collections
ROOT=Path(__file__).resolve().parents[1];WEB=ROOT/'research-explorer/reporting/publication';OUT=ROOT/'docs/publication-20261208'
def main():
 receipts=[]
 for p in (OUT/'domains').glob('*.json'):
  d=json.loads(p.read_text(encoding='utf-8'));case=d['case'];points=d['certified'];groups=collections.defaultdict(list)
  for x in points:groups[str(x['origin_seed'])+'/'+str(x['origin_stage'])].append(x)
  samples={};selected={}
  for key,ps in groups.items():
   if 'C-weighted' in key or 'C-epsilon' in key:
    keep=sorted(ps,key=lambda p:p['physical'])[:200];samples[key]=dict(total=len(ps),shown=len(keep));selected.update({p['physical']:p for p in keep})
  # Retain exact objective values of real representative witnesses, no averaging.
  front=[];seen=set()
  for x in sorted(d['front'],key=lambda x:(x['objectives'],x['physical'])):
   k=tuple(x['objectives'])
   if k not in seen:seen.add(k);front.append(x)
  eps=json.loads(next((OUT/'selections').glob(case+'-101.json')).read_text(encoding='utf-8'))['epsilon']['epsilon']
  witnesses=[min((x for x in points if x['objectives'][1]<=e+1e-8),key=lambda p:(p['objectives'][0],p['objectives'][1],p['physical']),default=None) for e in eps]
  selected.update({p['physical']:p for p in front+witnesses if p})
  v=dict(d,certified=list(selected.values()),front=front,sample_counts=samples,total_certified=len(points),front_physical_total=len(d['front']),full_archive='../docs/publication-20261208/domains/'+p.name,visual_representatives='Actual witnesses for distinct raw objective tuples; all physical ties retained in full archive; HV unchanged')
  raw=json.dumps(v,ensure_ascii=False,separators=(',',':')).encode();z=gzip.compress(raw,mtime=0);key=case+'-domain';code='window.PUBLICATION_PENDING=window.PUBLICATION_PENDING||{};window.PUBLICATION_PENDING['+json.dumps(key)+']=(async()=>{const b=Uint8Array.from(atob('+json.dumps(base64.b64encode(z).decode())+'),c=>c.charCodeAt(0));const d=JSON.parse(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).text());window.PUBLICATION_DOMAINS=window.PUBLICATION_DOMAINS||{};window.PUBLICATION_DOMAINS['+json.dumps(case)+']=d;})();';target=WEB/(key+'.js');before=target.stat().st_size;target.write_text(code,encoding='utf-8');receipts.append(dict(case=case,full_certified=len(points),visual_certified=len(selected),HV=d['HV'],bytes_before=before,bytes_after=target.stat().st_size,payload_sha256=hashlib.sha256(raw).hexdigest()))
 (OUT/'VISUAL_SAMPLING.json').write_text(json.dumps(receipts,indent=2),encoding='utf-8');print(json.dumps(dict(domains=len(receipts),bytes_before=sum(x['bytes_before'] for x in receipts),bytes_after=sum(x['bytes_after'] for x in receipts))))
if __name__=='__main__':main()
