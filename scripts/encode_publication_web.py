"""Lossless gzip encoding for the existing offline archive loader; no scientific processing."""
import json,gzip,base64,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];WEB=ROOT/'research-explorer/reporting/publication'
def main():
 before=after=0;rows=[]
 for p in WEB.glob('*.js'):
  s=p.read_text(encoding='utf-8');key=p.stem
  if key in ['index','cooperative'] or 'PUBLICATION_PENDING' in s:continue
  if '-domain' in key:
   variable='PUBLICATION_DOMAINS';case=key.removesuffix('-domain');d=json.loads(s.split(']=',1)[1].rstrip(';'));hydrate=''
  else:
   variable='PUBLICATION_SELECTIONS';case=key;d=json.loads(s.split('const d=',1)[1].split(';const p=d.points;',1)[0]);hydrate='const p=d.points;for(const k of ["initial","reference"])d[k]=d[k].map(i=>p[i]);for(const k in d.fronts)d.fronts[k]=d.fronts[k].map(i=>p[i]);for(const j of d.jobs)for(const k of ["retained","front"])j[k]=j[k].map(i=>p[i]);delete d.points;'
  raw=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode();compressed=gzip.compress(raw,mtime=0);assert gzip.decompress(compressed)==raw
  code='window.PUBLICATION_PENDING=window.PUBLICATION_PENDING||{};window.PUBLICATION_PENDING['+json.dumps(key)+']=(async()=>{const b=Uint8Array.from(atob('+json.dumps(base64.b64encode(compressed).decode())+'),c=>c.charCodeAt(0));const text=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).text();const d=JSON.parse(text);'+hydrate+'window.'+variable+'=window.'+variable+'||{};window.'+variable+'['+json.dumps(case)+']=d;})();'
  before+=p.stat().st_size;p.write_text(code,encoding='utf-8');after+=p.stat().st_size;rows.append(dict(file=p.name,payload_sha256=hashlib.sha256(raw).hexdigest(),compressed_payload_sha256=hashlib.sha256(compressed).hexdigest()))
 out=ROOT/'docs/publication-20261208/WEB_ENCODING.json';out.write_text(json.dumps(dict(bytes_before=before,bytes_after=after,lossless=True,files=rows),indent=2),encoding='utf-8');print(json.dumps(dict(bytes_before=before,bytes_after=after,files=len(rows))))
if __name__=='__main__':main()
