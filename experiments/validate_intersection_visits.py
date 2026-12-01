"""Focused reuse of the existing 27-tour visit sample; no routing or search."""
import argparse,csv,json,time
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save,sha
from src.arc_routing.spatial import load_context
from src.arc_routing.intersection_visits import PathVisitIndex,visit_counts

BASE=PROJECT/'outputs/arc/definitive/20261128T125420Z'
PREVIOUS=PROJECT/'outputs/development/path-dp-20261201'

def sample():
    receipt=read(PREVIOUS/'N8-B08-cycling-diagnostics-i40-b200-s42/VISIT_BOUNDARIES.json')
    cats={};fronts={}
    for r in receipt['cases']:
        key=r['area'],r['mode']
        if key not in cats:
            cats[key]=read(BASE/f'N8/{key[0]}/{key[1]}/catalogue.json')
            fronts[key]={s['id']:s for s in read(next(PREVIOUS.glob(f'N8-{key[0]}-{key[1]}-exact-*/front.json')))}
        tour=fronts[key][r['id']]['tours'][r['tour']]
        yield r,cats[key],[read(cats[key]['paths'][pid]['support_file'])['ledger'] for pid in tour['path_ids']],tour['path_ids']

def joined(ledgers):
    result=[];interval=0
    for ledger in ledgers:
        old=None
        for p in ledger:
            if old!=p['interval']:interval+=1;old=p['interval']
            result.append(dict(p,route='visit-regression',interval=interval))
    return result

def validate(out):
    context=load_context();index=PathVisitIndex(context.ev);records=[];precompute=compose=reference_seconds=0.
    stable=lambda vs:sorted((v['unit'],v['type'],v['accepted'],v['origin_inside'],v['destination_inside'],v['reentry'],v.get('resolution'),v.get('pending_reason')) for v in vs)
    for r,cat,ledgers,pids in sample():
        keys=[(r['area'],r['mode'],pid) for pid in pids];start=time.perf_counter()
        for key,ledger in zip(keys,ledgers):
            if key not in index.paths:index.add(key,ledger)
        precompute+=time.perf_counter()-start;start=time.perf_counter()
        actual=index.evaluate(keys);compose+=time.perf_counter()-start
        full=joined(ledgers);start=time.perf_counter();expected=context.ev.visits(full);reference_seconds+=time.perf_counter()-start
        assert visit_counts(expected)['accepted']==r['full_excluding_origin'],'Original27-tour reference changed'
        assert sum(visit_counts(expected)['pending'].values())==r['pending_full'],'Original pending count changed'
        record=dict(area=r['area'],mode=r['mode'],id=r['id'],tour=r['tour'],paths=pids,
          previous_naive_matched=r['type_rule_matches_same_policy'],counts_match=visit_counts(actual)==visit_counts(expected),
          event_classification_match=stable(actual)==stable(expected),reference=visit_counts(expected),composed=visit_counts(actual))
        records.append(record);context.ev._visits_cache.clear()
    result=dict(tours=len(records),counts_match=sum(r['counts_match'] for r in records),event_classification_match=sum(r['event_classification_match'] for r in records),
      previous_discrepancies=sum(not r['previous_naive_matched'] for r in records),recovered_discrepancies=sum(not r['previous_naive_matched'] and r['counts_match'] and r['event_classification_match'] for r in records),
      unique_profile_paths=len(index.paths),ledger_pieces_precomputed=index.pieces,boundary_facts_stored=index.boundary_facts,
      seconds=dict(precompute=precompute,compose=compose,independent_full_tour=reference_seconds),cases=records,
      scientific_status='Technical boundary-composition validation only; nodal objective, pending-visit inclusion and rate aggregation unchanged')
    save(out/'VALIDATION.json',result)
    save(out/'SOURCES.json',{str(p):sha(p) for p in [Path(__file__),Path(__file__).parents[1]/'src/arc_routing/intersection_visits.py',Path(__file__).parents[1]/'src/spatial/spatial.py',Path(__file__).parents[1]/'src/spatial/visits.py',PREVIOUS/'N8-B08-cycling-diagnostics-i40-b200-s42/VISIT_BOUNDARIES.json']})
    print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2))
    assert result['counts_match']==result['event_classification_match']==27,'Boundary rule does not reproduce the original sample'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--validate',action='store_true');a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    if a.validate:return validate(a.out)
    context=load_context();ev=context.ev;details=[]
    differences=list(csv.DictReader((PREVIOUS/'analysis/VISIT_DIFFERENCES.csv').open(encoding='utf-8-sig')))
    for r,cat,ledgers,pids in sample():
        affected=[d for d in differences if all(str(r[k])==d[k] for k in ['area','mode','id','tour'])]
        if not affected:continue
        full=joined(ledgers);visits=ev.visits(full)
        for d in affected:
            uid=d['unit'];legs=[]
            for number,(ledger,pid) in enumerate(zip(ledgers,pids)):
                rows=[v for v in ev.visits(ledger) if v['unit']==uid]
                if rows:
                    legs.append(dict(leg=number,path=pid,visits=rows,boundary_tokens=[('inside' if any(e['unit']==uid for e in p['evidence']) else 'unknown' if p['state'] in ('unmatched_physical','uncertain_geometry') else 'outside') for p in ledger[:2]+ledger[-2:]]))
            details.append(dict(**d,full_visits=[v for v in visits if v['unit']==uid],legs=legs))
    save(a.out/'ROOT_CAUSES.json',details)
    for d in details:
        print(d['area'],d['mode'],d['tour'],d['unit'],'full',[(v['type'],v.get('resolution'),v.get('pending_reason')) for v in d['full_visits']], 'legs',[(l['leg'],[(v['type'],v.get('resolution'),v.get('pending_reason')) for v in l['visits']]) for l in d['legs']])
if __name__=='__main__':main()
