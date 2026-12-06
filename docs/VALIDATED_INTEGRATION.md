# Validated routing integration ? 4 December 2026

This integration promotes reviewed functionality from controlled execution snapshots
into the canonical root modules. Historical snapshots and outputs are immutable.
The research objective remains modeled cost versus historical crash involvement H;
no exposure-calibrated probability, crash prediction or new safety claim is made.

## Provenance and boundaries

Source baseline: controlled-br-v2, descending from controlled-certified-20261203 and
controlled-cache-v1. The source inventory hashes and recovery evidence are local
in docs/others/INVENTORY.json and REPOSITORY_INTEGRATION_AUDIT.md. No official
module imports these local files. The reviewed commits contain the implementation
and regression tests; large inputs remain documented external resources.

Integrated: explicit unknown intersection ownership, bounded OSRM annotation/route
distance reconciliation (0.5?1 m, unchanged physical costs/times), invalid stationary
transfer rejection, complete fixed-plan DP and completed-prefix reuse, scalarization-
independent label caches, exact-objective discovery indexing, compact F(S) journals,
per-job certification/profiling and separate epsilon exploration/admissibility.

Not integrated: snapshot endpoint tolerance widening from 0.2 m to 1?5 m in
intersection_visits.py. This may change episode membership and needs scientific
resolution or case-specific domain identity evidence. Canonical 0.2 m remains intact.
No experimental five-seed comparison may silently cross these domains.

## Archive semantics

pareto_archive.ParetoArchive preserves path_dp_study.archive_add insertion order,
rejection-before-removal, repeated-ID replacement and the canonical framework
predicate: all a_i <= b_i + 1e-9 and at least one a_i < b_i - 1e-9. This relation
can be nontransitive; the incremental archive is not replaced by a sorted 2D front
or exhaustive dominance. Exact (C,H) groups share dominance work but retain every
physical ID and payload. No rounding is used for acceleration. Canonical distinct_vectors uses greedy maximum-coordinate distance <=1e-9,
retaining an original unrounded representative. Historical reports may use different
count conventions; these are reporting choices, not this archive grouping rule.
DPOracle.record retains its separate conservative non-worse predicate; tour DP
continues comparing equivalent boundary states and enforcing per-tour duration.
At complete-plan combination there is no fleet-wide sum-duration constraint, so
exact C/H pruning is sufficient; every constituent tour remains operationally valid.

## ILS and epsilon

Native GLIMS remains unchanged. Experimental certified_search must be enabled
explicitly with certified_search=true. BR-G0 and BR-T0 use the archived BR-v2
strict-improvement acceptance, identical candidate budgets and independent seeded
random streams. Geometric beta is sampled uniformly in [0.05,0.25]; triangular
rank sampling is the existing decreasing discrete distribution. Geometric draws
that exceed the list use the archived uniform rank fallback; this is not described
as a pure conditionally truncated geometric distribution. These are retained
experimental variants, not a superiority claim or new default methodology.
Pareto discoveries never replace the ILS acceptance test. Infeasible epsilon targets
may retain operationally feasible exploration, but front contains only own-bound
admissible solutions; exploration_front and epsilon_best remain separate. Initial
and final incumbent metadata explicitly identify epsilon admissibility. No-admissible-
found is not a proof of global infeasibility.

VisitReplayCache is case-local and keyed by the ordered full physical path tuple,
including repeated traversals; it returns defensive copies. Its default capacity is
0 (disabled). Positive certification_cache_entries explicitly enables the experimental
cache. A/B/C wall times do not establish a general speedup. DP caches reuse only
completed scalarization-independent fronts; eviction removes whole entries, counts
aliased front lists once, and cannot truncate F(S).

## Low-memory consolidation and recovery

ijson 3.6.0 is a declared official requirement. result_stream reads a physical row
at a time, retaining compact source locators, and atomically writes full legacy-
compatible front arrays without loading all job portfolios together. Metadata skips
large fronts. The actual combined_rates_pilot.compute uses this path. Resume skips
complete jobs of its new result_schema; older job schemas require a distinct run
directory and must never be silently reinterpreted. Interrupted scalarizations restart
their seed; this is not RNG/iteration-level checkpoint recovery.

Read-only recovery command (choose a NEW output directory):

```powershell
.\.venv\Scripts\python.exe -B -m experiments.consolidate_certified --case outputs/arc/controlled-cache-v1/C/N20/B10/walking --output docs/others/C-recovery-new
```

This reconstructs fronts from stored certificates; it does not independently replay
physical tours or fabricate COMPLETE.json/C-GATE.json in historical campaigns.
Legacy C front includes epsilon exploration, so admissibility counts are reported
separately. Full independent replay and original job SHA checks are separate gates.
No original eight-job C optimization is to be repeated.

## Focused regression

Tests: test_pareto_archive, test_controlled_certified, test_certified_search,
test_certification_cache, test_path_dp, test_combined_history, test_combined_pilot,
test_combined_repair and test_zero_od. Cover nontransitivity/order, exact ties,
sub/equal/super-tolerance, repeated IDs, physical payloads, per-method/global
streaming, atomic failure, strict BR acceptance, epsilon and independent tiny DP
enumeration. Run from the repository root with python -B -m unittest and the
listed tests.* module names; no auxiliary PYTHONPATH is required.


## Final evidence update

60 focused regressions pass, with2original isolated-runtime skips. The additional
repeated-ID test fixes stale discovery-index membership without changing the
original conservative Oracle rule. Normal tests require no manual PYTHONPATH.
The git-only isolation at adea2d8 passed59tests/2skips; later bookkeeping/import
changes have focused regression receipts. See integration-evidence-20261204.json.

C recovery gate is now technically passed: all45425physical rows independently
replayed,8job hashes and134runtime hashes preserved, cost error2.84e-14/H8.53e-14.
Recovered fronts retain8130physical/372exact numerical vectors globally,
12045/538weighted and8130/372epsilon. Legacy exploration is not universally
own-bound admissible:3076of5928strict-target rows qualify. No native historical
COMPLETE.json was fabricated and the original campaign outputs remain intact.

Full original-vs-grouped incremental replay of the same45425compact references
is exactly equal, including row order. Measured wall times1189.750383s versus
11.540793s; grouped dominance calls3001835. This excludes IO/certification, ran
alongside read-only checks, and is not an ILS or general speedup claim. Full physical
streaming consolidation took316.536920s with95.420416MBpeakRSS. Independent
physical replay took1643.687344s with894.672896MBpeakRSS.

The endpoint-policy discrepancy has a concrete domain effect:105of499path
summaries differ in A,0of81in B and0of613in C. Historical hashes were exactly
reproduced. These are summary differences, not demonstrated objective/front
changes. B/C historical domains are equivalent under both rules; A must not be
silently combined across definitions. A specific approval for widening0.2m to1?5m
has not been located. Canonical0.2m remains; the five-seed comparison is deferred
for scientific disposition of A. Previously completed seed101controls are preserved.
