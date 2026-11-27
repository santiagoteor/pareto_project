"""Finite complete-tour domain and exact set-partitioning reference.

No independently registered OD legs are composed. Additive tour objectives are
validated against the complete-solution oracle before scientific inclusion.
"""
import math
import time
from collections import defaultdict,Counter
from dataclasses import dataclass
from functools import lru_cache

from evaluator import Candidate, CandidateEvaluator, HistoricalOracle, PathCatalogue, ROOT, read
from regression import harmonized_records, setup

TOL = 1e-9


@dataclass
class Tour:
    reference: object
    mask: int
    cost: float
    history: float
    result: dict


class Domain:
    def __init__(self, scenario, mode, catalogue, oracle, clients, instance_hash, rules, tolerance,
                 cost_function, identity_namespace):
        self.scenario, self.mode = scenario, mode
        self.catalogue, self.oracle, self.clients = catalogue, oracle, clients
        self.instance_hash, self.identity_namespace = instance_hash, identity_namespace
        self.adapter = CandidateEvaluator(catalogue, oracle, clients, instance_hash, rules, tolerance, cost_function)
        self.tours = []
        self.by_physical = {}
        self.source_plans = []
        self.full_cache = {}
        self.reference_cache = {}
        self.evaluation_stats = Counter()

    def candidate(self, plan, label="candidate"):
        return Candidate(label, self.scenario, self.mode, self.instance_hash,
                         tuple(self.tours[i].reference for i in sorted(plan)), self.identity_namespace)

    def add(self, reference):
        if reference.path_id in self.reference_cache:
            return self.reference_cache[reference.path_id]
        mask = sum(1 << (i-1) for i in reference.order)
        candidate = Candidate("tour", self.scenario, self.mode, self.instance_hash, (reference,), self.identity_namespace)
        result = self.adapter.evaluate(candidate, required_customers=reference.order,compact=True)
        if not result["feasibility"]["operational_constraints"]:
            raise ValueError("Tour fails unchanged operational constraints")
        if result["linear_observed_index"] is None:
            raise ValueError("Tour has no observed linear index; no zero imputation is allowed")
        key = result["historical"]["physical_identity"]
        if key in self.by_physical:
            self.reference_cache[reference.path_id] = self.by_physical[key]
            return self.by_physical[key]
        i = len(self.tours)
        self.tours.append(Tour(reference, mask, result["cost"]["total_eur"], result["linear_observed_index"], result))
        self.by_physical[key] = i
        self.reference_cache[reference.path_id] = i
        return i

    def evaluate(self, plan):
        self.evaluation_stats['requests'] += 1
        key = tuple(sorted(plan))
        if key not in self.full_cache:
            self.evaluation_stats['authoritative_calls'] += 1
            result = self.adapter.evaluate(self.candidate(key),compact=True)
            if not result["feasibility"]["operational_constraints"]:
                raise ValueError("Full candidate infeasible")
            for expected, actual in ((sum(self.tours[i].cost for i in key), result["cost"]["total_eur"]),
                                     (sum(self.tours[i].history for i in key), result["linear_observed_index"])):
                if actual is None or abs(expected-actual) > 1e-8:
                    raise ValueError("Complete-tour objective additivity validation failed")
            self.full_cache[key] = result
        else:
            self.evaluation_stats['cache_hits'] += 1
        return self.full_cache[key]


def load_domains(config_path, archived=True, group_filter=None,memoize_visits=False):
    cfg, methods, rules, cost_function = setup(config_path)
    h = cfg["harmonized"]
    out = ROOT / h["observed"]
    oracle = HistoricalOracle(out / "support", ROOT / cfg["history_root"], out / "events_enriched.json",
                              methods["context_history"], out / "osrm_u2.sqlite", read(ROOT / cfg["profiles"]),memoize_visits=memoize_visits)
    catalogue, domains = PathCatalogue(), {}
    if archived:
        for source, expected, clients, instance_hash, scenario, tours in harmonized_records(cfg):
            key = scenario + "|" + source["mode"]
            if group_filter and key not in group_filter:continue
            if key not in domains:
                domains[key] = Domain(scenario, source["mode"], catalogue, oracle, clients, instance_hash,
                                      rules[source["mode"]], cfg["tolerances"], cost_function, source["profile_namespace"])
            domain = domains[key]
            plan = []
            for order, body, path, snaps, evidence in tours:
                reference = catalogue.register(scenario, source["mode"], order, body, path,
                                               oracle.evaluators[source["mode"]].namespace, snaps,
                                               source["profile_namespace"], evidence)
                plan.append(domain.add(reference))
            actual = domain.evaluate(plan)
            if abs(actual["cost"]["total_eur"]-source["cost_eur"]) > 1e-8 or actual["historical"]["physical_identity"] != source["physical_identity"]:
                raise ValueError("Harmonized regression failed while loading bounded domain")
            if abs(actual["linear_observed_index"]-expected["linear_observed_proxy"]) > 1e-8:
                raise ValueError("Harmonized historical regression failed")
            if actual['nodal']!=expected['nodal']:raise ValueError('Harmonized nodal replay failed')
            conserved=dict(annotated_m=expected['annotated_distance_m'],valid_linear_m=expected['corridor']['evaluable_traversal_m'],
                           invalid_denominator_m=expected['corridor']['invalid_denominator_m'],intersection_m=expected['intersection_supported_m'],
                           unassociated_m=expected['unassociated_context_m'],strict_m=expected['strict_supported_m'])
            if any(abs(actual['lengths'][k]-v)>1e-8 for k,v in conserved.items()):raise ValueError('Harmonized support replay failed')
            domain.source_plans.append(tuple(sorted(plan)))
    return cfg, oracle, catalogue, domains


