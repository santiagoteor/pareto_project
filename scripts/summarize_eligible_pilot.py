"""Consolidate completed N8 receipts without scientific reevaluation."""
import csv,json
from bootstrap import PROJECT
ROOT=PROJECT/'outputs/arc/combined-pilot/combined-pilot-20261202-eligible-v2'
def main():
 rows=[]
 for area in ['B10','B04','B08']:
  for mode in ['driving','cycling','walking']:
   case=ROOT/f'N8/{area}/{mode}';row=dict(neighborhood=area,mode=mode,status='pending')
   def read(name):return json.loads((case/name).read_text(encoding='utf-8'))
   if (case/'COMPLETE.json').exists():
    r=read('COMPLETE.json');x=read('exact.json');s=read('PREPARED.json');front=read('front.json')
    row.update(status='complete',solutions=r['solutions'],heuristic_vectors=r['vectors'],exact_vectors=r['exact_vectors'],optimization_seconds=r['optimization_seconds'],exact_seconds=x['seconds'],preprocessing_seconds=s['preprocessing_seconds'],paths=s['paths'],cost_min=min(z['objectives'][0] for z in front),cost_max=max(z['objectives'][0] for z in front),H_min=min(z['objectives'][1] for z in front),H_max=max(z['objectives'][1] for z in front),all_certified=all(z['historical_evaluation_complete'] for z in front),customers=8,packages=60,seed=101)
    for variant,methods in r['methods'].items():
     for method,stats in methods.items():
      if stats['executed']:row[variant+'_'+method+'_exact_recovered']=stats['exact_vectors_recovered']
   elif (case/'BLOCKED.json').exists():row.update(status='blocked',error=read('BLOCKED.json')['error'])
   elif (case/'jobs').exists():row.update(status='running',completed_jobs=len(list((case/'jobs').glob('*.json'))))
   rows.append(row)
 keys=list(dict.fromkeys(k for r in rows for k in r));dest=ROOT/'SUMMARY.csv';temp=dest.with_suffix('.csv.tmp')
 with temp.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
 temp.replace(dest)
 # Portable SVG export using only the standard library.
 from html import escape
 for row in rows:
  if row['status']!='complete':continue
  case=ROOT/f"N8/{row['neighborhood']}/{row['mode']}";figdir=case/'figures';figdir.mkdir(exist_ok=True)
  exact=json.loads((case/'exact.json').read_text())['front'];series=[('Exacta en dominio adquirido','#30343b','D',exact)]
  for method,marker,color,label in [('weighted_sum','o','#0072B2','Suma ponderada + DP'),('epsilon_constraint','^','#D55E00','Epsilon-restriccion + DP')]:series.append((label,color,marker,json.loads((case/'method-fronts'/('dp-'+method+'.json')).read_text())))
  vectors=[r['objectives'] for _,_,_,data in series for r in data];lo=[min(v[k] for v in vectors) for k in (0,1)];hi=[max(v[k] for v in vectors) for k in (0,1)];sp=[max(hi[k]-lo[k],abs(lo[k])*.02,1e-6) for k in (0,1)]
  def pos(v):return 100+580*(v[0]-lo[0]+sp[0]*.1)/(sp[0]*1.2),365-260*(v[1]-lo[1]+sp[1]*.1)/(sp[1]*1.2)
  svg=['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="500" viewBox="0 0 800 500"><rect width="800" height="470" fill="white"/><g font-family="Arial,sans-serif" font-size="13" fill="#25352e">',f'<text x="100" y="30" font-size="18">N8 | {row["neighborhood"]} | {row["mode"]} | semilla 101</text>','<path d="M100 75V365H710" stroke="#65756a" fill="none"/>','<text x="300" y="416">Coste operativo modelizado (EUR)</text>','<text transform="translate(24 355) rotate(-90)">H combinado (equivalentes de eventos/anio)</text>']
  for k in range(5):
   t=k/4;x=100+580*(t+.1)/1.2;y=365-260*(t+.1)/1.2;svg.extend([f'<text x="{x:.2f}" y="389" text-anchor="middle">{lo[0]+t*sp[0]:.4f}</text>',f'<text x="90" y="{y:.2f}" text-anchor="end">{lo[1]+t*sp[1]:.3f}</text>'])
  for j,(label,color,marker,data) in enumerate(series):
   svg.append(f'<text x="100" y="{440+j*14}" fill="{color}">{escape(label)}</text>')
   for v in {tuple(round(x,9) for x in r['objectives']):r['objectives'] for r in data}.values():
    x,y=pos(v);title=escape(f'{label}: C={v[0]:.14g}; H={v[1]:.14g}');svg.append(f'<g><title>{title}</title>')
    if marker=='D':svg.append(f'<path d="M{x},{y-6}l6,6l-6,6l-6,-6Z" fill="none" stroke="{color}"/>')
    elif marker=='^':svg.append(f'<path d="M{x},{y-4}l4,8h-8Z" fill="{color}"/>')
    else:svg.append(f'<circle cx="{x}" cy="{y}" r="3" fill="{color}"/>')
    svg.append('</g>')
  svg.append('</g></svg>');(figdir/'pareto.svg').write_text(''.join(svg),encoding='utf-8')
 print(json.dumps(rows,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
