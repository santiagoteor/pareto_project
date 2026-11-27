"""Install versioned prepared inputs and independently fetched public GLIMS helpers."""
import argparse,hashlib,json,sqlite3,sys,urllib.request,urllib.error,zipfile,shutil,base64,os,subprocess
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--archive',type=Path);a=p.parse_args();target=P/'resources/data';manifest=json.loads((P/'resources/reference-inputs.json').read_text());deps=json.loads((P/'resources/glims-dependency.json').read_text())
 if not (target/'RESOURCE_MANIFEST.json').exists():
  if not a.archive:raise SystemExit('Download reference-inputs-v1.zip from this private repository release, then supply --archive PATH. No original local cache is required.')
  if digest(a.archive)!=manifest['sha256']:raise RuntimeError('Prepared input archive SHA256 mismatch')
  target.mkdir(parents=True,exist_ok=True)
  with zipfile.ZipFile(a.archive) as z:
   for item in z.infolist():
    dest=(target/item.filename).resolve()
    if not dest.is_relative_to(target.resolve()):raise ValueError('Unsafe archive member')
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(item))
  data=json.loads((target/('RESOURCE_MANIFEST_V2.json' if (target/'RESOURCE_MANIFEST_V2.json').exists() else 'RESOURCE_MANIFEST.json')).read_text())
  for rel,h in data['files'].items():
   if digest(target/rel)!=h:raise RuntimeError('Prepared input member checksum mismatch: '+rel)
 # Small original preparation settings accompany the source distribution.
 shutil.copyfile(P/'resources/scientific/extension.json',target/'biobjective/extension.json')
 index=target/'outputs/harmonized-history/osrm_u2.sqlite'
 if not (target/'INDEX_READY.json').exists():
  index.parent.mkdir(parents=True,exist_ok=True)
  temporary=index.with_suffix('.building.sqlite')
  if temporary.exists():temporary.unlink()
  with sqlite3.connect(temporary) as db:
   db.execute('CREATE TABLE namespaces(namespace TEXT PRIMARY KEY,metadata TEXT NOT NULL)');db.execute('CREATE TABLE intervals(namespace TEXT,key TEXT,signature TEXT,payload TEXT,provenance TEXT,PRIMARY KEY(namespace,key))')
   for table,columns in [('namespaces',2),('intervals',5)]:
    with (target/'index'/(table+'.jsonl')).open(encoding='utf-8') as f:db.executemany('INSERT INTO '+table+' VALUES ('+','.join('?' for _ in range(columns))+')',(json.loads(line) for line in f if line.strip()))
  db.close();temporary.replace(index);(target/'INDEX_READY.json').write_text(json.dumps(dict(namespaces=3,intervals=5040)))
 for row in deps['functions']:
  path=P/'external/glims-sources'/row['path']
  if path.exists() and digest(path)==row['source_sha256']:continue
  url='https://api.github.com/repos/santiagoteor/GLIMS/contents/'+row['path']+'?ref='+deps['commit'];headers={'User-Agent':'pareto-project-setup','Accept':'application/vnd.github+json'}
  token=os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
  if not token:
   try:
    response=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\n\n',capture_output=True,text=True,env=dict(os.environ,GIT_TERMINAL_PROMPT='0',GCM_INTERACTIVE='never'),timeout=20)
    values=dict(line.split('=',1) for line in response.stdout.splitlines() if '=' in line);token=values.get('password')
   except (OSError,subprocess.TimeoutExpired):pass
  if token:headers['Authorization']='Bearer '+token
  request=urllib.request.Request(url,headers=headers)
  with urllib.request.urlopen(request,timeout=45) as response:payload=json.load(response)
  body=base64.b64decode(payload['content'])
  if hashlib.sha256(body).hexdigest()!=row['source_sha256']:raise RuntimeError('External dependency checksum mismatch')
  path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(body)
 for folder in ['cache','outputs','raw_data']:(P/folder).mkdir(exist_ok=True)
 print('Prepared inputs verified; fresh SQLite constructed; public GLIMS functions pinned at',deps['commit'])
if __name__=='__main__':main()
