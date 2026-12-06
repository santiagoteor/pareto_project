"""Independent tiny acquired-domain enumeration; no OSRM or real fits."""
import copy,itertools,random,time,unittest
from bootstrap import activate
activate()
from tests.test_arc_routing import fixture
from src.arc_routing.path_dp import FixedPlanDP,DeadlineReached,LabelLimit,epsilon_guide,objective_front
from src.arc_routing.dp_search import DPOracle,BudgetedBaseline,PlanBudgetExceeded
from src.arc_routing.catalogue import continuation_valid
from src.arc_routing.common import key

def brute(cat,instance,rule,rates,plan):
    choices=[]
    for order in plan:
        if sum(instance['clients'][i-1]['Demand'] for i in order)>rule.capacity:return []
        legs=[next(p['paths'] for p in cat['pairs'] if (p['u'],p['v'])==(u,v)) for u,v in zip([0,*order],[*order,0])]
        valid=[]
        for ids in itertools.product(*legs):
            if not all(continuation_valid(cat,s,a,b) for s,a,b in zip(order,ids,ids[1:])):continue
            duration=rule.preparation_min+rule.service_min*len(order)+sum(cat['paths'][i]['duration_s']/60 for i in ids)
            if duration>rule.maximum_duration_min+1e-8:continue
            cost=sum(cat['paths'][i]['travel_cost_eur'] for i in ids)+rule.service_min/60*rule.labor_per_hour*len(order)
            h=sum(l/1000*rates[u] for i in ids for u,l in cat['paths'][i]['unit_lengths_m'].items())
            valid.append((cost,h,duration,ids))
        choices.append(valid)
    return [(sum(x[0] for x in combo),sum(x[1] for x in combo),sum(x[2] for x in combo)) for combo in itertools.product(*choices)]

def vectors(values):
    unique=set((round(v[0],8),round(v[1],8)) for v in values)
    return {a for a in unique if not any(all(b[i]<=a[i] for i in [0,1]) and b!=a for b in unique)}

def two_paths(seed=7):
    cat,inst,rule=fixture();rng=random.Random(seed)
    for pair in cat['pairs']:
        p=pair['paths'][0];alt=p+'alt';x=copy.deepcopy(cat['paths'][p]);x.update(id=alt,travel_cost_eur=.4+rng.random()*2,duration_s=10+rng.random()*80,unit_lengths_m={'C':rng.random()*1000});cat['paths'][alt]=x;pair['paths'].append(alt)
    return cat,inst,rule

