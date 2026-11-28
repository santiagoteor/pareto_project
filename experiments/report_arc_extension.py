"""Saved-output comparison; no rerouting, search or historical recomputation."""
import argparse,statistics
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save
from experiments.arc_pilot import csvout,plot
from statistical_campaign import hypervolume
from extension_projection import distinct_vectors

def summary(folder):
 jobs=read(folder/'search_jobs.json');eps=[j for j in jobs if j['epsilon'] is not None];front=read(folder/'front.json');result=read(folder/'result.json');it=[e['detail']['iteration'] for j in jobs for e in j.get('improvement_history',[]) if e['stage']=='m3_ils_iteration' and e['detail']['accepted']]
 return dict(vectors=len(distinct_vectors(front)),physical_front_solutions=len(front),native_seconds=result['native_calls_seconds'],total_seconds=result['optimization_seconds'],epsilon_returns=sum(j['returned_epsilon_feasible'] for j in eps),epsilon_jobs=len(eps),path_proposals=sum(j['stats'].get('path_proposals',0) for j in jobs),accepted_path_moves=sum(j['stats'].get('path_moves_accepted',0) for j in jobs),last_accepted_iteration=max(it,default=0),unique_evaluated=result['unique_evaluated_solutions'])

def main():
 ap=argparse.ArgumentParser();ap.add_argument('study');a=ap.parse_args();out=Path(a.study);assert (out/'COMPLETE.json').exists();cfg=read(out/'config.json');rows=[];dest=out/'report';dest.mkdir(exist_ok=True)
 for i,case in enumerate(cfg['paired']):
  for method in ('guide','substitution'):
   folder=out/f'paired-{i}-{method}';row=dict(case=case['field'],method=method,**summary(folder));row['hypervolume']=hypervolume(read(folder/'front.json'),read(folder/'convergence.json')['reference']);rows.append(row)
 csvout(dest/'paired.csv',rows)
 sensitivity=[]
 for field in (cfg['acquisition']['field'],'2024-2025-gamma_poisson-'+cfg['acquisition']['mode']):
  for pool in ('original','union'):
   folder=out/('sensitivity-'+field+'-'+pool);row=dict(field=field,pool=pool,**summary(folder));row['hypervolume']=hypervolume(read(folder/'front.json'),read(folder/'convergence.json')['reference']);sensitivity.append(row)
 csvout(dest/'acquisition.csv',sensitivity)
 c=read(out/'continuation/result.json');acq=[read(out/('acquire-'+v['name'])/'result.json') for v in cfg['acquisition']['variants']]
 md=['# Focused arc refinement results','', 'All original pilot outputs unchanged. Native GLIMS sequence budgets, seeds, scales and epsilon targets matched. Added path proposals/CPU are reported separately; this is not matched total CPU or a metaheuristic-superiority test.','', '| Case | Method | Vectors | Epsilon feasible returns | Native seconds | Path moves |','|---|---|---:|---:|---:|---:|']
 for r in rows:md.append(f"|{r['case']}|{r['method']}|{r['vectors']}|{r['epsilon_returns']}/{r['epsilon_jobs']}|{r['native_seconds']:.3f}|{r['accepted_path_moves']}|")
 md+=['','## Acquired paths','']+[f"- {r['variant']['name']}: {r['new_paths_vs_original']} paths not in original pool; {r['seconds']:.2f}s preprocessing/acquisition." for r in acq]
 md+=['',f"Frozen union: {len(read(out/'union_catalogue.json')['paths'])} distinct directed OD paths; original166. Same union for both historical fields.",'','| Field | Pool | Vectors | HV (shared within field) | Native seconds |','|---|---|---:|---:|---:|']
 for r in sensitivity:md.append(f"|{r['field']}|{r['pool']}|{r['vectors']}|{r['hypervolume']:.8g}|{r['native_seconds']:.3f}|")
 md+=['','## Convergence', '',f"Predeclared N20 driving observed2024-2025, seed42, alpha.5: last accepted improvement iteration{c['last_accepted_iteration']}; best scores by cap: {c['per_cap_best']}. Wall{c['seconds']:.3f}s. This does not prove transfer to every field, mode or N50. Some paired N8 jobs still improve at cap10; no universal convergence claim.",'','## Limits','','Single-leg coordinate descent can miss jointly beneficial substitutions, compatibility repairs requiring simultaneous changes, and unsupported full-plan solutions. Native guide-based duration/move screens remain a limitation. Bounds missed by a heuristic are not infeasibility certificates. Support is partial; unknown is not zero. Stock cycling/foot restriction processing and loaded cargo-bike feasibility remain conditional. Acquisition sensitivity is one predeclared mode/instance, not exhaustive calibration. No exact global front or algorithm-superiority claim.']
 (dest/'SUMMARY.md').write_text('\n'.join(md)+'\n',encoding='utf-8');print(dest)
if __name__=='__main__':main()
