"""Inspect/render SAVED N8 results only. No search, model evaluation or HV recomputation."""
import argparse,csv,hashlib,json,math,sys,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(PROJECT))
from bootstrap import activate
activate()
from figure_canvas import Canvas

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvout(p,rows):
 with p.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def inspect(folder):
 rows=list(csv.DictReader((folder/'searches.csv').open(encoding='utf-8',newline='')));refs=read(folder/'JOB_REFERENCES.json');raw=[];known={}
 def retain(identity,objectives,source,kind):
  if identity in known:
   assert max(abs(a-b) for a,b in zip(known[identity]['objectives'],objectives))<=1e-8
   known[identity]['evidence'].append(dict(source=str(source),kind=kind));return
  known[identity]=dict(physical_identity=identity,objectives=objectives,evidence=[dict(source=str(source),kind=kind)])
 for r in rows:
  p=Path(refs[r['job']]['path']);assert sha(p)==refs[r['job']]['sha256'];item=read(p);result=item['result'];assert hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()==item['result_sha256'];raw.append(result)
  retain(result['initial_identity'],result['initial_objectives'],p,'logged initial complete solution')
  for s in result['archive']:retain(s['physical_identity'],s['objectives'],p,'final per-search nondominated archive')
  if result.get('winner'):s=result['winner'];retain(s['physical_identity'],s['objectives'],p,'scalarization winner')
 exact=read(folder/'exact_finite.json') if (folder/'exact_finite.json').exists() else None;front=read(folder/'front.json');portfolio=read(folder/'portfolio.json');curve=read(folder/'discovery.json');methods={}
 for method in ['cost','history','weighted','epsilon']:
  selected=[r for r in rows if r['method']==method];methods[method]=dict(calls=len(selected),unique_parameters=sorted({float(r['parameter']) for r in selected if r['parameter']}),seeds=sorted({int(r['seed']) for r in selected}),failed=sum(r['feasible_found']!='True' for r in selected))
 counts=Counter()
 for r in raw:counts.update(r['evaluation_counts'])
 archive_ids={s['physical_identity'] for r in raw for s in r['archive']};winner_ids={r['winner']['physical_identity'] for r in raw if r.get('winner')};total_distinct=sum(r['distinct_evaluated'] for r in raw);lower=max(r['distinct_evaluated'] for r in raw);feasible=exact.get('complete_plans') if exact else None
 metrics=dict(case=folder.name,feasible_registered_plans=feasible,proposal_attempts=sum(r['proposals'] for r in raw),proposal_budget_sum=sum(r['proposal_budget'] for r in raw),full_evaluator_requests=counts.get('requests'),score_screenings=sum(r['score_screenings'] for r in raw),global_unique_evaluated='Not retained; no exact cross-job count recoverable',unique_plan_tuple_lower_bound=lower,unique_plan_tuple_upper_bound=min(total_distinct,feasible) if feasible else total_distinct,sum_per_job_distinct_evaluated=total_distinct,retained_portfolio=len(portfolio),union_final_search_archives=len(archive_ids),union_archives_equals_union_winners=archive_ids==winner_ids,final_global_archive=len(front),previously_plotted=len(portfolio),recoverable_logged_physical_solutions=len(known),now_plotted=len(known),exact_nondominated_vectors=len(exact['distinct_front_vectors']) if exact else None,search_calls=len(rows),cache_reused_calls=sum(r['reused']=='True' for r in rows),screening_cap_hits=sum(r['screening_budget_exhausted'] for r in raw),logged_rounds=len(curve['curves']),methods=methods,reference=curve['reference'],discovery_samples=curve['curves'])
 if exact:
  actual=sorted(tuple(round(v,9) for v in r['objectives']) for r in front);certified=sorted(tuple(round(v,9) for v in r['objectives']) for r in exact['distinct_front_vectors']);metrics['final_front_matches_exact']=actual==certified
 return metrics,list(known.values()),front,exact,curve

