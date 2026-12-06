"""Read certified physical metrics for existing budget selections; no evaluation."""
import csv,json,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.reporting.final_analysis import DEFAULT,read,save,digest

def main():
 closure=read(ROOT/'docs/others/scientific-campaign-final/logical-od-recovery-20261206/CONSOLIDATED_COMPLETION.json')
 cells={(r['case'],str(r['seed'])):r for r in closure['cases']};out={};connections={}
 with (DEFAULT/'analysis/RESULTADOS_PRESUPUESTOS.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
 try:
  for r in rows:
   if r['available']!='True':continue
   source=cells[r['case'],r['seed']];file=ROOT/source['artifact']
   if digest(file)!=source['sha256']:raise ValueError('Changed sealed completion')
   done=read(file);cache=done['cache']
   if cache not in connections:connections[cache]=sqlite3.connect(Path(cache).resolve().as_uri()+'?mode=ro',uri=True)
   found=connections[cache].execute('SELECT row_json FROM solutions WHERE physical=?',(r['physical'],)).fetchone()
   if found is None:raise ValueError('Missing certified physical witness')
   p=json.loads(found[0])
   if max(abs(float(r[k])-p['objectives'][i]) for i,k in enumerate(('C','H')))>1e-8:raise ValueError('Physical/objective discrepancy')
   key='|'.join(r[k] for k in ('case','seed','strategy','premium_budget'))
   out[key]=dict(distance_m=p['distance_m'],duration_min=p['duration_min'],tours=len(p['tours']),corridor_H=p['historical_linear'],intersection_H=p['historical_nodal'],physical=r['physical'],source_sha256=source['sha256'])
 finally:
  for db in connections.values():db.close()
 save(DEFAULT/'BUDGET_PHYSICAL_METRICS.json',out)
 print(len(out))
if __name__=='__main__':main()
