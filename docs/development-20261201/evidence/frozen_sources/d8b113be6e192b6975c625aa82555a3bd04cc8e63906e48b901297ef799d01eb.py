"""Focused existing-evidence diagnostics; no new model, route or assignment."""
import copy,itertools,math,random,time
from collections import Counter
from pathlib import Path
from bootstrap import activate,PROJECT,CODE
activate()
from src.arc_routing.common import read,save,sha,load_rules
from src.arc_routing.path_dp import FixedPlanDP
from src.arc_routing.path_exact import held_karp
from experiments.path_dp_study import BASE,OUT,load_case,archive_add,validate_rows

def run_diagnostics(spec):
    out=Path(spec['out']);out.mkdir(parents=True,exist_ok=True)
    save(out/'SOURCES.json',{str(p.relative_to(CODE)):sha(p) for p in [Path(__file__),CODE/'src/arc_routing/path_dp.py',CODE/'src/arc_routing/path_exact.py',CODE/'tests/test_path_dp.py']})
    def check():
        if time.time()>=spec['deadline_epoch']:raise TimeoutError('Diagnostic session cutoff')
    # Independent exhaustive enumeration of a small REAL acquired subdomain.
    cat,original,rule,rates,cost,scales,meta=load_case(8,'B10','driving')
    instance=copy.deepcopy(original);instance['clients']=instance['clients'][:5]
    from tests.test_path_dp import brute
    allfront=[];seen=set();combinations=0;start=time.perf_counter()
    for perm in itertools.permutations(range(1,6)):
        check()
        for cuts in range(1<<4):
            plan=[];first=0
            for i in range(4):
                if cuts&(1<<i):plan.append(tuple(perm[first:i+1]));first=i+1
            plan.append(tuple(perm[first:]));key=tuple(sorted(plan))
            if key in seen:continue
            seen.add(key)
            for c,h,d in brute(cat,instance,rule,rates,key):
                combinations+=1
                allfront=archive_add(allfront,dict(id=str(combinations),feasible=True,objectives=[c,h]))
    engine=FixedPlanDP(cat,instance,rule,rates,deadline=spec['deadline_epoch'])
    exact=held_karp(engine)
    expected={tuple(round(v,8) for v in r['objectives']) for r in allfront};actual={(round(r.cost,8),round(r.history,8)) for r in exact}
    assert actual==expected,'RealN5 brute/exact mismatch'
    save(out/'REAL_N5_ENUMERATION.json',dict(complete=True,derived_validation_subset='First5frozenN8SantAntoni driving customers; original demand and paths, not a new experimental instance',
      input_identity=meta,plans=len(seen),physical_combinations=combinations,vectors=len(actual),exact_matches_brute=True,seconds=time.perf_counter()-start))
    # Capacity implications only: not empirical parcel evidence or claimed tours.
    demand=[]; _,_,rules,_=load_rules()
    for size in [8,20,50]:
      for area in ['B04','B08','B10']:
        check();inst=read(BASE/f'N{size}/{area}/instance.json');rng=random.Random(20261201+size+int(area[1:]));values=[rng.randint(1,3) for _ in inst['clients']]
        original_total=sum(float(c['Demand']) for c in inst['clients'])
        demand.append(dict(size=size,area=area,original_total=original_total,alternative_total=sum(values),alternative_demands=values,seed=20261201+size+int(area[1:]),
          capacity_lower_bounds={mode:dict(capacity=cap,original=math.ceil(original_total/cap),alternative=math.ceil(sum(values)/cap)) for mode,cap in [(m,rules[m].capacity) for m in ['driving','cycling','walking']]},
          interpretation='Independent seeded synthetic1-3scenario; lower bounds ignore duration/continuity, not observed demand or proven tour counts'))
    save(out/'DEMAND_IMPLICATIONS.json',demand)
    # Verify the proposal's simple per-leg origin exclusion against the EXISTING
    # full-tour visit routine on retained exact endpoint witnesses.
    try:
        from src.arc_routing.spatial import load_context
        context=load_context();examples=[]
        for area in ['B04','B08','B10']:
          for mode in ['driving','cycling','walking']:
            check();exactfiles=list(OUT.glob(f'N8-{area}-{mode}-exact-*/front.json'))
            if not exactfiles:continue
            front=read(exactfiles[0]);selected={r['id']:r for r in [min(front,key=lambda r:r['objectives']),min(front,key=lambda r:(r['objectives'][1],r['objectives'][0]))]}
            cat=read(BASE/f'N8/{area}/{mode}/catalogue.json');cache={}
            for solution in selected.values():
              for tour_index,tour in enumerate(solution['tours']):
                check();full=[];interval=0;leg_visits=[]
                for pid in tour['path_ids']:
                    if pid not in cache:
                        ledger=read(cat['paths'][pid]['support_file'])['ledger'];cache[pid]=(ledger,context.ev.visits(ledger))
                    ledger,visits=cache[pid];leg_visits.extend(visits);old=None
                    for piece in ledger:
                        if piece['interval']!=old:interval+=1;old=piece['interval']
                        full.append(dict(piece,route=solution['id'],interval=interval))
                visits=context.ev.visits(full)
                count=lambda vs,drop:dict(Counter(v['unit'] for v in vs if v['accepted'] and not drop(v)))
                full_all=count(visits,lambda v:False);full_policy=count(visits,lambda v:v['origin_inside'])
                by_type=count(leg_visits,lambda v:v['type']=='origin_inside');by_flag=count(leg_visits,lambda v:v['origin_inside'])
                examples.append(dict(area=area,mode=mode,id=solution['id'],tour=tour_index,full_accepted=full_all,full_excluding_origin=full_policy,
                  legs_excluding_origin_type=by_type,legs_excluding_origin_flag=by_flag,
                  type_rule_matches_same_policy=by_type==full_policy,flag_rule_matches_same_policy=by_flag==full_policy,
                  pending_full=sum(not v['accepted'] for v in visits),pending_legs=sum(not v['accepted'] for v in leg_visits)))
            context.ev._visits_cache.clear()
        save(out/'VISIT_BOUNDARIES.json',dict(complete=True,tours=len(examples),type_rule_matches=sum(e['type_rule_matches_same_policy'] for e in examples),flag_rule_matches=sum(e['flag_rule_matches_same_policy'] for e in examples),
          original_policy_differs=sum(e['full_accepted']!=e['full_excluding_origin'] for e in examples),cases=examples,
          interpretation='Bounded endpoint-witness diagnostic only; no nodal contribution or pending-visit adoption. Comparison uses the same explicit origin-exclusion policy on both sides.'))
    except Exception as e:
        save(out/'VISIT_BOUNDARIES_BLOCKED.json',dict(error=repr(e),status='No change to the nodal method; partial diagnostics preserved'))
    save(out/'COMPLETE.json',dict(complete=True,kind='diagnostics',exact_realN5=True,demand_alternative_isolated=True,nodal_objective_changed=False))
    print('DIAGNOSTICS COMPLETE',out,flush=True)

