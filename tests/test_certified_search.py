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
