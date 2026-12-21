from pathlib import Path
import csv,json,hashlib,collections,math
R=Path(__file__).resolve().parents[3];O=Path(__file__).parent
aliases={'ALLOWANCE_RESULTS.csv':'RESULTADOS_PRESUPUESTOS.csv','FINAL_INVENTORY.csv':'INVENTARIO_DEFINITIVO.csv','PAIRED_COMPARISONS.csv':'COMPARACIONES_EMPAREJADAS.csv','RUN_BASES_AND_METRICS.csv':'RENDIMIENTO_COMPUTACIONAL.csv','SEED_ROBUSTNESS.csv':'ROBUSTEZ_SEMILLAS.csv','EPSILON_ORIGINAL.csv':'ADMISIBILIDAD_EPSILON.csv','EPSILON_SEARCHES.csv':'SUBPROBLEMAS_EPSILON.csv','MODEL_PARAMETERS.csv':'MODEL_PARAMETERS_VERIFIED.csv'}
roots=[R/'docs/scientific-final/source',R/'docs/scientific-final/analysis',R/'deliverables/overleaf-supervisor-review-v2/analysis',R/'paper/vehicles/supplementary/data']
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
def numeq(a,b):
 if a==b:return True
 try:return math.isclose(float(a),float(b),rel_tol=0,abs_tol=0)
 except (ValueError,TypeError):return a.lower()==b.lower()
report=[]
for p in (O/'remote/data').glob('*.csv'):
 if p.name=='CLAIM_TRACEABILITY.csv':continue
 names=[aliases.get(p.name,p.name),p.name];src=next((x for name in [p.name,aliases.get(p.name,p.name)] for root in roots for x in root.rglob(name)),None)
 if not src:report.append(dict(file=p.name,source='',status='NO_SOURCE_MATCH',rows=len(read(p))));continue
 a,b=read(p),read(src);common=[k for k in a[0] if k in b[0]];diff=[]
 # Match rows by strongest available invariant composite key, checking uniqueness.
 choices=[['case','seed','strategy','premium_budget','metric'],['case','seed','job'],['case','seed','q'],['case','seed','strategy'],['case','seed'],['unit','group','test','model_a','model_b'],['unit','group','test','model'],['unit','group','variable'],['unit','group'],['size','strategy','premium_budget','metric'],['mode','strategy'],['case']]
 keys=next((ks for ks in choices if all(k in common for k in ks) and len({tuple(r[k] for k in ks) for r in a})==len(a) and len({tuple(r[k] for k in ks) for r in b})==len(b)),None)
 if p.name=='MODEL_PARAMETERS.csv':
  for r in b:
   r['variable']={'const':'constant','conexion':'connector','calmada':'calmed','oneway':'one_way','carril_bici':'cycling_facility','log_L':'log_length','log_longitud':'log_length','alpha':'dispersion_k','semaforo':'traffic_signal','ramas_4mas':'four_plus_branches'}.get(r['variable'],r['variable'])
 if keys:
  indexed={tuple(r[k] for k in keys):r for r in b};missing=[]
  for i,r in enumerate(a):
   q=indexed.get(tuple(r[k] for k in keys))
   if q is None:missing.append(i);continue
   for k in common:
    if not numeq(r[k],q[k]):diff.append({'row':i,'column':k,'remote':r[k],'source':q[k]})
 else:
  missing=[]
  for i,(r,q) in enumerate(zip(a,b)):
   for k in common:
    if not numeq(r[k],q[k]):diff.append({'row':i,'column':k,'remote':r[k],'source':q[k]})
 report.append(dict(file=p.name,source=str(src.relative_to(R)),rows=len(a),source_rows=len(b),common_columns=len(common),keys=keys,status='MATCH' if len(a)==len(b) and not diff and not missing else 'DIFFERENCES',different_cells=len(diff),missing_rows=missing,examples=diff[:12]))
(O/'TABLE_COMPARISON.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
for r in report:print(r['file'],r['status'],r.get('different_cells',0))