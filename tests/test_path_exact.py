import itertools,unittest
from bootstrap import activate
activate()
from tests.test_path_dp import two_paths,brute,vectors
from src.arc_routing.path_dp import FixedPlanDP
from src.arc_routing.path_exact import held_karp

class ExactTests(unittest.TestCase):
    def test_orders_paths_and_partition_independent_enumeration(self):
        for n in [3,4]:
            cat,inst,rule=two_paths(n);inst['clients']=inst['clients'][:n];rule.capacity=2
            all_values=[]
            for perm in itertools.permutations(range(1,n+1)):
                for cuts in range(1<<(n-1)):
                    plan=[];start=0
                    for i in range(n-1):
                        if cuts&(1<<i):plan.append(list(perm[start:i+1]));start=i+1
                    plan.append(list(perm[start:]));all_values.extend(brute(cat,inst,rule,{'C':2},plan))
            engine=FixedPlanDP(cat,inst,rule,{'C':2});result=held_karp(engine)
            self.assertEqual(vectors(all_values),vectors((x.cost,x.history) for x in result))
            for x in result:self.assertEqual(sorted(i for r in x.parts for i in r.order),list(range(1,n+1)))
    def test_one_tour_duration_and_infeasible_return(self):
        cat,inst,rule=two_paths();inst['clients']=inst['clients'][:3];rule.capacity=20;rule.maximum_duration_min=23
        values=[]
        for perm in itertools.permutations([1,2,3]):values.extend(brute(cat,inst,rule,{'C':1},[list(perm)]))
        # Restrict duration sufficiently to make multi-tour alternatives still
        # possible; compare every partition rather than assuming a single tour.
        for p in itertools.permutations([1,2,3]):
            for cut in [1,2]:values.extend(brute(cat,inst,rule,{'C':1},[list(p[:cut]),list(p[cut:])]))
            values.extend(brute(cat,inst,rule,{'C':1},[[p[0]],[p[1]],[p[2]]]))
        result=held_karp(FixedPlanDP(cat,inst,rule,{'C':1}))
        self.assertEqual(vectors(values),vectors((x.cost,x.history) for x in result))
        for pair in cat['pairs']:
            if pair['v']==0:
                for pid in pair['paths']:cat['paths'][pid]['duration_s']=100000
        self.assertEqual(held_karp(FixedPlanDP(cat,inst,rule,{'C':1})),[])
if __name__=='__main__':unittest.main()
