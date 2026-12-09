"""Read-only transfer audit. Writes only a new report directory; never runs a solver."""
import argparse,csv,gzip,hashlib,json,math,re,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def csvout(p,rows):
 rows=list(rows)
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--out',type=Path,required=True);p.add_argument('--verify-prepared',action='store_true');p.add_argument('--verify-sealed',action='store_true');a=p.parse_args();r=a.root.resolve();out=a.out.resolve()
 if (out/'AUDIT.json').exists():raise FileExistsError('Use a new report folder; do not overwrite a completed audit')
 out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();checks={};hashes={}
 def checkfile(path,expected=None):
  q=r/Path(path.replace('\\','/'));exists=q.is_file();h=hashes.get(q)
  if exists and h is None:h=hashes[q]=sha(q)
  return {'path':path,'available':exists,'bytes':q.stat().st_size if exists else None,'sha256':h,'expected':expected,'match':exists and (not expected or h==expected)}
 try:names=subprocess.check_output(['git','ls-files'],cwd=r).decode('utf-8').splitlines()
 except (OSError,subprocess.CalledProcessError):names=[p.relative_to(r).as_posix() for folder in ('src','experiments','configs','scripts','tests','resources','paper') for p in (r/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
 source=[];paths=[]
 for name in names:
  q=r/name
  if q.suffix not in ('.py','.json','.md','.txt','.toml','.yml','.tex','.bib','.ps1','.ipynb','.js','.html','.css') or not q.is_file():continue
  if name.startswith(('src/','experiments/','configs/','scripts/','tests/','resources/','paper/','rates/','notebooks/','research-explorer/')) or '/' not in name:
   source.append(dict(role=name.split('/')[0] if '/' in name else 'root',**checkfile(name)))
   if q.suffix in ('.py','.json','.ps1','.toml','.txt'):
    for i,line in enumerate(q.read_text(encoding='utf-8-sig',errors='replace').splitlines(),1):
     for m in re.finditer(r'(?<![A-Za-z])[A-Za-z]:[\\/][^\"\'\r\n<>|]*',line):paths.append(dict(file=name,line=i,local_path=m.group(0)[:220],classification='provenance/default/test path; review consumer before relocating'))
 csvout(out/'SOURCES.csv',source);csvout(out/'LOCAL_PATHS.csv',paths)
 prepared=[];domains=[]
 for f in sorted((r/'configs/final-prepared').glob('*.json')):
  c=read(f);files=c['prepared']['files'];rows=[]
  for role,item in files.items():
   rel=item['path'].replace('\\','/');q=r/rel;row=dict(case=c['case'],role=role,path=rel,expected_sha256=item['sha256'],available=q.is_file(),bytes=q.stat().st_size if q.is_file() else None)
   if a.verify_prepared:row.update(actual_sha256=checkfile(rel,item['sha256'])['sha256'],match=checkfile(rel,item['sha256'])['match'])
   prepared.append(row);rows.append(row)
  domains.append(dict(case=c['case'],mode=c['mode'],config=f.relative_to(r).as_posix(),config_sha256=sha(f),optimization_seeds=json.dumps(c['optimization_seeds']),preliminary_seed=c.get('preliminary_seed'),python_hash_seed=c.get('python_hash_seed'),iterations=c['iterations'],patience=c['patience'],method_plan_budget=c['method_plan_budget'],weights=json.dumps(c['weights']),epsilon_jobs=json.dumps(c['fixed_epsilon_jobs']),input_files_available=all(x['available'] for x in rows)))
 csvout(out/'DOMAINS.csv',domains);csvout(out/'PREPARED_INPUTS.csv',prepared)
 campaigns=[]
 for parent in ('outputs','outputs/arc','research/experiment/biobjective/runs','research/runtime-snapshots'):
  for d in sorted((r/parent).iterdir()) if (r/parent).exists() else []:
   if d.is_dir():campaigns.append(dict(path=d.relative_to(r).as_posix(),role='historical evidence, not automatically a valid completed campaign',top_level_status_files=';'.join(p.name for p in d.iterdir() if p.is_file() and p.suffix in ('.json','.csv','.md'))))
 csvout(out/'CAMPAIGN_DIRECTORIES.csv',campaigns)
 m=read(r/'docs/scientific-final/SOURCE_MANIFEST.json');comp=r/'docs/scientific-final/evidence.json.gz';raw=gzip.decompress(comp.read_bytes());checks['compact_compressed_sha256']=sha(comp)==m['compressed_evidence_sha256'];checks['compact_content_sha256']=hashlib.sha256(raw).hexdigest()==m['evidence_sha256'];e=json.loads(raw);del raw
 assert all(checks.values()),checks
 cells=e['cells'];checks['27_domains']=len(e['domains'])==27;checks['135_unique_case_seed']=len(cells)==135 and len({(c['case'],c['seed'])for c in cells})==135;checks['five_seeds']=set(c['seed']for c in cells)=={101,202,303,404,505}
 counts={};epsilon=[]
 for cell in cells:
  for method,rows in cell['fronts'].items():
   if method not in ('A','B','C','weighted_sum','epsilon_constraint'):continue
   for row in rows:
    assert len(row['objectives'])==2 and all(math.isfinite(v) and v>=0 for v in row['objectives']), (cell['case'],method,row['id'])
   counts[method]=counts.get(method,0)+len(rows)
 # The archived exporter records each individual target and its actual admitted front.
 epsfile=r/'docs/publication-20261208/EPSILON_ORIGINAL.csv'
 if epsfile.exists():
  with epsfile.open(encoding='utf-8-sig')as f:epsilon=list(csv.DictReader(f))
  csvout(out/'EPSILON_ORIGINAL.csv',epsilon)
 sources=[]
 for item in m['sources']:
  q=r/Path(item['path'].replace('\\','/'));row=dict(item,available=q.is_file(),size_match=q.is_file()and q.stat().st_size==item['bytes'])
  if a.verify_sealed:row.update(actual_sha256=checkfile(item['path'],item['sha256'])['sha256'],hash_match=checkfile(item['path'],item['sha256'])['match'])
  sources.append(row)
 csvout(out/'SEALED_SOURCES.csv',sources)
 distribution=read(r/'docs/scientific-final/DISTRIBUTION_REQUIREMENTS.json');dbs=[dict(path=k,bytes=v['bytes'],available=(r/k).is_file(),sha256_not_recomputed=True)for k,v in distribution['physical_archives'].items()];csvout(out/'CERTIFICATE_DATABASES.csv',dbs)
 result=dict(source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=r).decode().strip() if (r/'.git').exists()else None,checks=checks,domains=len(domains),prepared_unique_files=len({p['path']for p in prepared}),prepared_hashes_checked=a.verify_prepared,prepared_failures=[p for p in prepared if not p.get('match',p['available'])],sealed_sources=len(sources),sealed_hashes_checked=a.verify_sealed,sealed_failures=[p for p in sources if not p.get('hash_match',p['size_match'])],certificate_databases=len(dbs),certificate_database_bytes=sum(p['bytes']for p in dbs),database_bytes_not_hashed_or_recertified=True,archived_physical_references_by_method=counts,campaign_directories=len(campaigns),canonical_source_files=len(source),local_path_occurrences=len(paths),elapsed_seconds=time.perf_counter()-start)
 (out/'AUDIT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items()if k not in ('prepared_failures','sealed_failures')}));return 0 if all(checks.values()) and not result['prepared_failures'] and not result['sealed_failures']else 2
if __name__=='__main__':raise SystemExit(main())