def render(folder,target,m,known,front,exact,discovery):
 blue='#176b98';grey='#9aa3ad';black='#25313b';white='#ffffff'
 cv=Canvas(1400,1000);left,right,top,bottom=190,1320,180,730
 all_values=[r['objectives'] for r in known]+[r['objectives'] for r in front]+([r['objectives'] for r in exact['distinct_front_vectors']] if exact else [])
 low=[min(v[k] for v in all_values) for k in (0,1)];high=[max(v[k] for v in all_values) for k in (0,1)]
 for k in (0,1):
  span=high[k]-low[k]
  if span<1e-9:span=max(abs(low[k])*.05,1.)
  low[k]=max(0.,low[k]-.15*span);high[k]+=.15*span
 def xy(v):return left+(right-left)*(v[0]-low[0])/(high[0]-low[0]),bottom-(bottom-top)*(v[1]-low[1])/(high[1]-low[1])
 for i in range(6):
  x=left+(right-left)*i/5;y=bottom-(bottom-top)*i/5
  cv.line(x,top,x,bottom,'#e4e8ec',1);cv.line(left,y,right,y,'#e4e8ec',1)
  cv.text(x,bottom+35,f'{low[0]+(high[0]-low[0])*i/5:.5g}',20,'middle');cv.text(left-15,y+7,f'{low[1]+(high[1]-low[1])*i/5:.5g}',20,'end')
 cv.line(left,top,left,bottom,black,1.6);cv.line(left,bottom,right,bottom,black,1.6)
 for r in known:cv.point(*xy(r['objectives']),grey,6)
 if exact:
  for r in exact['distinct_front_vectors']:
   x,y=xy(r['objectives']);cv.point(x,y,black,15,diamond=True);cv.point(x,y,white,11,diamond=True)
 for r in front:cv.point(*xy(r['objectives']),blue,6)
 cv.text(700,42,folder.name,26,'middle');cv.text(700,82,f"Logged recoverable solutions: {len(known)} | final BR front: {len(front)} | exact vectors: {m['exact_nondominated_vectors']}",22,'middle')
 cv.text(700,120,'Finite registered catalogue; markers only, no interpolated front.',21,'middle')
 cv.text(750,800,'Modelled operating cost (EUR)',25,'middle');cv.text(45,460,'Partial historical / model index',23,'middle',rotate=True)
 cv.point(195,850,grey,6);cv.text(215,858,'Recorded initial/archive solutions',21)
 cv.point(755,850,blue,6);cv.text(775,858,'Final BR-CWS/ILS front',21)
 cv.point(195,900,black,13,diamond=True);cv.point(195,900,white,9,diamond=True);cv.text(215,908,'Exact finite-domain reference (coincident markers)',21)
 units=front[0].get('historical_units','See saved front units');cv.text(190,950,'Historical units: '+units,19)
 cv.text(190,982,'Grey points are NOT the full evaluated population. Nodal component remains separate.',18)
 (target/(folder.name+'.svg')).write_text('\n'.join(cv.svg+['</svg>']),encoding='utf-8');cv.image.save(target/(folder.name+'.png'),dpi=(400,400))
 samples=discovery['curves'];chart=Canvas(1400,900);left,right,top,bottom=190,1320,180,650
 ys=[s['hypervolume'] for s in samples];span=max(ys)-min(ys)
 if span<1e-9:span=max(abs(ys[0])*.01,1.)
 lo=min(ys)-.15*span;hi=max(ys)+.15*span;xhi=max(s['proposal_effort'] for s in samples)*1.10
 for i in range(6):
  x=left+(right-left)*i/5;y=bottom-(bottom-top)*i/5;chart.line(x,top,x,bottom,'#e4e8ec');chart.line(left,y,right,y,'#e4e8ec');chart.text(x,bottom+35,f'{xhi*i/5:.5g}',20,'middle');chart.text(left-15,y+7,f'{lo+(hi-lo)*i/5:.7g}',20,'end')
 chart.line(left,top,left,bottom,black,1.6);chart.line(left,bottom,right,bottom,black,1.6)
 for s in samples:
  x=left+(right-left)*s['proposal_effort']/xhi;y=bottom-(bottom-top)*(s['hypervolume']-lo)/(hi-lo);chart.point(x,y,blue,7);chart.text(x,y-22,f"R{s['round']+1}: {s['vectors']} vector(s)",19,'middle')
 chart.text(700,44,folder.name+' - logged discovery',25,'middle');chart.text(700,86,'Round-end samples only; within-round convergence was not saved.',22,'middle')
 chart.text(700,125,'Fixed saved reference: ('+', '.join(f'{v:.8g}' for v in discovery['reference'])+')',20,'middle')
 chart.text(760,740,'Cumulative completed-job proposal attempts',24,'middle');chart.text(45,435,'Hypervolume (within-case units)',22,'middle',rotate=True)
 chart.text(190,805,'Zoomed Y axis. No fabricated origin, intermediate observations or connecting trajectory.',20)
 chart.text(190,850,'Reference is the original prospective upper bound; it has not been changed.',20)
 (target/(folder.name+'-discovery.svg')).write_text('\n'.join(chart.svg+['</svg>']),encoding='utf-8');chart.image.save(target/(folder.name+'-discovery.png'),dpi=(400,400))
 (target/(folder.name+'.json')).write_text(json.dumps(dict(source_case=str(folder),reference_unchanged=discovery['reference'],plot_scope='All recoverable saved initial/archive/winner identities, not all evaluations',plotted_solutions=len(known),final_archived=len(front),exact_vectors=m['exact_nondominated_vectors'],axis_margin_fraction=.15,interpolation=False,discovery_scope='Unchanged round-end logged HV values only'),indent=2)+'\n')
 csvout(target/(folder.name+'-recorded-points.csv'),[dict(physical_identity=r['physical_identity'],cost_eur=r['objectives'][0],historical_value=r['objectives'][1],evidence=json.dumps(r['evidence'])) for r in known])

