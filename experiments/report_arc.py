"""Read saved arc results only: independent coefficient check and compact scientific report."""
import argparse,csv,html,json,re,shutil
from pathlib import Path
from datetime import datetime,timezone
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save,sha
from extension_projection import distinct_vectors
def step_plot(path,curves):
 if not curves:return
 xs=[r['evaluation_calls'] for r in curves];ys=[r['hypervolume'] for r in curves]
 dx=max(1,max(xs)-min(xs));dy=max(max(ys)-min(ys),abs(max(ys))*.002,1e-8)
 lo=min(ys)-dy*.1;hi=max(ys)+dy*.1
 xy=lambda x,y:(90+700*(x-min(xs))/dx,470-350*(y-lo)/(hi-lo))
 commands=[]
 for i,(x,y) in enumerate(zip(xs,ys)):
  a,b=xy(x,y);commands.append(('M' if i==0 else 'H')+str(a)+((','+str(b)) if i==0 else ' V'+str(b)))
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="570"><rect width="900" height="570" fill="white"/><g font-family="sans-serif"><text x="60" y="40">Observed hypervolume discovery (fixed case reference)</text><path d="M90,120V470H790" fill="none" stroke="black"/><path d="{" ".join(commands)}" fill="none" stroke="#c62828"/><text x="90" y="500">{min(xs)} evaluations</text><text x="650" y="500">{max(xs)} evaluations</text><text x="90" y="540">Actual samples only; repeats counted; no fabricated origin or convergence claim.</text><text x="20" y="120">{hi:.6g}</text><text x="20" y="470">{lo:.6g}</text></g></svg>'
 path.write_text(svg,encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--runs',nargs='+',required=True);a=ap.parse_args()
 dest=PROJECT/'outputs/arc/reports'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');dest.mkdir(parents=True,exist_ok=False);fig=dest/'figures';fig.mkdir()
 rows=[];sources=[];allchecks=[];fit_cache={};path_coefficients=[]
 for argument in a.runs:
  root=Path(argument);receipt=read(root/'COMPLETE.json')
  if not receipt.get('passed'):raise ValueError('Uncompleted run')
  size=receipt['size'];cats=read(root/'catalogue_summary.json');prov=read(root/'fields_provenance.json');summary=read(root/'summary.json');sources.append({'run':str(root),'receipt_sha256':sha(root/'COMPLETE.json'),'source_snapshot_sha256':sha(root/'sources.zip')})
  for s in summary:
   folder=root/s['field'];front=read(folder/'front.json');evaluated=read(folder/'evaluated.json');jobs=read(folder/'search_jobs.json');discovery=read(folder/'convergence.json');catalogue=read(root/(s['mode']+'_catalogue.json'));meta=next(c for c in cats if c['mode']==s['mode'])
   fit=prov[s['field']]
   if 'file' not in fit:raise ValueError('Reference reconstruction required; no silent field approximation')
   if fit['file'] not in fit_cache:
    if sha(fit['file'])!=fit['sha256']:raise ValueError('Fitted source changed')
    f=read(fit['file']);fit_cache[fit['file']]=dict(zip(f['unit_ids'],f['rates']))
   rates=fit_cache[fit['file']]
   for pid,path in catalogue['paths'].items():
    coefficient=sum(length/1000*rates[u] for u,length in path['unit_lengths_m'].items())
    path_coefficients.append({'run':root.name,'size':size,'field':s['field'],'mode':s['mode'],'path_id':pid,'origin':path['origin'],'destination':path['destination'],'distance_m':path['distance_m'],'travel_duration_s':path['duration_s'],'travel_cost_eur':path['travel_cost_eur'],'partial_historical_coefficient':coefficient,'valid_linear_m':path['valid_linear_m'],'unknown_m':path['unknown_m'],'intersection_m':path['intersection_m'],'invalid_denominator_m':path['invalid_denominator_m'],'zero_on_supported_part_only':s['field'].split('-')[2]=='observed' and coefficient==0 and path['valid_linear_m']>0,'body_file':path['body_file'],'support_file':path['support_file'],'units':fit.get('units')})
   for solution in front:
    expected=sum(length/1000*rates[u] for tour in solution['tours'] for pid in tour['path_ids'] for u,length in catalogue['paths'][pid]['unit_lengths_m'].items())
    if abs(expected-solution['objectives'][1])>1e-8:raise ValueError('Historical objective/path coefficient mismatch')
    if not(solution['feasible'] and solution['glims_cost_validated'] and solution['physical_paths_preserved']):raise ValueError('Unvalidated front')
    allchecks.append({'run':str(root),'field':s['field'],'solution':solution['id'],'historical_aggregation_residual':expected-solution['objectives'][1],'operational_cost_check':True,'selected_paths_preserved':True})
   feasible=[r for r in evaluated if r['feasible']];label=f"N{size}_{root.name}_{s['field']}"
   shutil.copy2(folder/'pareto.svg',fig/(label+'_pareto.svg'));step_plot(fig/(label+'_convergence.svg'),discovery['curves'])
   ranges=lambda field:[min(r[field] for r in front),max(r[field] for r in front)]
   vectorcount=len(distinct_vectors(front));epsilon=[j for j in jobs if j['epsilon'] is not None]
   rows.append({'run':root.name,'size':size,'mode':s['mode'],'field':s['field'],'units':fit.get('units'),'directed_pairs':meta['directed_pairs'],'distinct_paths':meta['distinct_od_paths'],'preprocessing_seconds_per_mode_not_per_field':meta['preprocessing_seconds'],'http_requests_per_mode':meta['http_requests'],'http_cache_hits_per_mode':meta['http_cache_hits'],'continuations':meta['continuations'],'confirmed_continuations':meta['verified_continuations'],'unresolved_continuations':meta['continuations']-meta['verified_continuations'],'same_path_duration_checks':meta['identical_path_duration_checks'],'evaluation_requests':s['evaluated_calls'],'unique_evaluated_solutions':len(evaluated),'feasible_distinct_solutions':len(feasible),'distinct_logistic_plans':len({tuple(tuple(t) for t in r['plan']) for r in feasible}),'nondominated_physical_solutions':len(front),'nondominated_vectors_tolerance_1e_minus_9':vectorcount,'raw_exact_float_vectors':len({tuple(r['objectives']) for r in front}),'front_cost_min_eur':min(r['objectives'][0] for r in front),'front_cost_max_eur':max(r['objectives'][0] for r in front),'front_history_min':min(r['objectives'][1] for r in front),'front_history_max':max(r['objectives'][1] for r in front),'front_coverage_min':ranges('coverage')[0],'front_coverage_max':ranges('coverage')[1],'front_unknown_m_min':ranges('unknown_m')[0],'front_unknown_m_max':ranges('unknown_m')[1],'front_nodal_min':ranges('nodal_component')[0],'front_nodal_max':ranges('nodal_component')[1],'front_pushing_bike_m_max':ranges('pushing_bike_m')[1],'field_search_validation_report_seconds':s['optimization_seconds'],'measured_native_call_seconds':sum(j['seconds'] for j in jobs),'other_bookkeeping_validation_report_seconds':s['optimization_seconds']-sum(j['seconds'] for j in jobs),'weighted_jobs':sum(j['epsilon'] is None for j in jobs),'epsilon_jobs':len(epsilon),'epsilon_returned_feasible':sum(j.get('returned_epsilon_feasible') is True for j in epsilon),'python_peak_rss_bytes':receipt.get('python_peak_rss_bytes'),'python_tracemalloc_peak_bytes':receipt['python_tracemalloc_peak_bytes'],'hypervolume_reference':discovery['reference'],'last_hypervolume':discovery['curves'][-1]['hypervolume'] if discovery['curves'] else None})
 with (dest/'RESULTS.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
  for row in rows:w.writerow({k:json.dumps(v) if isinstance(v,list) else v for k,v in row.items()})
 with (dest/'OD_COEFFICIENTS.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(path_coefficients[0]));w.writeheader();w.writerows(path_coefficients)
 save(dest/'RESULTS.json',rows);save(dest/'OBJECTIVE_CHECKS.json',allchecks);save(dest/'SOURCES.json',sources)
 groups={}
 for r in rows:groups.setdefault((r['size'],r['mode']),[]).append(r)
 md=['# Arc-routing pilot: measured results','',f'{len(rows)} completed field cases; {len(allchecks)} reported front solutions independently checked against saved physical-path coefficients. Existing objectives/front membership are not recomputed or replaced.','', '| N | Mode | Directed OD / paths | Pareto vectors per field (1e-9) | Front cost EUR | Front valid linear coverage | Mode preprocessing s | Field evaluation wall s |','|---|---|---|---|---|---|---|---|']
 for (n,m),g in groups.items():
  md.append(f"| {n} | {m} | {g[0]['directed_pairs']} / {g[0]['distinct_paths']} | {min(r['nondominated_vectors_tolerance_1e_minus_9'] for r in g)}–{max(r['nondominated_vectors_tolerance_1e_minus_9'] for r in g)} | {min(r['front_cost_min_eur'] for r in g):.3f}–{max(r['front_cost_max_eur'] for r in g):.3f} | {100*min(r['front_coverage_min'] for r in g):.1f}–{100*max(r['front_coverage_max'] for r in g):.1f}% | {g[0]['preprocessing_seconds_per_mode_not_per_field']:.2f} | {sum(r['field_search_validation_report_seconds'] for r in g):.2f} |")
 md+=['','## Interpretation and boundaries','- New path sets and arbitrary native customer orders define a different domain from old complete-tour catalogues; old exact fronts are not optimality certificates for this graph.','- Counts use the existing 1e-9 objective-equivalence tolerance, not exact binary-float tuple cardinality. All physical solutions and original values remain preserved.','- Native search times are measured calls including observation; total field wall also contains final validation, archive construction and reporting. Mode preprocessing is shared across the fields and must not be multiplied by field count. Driver input datasets were reused after targeted development; cold total build wall was not separately measured for those earlier attempts. OSRM logs preserve engine component measurements.','- Common path sets are acquired using observed 2024–2025 and fixed acquisition preferences/unsupported guard. That restriction can favor the selector field; it is not a complete search over all road paths.','- Historical indices remain partial. Unknown, intersection and invalid-denominator length are not confirmed zero. The unsupported routing guard is not an estimated accident intensity and never enters reported cost/travel time.','- Costs use original GLIMS independent-OD duration plus stop-service convention; short continuation probes are not proof of every via-way state, road legality, loaded cargo-bike feasibility or door-to-door service. Correction: the source contains3,931 restriction relations and driving processes them; cycling/foot stock profiles disable their processing (docs/ARC_READINESS.md).','- Nodal components are separate; repeated visits are traversals, not duplicated accident identities. No individual crash probability, causal safety ranking or definitive full-route Pareto claim is supported.','- Convergence plots retain actual evaluation samples and original prospective references; finite heuristic discovery curves do not certify convergence.','- No N50 execution, old campaign resumption, manuscript change, commit or push was performed.']
 (dest/'SUMMARY.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
 state=read(PROJECT/'docs/ARC_ROUTING_PROGRESS.json');state.update(status='pilots and bounded benchmark reported',report=str(dest),reported_cases=len(rows),independent_historical_objective_checks=len(allchecks));save(PROJECT/'docs/ARC_ROUTING_PROGRESS.json',state)
 print(str(dest));print('\n'.join(md[:10]))
if __name__=='__main__':main()