class PathDPTests(unittest.TestCase):
    def test_shared_job_cache_preserves_labels_and_resets_guards(self):
        cat,inst,rule=two_paths();plan=[[1,2],[3,4]]
        e=FixedPlanDP(cat,inst,rule,{'C':2})
        expected=e.plan_front(plan)
        e.begin_job(time.time()+60)
        self.assertEqual(e.plan_front(plan),expected)
        self.assertEqual(e.stats['plan_cache_hits'],1)
        self.assertEqual(e.stats['labels_generated'],0)
        for alpha in (0,.25,.75,1):
            for epsilon in (None,1,10):
                self.assertEqual(e.select(expected,alpha,epsilon),e.select(e.plan_front(plan),alpha,epsilon))
        e.begin_job(time.time()+60,cache_label_budget=0)
        self.assertEqual(e.stats['cache_evictions'],1)
        self.assertEqual(e.plan_front(plan),expected)
        e.begin_job(time.time()-1)
        with self.assertRaises(DeadlineReached):e.plan_front(plan)
    def test_multiple_tours_enumeration(self):
        for seed in range(5):
            cat,inst,rule=two_paths(seed);plan=[[1,2],[3,4]];engine=FixedPlanDP(cat,inst,rule,{'C':2})
            self.assertEqual(vectors(brute(cat,inst,rule,{'C':2},plan)),vectors((x.cost,x.history) for x in engine.plan_front(plan)))
            self.assertEqual(engine.plan_front(plan),engine.plan_front(plan));self.assertGreater(engine.stats['plan_cache_hits'],0)
    def test_simultaneous_changes_and_global_epsilon(self):
        cat,inst,rule=two_paths();inst['clients']=inst['clients'][:2];rule.capacity=2;rule.service_min=0;rule.preparation_min=0
        cat['transitions']={};cat['path_transitions']={}
        for pid,path in cat['paths'].items():path.update(travel_cost_eur=0,unit_lengths_m={'C':0})
        a=str((0,1));b=a+'alt';c=str((1,2));d=c+'alt';back=str((2,0))
        for pid,cost,h in [(a,1,5),(b,3,2),(c,1,5),(d,3,2)]:cat['paths'][pid].update(travel_cost_eur=cost,unit_lengths_m={'C':1000*h})
        for stop,i,j in [(1,a,c),(1,b,d),(2,c,back),(2,d,back)]:cat['path_transitions'][key([stop,i,j])]=dict(valid=True,kind='exact_full_path_pair')
        old=BudgetedBaseline(cat,inst,rule,{'C':1},0,epsilon=5).evaluate([[1,2]])
        new=DPOracle(cat,inst,rule,{'C':1},0,epsilon=5).evaluate([[1,2]])
        self.assertEqual(old['objectives'],[2,10]);self.assertEqual(new['objectives'],[6,4])
        infeasible=DPOracle(cat,inst,rule,{'C':1},0,epsilon=3).evaluate([[1,2]])
        self.assertEqual(infeasible['objectives'],[6,4]);self.assertGreater(infeasible['objectives'][1],3)
        # Two tours: epsilon applies to the SUM, not independently to each tour.
        cat,inst,rule=two_paths();inst['clients']=inst['clients'][:2];rule.service_min=0;rule.preparation_min=0;rule.capacity=1
        engine=FixedPlanDP(cat,inst,rule,{'C':2});rows=brute(cat,inst,rule,{'C':2},[[1],[2]]);bound=sorted(x[1] for x in rows)[len(rows)//2]
        chosen=engine.select(engine.plan_front([[1],[2]]),.5,bound)
        best=min((max(0,h-bound-1e-8),c,h) for c,h,t in rows)
        self.assertAlmostEqual(chosen.cost,best[1]);self.assertAlmostEqual(chosen.history,best[2])
    def test_duration_return_and_identity(self):
        cat,inst,rule=two_paths();rule.maximum_duration_min=16.5
        engine=FixedPlanDP(cat,inst,rule,{'C':1});plan=[[1,2],[3,4]]
        self.assertEqual(vectors(brute(cat,inst,rule,{'C':1},plan)),vectors((x.cost,x.history) for x in engine.plan_front(plan)))
        for order in [[],[1,1],[9]]:
            with self.assertRaises(ValueError):engine.fixed_tour(order)
        with self.assertRaises(ValueError):engine.plan_front([[1,2]])
        for pid in next(p['paths'] for p in cat['pairs'] if (p['u'],p['v'])==(2,0)):cat['paths'][pid]['duration_s']=100000
        self.assertEqual(FixedPlanDP(cat,inst,rule,{'C':1}).plan_front(plan),[])
    def test_continuation_states_and_resource_pruning(self):
        cat,inst,rule=two_paths();cat['transitions']={};cat['path_transitions']={};rng=random.Random(44)
        for stop in range(1,5):
            incoming=[pid for pair in cat['pairs'] if pair['v']==stop for pid in pair['paths']]
            outgoing=[pid for pair in cat['pairs'] if pair['u']==stop for pid in pair['paths']]
            for a,b in itertools.product(incoming,outgoing):cat['path_transitions'][key([stop,a,b])]=dict(valid=rng.random()>.3,kind='exact_full_path_pair')
        engine=FixedPlanDP(cat,inst,rule,{'C':2});plan=[[1,2],[3,4]]
        self.assertEqual(vectors(brute(cat,inst,rule,{'C':2},plan)),vectors((x.cost,x.history) for x in engine.plan_front(plan)))
    def test_guards_never_return_approximate_front(self):
        cat,inst,rule=fixture()
        with self.assertRaises(DeadlineReached):FixedPlanDP(cat,inst,rule,{'C':1},deadline=time.time()-1).plan_front([[1,2],[3,4]])
        with self.assertRaises(LabelLimit):FixedPlanDP(cat,inst,rule,{'C':1},max_generated=1).plan_front([[1,2],[3,4]])
        o=DPOracle(cat,inst,rule,{'C':1},.5,plan_limit=1);o.evaluate([[1,2],[3,4]])
        with self.assertRaises(PlanBudgetExceeded):o.evaluate([[2,1],[3,4]])
        self.assertAlmostEqual(epsilon_guide(0,0,10),.9);self.assertAlmostEqual(epsilon_guide(10,0,10),.1)
    def test_all_objective_combinations_archived_and_baseline_untouched(self):
        cat,inst,rule=two_paths();before=copy.deepcopy(cat);o=DPOracle(cat,inst,rule,{'C':1},.5);o.evaluate([[1,2],[3,4]])
        expected=vectors(brute(cat,inst,rule,{'C':1},[[1,2],[3,4]]))
        self.assertEqual(expected,vectors(r['objectives'] for r in o.evaluated.values()));self.assertEqual(cat,before)

if __name__=='__main__':unittest.main()