def main():
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,default=PROJECT/'outputs/N8/consolidation-n8-validation');a=p.parse_args();run=a.run.resolve();target=run/'figures';target.mkdir(exist_ok=True)
 cases=sorted(f for f in run.glob('neighborhoods/*/modes/*/optimization/*') if (f/'SUCCESS.json').exists())
 if not cases:raise RuntimeError('No completed saved cases')
 scientific={str(p):sha(p) for f in cases for p in f.iterdir() if p.is_file()}
 previous=target/'PREVIOUS_FIGURES_BEFORE_DIAGNOSIS.zip'
 if not previous.exists():
  with zipfile.ZipFile(previous,'w',zipfile.ZIP_DEFLATED) as z:
   for f in target.iterdir():
    if f.is_file() and f.suffix in ('.svg','.png','.json'):z.write(f,f.name)
 all_metrics=[]
 for case in cases:
  m,known,front,exact,discovery=inspect(case);render(case,target,m,known,front,exact,discovery);all_metrics.append(m)
 assert all(sha(Path(name))==h for name,h in scientific.items()),'Scientific artifact changed during inspection'
 payload=dict(renderer_sha256=sha(Path(__file__)),scientific_files_unchanged=True,scientific_file_hashes=scientific,cases=all_metrics)
 (target/'DIAGNOSTIC_COUNTS.json').write_text(json.dumps(payload,indent=2)+'\n')
 fields=['case','feasible_registered_plans','proposal_attempts','full_evaluator_requests','score_screenings','unique_plan_tuple_lower_bound','unique_plan_tuple_upper_bound','sum_per_job_distinct_evaluated','retained_portfolio','final_global_archive','previously_plotted','now_plotted','exact_nondominated_vectors','search_calls','cache_reused_calls','screening_cap_hits','logged_rounds']
 csvout(target/'DIAGNOSTIC_COUNTS.csv',[{k:r[k] for k in fields} for r in all_metrics])
 print(json.dumps([{k:r[k] for k in fields} for r in all_metrics],indent=2))
if __name__=='__main__':main()
