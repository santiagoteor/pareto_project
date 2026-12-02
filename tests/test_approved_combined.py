"""Approved-policy and acquisition fixtures; no scientific fit or OSRM build."""
import copy,unittest
from tests.test_intersection_visits import evaluator,OUT,ENTRY,EXIT,piece
from tests.test_rate_integration import bundle
from tests.test_combined_history import fixture
from src.arc_routing.intersection_visits import PathVisitIndex,visit_counts
from src.arc_routing.combined_history import VisitCost,CombinedFixedPlanDP,evaluate_combined
from src.arc_routing.rate_integration import combined_acquisition_weights

def index(parts):
    result=PathVisitIndex(evaluator(),visit_policy='circulation')
    for i,part in enumerate(parts):result.add(i,part)
    return result

def accepted(p):return dict(p,evidence=[dict(unit='J',status='context_accepted')])

def transfer():
    edges={}
    for k,u,v,c,j in [('a','0','1',{'C':.5},{'J':.5}),('ar','1','0',{'C':.5},{'J':.5}),('b','1','2',{'C':1.},{})]:
        edges[k]=dict(coordinate_key=k,u=u,v=v,fractions=c,intersection_fractions=j,distance_m=100.,physical_sources=['way'],literal_levels=[{'layer':None}])
    return dict(edges=edges,ambiguous_coordinate_keys=[])

