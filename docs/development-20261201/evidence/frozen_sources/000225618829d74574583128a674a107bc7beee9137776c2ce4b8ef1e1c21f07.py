"""Isolated seeded 1--3 demand diagnostic; original instances remain untouched."""
import argparse,copy,datetime,json,os,random,subprocess,sys,time
from pathlib import Path
from bootstrap import activate,PROJECT,CODE
activate()
from src.arc_routing.common import read,save,sha,peak_rss
from src.arc_routing.path_dp import FixedPlanDP
from src.arc_routing.path_exact import held_karp
from src.arc_routing.search import Oracle
from experiments.path_dp_study import OUT,load_case,validate_rows,OwnedJob
from extension_projection import distinct_vectors

def worker(spec):
    out=Path(spec['out']);start=time.perf_counter()
    cat,original,rule,rates,cost,scales,meta=load_case(8,spec['area'],'walking')
    instance=copy.deepcopy(original);seed=20261209+int(spec['area'][1:]);rng=random.Random(seed)
    for customer in instance['clients']:customer['Demand']=rng.randint(1,3)
    save(out/'DERIVED_INSTANCE.json',instance);save(out/'INPUTS.json',dict(original=meta,demand_seed=seed,derived_sha256=sha(out/'DERIVED_INSTANCE.json'),status='synthetic diagnostic, not empirical demand or approved replacement'))
    sources={str(p.relative_to(CODE)):sha(p) for p in [Path(__file__),CODE/'src/arc_routing/path_dp.py',CODE/'src/arc_routing/path_exact.py']};save(out/'SOURCES.json',sources)
    engine=FixedPlanDP(cat,instance,rule,rates,deadline=spec['deadline_epoch'],max_labels=400000,max_generated=20000000)
    try:labels=held_karp(engine)
    except BaseException as e:
        save(out/'INCOMPLETE.json',dict(error=repr(e),stats=dict(engine.stats),optimality_claim=False));raise
    oracle=Oracle(cat,instance,rule,rates,.5);rows=[oracle.assemble([t.order for t in a.parts],[engine.tour_row(t) for t in a.parts]) for a in labels]
    validation=validate_rows(rows,cat,instance,rule,rates,cost)
    assert all(sha(CODE/name)==digest for name,digest in sources.items())
    save(out/'front.json',rows)
    from experiments.arc_pilot import plot
    plot(out/'pareto.svg',rows,rows,'Isolated N8 walking synthetic 1-3 demand: '+spec['area'])
    save(out/'COMPLETE.json',dict(complete=True,kind='low_demand_diagnostic',area=spec['area'],mode='walking',vectors=len(distinct_vectors(rows)),
        total_demand=sum(c['Demand'] for c in instance['clients']),tour_counts=sorted(set(len(r['tours']) for r in rows)),
        seconds=time.perf_counter()-start,peak_rss_bytes=peak_rss(),validation=validation,stats=dict(engine.stats),
        interpretation='Exact acquired-domain diagnostic; not evidence of realistic parcel volumes and not a replacement for original experiments'))

def main():
    p=argparse.ArgumentParser();p.add_argument('--clock',type=Path);p.add_argument('--worker',type=Path);a=p.parse_args()
    if a.worker:return worker(read(a.worker))
    cutoff=datetime.datetime.fromisoformat(read(a.clock)['experiment_stop']).timestamp()
    for area in ['B04','B08','B10']:
        out=OUT/('low-demand-N8-'+area+'-walking')
        if (out/'COMPLETE.json').exists():continue
        if time.time()+30>=cutoff:break
        out.mkdir(exist_ok=True);spec=dict(area=area,out=str(out),deadline_epoch=min(cutoff,time.time()+180));save(out/'TASK.json',spec)
        with (out/'stdout.log').open('a') as stdout,(out/'stderr.log').open('a') as stderr:
            process=subprocess.Popen([sys.executable,'-B','-m','experiments.path_dp_low_demand','--worker',str(out/'TASK.json')],cwd=CODE,stdout=stdout,stderr=stderr)
            owner=OwnedJob(process)
            try:
                try:code=process.wait(timeout=max(1,spec['deadline_epoch']-time.time()+2))
                except subprocess.TimeoutExpired:code=-999
            finally:owner.close()
        save(out/'EXIT.json',dict(code=code,complete=(out/'COMPLETE.json').exists(),owned_tree_closed=True))
        print(area,'low demand',code,(out/'COMPLETE.json').exists(),flush=True)
if __name__=='__main__':main()
