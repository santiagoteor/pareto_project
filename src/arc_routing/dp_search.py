"""Optional DP adapter. Legacy Oracle/GLIMS sources are unchanged."""
from collections import Counter
from .search import Oracle
from .path_dp import FixedPlanDP,EvaluationLimit

class PlanBudgetExceeded(EvaluationLimit):pass

class PlanBudget:
    def _init_budget(self,limit):self.plan_limit=limit;self.budget_plans=set()
    def score(self,matrix,routes):
        self.stats['native_score_requests']+=1
        if Counter(i for r in routes for i in r)!=Counter(range(1,self.n+1)):
            self.stats['partial_guide_requests']+=1
        return super().score(matrix,routes)
    def _count_plan(self,routes):
        self.stats['evaluation_requests']+=1
        plan=tuple(sorted(tuple(r) for r in routes if r))
        if Counter(i for r in plan for i in r)!=Counter(range(1,self.n+1)):return
        self.stats['complete_plan_requests']+=1
        if plan not in self.budget_plans:
            if self.plan_limit is not None and len(self.budget_plans)>=self.plan_limit:raise PlanBudgetExceeded('Distinct complete-plan budget exhausted')
            self.budget_plans.add(plan);self.stats['budget_distinct_complete_plans']+=1

class BudgetedBaseline(PlanBudget,Oracle):
    def __init__(self,*args,plan_limit=None,**kw):super().__init__(*args,**kw);self._init_budget(plan_limit)
    def evaluate(self,routes):self._count_plan(routes);return super().evaluate(routes)

class DPOracle(PlanBudget,Oracle):
    def __init__(self,*args,engine=None,plan_limit=None,**kw):
        super().__init__(*args,**kw);self._init_budget(plan_limit)
        self.engine=engine or FixedPlanDP(self.cat,self.instance,self.rule,self.rates)
        if hasattr(self.engine,'visits'):
            from .combined_pipeline import apply_combined_guides
            apply_combined_guides(self,self.engine)
        # Native guide-duration screening uses a genuine lower bound, never a
        # longer arbitrary selected path that could reject a DP-feasible order.
        for pair,pids in self.alternatives.items():self.times[pair]=min(self.cat['paths'][pid]['duration_s']/60 for pid in pids)
    def evaluate(self,routes):
        self.engine.check();self._count_plan(routes)
        plan=tuple(sorted(tuple(r) for r in routes if r));self.stats['requests']+=1
        if plan in self.cache:self.stats['solution_cache_hits']+=1;return self.cache[plan]
        self.stats['distinct_plans']+=1
        labels=self.engine.plan_front(plan)
        chosen=self.engine.select(labels,self.alpha,self.epsilon,self.cscale,self.hscale)
        result=None
        for label in labels:
            row=self.assemble(plan,[self.engine.tour_row(t) for t in label.parts])
            if all('historical_combined' in t for t in row['tours']):
                row.update(historical_objective_kind='experimental_combined_supported_corridor_plus_intersections',
                    historical_units='assigned-events/year',historical_linear=sum(t['historical_linear'] for t in row['tours']),
                    historical_nodal=sum(t['historical_nodal'] for t in row['tours']))
            self.record(row)
            if label is chosen:result=row
        if result is None:
            result=self.assemble(plan,[self.one_route(r) for r in plan]);result['feasible']=False
            result['infeasible_reason']='No feasible compatible fixed-plan physical paths'
        self.cache[plan]=result
        if getattr(self,'observer',None):self.observer(result)
        return result
