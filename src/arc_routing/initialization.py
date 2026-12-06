"""Approved prospective three-guide BR-G0 common initialization.

The caller supplies a single pool engine (exact label reuse across three guides)
and fresh, independent engines for subsequent weighted/epsilon searches.
"""
from time import perf_counter
from .certified_search import solve_certified
from .pareto_archive import ParetoArchive


def common_initialization(oracle_factory,seed,iterations=100,patience=20,candidate_limit=12,annotate=lambda r:r,*,require_multiple_plans=True):
    started=perf_counter();archive=ParetoArchive();guides=[]
    for alpha in (0.,.5,1.):
        oracle=oracle_factory(alpha)
        solve_certified(oracle,seed,iterations,patience,candidate_limit,'BR-G0',preserve_local_diversity=True)
        archive.extend(annotate(r) for r in oracle.discovery_front)
        guides.append({'alpha':alpha,'stats':dict(oracle.stats),'engine_stats':dict(oracle.engine.stats),'initial_incumbent':oracle.initial_incumbent})
    rows=archive.values()
    if not rows:raise ValueError('Common initialization retained no feasible solution')
    if require_multiple_plans and len({tuple(tuple(t) for t in r['plan']) for r in rows})<2:
        raise ValueError('Common initialization retained fewer than two plans; no silent protocol replacement')
    return rows,{'construction_seconds':perf_counter()-started,'guides':guides,'seed':seed,
        'provenance':'Prospective BR-CWS/ILS cost/H/compromise; no retrospective imported solutions'}
