"""Read sealed reports only; never evaluates solutions or rewrites source runs."""
import csv,hashlib,json,shutil
from pathlib import Path
from datetime import datetime,timezone
P=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 parent=P/'outputs/arc/definitive/20261128T125420Z';log=P/'outputs/arc/zero-od/queue.stdout.log';roots=[parent]
 if log.exists():
  for line in log.read_text(encoding='utf-8',errors='replace').splitlines():
   if line.startswith('Output directory: '):
    root=Path(line.split(': ',1)[1])
    if root not in roots:roots.append(root)
 out=P/'outputs/arc'/('final-report-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));out.mkdir();fig=out/'FIGURES';fig.mkdir();rows=[];trace=[]
 cfg=read(parent/'config.json');fields=read(parent/'fields_provenance.json');expected={(n,b,label.rsplit('-',1)[1],label) for n in cfg['sizes'] for b in cfg['neighborhoods'] for label in fields};found=set()
 for root in roots:
  rcfg=read(root/'config.json')
  assert all(rcfg[k]==cfg[k] for k in ['search','robustness','acquisition_preferences']),'Scientific configurations differ'
  for row in read(root/'summary.json') if (root/'summary.json').exists() else []:
   key=(row['size'],row['neighborhood'],row['mode'],row['field']);found.add(key);folder=root/f'N{key[0]}'/key[1]/key[2]/key[3];row=dict(row,source_root=str(root));rows.append(row)
   for name in ['pareto.svg','discovery.svg']:
    src=folder/name
    if src.exists():
     dest=fig/('_'.join(map(str,key))+'_'+name);shutil.copy2(src,dest);trace.append({'source':str(src),'source_sha256':sha(src),'publication_figure':str(dest),'run_sources_sha256':sha(root/'sources.json'),'config_sha256':sha(root/'config.json')})
 keys=sorted(set().union(*(r.keys() for r in rows))) if rows else ['source_root']
 with (out/'summary.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,keys);w.writeheader();w.writerows({k:json.dumps(v) if isinstance(v,(list,dict)) else v for k,v in r.items()} for r in rows)
 missing=sorted(expected-found);complete=not missing and all((r/'COMPLETE.json').exists() for r in roots) and len(roots)==2
 empty=[{k:r[k] for k in ['size','neighborhood','mode','field']} for r in rows if not r.get('nondominated_solutions')]
 status={'all_expected_execution_records_present':complete,'all_cases_have_feasible_portfolios':complete and not empty,'empty_cases':empty,'complete_matrix_semantics':'Legacy field counts records, not feasibility', 'complete_matrix':complete,'rows':len(rows),'expected_cases':len(expected),'missing_cases':missing,'source_roots':list(map(str,roots)),'figure_traceability':trace,'scientific_recalculation':False}
 (out/'MANIFEST.json').write_text(json.dumps(status,indent=2),encoding='utf-8')
 lines=['# Arc study consolidated results','',f'All expected execution records present: {complete}. Available {len(rows)} of {len(expected)} admitted field cases; {len(empty)} have no feasible retained portfolio. Record completeness does not certify a usable comparison matrix. Missing and empty cases are listed in MANIFEST.json.','', '|N|Neighborhood|Mode|Field|Vectors|Cost EUR range|Partial H range|','|---:|---|---|---|---:|---|---|']
 for r in rows:lines.append(f"|{r['size']}|{r['neighborhood']}|{r['mode']}|{r['field']}|{r['nondominated_vectors']}|{r['cost_range']}|{r.get('historical_range')}|")
 lines+=['','Exploratory fronts conditioned on partial spatial support. Nodal terms stay separate; unknown support is not zero. No global optimality or algorithm-superiority claim. Raw runs and their checkpoints remain unchanged.']
 (out/'summary.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');(P/'outputs/arc/zero-od/FINAL_REPORT.json').write_text(json.dumps({'output':str(out),'complete_matrix':complete,'all_cases_have_feasible_portfolios':complete and not empty,'empty_case_count':len(empty)}),encoding='utf-8');print(out,flush=True)
if __name__=='__main__':main()