class ApprovedCombinedTests(unittest.TestCase):
    def test_start_end_and_stationary(self):
        stationary=piece(1,1,distance=0,start=0,end=0,state='zero_distance',status='context_accepted')
        for parts,count in [([[accepted(EXIT),OUT]],1),([[OUT,accepted(ENTRY)]],1),([[stationary]],0),([[stationary],[stationary]],0),([[accepted(EXIT),OUT],[OUT,accepted(ENTRY)]],2)]:
            ix=index(parts);v=VisitCost(ix,{'J':3.},exclude_origin=False);s=v.initial();h=0.
            for i in range(len(parts)):s,d=v.step(s,i);h+=d
            self.assertEqual(h+v.finish(s),3*count)
            self.assertEqual(sum(visit_counts(ix.evaluate(range(len(parts))),exclude_origin=False)['accepted'].values()),count)
    def test_destination_requires_entry_and_unknown_is_not_exit(self):
        middle=accepted(piece(1,2,start=.5,end=1.5))
        ix=index([[OUT,middle]]);self.assertEqual(ix.evaluate([0])[0]['type'],'pending')
        ix=index([[OUT,ENTRY],[piece(inside=False,state='unmatched_physical')],[EXIT,OUT]])
        v=VisitCost(ix,{'J':3},exclude_origin=False);s=v.initial()
        for k in range(3):s,_=v.step(s,k)
        self.assertTrue(v.pending(s));self.assertFalse(visit_counts(ix.evaluate([0,1,2]),exclude_origin=False)['accepted'])
    def test_closed_episode_drops_only_redundant_boundary_state(self):
        ix=index([[OUT,ENTRY,EXIT,OUT],[OUT]])
        v=VisitCost(ix,{'J':3.},exclude_origin=False)
        seen,h=v.step(v.initial(),0);not_seen,z=v.step(v.initial(),1)
        self.assertEqual(h,3.);self.assertEqual(z,0.);self.assertEqual(seen,not_seen)
    def test_explicit_rejection_does_not_create_a_phantom_intersection_visit(self):
        ix=index([[piece(status='rejected')]])
        self.assertEqual(ix.evaluate([0]),[])
        v=VisitCost(ix,{},exclude_origin=False);state,h=v.step(v.initial(),0)
        self.assertEqual(h+v.finish(state),0.)
    def test_strict_dp_rejects_pending_not_other_solutions(self):
        cat,inst,rule,old,receipt=fixture(2);ix=PathVisitIndex(evaluator(),visit_policy='circulation')
        for pid in cat['paths']:
            ix.add(pid,[OUT,ENTRY] if pid.endswith('alt') else [OUT])
        e=CombinedFixedPlanDP(bundle(),cat,inst,rule,visit_index=ix,exclude_origin=False,partition=receipt,require_complete_visits=True)
        result=e.plan_front([[1,2]]);self.assertTrue(result);self.assertGreater(e.stats['unresolved_visit_tour_rejections'],0)
        for label in result:self.assertFalse(e.tour_row(label)['pending_visits'])
    def test_intersection_metres_are_not_unknown_or_double_charged(self):
        cat,inst,rule,ix,receipt=fixture(2);pid=next(iter(cat['paths']))
        r=evaluate_combined(bundle(),cat,[[pid]],visit_index=ix,exclude_origin=False,partition=receipt)
        self.assertEqual(r['intersection_supported_m'],100.);self.assertEqual(r['supported_m'],100.)
        self.assertEqual(r['unsupported_m'],0.);self.assertEqual(r['combined_spatial_coverage'],1.)
    def test_exact_solver_under_approved_origin_and_destination_rules(self):
        import itertools
        from tests.test_combined_history import CombinedTests
        from tests.test_path_dp import vectors
        from src.arc_routing.path_exact import held_karp
        cat,inst,rule,old,receipt=fixture(3);ix=PathVisitIndex(evaluator(),visit_policy='circulation')
        for pair in cat['pairs']:
            for pid in pair['paths']:
                ix.add(pid,[accepted(EXIT),OUT] if pair['u']==0 else [OUT,accepted(ENTRY)] if pair['v']==0 else [OUT])
        engine=CombinedFixedPlanDP(bundle(),cat,inst,rule,visit_index=ix,exclude_origin=False,partition=receipt,require_complete_visits=True)
        values=[];brute=CombinedTests().brute
        for order in itertools.permutations([1,2,3]):
            for cuts in range(4):
                plan=[];start=0
                for i in range(2):
                    if cuts&(1<<i):plan.append(order[start:i+1]);start=i+1
                plan.append(order[start:]);values.extend(brute(cat,rule,ix,receipt,plan,exclude_origin=False))
        exact=held_karp(engine)
        self.assertEqual(vectors(values),vectors((x.cost,x.history) for x in exact))
        for label in exact:
            for tour in label.parts:self.assertEqual(engine.tour_row(tour)['historical_nodal'],6.)
    def test_normalization_reverse_edges_and_zero_are_preserved(self):
        t=transfer();before=copy.deepcopy(t);r=combined_acquisition_weights(bundle(),t)
        self.assertEqual(t,before);self.assertAlmostEqual(r['intersection_support_km']['J'],.05)
        # 50m of a100m edge at60/year/km plus half corridor rate gives31.
        self.assertAlmostEqual(r['values']['a'][0]*r['normalization'],31.)
        self.assertEqual(r['values']['a'],r['values']['ar'])
        b=bundle();b.payload['intersections']['J']['mean']=0.;z=combined_acquisition_weights(b,t)
        self.assertAlmostEqual(z['values']['a'][0]*z['normalization'],1.)
    def test_missing_null_overlap_and_old_transfer_fail(self):
        for null in [False,True]:
            b=bundle()
            if null:b.payload['intersections']['J']['mean']=None
            else:del b.payload['intersections']['J']
            with self.assertRaises(ValueError):combined_acquisition_weights(b,transfer())
        t=transfer();del t['edges']['a']['intersection_fractions']
        with self.assertRaises(ValueError):combined_acquisition_weights(bundle(),t)
        t=transfer();t['edges']['a']['fractions']['C']=.8
        with self.assertRaises(ValueError):combined_acquisition_weights(bundle(),t)
    def test_explicit_acquisition_guard_does_not_impute_a_missing_rate(self):
        b=bundle();b.payload['intersections']['J'].update(mean=None,kind='unknown')
        r=combined_acquisition_weights(b,transfer(),allow_guarded_missing=True)
        self.assertAlmostEqual(r['values']['a'][1],.5)
        self.assertEqual(r['provenance']['a']['guarded_missing_rates'],{'J':.5})
        self.assertIsNone(b.payload['intersections']['J']['mean'])
        cat,inst,rule,ix,part=fixture(2)
        with self.assertRaises(ValueError):CombinedFixedPlanDP(b,cat,inst,rule,visit_index=ix,exclude_origin=False,partition=part)
    def test_synthetic_candidate_diversity_with_approved_preferences(self):
        r=combined_acquisition_weights(bundle(),transfer());scale=r['normalization']
        # Abstract feasible parallel paths, not claimed OSRM experimental output.
        paths={'economic':dict(economic=2.,distance_km=.1,density=r['values']['a'][0]),
               'lower_history':dict(economic=3.,distance_km=.1,density=r['values']['b'][0])}
        chosen={alpha:min(paths,key=lambda k:(1-alpha)*paths[k]['economic']+alpha*paths[k]['distance_km']*60*paths[k]['density']) for alpha in [0.,.5,.75,.9]}
        self.assertEqual(chosen[0.],'economic');self.assertEqual(chosen[.9],'lower_history');self.assertEqual(len(set(chosen.values())),2)

if __name__=='__main__':unittest.main()
