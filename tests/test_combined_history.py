"""Synthetic rate/visit integration only; not production scientific evidence."""
import copy,itertools,unittest
from dataclasses import replace
from tests.test_path_dp import two_paths,vectors
from tests.test_intersection_visits import evaluator,OUT,ENTRY,EXIT,piece
from tests.test_rate_integration import bundle
from src.arc_routing.intersection_visits import PathVisitIndex,visit_counts
from src.arc_routing.combined_history import CombinedFixedPlanDP,VisitCost,evaluate_combined,require_partition,acquisition_path_scores
from src.arc_routing.path_exact import held_karp
from src.arc_routing.catalogue import continuation_valid
from src.arc_routing.dp_search import DPOracle

def fixture(n=3):
    cat,inst,rule=two_paths();inst['clients']=inst['clients'][:n];rule.capacity=2
    cat['pairs']=[r for r in cat['pairs'] if r['u']<=n and r['v']<=n]
    keep={pid for r in cat['pairs'] for pid in r['paths']};cat['paths']={pid:x for pid,x in cat['paths'].items() if pid in keep}
    idx=PathVisitIndex(evaluator());receipt=dict(source='synthetic interval evidence',assignment_policy='synthetic disjoint support; not adopted',paths={})
    for pair in cat['pairs']:
        for i,pid in enumerate(pair['paths']):
            cat['paths'][pid].update(distance_m=200.,unit_lengths_m={'C':100.})
            ledger=[OUT,ENTRY] if pair['v']==1 else [EXIT,OUT] if pair['u']==1 else [OUT]
            if i:ledger=[OUT,ENTRY,EXIT,OUT]+ledger
            idx.add(pid,ledger)
            receipt['paths'][pid]=[dict(start_m=0.,end_m=100.,type='corridor',unit='C'),dict(start_m=100.,end_m=200.,type='intersection',unit='J')]
    return cat,inst,rule,idx,receipt

