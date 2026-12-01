"""Bounded acquired-domain references. No old optimum is injected into search."""
import time,signal
from pathlib import Path
from bootstrap import activate,PROJECT,CODE
activate()
from src.arc_routing.common import save,sha,peak_rss
from src.arc_routing.path_dp import FixedPlanDP
from src.arc_routing.path_exact import held_karp
from src.arc_routing.search import Oracle
from experiments.path_dp_study import load_case,validate_rows
from extension_projection import distinct_vectors

def run_exact(spec):
    def interrupt(*_):raise KeyboardInterrupt('Exact reference watchdog')
    if hasattr(signal,'SIGBREAK'):signal.signal(signal.SIGBREAK,interrupt)
    out=Path(spec['out']);out.mkdir(parents=True,exist_ok=True);start=time.perf_counter()
    cat,instance,rule,rates,cost,scales,meta=load_case(spec['size'],spec['area'],spec['mode'])
    loading=time.perf_counter()-start;save(out/'INPUTS.json',meta)
    engine=FixedPlanDP(cat,instance,rule,rates,deadline=spec['deadline_epoch'],max_labels=400000,max_generated=20000000)
    sources={str(p.relative_to(CODE)):sha(p) for p in [Path(__file__),CODE/'src/arc_routing/path_exact.py',CODE/'src/arc_routing/path_dp.py',CODE/'experiments/path_dp_study.py']};save(out/'SOURCES.json',sources)
    try:labels=held_karp(engine)
    except BaseException as e:
        save(out/'INCOMPLETE.json',dict(error=repr(e),stats=dict(engine.stats),seconds=time.perf_counter()-start,optimality_claim=False));raise
    oracle=Oracle(cat,instance,rule,rates,.5);rows=[]
    for label in labels:
        plan=[r.order for r in label.parts]
        row=oracle.assemble(plan,[engine.tour_row(t) for t in label.parts]);rows.append(row)
    validation=validate_rows(rows,cat,instance,rule,rates,cost)
    assert all(sha(CODE/name)==digest for name,digest in sources.items()),'Exact source changed during execution'
    save(out/'front.json',rows)
    from experiments.arc_pilot import plot
    plot(out/'pareto.svg',rows,rows,f"N{spec['size']} {spec['area']} {spec['mode']}: finite acquired-path exact reference")
    result=dict(complete=True,size=spec['size'],area=spec['area'],mode=spec['mode'],variant='exact',vectors=len(distinct_vectors(rows)),
      solutions=len(rows),seconds=time.perf_counter()-start,loading_seconds=loading,peak_rss_bytes=peak_rss(),stats=dict(engine.stats),validation=validation,
      scope='Exact objective-vector reference within fixed acquired directed paths, certified customer continuations and original operational constraints; not full OSM network or all tied physical realizations',
      numeric_scope='Floating sums of archived coefficients; feasibility tolerance1e-8min and reported vector tolerance1e-9; no approximate label truncation',input_identity=meta)
    save(out/'COMPLETE.json',result);print('EXACT COMPLETE',result['vectors'],result['seconds'],flush=True)
