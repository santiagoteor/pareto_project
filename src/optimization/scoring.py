"""Common scored-candidate oracle and semantics-preserving NSGA overhead fixes."""
import ast,copy,hashlib,inspect,time,functools
from collections import Counter
from contextlib import contextmanager
from types import SimpleNamespace

class Stop(Exception):pass

class Limit:
    def __init__(self,evaluations,seconds,used=0,elapsed=0):
        import math
        if not math.isfinite(evaluations) or evaluations<1 or int(evaluations)!=evaluations or not math.isfinite(seconds) or seconds<=0:raise ValueError('Invalid budget')
        self.maximum=evaluations;self.seconds=seconds;self.used=used;self.prior=elapsed;self.start=time.perf_counter()
    def elapsed(self):return self.prior+time.perf_counter()-self.start
    def check(self):
        if self.used>=self.maximum:raise Stop('evaluation-budget')
        if self.elapsed()>=self.seconds:raise Stop('wall-budget')
    def charge(self):self.check();self.used+=1

def dominates(a,b):return all(x<=y+1e-9 for x,y in zip(a,b)) and any(x<y-1e-9 for x,y in zip(a,b))

class Oracle:
    def __init__(self,domain,limit,on_progress=lambda o:None,state=None):
        self.base=domain;self.limit=limit;self.on_progress=on_progress;self.counts=Counter((state or {}).get('counts',{}));self.archive=copy.deepcopy((state or {}).get('archive',{}));self.seconds=Counter();self.seen=set()
    def __getattr__(self,name):return getattr(self.base,name)
    def vector(self,plan,scope='candidate',publish=True):
        plan=tuple(sorted(plan));t=time.perf_counter()
        if scope=='candidate':self.limit.charge()
        covered=0
        for i in plan:
            mask=self.base.tours[i].mask
            if mask<=0 or mask>>len(self.clients) or (scope=='candidate' and covered&mask):raise ValueError('Invalid cover in objective oracle')
            covered|=mask
        c=sum(self.base.tours[i].cost for i in plan);h=sum(self.base.tours[i].history for i in plan)
        full=covered==(1<<len(self.clients))-1
        self.counts[scope+'_queries']+=1;self.counts['tour_contribution_pairs']+=len(plan);self.counts[scope+'_tour_contributions']+=len(plan)
        self.counts['complete_queries' if full else 'partial_queries']+=int(scope=='candidate')
        self.seconds['scoring']+=time.perf_counter()-t
        if scope=='candidate':
            if publish:self.on_progress(self)
        return (c or 1.,h or 1.) if scope=='normalization' else (c,h)
    def _retain(self,plan,obj,count_new=True):
        t=time.perf_counter();key='tour-plan:'+hashlib.sha256(repr(plan).encode()).hexdigest()
        if count_new:self.seen.add(plan)
        if not any(dominates(v['objectives'],obj) for v in self.archive.values()):
            self.archive={k:v for k,v in self.archive.items() if not dominates(obj,v['objectives'])}
            self.archive[key]=dict(plan=list(plan),objectives=list(obj),physical_identity=key,lengths=None,nodal=None)
        self.seconds['archive_dominance']+=time.perf_counter()-t
    def evaluate(self,plan):
        c,h=self.vector(plan,publish=False)
        covered=0
        for i in plan:covered|=self.base.tours[i].mask
        if covered!=(1<<len(self.clients))-1:raise ValueError('A complete fitness must serve everyone')
        self._retain(tuple(sorted(plan)),(c,h));self.on_progress(self)
        key='tour-plan:'+hashlib.sha256(repr(tuple(sorted(plan))).encode()).hexdigest()
        return dict(cost=dict(total_eur=c),linear_observed_index=h,historical=dict(physical_identity=key),lengths=None,nodal=None)
    def verify(self,row):
        """Integrity work, not a new algorithm query; never inject another front."""
        t=time.perf_counter();plan=tuple(row['plan'])
        v=(sum(self.base.tours[i].cost for i in plan),sum(self.base.tours[i].history for i in plan))
        if max(abs(a-b) for a,b in zip(v,row['objectives']))>1e-8:raise ValueError('Cached candidate differs')
        self._retain(tuple(sorted(plan)),v,count_new=False)
        self.counts['cache_integrity_checks']+=1;self.seconds['cache_integrity']+=time.perf_counter()-t
        key='tour-plan:'+hashlib.sha256(repr(tuple(sorted(plan))).encode()).hexdigest()
        return dict(cost=dict(total_eur=v[0]),linear_observed_index=v[1],historical=dict(physical_identity=key))

@contextmanager
def profiled_evolution(module,profile):
    old_stop=module.BudgetStop;module.BudgetStop=Stop
    original={k:getattr(module,k) for k in ('decode','order_crossover','ranks_crowding')}
    source=inspect.getsource(original['order_crossover']);tree=ast.parse(source);fn=tree.body[0]
    # Hoist exactly one deterministic set construction, preserving RNG calls.
    position=next(i for i,n in enumerate(fn.body) if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='remaining' for x in n.targets))
    fn.body.insert(position,ast.parse('_segment=set(a[lo:hi])').body[0]);changed=[0]
    class Hoist(ast.NodeTransformer):
        def visit_Compare(self,n):
            for i,value in enumerate(n.comparators):
                if isinstance(value,ast.Call) and ast.unparse(value)=='set(a[lo:hi])':n.comparators[i]=ast.Name('_segment',ast.Load());changed[0]+=1
            return self.generic_visit(n)
    tree=Hoist().visit(tree);ast.fix_missing_locations(tree);assert changed[0]==1
    ns={};exec(compile(tree,'<equivalent-order-crossover>','exec'),ns);fast=ns['order_crossover']
    @functools.lru_cache(maxsize=16)
    def rank_cached(values):return original['ranks_crowding'](values)
    def timed(name,fn):
        def call(*args,**kwargs):
            started=time.perf_counter()
            try:return fn(*args,**kwargs)
            finally:profile[name]+=time.perf_counter()-started
        return call
    module.decode=timed('decode_repair',original['decode'])
    module.order_crossover=timed('variation',fast)
    module.ranks_crowding=timed('selection_dominance',lambda values:rank_cached(tuple(tuple(v) for v in values)))
    try:yield dict(order_crossover_set_hoist=True,parent_objective_rank_cache=True,rng_semantics_changed=False)
    finally:
        profile['rank_cache_hits']=rank_cached.cache_info().hits
        module.BudgetStop=old_stop
        for k,v in original.items():setattr(module,k,v)