def partitions(tours, n, limit=100000):
    """Exhaustive finite-domain exact cover, canonical smallest uncovered client.

    Different tour/path choices are retained; permutations of the same tours are
    not counted again. No dominance pruning loses physical multiplicities.
    """
    full = (1 << n) - 1
    by_customer = defaultdict(list)
    for i, t in enumerate(tours):
        for bit in range(n):
            if t.mask & (1 << bit):
                by_customer[bit].append(i)
    emitted = 0
    def visit(covered, chosen):
        nonlocal emitted
        if covered == full:
            emitted += 1
            if emitted > limit:
                raise RuntimeError("Exact finite-domain plan budget exceeded; no truncated exact claim")
            yield tuple(sorted(chosen))
            return
        bit = next(i for i in range(n) if not covered & (1 << i))
        for index in by_customer[bit]:
            tour = tours[index]
            if not (covered & tour.mask):
                yield from visit(covered | tour.mask, chosen + (index,))
    yield from visit(0, ())


def vector(result):
    return result["cost"]["total_eur"], result["linear_observed_index"]


def dominates(a, b):
    return all(x <= y + TOL for x, y in zip(a, b)) and any(x < y - TOL for x, y in zip(a, b))


def nondominated(rows):
    return [r for r in rows if not any(dominates(s["objectives"], r["objectives"]) for s in rows)]


def exact(domain, limit):
    started = time.perf_counter()
    rows = []
    for plan in partitions(domain.tours, len(domain.clients), limit):
        result = domain.evaluate(plan)
        rows.append(dict(plan=list(plan), physical_identity=result["historical"]["physical_identity"],
                         objectives=list(vector(result)), lengths=result["lengths"], nodal=result["nodal"]))
    if not rows:
        raise ValueError("No exact cover exists within the complete-tour catalogue")
    if len({r["physical_identity"] for r in rows}) != len(rows):
        raise ValueError("Duplicate physical solution in exact domain")
    front = nondominated(rows)
    vectors = defaultdict(list)
    for r in front:
        vectors[tuple(round(v, 9) for v in r["objectives"])].append(r["physical_identity"])
    sources = set(domain.source_plans)
    return dict(exact_within_finite_catalogue=True, unrestricted_routing_exact=False,
                tours=len(domain.tours), complete_plans=len(rows), source_plans=len(sources),
                new_combinations=sum(tuple(r["plan"]) not in sources for r in rows),
                front=front, distinct_front_vectors=[dict(objectives=list(k), physical_multiplicity=len(v)) for k,v in vectors.items()],
                all_plans=rows, elapsed_seconds=time.perf_counter()-started)


