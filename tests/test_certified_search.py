import unittest
from types import SimpleNamespace
from collections import Counter
from src.arc_routing.certified_search import solve_certified

class FakeOracle:
    n=4
    def __init__(self,epsilon=None):
        self.engine=SimpleNamespace(load={i:1 for i in range(1,5)},check=lambda:None)
        self.rule=SimpleNamespace(capacity=2)
        self.arcscore={(i,j):1 for i in range(5) for j in range(5) if i!=j and (i,j)!=(1,2)}
        self.stats=Counter();self.profile_history=[];self.epsilon=epsilon
        self.seen=[]
    def evaluate(self,plan):
        assert sorted(i for r in plan for i in r)==[1,2,3,4]
        assert all(len(r)<=2 for r in plan)
        feasible=(3,4) not in plan
        row=dict(plan=plan,feasible=feasible,objectives=[len(plan),sum(len(r)**2 for r in plan)])
        self.seen.append(row);return row
    def preference(self,r):
        c,h=r['objectives'];return (c,h) if self.epsilon is None else (max(0,h-self.epsilon),c,h)
    def improves(self,a,b):return a<b

class CertifiedSearchTests(unittest.TestCase):
    def test_feasible_merges_and_sparse_arcs(self):
        o=FakeOracle();r=solve_certified(o,101,10,3,12)
        self.assertTrue(r['feasible']);self.assertEqual(r['objectives'][0],2)
        self.assertGreater(o.stats['certified_merges'],0)
        self.assertTrue(all((1,2) not in list(zip(t,t[1:])) for x in o.seen for t in x['plan']))
    def test_epsilon_changes_acceptance(self):
        o=FakeOracle(4);r=solve_certified(o,101,10,3,12)
        self.assertEqual(r['objectives'],[4,4]);self.assertEqual(o.stats['certified_merges'],0)
    def test_reproducibility(self):
        a,b=FakeOracle(),FakeOracle()
        self.assertEqual(solve_certified(a,101,10,3),solve_certified(b,101,10,3));self.assertEqual(a.seen,b.seen)


class StrictBRTests(unittest.TestCase):
    def test_strict_acceptance_both_distributions_and_epsilon(self):
        for strategy in ('BR-G0','BR-T0'):
            for epsilon in (None,4,0):
                o=FakeOracle(epsilon)
                best=solve_certified(o,101,12,4,12,strategy)
                previous=o.initial_incumbent['objectives']
                for point in o.profile_history:
                    old=dict(feasible=True,objectives=previous)
                    new=dict(feasible=True,objectives=point['current_objectives'])
                    self.assertLessEqual(o.preference(new),o.preference(old))
                    previous=point['current_objectives']
                self.assertEqual(best['objectives'],o.final_incumbent['objectives'])
                self.assertTrue(best['feasible'])
                if epsilon==0:self.assertFalse(o.final_incumbent['epsilon_admissible'])
                a=FakeOracle(epsilon);other=solve_certified(a,101,12,4,12,strategy)
                self.assertEqual(best,other);self.assertEqual(o.seen,a.seen)

    def test_biased_draws_reproducible_and_in_range(self):
        import random
        from src.arc_routing.certified_search import biased_index
        for triangular in (False,True):
            a=random.Random(101);b=random.Random(101)
            xs=[biased_index(a,20,triangular) for _ in range(500)]
            self.assertEqual(xs,[biased_index(b,20,triangular) for _ in range(500)])
            self.assertTrue(all(0<=i<20 for i in xs))
            self.assertLess(sum(xs)/len(xs),9.5)

class ClosureRegressionTests(unittest.TestCase):
    def counted(self):
        o=FakeOracle();base=o.evaluate
        def counted(plan):
            o.stats['evaluation_requests']+=1
            return base(plan)
        o.evaluate=counted
        return o
    def test_H1_random_local_candidates_reach_evaluator(self):
        legacy=self.counted();fixed=self.counted()
        for o in (legacy,fixed):
            o.n=8;o.engine.load={i:1 for i in range(1,9)};o.rule.capacity=4
            o.arcscore={(i,j):1 for i in range(9) for j in range(9) if i!=j}
            def evaluate(plan,o=o):
                o.stats['evaluation_requests']+=1
                assert sorted(i for r in plan for i in r)==list(range(1,9))
                return dict(plan=plan,feasible=all(len(r)<=4 for r in plan),objectives=[len(plan),sum(len(r)**2 for r in plan)])
            o.evaluate=evaluate
        solve_certified(legacy,101,5,20,12,'BR-G0',preserve_local_diversity=False)
        solve_certified(fixed,101,5,20,12,'BR-G0',preserve_local_diversity=True)
        self.assertEqual(legacy.stats['local_random_candidates_evaluated'],0)
        self.assertGreater(fixed.stats['local_random_candidates_evaluated'],0)
        self.assertLessEqual(fixed.stats['local_candidates_evaluated'],5*8)
    def test_common_initial_pool_is_selected_and_not_mutated(self):
        import copy
        for eps in (None,4):
            o=self.counted();o.epsilon=eps;o.record=lambda row:None
            pool=[dict(plan=[[1],[2],[3],[4]],feasible=True,objectives=[4,4]),dict(plan=[[1,3],[2,4]],feasible=True,objectives=[2,8])];before=copy.deepcopy(pool)
            result=solve_certified(o,101,0,20,12,'BR-G0',initial_solutions=pool)
            initial=min(pool,key=o.preference)
            self.assertEqual(o.initial_incumbent['objectives'],initial['objectives']);self.assertEqual(pool,before)
            self.assertLessEqual(o.preference(result),o.preference(initial))
    def test_distinct_plan_budget_stops_cleanly(self):
        o=self.counted();o.plan_limit=5;o.budget_plans=set();base=o.evaluate
        def budgeted(plan):o.budget_plans.add(plan);return base(plan)
        o.evaluate=budgeted
        result=solve_certified(o,101,100,20,12,'BR-G0')
        self.assertTrue(result['feasible']);self.assertLessEqual(len(o.budget_plans),5);self.assertEqual(o.stats['termination_plan_limit'],1)