class CombinedTests(unittest.TestCase):
    def test_streaming_matches_full_composer_all_partitions(self):
        ledger=[OUT,ENTRY,piece(1,1,start=0,end=0,distance=0,state='zero_distance'),EXIT,OUT,ENTRY,EXIT,OUT]
        for cuts in range(128):
            idx=PathVisitIndex(evaluator());parts=[];start=0
            for i in range(7):
                if cuts&(1<<i):parts.append(ledger[start:i+1]);start=i+1
            parts.extend([ledger[start:],[]])
            for i,x in enumerate(parts):idx.add(i,x)
            for exclude in [False,True]:
                v=VisitCost(idx,{'J':3.},exclude_origin=exclude);state=v.initial();value=0.
                for i in range(len(parts)):state,delta=v.step(state,i);value+=delta
                value+=v.finish(state)
                self.assertEqual(value,3*visit_counts(idx.evaluate(range(len(parts))),exclude_origin=exclude)['accepted'].get('J',0))
    def test_unknown_origin_reentry_levels(self):
        for parts in [[[EXIT,OUT],[OUT,ENTRY]],[[OUT,ENTRY],[piece(inside=False,state='unmatched_physical')],[EXIT,OUT]],[[OUT,ENTRY,EXIT,OUT]]*3]:
            for exclude in [False,True]:
                idx=PathVisitIndex(evaluator())
                for i,x in enumerate(parts):idx.add(i,x)
                v=VisitCost(idx,{'J':3.},exclude_origin=exclude);s=v.initial();value=0
                for i in range(len(parts)):s,d=v.step(s,i);value+=d
                self.assertEqual(value+v.finish(s),3*visit_counts(idx.evaluate(range(len(parts))),exclude_origin=exclude)['accepted'].get('J',0))
    def brute(self,cat,rule,idx,receipt,plan,exclude_origin=True):
        options={ (r['u'],r['v']):r['paths'] for r in cat['pairs']};routes=[]
        for order in plan:
            if len(order)>rule.capacity:return []
            valid=[]
            for ids in itertools.product(*(options[u,v] for u,v in zip([0,*order],[*order,0]))):
                if not all(continuation_valid(cat,s,a,b) for s,a,b in zip(order,ids,ids[1:])):continue
                duration=rule.preparation_min+rule.service_min*len(order)+sum(cat['paths'][pid]['duration_s']/60 for pid in ids)
                if duration>rule.maximum_duration_min+1e-8:continue
                h=evaluate_combined(bundle(),cat,[ids],visit_index=idx,exclude_origin=exclude_origin,partition=receipt)['combined_objective']
                cost=sum(cat['paths'][pid]['travel_cost_eur'] for pid in ids)+rule.service_min/60*rule.labor_per_hour*len(order)
                valid.append((cost,h,duration))
            routes.append(valid)
        return [tuple(sum(x[i] for x in r) for i in range(3)) for r in itertools.product(*routes)]
    def test_fixed_dp_and_exact_match_independent_enumeration(self):
        cat,inst,rule,idx,receipt=fixture();engine=CombinedFixedPlanDP(bundle(),cat,inst,rule,visit_index=idx,exclude_origin=True,partition=receipt)
        plan=[[1],[2,3]]
        self.assertEqual(vectors(self.brute(cat,rule,idx,receipt,plan)),vectors((x.cost,x.history) for x in engine.plan_front(plan)))
        values=[]
        for order in itertools.permutations([1,2,3]):
            for cuts in range(4):
                plan=[];start=0
                for i in range(2):
                    if cuts&(1<<i):plan.append(order[start:i+1]);start=i+1
                plan.append(order[start:]);values.extend(self.brute(cat,rule,idx,receipt,plan))
        exact=held_karp(engine)
        self.assertEqual(vectors(values),vectors((x.cost,x.history) for x in exact))
        for x in exact:
            for t in x.parts:self.assertAlmostEqual(engine.tour_row(t)['historical_combined'],t.history)
    def test_pruning_requires_equal_boundary_state(self):
        cat,inst,rule,idx,receipt=fixture();engine=CombinedFixedPlanDP(bundle(),cat,inst,rule,visit_index=idx,exclude_origin=True,partition=receipt)
        x=engine.initial_label(1,0);y=replace(x,cost=0,boundary=(x.boundary[0],(('distinct',x.boundary[0]),)))
        bucket=[];engine.insert(bucket,x);engine.insert(bucket,y);self.assertEqual(len(bucket),2)
    def test_same_last_path_different_open_visit_changes_front(self):
        cat,inst,rule,old,receipt=fixture(2);rule.service_min=0;rule.preparation_min=0
        options={(r['u'],r['v']):r for r in cat['pairs']}
        a,b=options[0,1]['paths'];middle=options[1,2]['paths'][0];back=options[2,0]['paths'][0]
        options[1,2]['paths']=[middle];options[2,0]['paths']=[back]
        idx=PathVisitIndex(evaluator())
        for pid,path in cat['paths'].items():
            path['travel_cost_eur']=1.
            idx.add(pid,[OUT,ENTRY] if pid==a else [OUT] if pid==b else [] if pid==middle else [EXIT,OUT] if pid==back else [OUT])
        cat['paths'][b]['travel_cost_eur']=2.
        engine=CombinedFixedPlanDP(bundle(),cat,inst,rule,visit_index=idx,exclude_origin=True,partition=receipt)
        front=engine.plan_front([[1,2]])
        self.assertEqual(vectors((x.cost,x.history) for x in front),{(3.,3.6),(4.,.6)})
        self.assertEqual(engine.select(front,.5,epsilon=1.).cost,4.)
    def test_strict_missing_rates_and_partition(self):
        cat,inst,rule,idx,receipt=fixture()
        for field in ['corridors','intersections']:
            for null in [False,True]:
                b=bundle();key='C' if field=='corridors' else 'J'
                if null:b.payload[field][key]['mean']=None
                else:del b.payload[field][key]
                with self.assertRaises(ValueError):CombinedFixedPlanDP(b,cat,inst,rule,visit_index=idx,exclude_origin=True,partition=receipt)
        bad=copy.deepcopy(receipt);bad['paths'][next(iter(cat['paths']))][1]['start_m']=99
        with self.assertRaisesRegex(ValueError,'Overlapping'):require_partition(cat,bad)
        with self.assertRaises(ValueError):require_partition(cat,None)
        with self.assertRaises(ValueError):VisitCost(idx,{'J':3},exclude_origin=None)
    def test_combined_osrm_is_not_silently_corridor_only(self):
        from unittest.mock import patch
        from src.arc_routing.osrm import dataset
        with patch('src.arc_routing.osrm.docker',side_effect=AssertionError('No external IO')):
            with self.assertRaises(ValueError):
                dataset('cycling','fixture',.5,{}, {},{},None,historical_objective='combined')
    def test_oracle_and_acquisition_preserve_paths_costs(self):
        cat,inst,rule,idx,receipt=fixture();snapshot=copy.deepcopy(cat)
        engine=CombinedFixedPlanDP(bundle(),cat,inst,rule,visit_index=idx,exclude_origin=True,partition=receipt)
        for epsilon in [None,0.,20.]:
            oracle=DPOracle(cat,inst,rule,{'C':2},.5,epsilon=epsilon,engine=engine)
            row=oracle.evaluate([[1],[2,3]])
            self.assertEqual(row['historical_units'],'assigned-events/year');self.assertEqual(row['historical_objective_kind'],'experimental_combined_supported_corridor_plus_intersections')
            self.assertTrue(row['feasible']);self.assertAlmostEqual(row['objectives'][1],sum(t['historical_linear']+t['historical_nodal'] for t in row['tours']))
        scores=acquisition_path_scores(bundle(),cat,visit_index=idx,exclude_origin=True,partition=receipt)
        self.assertEqual(set(scores),set(cat['paths']));self.assertEqual(cat,snapshot)

if __name__=='__main__':unittest.main()
