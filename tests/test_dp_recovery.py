"""Focused resource-scope and deterministic service-witness regressions."""
import unittest,itertools
from tests.test_arc_routing import fixture
from src.arc_routing.path_dp import FixedPlanDP,LabelLimit
from src.arc_routing.dp_search import DPOracle
from src.arc_routing.certified_search import solve_certified
from src.arc_routing.feasible_start import service_plan
class RecoveryTests(unittest.TestCase):
 def test_generated_guard_is_per_complete_evaluation(self):
  cat,inst,rule=fixture();plans=[((1,2),(3,4)),((2,1),(3,4)),((1,3),(2,4)),((1,4),(2,3))]
  reference=FixedPlanDP(cat,inst,rule,{'C':2.});expected=[]
  for p in plans:expected.append([(v.cost,v.history,v.paths) for v in reference.plan_front(p)])
  limit=reference.stats['maximum_evaluation_generated']+1
  e=FixedPlanDP(cat,inst,rule,{'C':2.},max_generated=limit)
  for p,front in zip(plans,expected):self.assertEqual([(v.cost,v.history,v.paths) for v in e.plan_front(p)],front)
  self.assertGreater(e.stats['labels_generated'],limit)
  self.assertLessEqual(e.stats['maximum_evaluation_generated'],limit)
 def test_single_evaluation_guard_remains_effective(self):
  cat,inst,rule=fixture();e=FixedPlanDP(cat,inst,rule,{'C':2.},max_generated=1)
  with self.assertRaises(LabelLimit):e.plan_front(((1,2),(3,4)))
  self.assertEqual(e._evaluation_depth,0);self.assertEqual(e.stats['last_evaluation_generated'],2)
 def test_sparse_domain_recovers_preparation_plan_and_charges_it(self):
  cat,inst,rule=fixture();cat['pairs']=[p for p in cat['pairs'] if (p['u'],p['v'])!=(0,1)]
  e=FixedPlanDP(cat,inst,rule,{'C':2.});self.assertTrue(service_plan(e));o=DPOracle(cat,inst,rule,{'C':2.},.5,engine=e,plan_limit=10)
  solve_certified(o,101,0,20,1,'BR-G0')
  self.assertEqual(o.stats['preparation_witness_fallback'],1)
  self.assertEqual(sorted(i for r in o.initial_incumbent['plan'] for i in r),[1,2,3,4])
  self.assertIn(tuple(tuple(t) for t in o.initial_incumbent['plan']),o.budget_plans)
  self.assertTrue(o.initial_incumbent['provenance']['charged_through_normal_evaluate'])
 def test_regular_singleton_initialization_unchanged(self):
  cat,inst,rule=fixture();o=DPOracle(cat,inst,rule,{'C':2.},.5)
  solve_certified(o,101,0,20,1,'BR-G0')
  self.assertEqual(o.stats['preparation_witness_fallback'],0)
  self.assertEqual(o.initial_incumbent['provenance']['kind'],'usual_initialization')

 def test_whole_cache_eviction_preserves_exact_front(self):
  cat,inst,rule=fixture();e=FixedPlanDP(cat,inst,rule,{'C':2.});p=((1,2),(3,4))
  expected=[(v.cost,v.history,v.paths) for v in e.plan_front(p)]
  e.begin_job(float('inf'),cache_label_budget=0)
  self.assertFalse(e.plan_cache);self.assertFalse(e.combination_cache);self.assertFalse(e.tour_cache)
  self.assertEqual([(v.cost,v.history,v.paths) for v in e.plan_front(p)],expected)

 def test_linear_skyline_equals_previous_exact_predicate(self):
  import random
  from src.arc_routing.path_dp import Label,objective_front
  rng=random.Random(101);labels=[Label(rng.randrange(40)/7,rng.randrange(40)/9,rng.randrange(10),paths=(str(i),)) for i in range(500)]
  reference=[];seen=set()
  for l in sorted(labels,key=lambda x:(x.cost,x.history,x.duration,x.paths)):
   v=(l.cost,l.history)
   if v in seen or any(x.cost<=l.cost and x.history<=l.history for x in reference):continue
   reference.append(l);seen.add(v)
  self.assertEqual(objective_front(labels),reference)
