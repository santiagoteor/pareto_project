"""Reevaluate a retained physical portfolio only; never generates/changes routes."""
import argparse,csv,json,hashlib
from pathlib import Path
from bootstrap import activate
activate()
from src.arc_routing.rate_interface import RateBundle
from src.arc_routing.rate_integration import reevaluate_portfolio
from src.reporting.historical_interpretation import interpretation,representatives

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['bundle','catalogue','portfolio','out']:p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--mode',choices=['driving','cycling','walking'],required=True);p.add_argument('--years',nargs='+',type=int,required=True)
    p.add_argument('--scenario',required=True);p.add_argument('--support-version',required=True)
    p.add_argument('--synthetic-test',action='store_true');a=p.parse_args()
    if a.out.exists() and any(a.out.iterdir()):raise FileExistsError('Use a new output directory')
    inputs={k:dict(file=str(getattr(a,k)),sha256=sha(getattr(a,k))) for k in ['bundle','catalogue','portfolio']}
    read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
    b=RateBundle.parse(read(a.bundle),mode=a.mode,years=a.years,allow_test_fixture=a.synthetic_test)
    cat,solutions=read(a.catalogue),read(a.portfolio)
    evaluated=reevaluate_portfolio(b,cat,solutions)
    identity=dict(scenario=a.scenario,mode=a.mode,years=sorted(set(a.years)),representation=b.payload.get('representation',b.payload['source']),units=evaluated[0]['components']['linear_units'] if evaluated else None,support_version=a.support_version)
    rows=[dict(identity,id=r['solution_id'],cost_eur=r['cost_eur'],historical_partial=r['components']['linear_partial'],distance_m=r['components']['travel_m'],coverage=r['components']['coverage'],unsupported_m=r['components']['unsupported_m']) for r in evaluated]
    if not rows:raise ValueError('Empty retained portfolio')
    reference=min(rows,key=lambda r:(r['cost_eur'],r['historical_partial'],r['id']))
    for row in rows:row.update(interpretation(row,reference))
    from framework import nondominated
    front=nondominated([dict(r,objectives=[r['cost_eur'],r['historical_partial']]) for r in rows])
    a.out.mkdir(parents=True,exist_ok=True)
    write=lambda name,value:(a.out/name).write_text(json.dumps(value,indent=2,allow_nan=False),encoding='utf-8')
    write('components.json',evaluated);write('rows.json',rows);write('representatives.json',representatives(front))
    with (a.out/'rows.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    from experiments.arc_pilot import plot
    chart=lambda data:[dict(objectives=[r['cost_eur'],r['historical_partial']]) for r in data]
    title=('SYNTHETIC TEST ONLY; ' if b.payload['status']=='synthetic_test' else '')+'Same portfolio; supplied partial corridor H'
    plot(a.out/'pareto.svg',chart(rows),chart(front),title)
    assert all(sha(getattr(a,k))==v['sha256'] for k,v in inputs.items())
    write('MANIFEST.json',dict(schema='vehicles-same-portfolio-1',inputs=inputs,status=b.payload['status'],solutions=len(rows),nondominated_vectors=len({(r['cost_eur'],r['historical_partial']) for r in front}),nodal='Not evaluated by this CLI: provide the cached PathVisitIndex through the library, never reconstruct visits from path counts',production_gates='D1-D3 pending; synthetic is not evidence',outputs={p.name:sha(p) for p in a.out.iterdir() if p.is_file()}))
    print(json.dumps(dict(output=str(a.out.resolve()),solutions=len(rows),status=b.payload['status'])))
if __name__=='__main__':main()
