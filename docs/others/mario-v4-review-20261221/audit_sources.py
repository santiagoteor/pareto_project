from pathlib import Path
import hashlib,json,csv,subprocess,urllib.request,concurrent.futures,zipfile,fitz
R=Path(__file__).resolve().parents[3]; O=Path(__file__).parent
sha=lambda p: hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def get(u):
 return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Vehicles-read-only-audit'}),timeout=60).read()
meta=json.loads(get('https://api.github.com/repos/Mariosoto709/vehicles_suplemmentary')); tree=json.loads(get('https://api.github.com/repos/Mariosoto709/vehicles_suplemmentary/git/trees/87fc03d8f4ec51b77f417345a40ab5a010844b4e?recursive=1'))
(O/'remote').mkdir(exist_ok=True)
(O/'REMOTE_INVENTORY.json').write_text(json.dumps({'metadata':meta,'tree':tree},ensure_ascii=False,indent=2),encoding='utf-8')
selected=[x for x in tree['tree'] if x['type']=='blob' and (x['path'].startswith(('data/','docs/')) or x['path'] in ['README.md','explorer/README.md','explorer/index.html','explorer/publication-view.js','explorer/route-explorer.js','explorer/solution-selection.js','explorer/seed-sets.js','explorer/explorer.js','explorer/application.js'])]
def fetch(x):
 p=O/'remote'/x['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(get('https://raw.githubusercontent.com/Mariosoto709/vehicles_suplemmentary/'+tree['sha']+'/'+x['path']));return x['path']
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: fetched=list(ex.map(fetch,selected))
for src,name in [(r'D:\Descargas\Artículo Vehicles lo que falta revisar antes de enviar.pdf','MARIO_REQUESTS'),(r'D:\Descargas\Vehicles_Mario_Santiago.pdf','MANUSCRIPT_V4')]:
 d=fitz.open(src);(O/(name+'.txt')).write_text('\n'.join('PAGE '+str(i+1)+'\n'+p.get_text() for i,p in enumerate(d)),encoding='utf-8');d[3 if len(d)>3 else 0].get_pixmap(matrix=fitz.Matrix(1,1)).save(str(O/(name+'_sample.png')))
exports=[]
for name in ['mario-project-source-20261208.zip','mario-final-prepared-inputs-20261208.zip','mario-glims-helpers-20261208.zip']:
 p=R/'exports'/name
 if p.exists():
  with zipfile.ZipFile(p) as z: entries=[{'name':i.filename,'bytes':i.file_size,'crc':i.CRC} for i in z.infolist()]
  exports.append({'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':sha(p),'entries':entries,'crc_payload_scan':'not_run: SHA compared to delivery records separately'})
(O/'EXPORTS.json').write_text(json.dumps(exports,indent=2),encoding='utf-8')
protected=['docs/scientific-final/evidence.json','docs/scientific-final/analysis/MANIFEST.json','docs/scientific-final/source/FINAL_RESULTS_135.csv','paper/vehicles/main.tex','deliverables/overleaf-supervisor-review-v2/Vehicles_Overleaf_Supervisor_Review_v2.zip']
(O/'PRESERVATION.json').write_text(json.dumps({x:sha(R/x) for x in protected if (R/x).exists()},indent=2),encoding='utf-8')
rows=list(csv.DictReader((R/'docs/scientific-final/analysis/INVENTARIO_DEFINITIVO.csv').open(encoding='utf-8-sig')))
profiles=[]
for r in rows:
 p=R/r['source'];m=json.loads(p.read_text(encoding='utf-8-sig')); profiles.append({'case':r['case'],'manifest':r['source'],'hash_ok':sha(p)==r['source_sha256'],'keys':list(m),'nearby':[(x.name,x.stat().st_size) for x in p.parent.iterdir() if x.is_file()]})
(O/'DOMAIN_ARTIFACTS.json').write_text(json.dumps(profiles,indent=2),encoding='utf-8')
print(json.dumps({'fetched':len(fetched),'remote_files':len(tree['tree']),'commit':tree['sha'],'exports':[(x['path'],x['sha256']) for x in exports],'domain_hashes_ok':sum(x['hash_ok'] for x in profiles)},indent=2))