"""Read-only source-qualified overnight matrices and scientific report."""
import csv,json,datetime
from pathlib import Path
from bootstrap import PROJECT

def main():
 plan=json.loads((PROJECT/'configs/overnight-plan.json').read_text(encoding='utf-8'));rows=[]
 for size in [8,20]:
  for area in ['B10','B04','B08']:
   for mode in ['driving','cycling','walking']:
    rel=plan['n8_sources'][f'8|{area}|{mode}'] if size==8 else f"outputs/arc/combined-pilot/{plan['n20_run']}/N20/{area}/{mode}";folder=PROJECT/rel
    read=lambda name:json.loads((folder/name).read_text(encoding='utf-8'))
    row=dict(size=size,area=area,mode=mode,source=rel,status='pending')
    rows.append(row)
    if (folder/'COMPLETE.json').exists():
     d=read('COMPLETE.json');row.update(status='complete',exact_vectors=d['exact_vectors'],heuristic_vectors=d['vectors'],heuristic_seconds=d['optimization_seconds'],seed=d['optimization_seed']);front=read('front.json')
     for m,stat in d['methods']['dp'].items():
      row[m+'_exact_recovered']=stat['exact_vectors_recovered'];row[m+'_vectors']=stat['nondominated_vectors'];row[m+'_exact_percent']=100*stat['exact_vectors_recovered']/d['exact_vectors'] if d['exact_vectors'] and stat['exact_vectors_recovered'] is not None else None
    elif (folder/'PARTIAL_CERTIFIED.json').exists():
     d=read('PARTIAL_CERTIFIED.json');row.update(status='certified_partial_budget',partial_method=d['method'],reason=d['reason'],heuristic_vectors=len(d['front']));front=d['front']
    else:
     if (folder/'BLOCKED.json').exists():row.update(status='blocked_or_interrupted',reason=read('BLOCKED.json')['error'])
     elif (folder/'WORKER.json').exists():row.update(status=read('WORKER.json')['status'])
     elif (folder/'jobs').exists():row.update(status='incomplete',completed_jobs=len(list((folder/'jobs').glob('*.json'))))
     continue
    if (folder/'exact.json').exists():row['exact_seconds']=read('exact.json')['seconds']
    if (folder/'PREPARED.json').exists():row['prepare_seconds']=read('PREPARED.json')['preprocessing_seconds']
    row.update(cost_min=min(p['objectives'][0] for p in front),cost_max=max(p['objectives'][0] for p in front),H_min=min(p['objectives'][1] for p in front),H_max=max(p['objectives'][1] for p in front))
    for key in ['approximated_corridor_m','approximated_intersection_m','linear_approximate_H','nodal_approximation_H_upper_bound']:
     vals=[p.get('spatial_approximation',{}).get(key,0.) for p in front];row[key+'_min']=min(vals);row[key+'_max']=max(vals)
 out=PROJECT/'outputs/overnight-20261202';out.mkdir(exist_ok=True,parents=True);keys=list(dict.fromkeys(k for r in rows for k in r))
 with (out/'MATRIX.csv').open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
 (out/'MATRIX.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 lines=['# Overnight scientific results',datetime.datetime.now().astimezone().isoformat(),'','Exactness is restricted to the acquired path domain. H is annual historical event equivalents, not an individual accident probability.','', '| Size | Area | Mode | Status | Exact vectors | Weighted recovered | Epsilon recovered |','|---|---|---|---|---:|---:|---:|']
 for r in rows:lines.append('| '+' | '.join(str(r.get(k,'—')) for k in ['size','area','mode','status','exact_vectors','weighted_sum_exact_recovered','epsilon_constraint_exact_recovered'])+' |')
 lines+=['','Times and approximation ranges: MATRIX.csv. Approximated metres are already included in archived physical OSRM movement; no additional physical distance, duration or operating cost is added. Nodal approximation H is an explicitly conservative upper bound for episodes with mixed direct/projected evidence.','N20 partial certified portfolios, when present, are not completed scalarizations or definitive fronts. No N50/five-seed campaign.','Source snapshots and deadline registry are under outputs/overnight-20261202 and research/runtime-snapshots/r9,r10,r11.']
 (out/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print(json.dumps(dict(n8_complete=sum(r['size']==8 and r['status']=='complete' for r in rows),n20_complete=sum(r['size']==20 and r['status']=='complete' for r in rows),n20_partial=sum(r['size']==20 and r['status']=='certified_partial_budget' for r in rows))))
if __name__=='__main__':main()
