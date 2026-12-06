import unittest,copy
from tests.test_path_dp import two_paths,vectors
from src.arc_routing.path_dp import FixedPlanDP,objective_front
from src.arc_routing.dp_search import DPOracle
from src.arc_routing.certified_search import solve_certified
class ControlledTests(unittest.TestCase):
 def test_prefix_equivalence_and_independent_archives(self):
  cat,inst,rule=two_paths();rates={'C':2};e=FixedPlanDP(cat,inst,rule,rates)
  for plan in [((1,),(2,),(3,4)),((1,),(2,),(4,3)),((1,),(3,),(2,4))]:
   cold=FixedPlanDP(cat,inst,rule,rates);expected=cold.plan_front(plan);actual=e.plan_front(plan)
   self.assertEqual(expected,actual)
  self.assertGreater(e.stats['combination_cache_hits'],0)
  e.begin_job(None);a=DPOracle(cat,inst,rule,rates,.5,engine=e);a.evaluate([[1],[2],[3,4]])
  b=DPOracle(cat,inst,rule,rates,.5,epsilon=0,engine=e);self.assertEqual(b.discovery_front,[]);b.evaluate([[1],[2],[3,4]])
  self.assertTrue(b.discovery_front);self.assertEqual(b.stats['reused_plan_fronts'],1)
  self.assertTrue(all(r['feasible'] for r in b.discovery_front));self.assertTrue(all(r['objectives'][1]>0 for r in b.discovery_front))
  before=[(l.cost,l.history,l.duration) for l in e.plan_front([[1],[2],[3,4]])];e.begin_job(None,0)
  self.assertEqual(before,[(l.cost,l.history,l.duration) for l in e.plan_front([[1],[2],[3,4]])])
 def test_real_dp_incumbent_and_complete_F(self):
  cat,inst,rule=two_paths();e=FixedPlanDP(cat,inst,rule,{'C':2});o=DPOracle(cat,inst,rule,{'C':2},.5,engine=e);seen={}
  o.plan_observer=lambda p,l,reused:seen.setdefault(p,[(x.cost,x.history) for x in objective_front(l)])
  best=solve_certified(o,101,5,3);self.assertTrue(best['feasible']);self.assertEqual(o.stats['certified_initial_incumbent'],1)
  self.assertEqual(len(seen),o.stats['distinct_plans']);self.assertTrue(all(k in e.plan_cache for k in seen));self.assertTrue(all(r['feasible'] for r in o.discovery_front))

 def test_invalid_stationary_transfer_cannot_enter_DP(self):
  from tests.test_zero_od import ZeroTests
  cat,inst,rule=ZeroTests().setup_case();cat['paths'][str((1,2))]['duration_s']=1
  e=FixedPlanDP(cat,inst,rule,{'C':1});self.assertEqual(e.fixed_tour((1,2)),[])

 def test_archive_matches_original_record_including_near_ties(self):
  import random
  from src.arc_routing.search import Oracle
  cat,inst,rule=two_paths();old=Oracle(cat,inst,rule,{'C':2},.5);new=DPOracle(cat,inst,rule,{'C':2},.5);rng=random.Random(741)
  for i in range(1200):
   row=dict(id=str(i),objectives=[rng.randrange(12)+rng.choice([0,5e-10,1e-9,2e-9]),rng.randrange(12)+rng.choice([0,5e-10,1e-9,2e-9])],feasible=True)
   old.record(row);new.record(row)
   self.assertEqual({r['id'] for r in old.discovery_front},{r['id'] for r in new.discovery_front})
 def test_exact_two_objective_combination_matches_brute(self):
  from tests.test_path_dp import brute,vectors
  for seed in range(30):
   cat,inst,rule=two_paths(seed);plan=[[1],[2],[3,4]];e=FixedPlanDP(cat,inst,rule,{'C':2})
   self.assertEqual(vectors(brute(cat,inst,rule,{'C':2},plan)),vectors((x.cost,x.history) for x in e.plan_front(plan)))


class RepeatedIdentityTests(unittest.TestCase):
 def test_dp_record_preserves_original_physical_replacement(self):
  import random
  from src.arc_routing.search import Oracle
  cat,inst,rule=two_paths();old=Oracle(cat,inst,rule,{'C':2},.5);new=DPOracle(cat,inst,rule,{'C':2},.5);rng=random.Random(437)
  for i in range(600):
   row=dict(id=str(rng.randrange(40)),objectives=[rng.randrange(8)+rng.choice([0,5e-10,2e-9]),rng.randrange(8)+rng.choice([0,5e-10,2e-9])],feasible=True)
   old.record(row);new.record(row)
   self.assertEqual(old.discovery_front,new.discovery_front)
   self.assertEqual(sum(map(len,new._groups.values())),len(new.discovery_front))