def exact_dp(domain, label_limit=10000):
    """Exact finite-tour subset DP; physical multiplicities via backpointer counts.

    Prunes only dominated objective labels, retaining every tied-label count.
    Canonical smallest-remaining-customer enumeration avoids tour permutations.
    Authoritatively validates each front representative; all tours were already
    individually validated and constraints are independent per tour.
    """
    started=time.perf_counter();full=(1<<len(domain.clients))-1
    @lru_cache(None)
    def solve(mask):
        if not mask:return [(0.,0.,(),1)],1
        bit=mask & -mask;labels=[];count=0
        for i,t in enumerate(domain.tours):
            if not t.mask & bit or t.mask & mask != t.mask:continue
            tails,total=solve(mask ^ t.mask);count+=total
            for c,h,plan,multiplicity in tails:
                labels.append((c+t.cost,h+t.history,tuple(sorted((i,)+plan)),multiplicity))
        # Numerical equality uses the same explicit 1e-9 objective tolerance as
        # existing finite Pareto selection; store representative raw values.
        grouped=[]
        for c,h,plan,n in sorted(labels,key=lambda x:(x[0],x[1],x[2])):
            equal=next((j for j,v in enumerate(grouped) if abs(v[0]-c)<=TOL and abs(v[1]-h)<=TOL),None)
            if equal is not None:
                v=grouped[equal];grouped[equal]=(v[0],v[1],v[2],v[3]+n)
            elif not any(dominates(v[:2],(c,h)) for v in grouped):
                grouped=[v for v in grouped if not dominates((c,h),v[:2])]
                grouped.append((c,h,plan,n))
            if len(grouped)>label_limit:raise RuntimeError('Exact label budget exceeded; stop rather than truncate')
        return grouped,count
    labels,count=solve(full)
    if not labels:raise ValueError('No exact cover in finite catalogue')
    front=[]
    for c,h,plan,n in labels:
        result=domain.evaluate(plan)
        if max(abs(a-b) for a,b in zip((c,h),vector(result)))>1e-8:raise ValueError('Exact DP additivity mismatch')
        front.append(dict(objectives=list(vector(result)),physical_multiplicity=n,plan=list(plan),
                          physical_identity=result['historical']['physical_identity'],lengths=result['lengths'],nodal=result['nodal']))
    return dict(exact_within_finite_catalogue=True,unrestricted_routing_exact=False,tours=len(domain.tours),
                complete_plans=count,front=front,distinct_front_vectors=[dict(objectives=r['objectives'],physical_multiplicity=r['physical_multiplicity']) for r in front],
                front_physical_multiplicity=sum(r['physical_multiplicity'] for r in front),
                subset_states=solve.cache_info().currsize,elapsed_seconds=time.perf_counter()-started)


def exact_epsilon(domain,epsilon=None,objective='cost',time_limit=5.,threads=None):
    """HiGHS set-partitioning reference at a specified epsilon, finite tours only.

    Uses existing SciPy; no dependencies are installed. Every returned plan is
    checked by the complete oracle. Time-limited incumbents are NOT exact.
    """
    import numpy as np
    from scipy.optimize import milp,Bounds,LinearConstraint
    n=len(domain.clients);m=len(domain.tours)
    a=np.array([[float(bool(t.mask & (1<<i))) for t in domain.tours] for i in range(n)])
    h=np.array([t.history for t in domain.tours]);c=np.array([t.cost for t in domain.tours])
    constraints=[LinearConstraint(a,np.ones(n),np.ones(n))]
    if epsilon is not None:constraints.append(LinearConstraint(h.reshape(1,-1),[-np.inf],[epsilon]))
    for attempt in range(5):
        options=dict(time_limit=time_limit,mip_rel_gap=0.,disp=False)
        if threads is not None:
            if not isinstance(threads,int) or threads<1:raise ValueError('Positive solver thread count required')
            options['threads']=threads
        # Installed SciPy forwards HiGHS-specific options verbatim (verified locally).
        import warnings
        with warnings.catch_warnings():
            if threads is not None:warnings.filterwarnings('ignore',message='Unrecognized options detected.*threads.*',category=RuntimeWarning)
            solved=milp(c=c if objective=='cost' else h,integrality=np.ones(m),bounds=Bounds(np.zeros(m),np.ones(m)),
                        constraints=constraints,options=options)
        if solved.status==2:return dict(exact=True,infeasible=True,scope='finite catalogue',status=int(solved.status),epsilon=epsilon)
        if solved.x is None:return dict(exact=False,infeasible=False,status=int(solved.status),message=str(solved.message))
        plan=tuple(i for i,x in enumerate(solved.x) if x>.5);result=domain.evaluate(plan)
        if epsilon is not None and result['linear_observed_index']>epsilon+TOL:
            row=np.zeros(m);row[list(plan)]=1.
            constraints.append(LinearConstraint(row.reshape(1,-1),[-np.inf],[len(plan)-1]));continue
        value=result['cost']['total_eur'] if objective=='cost' else result['linear_observed_index']
        if abs(value-solved.fun)>1e-8:raise RuntimeError('MILP/oracle objective mismatch')
        return dict(exact=solved.status==0,infeasible=False,scope='finite catalogue',status=int(solved.status),
                    epsilon=epsilon,objectives=list(vector(result)),plan=list(plan),lengths=result['lengths'],nodal=result['nodal'],
                    physical_identity=result['historical']['physical_identity'],mip_gap=float(solved.mip_gap),
                    dual_bound=float(solved.mip_dual_bound),binary_variables=m,customers=n)
    raise RuntimeError('MILP epsilon numerical feasibility unresolved; no tolerance relaxation')
