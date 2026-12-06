"""Optional DP adapter. Legacy Oracle/GLIMS sources are unchanged."""
from collections import Counter
from time import perf_counter
from bisect import bisect_left,bisect_right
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
    @property
    def discovery_front(self):
        if self._front_dirty:self._front_rows=list(self.evaluated.values());self._front_dirty=False
        return self._front_rows
    @discovery_front.setter
    def discovery_front(self,value):
        if value:raise ValueError('Do not inherit another scalarization archive')
        self._front_rows=[];self._front_dirty=False;self._groups={};self._keys=[];self._costs=[];self._min_h=[]
    def _index_archive(self):
        self._keys=sorted(self._groups);self._costs=[v[0] for v in self._keys];best=float('inf');self._min_h=[]
        for c,h in self._keys:best=min(best,h);self._min_h.append(best)
    def payload_is_dominated(self,c,h):
        # Exactly the existing conservative strict predicate, indexed by C.
        i=bisect_left(self._costs,c-1e-9)-1
        if i>=0 and self._min_h[i]<=h:return True
        i=bisect_right(self._costs,c)-1
        return i>=0 and self._min_h[i]<h-1e-9
    def record(self,row):
        if not row['feasible']:return
        self.stats['operationally_feasible_path_evaluations']+=1;c,h=row['objectives'];v=(c,h)
        if self.payload_is_dominated(c,h):self.stats['dominated_path_payloads_not_retained']+=1;return
        changed=v not in self._groups
        for old in list(self._groups):
            if c<=old[0] and h<=old[1] and (c<old[0]-1e-9 or h<old[1]-1e-9):
                for rid in self._groups.pop(old):self.evaluated.pop(rid,None)
                changed=True
        if row['id'] in self.evaluated:
            previous=tuple(self.evaluated[row['id']]['objectives'])
            if previous!=v:
                self._groups[previous].discard(row['id'])
                if not self._groups[previous]:self._groups.pop(previous)
                changed=True
        self._groups.setdefault(v,set()).add(row['id']);self.evaluated.pop(row['id'],None);self.evaluated[row['id']]=row;self._front_dirty=True
        if changed:self._index_archive()
        if getattr(self,'observer',None):self.observer(row)
    def evaluate(self,routes):
        self.engine.check();self._count_plan(routes)
        plan=tuple(sorted(tuple(r) for r in routes if r));self.stats['requests']+=1
        if plan in self.cache:self.stats['solution_cache_hits']+=1;return self.cache[plan]
        self.stats['distinct_plans']+=1
        started=perf_counter()
        reused=plan in self.engine.plan_cache
        try:labels=self.engine.plan_front(plan)
        except Exception as error:
            from .path_dp import EvaluationLimit
            if isinstance(error,EvaluationLimit):
                from .common import peak_rss
                fronts=[v for cache in (self.engine.tour_cache,self.engine.plan_cache,self.engine.combination_cache) for v in cache.values()]
                error.dp_diagnostics={'engine_stats':dict(self.engine.stats),'oracle_stats':dict(self.stats),'failed_plan':plan,'evaluation_generated':self.engine._evaluation_generated,'cached_unique_front_labels':sum(len(v) for v in {id(v):v for v in fronts}.values()),'peak_rss_bytes':peak_rss()}
            raise
        self.stats['reused_plan_fronts' if reused else 'new_plan_fronts']+=1
        if getattr(self,'plan_observer',None):self.plan_observer(plan,labels,reused)
        self.stats['dp_seconds']+=perf_counter()-started
        chosen=self.engine.select(labels,self.alpha,self.epsilon,self.cscale,self.hscale)
        result=None
        for label in labels:
            # Full F(S) remains in exact DP/journal; skip only a globally
            # dominated non-incumbent payload, never its mathematical label.
            if label is not chosen and self.payload_is_dominated(label.cost,label.history):
                self.stats['dominated_materializations_avoided']+=1;continue
            started=perf_counter()
            row=self.assemble(plan,[self.engine.materialize_tour(t) for t in label.parts])
            if all('historical_combined' in t for t in row['tours']):
                row.update(historical_objective_kind='experimental_combined_supported_corridor_plus_intersections',
                    historical_units='assigned-events/year',historical_linear=sum(t['historical_linear'] for t in row['tours']),
                    historical_nodal=sum(t['historical_nodal'] for t in row['tours']))
            self.stats['materialization_seconds']+=perf_counter()-started
            started=perf_counter()
            self.record(row)
            self.stats['record_seconds_including_observer']+=perf_counter()-started
            if label is chosen:result=row
        if result is None:
            result=self.assemble(plan,[self.one_route(r) for r in plan]);result['feasible']=False
            result['infeasible_reason']='No feasible compatible fixed-plan physical paths'
        self.stats['feasible_plan_evaluations' if result['feasible'] else 'infeasible_plan_evaluations']+=1
        self.stats['distinct_tour_sequences']=len(self.engine.tour_cache)
        self.cache[plan]=result
        if getattr(self,'observer',None):self.observer(result)
        return result
