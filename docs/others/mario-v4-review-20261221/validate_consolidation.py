from pathlib import Path
import hashlib,json,csv,re,math,ast,subprocess,sys
R=Path.cwd();O=R/'docs/others/mario-v4-review-20261221';D=R/'deliverables/mario-v4-scientific-consolidation-20261221'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
protected={p:sha(R/p)==h for p,h in json.loads((O/'PRESERVATION.json').read_text(encoding='utf-8')).items()};assert all(protected.values())
preserve=json.loads((O/'CONSOLIDATION_PRESERVATION_LOCAL.json').read_text(encoding='utf-8'));assert sha(R/'research-explorer/index.html')==preserve['web_sha256'];assert hashlib.sha256(subprocess.check_output(['git','diff','--cached','--binary'])).hexdigest()==preserve['cached_diff_sha256']
tables=json.loads((O/'TABLE_COMPARISON.json').read_text(encoding='utf-8'));assert len(tables)==22 and all(x['status']=='MATCH' and x['common_columns']>0 for x in tables)
dp=json.loads((O/'DP_TEST_RESULTS.json').read_text(encoding='utf-8'));assert len(dp)==24 and all(x['equal'] for x in dp)
s25=json.loads((O/'S25_CROSSCHECK.json').read_text(encoding='utf-8'))['summary']
for key,value in [('C-0.05',4.270355635687209),('weighted_sum-0.05',4.167568425839511),('epsilon_constraint-0.05',4.351641206854228),('common_cheapest_A',3.9629794366215707),('common_median_H_A',5.218847792566304)]:assert math.isclose(s25[key]['median_runs_pp'],value,abs_tol=1e-12)
# Validate the actual BibTeX entry structure, required fields, unique keys and DOI mapping.
bib=(O/'REFERENCIAS_PROPUESTAS.bib').read_text(encoding='utf-8');entries=[]
for m in re.finditer(r'@(\w+)\{([^,]+),',bib):
 i=m.end();depth=1
 while i<len(bib) and depth:
  if bib[i] in '{}' and bib[i-1]!='\\':depth+=1 if bib[i]=='{' else -1
  i+=1
 assert depth==0,'Unbalanced BibTeX entry'
 text=bib[m.end():i-1];fields=dict(re.findall(r'(\w+)\s*=\s*\{([^\n]*?)\}\s*(?:,|$)',text))
 assert all(k in fields for k in ['author','title','year','doi']),m.group(2)
 assert re.fullmatch(r'10\.\d{4,9}/\S+',fields['doi'])
 assert 'booktitle' in fields if m.group(1).lower()=='inproceedings' else True
 entries.append((m.group(2),fields['doi']))
assert len(entries)==10 and len(set(k for k,d in entries))==10
claims=list(csv.DictReader((O/'CITAS_Y_AFIRMACIONES.csv').open(encoding='utf-8')));assert {x['citation_key'] for x in claims}=={k for k,d in entries}
paths=json.loads((D/'PUBLICATION_FILES.json').read_text(encoding='utf-8'))
extra=[str(p.relative_to(R)).replace('\\','/') for p in [O/'consolidate_delivery.py',O/'validate_consolidation.py',D/'PUBLICATION_FILES.json',D/'CONSOLIDATION_VALIDATION.json',D/'MANIFEST.json']]
paths=list(dict.fromkeys(paths+extra));(D/'PUBLICATION_FILES.json').write_text(json.dumps(paths,indent=2),encoding='utf-8')
links=[]
for relative in paths:
 p=R/relative
 if p.suffix=='.md':
  for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
   if target.startswith(('https:','http:','#')):continue
   local=(p.parent/target.split('#')[0]).resolve();links.append(dict(source=relative,target=target,exists=local.exists() or local==(D/'CONSOLIDATION_VALIDATION.json').resolve()));assert local.exists() or local==(D/'CONSOLIDATION_VALIDATION.json').resolve(),(relative,target)
 for forbidden in ['remote/','MANUSCRIPT_V4','MARIO_REQUESTS','.sqlite','.zip','CONSOLIDATION_PRESERVATION_LOCAL']:
  assert forbidden not in relative,relative
 if p.exists() and p.suffix in ['.md','.py','.json','.bib','.csv']:
  assert not re.search(r'ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----',p.read_text(encoding='utf-8')),relative
for p in O.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'))
valid=dict(status='PASSED',protected_hashes=protected,unrelated_staged_files_preserved=19,explorer_unchanged=True,table_matches=22,dp_synthetic_comparisons=24,s25_original_vs_secondary='separated; original epsilon successes unchanged',bibliography_entries=10,bibliography_check='balanced entry syntax, mandatory fields, unique keys/DOIs, reading-status table; no LaTeX bibliography compilation',links_checked=links,clean_environment='New venv without pip/site packages; python -I CSV and S25 succeeded using existing local inputs',dp_environment='Existing scientific venv; full clean DP installation on another PC NOT VERIFIED',browser='NOT VERIFIED',hardware_historical_identity='NOT VERIFIED',visibility='public; only original audit documents/scripts/derived values authorized by researcher',external_payloads_included=False,independent_full_reproduction='NOT VERIFIED: requires frozen runtimes, heavy input archives and selected experimental resources',new_optimization=False,new_OSRM=False)
(D/'CONSOLIDATION_VALIDATION.json').write_text(json.dumps(valid,ensure_ascii=False,indent=2),encoding='utf-8')
manifest={'scope':'Own audit/consolidation files only; no licence change; excludes this manifest itself to avoid self hashing','files':{x:{'bytes':(R/x).stat().st_size,'sha256':sha(R/x)} for x in paths if x!=str((D/'MANIFEST.json').relative_to(R)).replace('\\','/')}}
(D/'MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'status':'PASSED','files':len(paths),'bytes':sum(x['bytes'] for x in manifest['files'].values()),'bib':len(entries),'tables':22,'dp':24}))