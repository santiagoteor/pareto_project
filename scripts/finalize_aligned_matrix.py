"""Source-aware final index; no science recomputation or manuscript overwrite."""
import csv,json,hashlib,ctypes
from pathlib import Path
from bootstrap import PROJECT
P=PROJECT;O=P/'outputs/arc/aligned-matrix-20261130';O.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if (O/'MANIFEST.json').exists():print('Existing frozen index preserved:',O);return
 me=sha(Path(__file__));meta=read(P/'outputs/arc/alignment-20261130/DRIVE_RECOVERY_PROCESSES.json')
 k=ctypes.WinDLL('kernel32',use_last_error=True);k.OpenProcess.argtypes=[ctypes.c_uint32,ctypes.c_int,ctypes.c_uint32];k.OpenProcess.restype=ctypes.c_void_p;k.WaitForSingleObject.argtypes=[ctypes.c_void_p,ctypes.c_uint32];k.CloseHandle.argtypes=[ctypes.c_void_p]
 for pid in [meta['parent'],meta['continuity']]:
  h=k.OpenProcess(0x00100000,False,pid)
  if h:
   try:k.WaitForSingleObject(h,0xffffffff)
   finally:k.CloseHandle(h)
  elif ctypes.get_last_error()!=87:raise RuntimeError('Cannot verify process exit')
 assert sha(Path(__file__))==me,'Reporting source changed while waiting'
 roots=[P/'outputs/arc/definitive/20261128T125420Z',P/'outputs/arc/definitive/20261128T190431Z',P/'outputs/arc/continuity-20261130/N20',P/'outputs/arc/continuity-20261130/N50'];rows={};lineage=[]
 cfg=read(roots[0]/'config.json');fields=read(roots[0]/'fields_provenance.json')
 expected={(n,b,f.rsplit('-',1)[1],f) for n in cfg['sizes'] for b in cfg['neighborhoods'] for f in fields}
 unfinished=[]
 for i,root in enumerate(roots):
  if not (root/'COMPLETE.json').exists():unfinished.append(str(root));continue
  other=read(root/'config.json')
  for key in ['search','robustness','models','periods','profiles']:assert other[key]==cfg[key],key
  for r in read(root/'summary.json'):
   key=(r['size'],r['neighborhood'],r['mode'],r['field']);folder=root/f"N{r['size']}"/r['neighborhood']/r['mode']/r['field'];assert (folder/'COMPLETE.json').exists() and (folder/'robustness/ADAPTER.json').exists()
   old=rows.get(key);lineage.append(dict(case=list(key),selected_root=str(root),previous_root=old['source_root'] if old else None,reason='Exact full-path certificate amendment; original results retained' if i>1 else 'Original or stationary-OD campaign'))
   rows[key]=dict(size=r['size'],neighborhood=r['neighborhood'],mode=r['mode'],field=r['field'],status='valid' if r['nondominated_solutions'] else 'empty',nondominated_vectors=r['nondominated_vectors'],cost_min_eur=min(r['cost_range']) if r['cost_range'] else None,cost_max_eur=max(r['cost_range']) if r['cost_range'] else None,historical_min=min(r['historical_range']) if r.get('historical_range') else None,historical_max=max(r['historical_range']) if r.get('historical_range') else None,coverage_min=min(r['front_coverage']) if r['front_coverage'] else None,coverage_max=max(r['front_coverage']) if r['front_coverage'] else None,source_root=str(root),config_sha256=sha(root/'config.json'),source_manifest_sha256=sha(root/'sources.json'),pareto_svg=str(folder/'pareto.svg'),bootstrap=str(folder/'robustness/bootstrap.json'))
 missing=sorted(expected-set(rows));data=list(rows.values())
 if data:
  with (O/'CASES.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(sorted(data,key=lambda r:(r['size'],r['neighborhood'],r['mode'],r['field'])))
 result=dict(expected=len(expected),records=len(data),usable=sum(x['status']=='valid' for x in data),missing=missing,unfinished_roots=unfinished,all_records_present=not missing and not unfinished,all_cases_usable=not missing and not unfinished and all(x['status']=='valid' for x in data),lineage=lineage,scientific_recalculation=False,manuscript_changed=False,interpretation='Exploratory fronts conditioned on observed spatial support; original failed and amended results have distinct provenance')
 (O/'MANIFEST.json').write_text(json.dumps(result,indent=2));(O/'README.md').write_text('# Source-aware matrix index\n\nSee MANIFEST.json for exact completeness and case lineage. CASES.csv references original/source-amended results and per-case figures. No historical score, front or manuscript has been recomputed or overwritten. Author review and final scientific synthesis are still required.\n');print(O,result['records'],result['usable'])
if __name__=='__main__':main()
