"""One predeclared saved N50 B10 cycling plan; no new campaign or routing."""
import json,time,hashlib
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.path_dp import FixedPlanDP,EvaluationLimit
from src.arc_routing.common import peak_rss,save
from experiments.path_dp_study import load_case,validate_rows

def main():
    out=PROJECT/'outputs/development/parallel-20261201/n50-fixed-plan'
    if (out/'RESULT.json').exists():raise FileExistsError('Do not repeat completed feasibility check')
    out.mkdir(parents=True,exist_ok=True)
    save(out/'SPEC.json',dict(size=50,area='B10',mode='cycling',field='existing observed2024-2025',selection='Saved minimum-cost complete plan; tie by ID; no search, new routes or rates',evaluation_seconds_limit=20,max_generated=1000000,max_labels=200000))
    t=time.perf_counter();cat,instance,rule,rates,costfn,scales,meta=load_case(50,'B10','cycling')
    front=json.loads((PROJECT/'outputs/arc/definitive/20261128T125420Z/N50/B10/cycling/2024-2025-observed-cycling/front.json').read_text(encoding='utf-8'))
    parent=min(front,key=lambda r:(r['objectives'][0],r['id']));loading=time.perf_counter()-t
    save(out/'INPUTS.json',dict(meta,parent_id=parent['id'],plan=parent['plan']))
    t=time.perf_counter();engine=FixedPlanDP(cat,instance,rule,rates,deadline=time.time()+20,max_generated=1000000,max_labels=200000)
    result=dict(complete=False,loading_seconds=loading)
    try:
        labels=engine.plan_front(parent['plan']);result.update(complete=True,objective_vectors=len({(x.cost,x.history) for x in labels}),labels=len(labels),feasible=bool(labels))
        # Preserve every attainable label of this fixed plan, not old results.
        save(out/'labels.json',[dict(cost_eur=x.cost,historical_partial=x.history,duration_min=x.duration,path_ids=list(x.paths)) for x in labels])
    except EvaluationLimit as e:result.update(blocked=str(e),no_approximate_front_returned=True)
    result.update(evaluation_seconds=time.perf_counter()-t,peak_rss_bytes=peak_rss(),stats=dict(engine.stats),scope='One fixed plan only; not N50 search adequacy or new-rate validation')
    save(out/'RESULT.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
