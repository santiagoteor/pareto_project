"""Saved-artifact summaries only; no objective recalculation."""
import csv,json
from pathlib import Path
from experiments.run import atomic,sealed

def summarize(out,cfg,tasks,status):
 rows=[]
 for stage,folder,args in tasks:
  if not (folder/'front.json').exists() or not sealed(folder):continue
  for r in json.loads((folder/'front.json').read_text(encoding='utf-8-sig')):
   rows.append(dict(analysis=stage,case=folder.name,neighborhood=folder.relative_to(out).parts[1],mode=folder.relative_to(out).parts[3],historical_units=r.get('historical_units'),algorithm='nsga2' if stage.startswith('nsga2-') else 'br-ils',cost_eur=r['objectives'][0],historical_partial=r['objectives'][1],physical_identity=r.get('physical_identity'),coverage=r.get('coverage'),nodal=json.dumps(r.get('nodal')),source=str(folder/'front.json')))
 target=out/'summary.csv'
 with target.open('w',newline='',encoding='utf-8') as f:
  fields=['analysis','case','neighborhood','mode','historical_units','algorithm','cost_eur','historical_partial','physical_identity','coverage','nodal','source'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 cp=out/'execution/checkpoint.json';state=json.loads(cp.read_text(encoding='utf-8-sig')) if cp.exists() else {};atomic(out/'performance.json',dict(batches=state.get('batches',[]),resources=state.get('resources',{})))
 (out/'summary.md').write_text(f"# N{cfg['size']} scientific execution\n\nStatus: {status}.\n\nOutput: {out.resolve()}\n\nSaved efficient physical solutions in summary.csv: {len(rows)}. Rows remain separate by neighborhood, modality, historical representation and algorithm. Historical objectives are partial/model-dependent, never probabilities. Nodal components remain separate.\n\nExact reference enabled: {cfg['exact_enabled']} (threshold {cfg['algorithms']['exact_threshold']}).\n\nLive progress: execution/checkpoint.json. Worker logs and task progress: execution/. Figures and full statistical/robustness reports: neighborhoods/<B>/modes/<mode>/reporting/summary/.\n",encoding='utf-8')
 return rows


def compare_saved(out,other):
 """Independent observed fronts; read saved objective vectors only."""
 rows=[]
 for folder in out.glob('neighborhoods/*/modes/*/nsga2/*'):
  br=other/folder.relative_to(out).parent.parent/'optimization'/folder.name
  if not (folder/'front.json').exists() or not (br/'front.json').exists():continue
  for algorithm,path in [('nsga2',folder/'front.json'),('reference-br-ils',br/'front.json')]:
   for r in json.loads(path.read_text(encoding='utf-8-sig')):rows.append(dict(case=folder.name,algorithm=algorithm,cost_eur=r['objectives'][0],historical_partial=r['objectives'][1],physical_identity=r.get('physical_identity'),source=str(path)))
 if rows:
  with (out/'independent_comparison.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 return rows
