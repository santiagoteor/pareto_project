"""Finite acquired-domain scan for applicability of the new partial-return rule."""
import copy,json
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save,sha
from src.arc_routing.spatial import load_context
from src.arc_routing.access_approximation import AccessContext
from src.arc_routing.combined_pipeline import compile_catalogue
from src.arc_routing.combined_history import evaluate_combined
from src.arc_routing.catalogue import continuation_valid
from experiments.combined_rates_pilot import preflight
cfg=read(PROJECT/'configs/overnight-combined.json');_,b=preflight(cfg);base=load_context();rows=[]
for area in ['B10','B04','B08']:
 for mode in ['driving','cycling','walking']:
  root=PROJECT/('outputs/arc/combined-pilot/combined-pilot-20261202-eligible-v2' if mode=='driving' else 'outputs/arc/combined-pilot/combined-pilot-20261202-access-v1')/f'N8/{area}/{mode}';source=root/'catalogue.json'
  if not source.exists():continue
  raw=copy.deepcopy(read(source))
  for p in raw['paths'].values():p['ledger']=p.get('raw_ledger',p['ledger']);p['unit_lengths_m']=p.get('raw_unit_lengths_m',p['unit_lengths_m'])
  ctx=base if mode=='driving' else AccessContext(base,b[mode],mode).bind(raw)
  cat,idx,part,rep=compile_catalogue(raw,ctx,b[mode]);partial=[];interior=[]
  for pid,(_,ss) in idx.paths.items():
   for uid,summary in ss.items():
    facts=summary.whole if summary.whole is not None else summary.head+summary.tail
    arms=[f.partial_arm for f in facts if f.partial_arm is not None]
    if arms:partial.append(dict(path_id=pid,unit=uid,origin=cat['paths'][pid]['origin'],destination=cat['paths'][pid]['destination'],arms=arms))
    if any(v.get('resolution')=='verified_partial_lineage_return' for v in summary.interior):interior.append(dict(path_id=pid,unit=uid))
  joins=[]
  tails={};heads={}
  for pid,(_,ss) in idx.paths.items():
   path=cat['paths'][pid]
   for uid,summary in ss.items():
    for table,stop,facts in [(tails,path['destination'],summary.whole if summary.whole is not None else summary.tail),(heads,path['origin'],summary.whole if summary.whole is not None else summary.head)]:
     positive=[f for f in facts if f.positive]
     if stop and len(positive)==1 and positive[0].partial_arm is not None and not positive[0].uncertain and positive[0].inside:table.setdefault((stop,uid),[]).append((pid,positive[0].partial_arm))
  for (stop,uid),incoming in tails.items():
   for pa,a in incoming:
    for pb,barm in heads.get((stop,uid),[]):
     if a[:3]!=(barm[0],barm[2],barm[1]) or abs(a[3]-barm[4])>1e-6 or abs(a[4]-barm[3])>1e-6:continue
     if not continuation_valid(cat,stop,pa,pb):continue
     visits=idx.evaluate([pa,pb]);resolved=any(v['unit']==uid and v.get('resolution')=='verified_partial_lineage_return' for v in visits)
     joins.append(dict(stop=stop,unit=uid,incoming=pa,outgoing=pb,locally_resolved=resolved))
  errors=[]
  for file in []:
   if not file.exists():continue
   old=read(file);old=old['front'] if isinstance(old,dict) else old
   for row in old:
    x=evaluate_combined(b[mode],cat,[t['path_ids'] for t in row['tours']],visit_index=idx,exclude_origin=False,partition=part);errors.append(abs(x['combined_objective']-row['objectives'][1]));assert x['historical_objective_complete']
  r=dict(area=area,mode=mode,source=str(source),source_sha256=sha(source),partial_boundary_paths=partial,newly_resolved_interior=interior,domain_may_expand=bool(joins or interior),compatible_partial_return_joins=joins,retained_replay_max_H_error=max(errors,default=0),retained_solutions_replayed=len(errors));rows.append(r);print(json.dumps(dict(area=area,mode=mode,partial_paths=len(partial),compatible_joins=len(joins),interior=len(interior),max_H_error=r['retained_replay_max_H_error'])),flush=True)
save(PROJECT/'outputs/overnight-20261202/DOMAIN_IMPACT.json',dict(cases=rows,rule='If no partial boundary facts or newly resolved interiors exist anywhere in the finite catalogue, the correction cannot change domain feasibility; affected domains require new exact/search evidence, not just selected-front replay'))
