"""Progressive read-only scientific analysis of sealed arc cases."""
import os,json,csv,hashlib
from pathlib import Path
P=Path(__file__).resolve().parents[1];root=P/'outputs/arc/definitive/20261128T125420Z';out=P/'outputs/arc/article-progress-20261129';out.mkdir(exist_ok=True);os.environ['MPLCONFIGDIR']=str(out/'mpl')
from bootstrap import activate
activate()
from figures import Figure

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if (out/'SUMMARY.json').exists():raise FileExistsError('Frozen diagnostic already exists; preserve it and select a new output location')
 rows=[];trace=[];summary=read(root/'summary.json');lookup={}
 for case in summary:
  n,b,m,f=case['size'],case['neighborhood'],case['mode'],case['field'];folder=root/f'N{n}'/b/m/f
  if not (folder/'COMPLETE.json').exists():continue
  front=read(folder/'front.json');cheap=min(front,key=lambda r:(r['objectives'][0],r['objectives'][1]));low=min(front,key=lambda r:(r['objectives'][1],r['objectives'][0]));ch,lh=cheap['objectives'][1],low['objectives'][1]
  row=dict(size=n,neighborhood=b,mode=m,field=f,vectors=case['nondominated_vectors'],retained=case['unique_evaluated_solutions'],cost_min=cheap['objectives'][0],cost_at_min_H=low['objectives'][0],premium_eur=low['objectives'][0]-cheap['objectives'][0],H_at_min_cost=ch,H_min=lh,H_reduction_pct=100*(ch-lh)/ch if ch>0 else None,support_at_min_cost=cheap['coverage'],support_at_min_H=low['coverage'],unknown_m_at_min_cost=cheap['unknown_m'],unknown_m_at_min_H=low['unknown_m'],distance_m_at_min_cost=cheap['distance_m'],distance_m_at_min_H=low['distance_m'],duration_min_at_min_cost=cheap['duration_min'],duration_min_at_min_H=low['duration_min'],native_seconds=case['native_calls_seconds'],jobs_at_cap=case.get('native_jobs_reaching_iteration_cap'),jobs_improving_at_cap=case.get('native_jobs_improving_at_cap'),robustness_complete=(folder/'robustness/ADAPTER.json').exists(),source_identity=read(folder/'COMPLETE.json')['source_identity'])
  rows.append(row);lookup[n,b,m,f]=(folder,front);trace.append({'field':f,'size':n,'neighborhood':b,'source':str(folder),'front_sha256':sha(folder/'front.json'),'complete_sha256':sha(folder/'COMPLETE.json')})
 with (out/'ENDPOINTS.csv').open('w',newline='',encoding='utf-8') as fp:
  w=csv.DictWriter(fp,list(rows[0]));w.writeheader();w.writerows(rows)
 (out/'ENDPOINTS.json').write_text(json.dumps(rows,indent=2),encoding='utf-8');(out/'SOURCES.json').write_text(json.dumps(trace,indent=2),encoding='utf-8')
 font=__import__('figure_canvas').Canvas(1800,1).font_path
 fig=Figure(1800,1550,'N8 observed2024-2025: exploratory fronts conditioned on spatial support');fig.font=font
 names={'B10':'Sant Antoni','B04':'Ribera','B08':'Antiga Esquerra'}
 for bi,b in enumerate(['B10','B04','B08']):
  for mi,m in enumerate(['driving','cycling','walking']):
   left=90+mi*600;top=130+bi*460;w=440;h=300;fig.text(left,top-28,names[b]+' / '+m,23);entry=lookup.get((8,b,m,'2024-2025-observed-'+m))
   if not entry:fig.text(left+90,top+150,'Pending: no result plotted',20);continue
   folder,front=entry;allrows=[r for r in read(folder/'evaluated.json') if r['feasible']];ids={r['id'] for r in front};dom=[r for r in allrows if r['id'] not in ids];vectors=[]
   for r in sorted(front,key=lambda r:r['objectives']):
    v=r['objectives']
    if not any(abs(v[0]-q[0])<=1e-9 and abs(v[1]-q[1])<=1e-9 for q in vectors):vectors.append(v)
   xs=[r['objectives'][0] for r in allrows];ys=[r['objectives'][1] for r in allrows];lo=[min(xs),min(ys)];hi=[max(xs),max(ys)]
   for j in [0,1]:
    d=max(hi[j]-lo[j],abs(hi[j])*.04,.001);lo[j]-=.12*d;hi[j]+=.12*d
   xy=lambda v:(left+w*(v[0]-lo[0])/(hi[0]-lo[0]),top+h-h*(v[1]-lo[1])/(hi[1]-lo[1]))
   fig.line([(left,top),(left,top+h),(left+w,top+h)],'#222',2)
   for t in range(4):
    fig.text(left+w*t/3-15,top+h+27,f'{lo[0]+(hi[0]-lo[0])*t/3:.4g}',17);fig.text(left-75,top+h-h*t/3+5,f'{lo[1]+(hi[1]-lo[1])*t/3:.3g}',17)
   for r in dom:fig.circle(*xy(r['objectives']),2,'#bbbbbb')
   fig.line([xy(v) for v in vectors],'#c62828',1)
   for v in vectors:fig.circle(*xy(v),4,'#c62828')
   fig.text(left+50,top+h+58,'Operating cost (EUR)',20);fig.text(left,top-5,'Partial historical index (events/year)',16)
 fig.text(55,1515,'Grey: retained dominated solutions. Red: nondominated vectors. Lines are visual guides only. Pending cells are not zero.',19)
 fig.save(out,'F_ARC_PARETO')
 fig=Figure(1800,650,'Observed2024-2025: valid linear support at the two objective endpoints');fig.font=font
 selected=[r for r in rows if r['size']==8 and r['field'].startswith('2024-2025-observed')];slot=160
 for i,r in enumerate(selected):
  x=90+i*slot
  for k,(val,color) in enumerate([(r['support_at_min_cost'],'#607d8b'),(r['support_at_min_H'],'#c62828')]):
   fig.rect(x+k*55,490-360*val,45,360*val,color);fig.text(x+k*55,480-360*val,f'{100*val:.1f}',16)
  fig.text(x,525,r['neighborhood'],18);fig.text(x,550,r['mode'],17)
 fig.text(65,600,'Blue-grey: minimum cost. Red: minimum partial index. Labels: percentage of reported route length with valid linear support.',19);fig.save(out,'F_ARC_SUPPORT')
 notes={'completed_search_cases':len(rows),'completed_robustness_cases':sum(r['robustness_complete'] for r in rows),'cases_with_positive_premium':sum(r['premium_eur']>1e-9 for r in rows),'cases_with_min_H_lower_support':sum(r['support_at_min_H']<r['support_at_min_cost']-1e-9 for r in rows),'max_premium_eur':max(r['premium_eur'] for r in rows),'cases_with_late_cap_improvement':sum(bool(r['jobs_improving_at_cap']) for r in rows),'scope':'Progress snapshot; never a complete matrix or safety ranking'}
 (out/'SUMMARY.json').write_text(json.dumps(notes,indent=2),encoding='utf-8');print(json.dumps(notes))
if __name__=='__main__':main()
