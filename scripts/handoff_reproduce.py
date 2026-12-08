"""Materialize already archived supplemental tables into a NEW analysis directory.
No fitting, SQLite, routing, optimization, or historical evaluation. Metadata are
preserved transcriptions, not independently reconstructed statistical estimates.
"""
import argparse,csv,hashlib,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def checked(root,name,expected):
 p=root/name
 if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:raise ValueError('Supplemental archive changed: '+name)
 return p
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--analysis',type=Path,required=True);a=p.parse_args();out=a.analysis.resolve()
 if out.is_relative_to(R/'docs/scientific-final') or out==R:raise ValueError('Never overwrite the official analysis')
 if (out/'ARCHIVE_ADDITIONS.json').exists():raise FileExistsError('Archive additions already materialized')
 m=json.loads((R/'docs/handoff-20261208/SUPPLEMENTAL_ARCHIVES.json').read_text());paths={n:checked(R,n,h)for n,h in m.items()}
 budget=out/'RESULTADOS_PRESUPUESTOS.csv'
 with budget.open(encoding='utf-8-sig',newline='')as f:reader=csv.DictReader(f);fields=list(reader.fieldnames);rows=list(reader)
 metrics=json.loads(paths['docs/scientific-final/BUDGET_PHYSICAL_METRICS.json'].read_text(encoding='utf-8-sig'));extra=['distance_m','duration_min','tours','corridor_H','intersection_H','source_sha256']
 for row in rows:
  if row['available']!='True':continue
  k='|'.join(row[n]for n in ['case','seed','strategy','premium_budget']);v=metrics[k]
  if v['physical']!=row['physical']:raise ValueError('Physical selection differs from archived supplemental metrics')
  row.update({name:v[name]for name in extra})
 with budget.open('w',encoding='utf-8-sig',newline='')as f:w=csv.DictWriter(f,fieldnames=fields+[n for n in extra if n not in fields]);w.writeheader();w.writerows(rows)
 for name in ['MODEL_METADATA','MODEL_PARAMETERS','OPERATIONAL_PARAMETERS']:shutil.copy2(paths['docs/scientific-final/analysis/'+name+'.csv'],out/(name+'.csv'))
 eps=json.loads(paths['docs/scientific-final/EPSILON_JOB_EVIDENCE.json'].read_text(encoding='utf-8-sig'))
 with (out/'SUBPROBLEMAS_EPSILON.csv').open('w',encoding='utf-8-sig',newline='')as f:w=csv.DictWriter(f,fieldnames=list(eps[0]));w.writeheader();w.writerows(eps)
 (out/'ARCHIVE_ADDITIONS.json').write_text(json.dumps(dict(source_hashes=m,statistical_metadata='copied validated archived transcriptions; no statistical refit',budget_rows=len(rows),epsilon_jobs=len(eps)),indent=2),encoding='utf-8');print(out)
if __name__=='__main__':main()
