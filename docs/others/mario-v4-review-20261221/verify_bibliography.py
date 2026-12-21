from pathlib import Path
import urllib.request,json,concurrent.futures,urllib.parse
O=Path(__file__).parent
DOIS=['10.1016/j.artint.2024.104260','10.4230/LIPIcs.ESA.2025.97','10.1007/s10479-026-07457-7','10.1016/j.trc.2025.105272','10.1016/j.compenvurbsys.2025.102271','10.1016/j.displa.2025.103088','10.1007/s13675-014-0030-7']
def fetch(d):
 try:
  u='https://api.crossref.org/works/'+urllib.parse.quote(d,safe='');b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Vehicles-bibliographic-review'}),timeout=45).read();return {'doi':d,'source':u,'metadata':json.loads(b)['message']}
 except Exception as e:return {'doi':d,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:rows=list(ex.map(fetch,DOIS))
(O/'BIBLIOGRAPHIC_METADATA.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
for r in rows:
 m=r.get('metadata',{});print(r['doi'],m.get('title'),m.get('container-title'),m.get('published'),r.get('error'))
bib=[]
for i,r in enumerate(rows):
 m=r.get('metadata');
 if not m:continue
 authors=' and '.join(a.get('family','')+', '+a.get('given','') for a in m.get('author',[]));date=m.get('published',{}).get('date-parts',[[None]])[0];key=m['author'][0]['family'].replace(' ','')+str(date[0])+'Proposal'
 bib.append('@article{'+key+',\n  author = {'+authors+'},\n  title = {'+m['title'][0]+'},\n  journal = {'+m.get('container-title',[''])[0]+'},\n  year = {'+str(date[0])+'},\n  doi = {'+r['doi']+'}\n}')
(O/'REFERENCIAS_PROPUESTAS.bib').write_text('\n\n'.join(bib),encoding='utf-8')