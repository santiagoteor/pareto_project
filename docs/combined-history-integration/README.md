# Additive corridor/intersection objective: routing-side development

2 December2026. Branch santiago/combined-history-integration, based on main
b1bb63e. Opt-in implementation tested with synthetic rates only; no campaign,
statistical fit, imputation, assignment change or PR12 merge.

## Existing validated components reused
PathVisitIndex/Episode and visit_counts are unchanged. The earlier27-tour,
five-discrepancy validation remains preserved; it was not rerun or overwritten.
RateBundle missing/null handling, operational rules, native GLIMS customer-order
neighborhoods, epsilon selection and acquired-domain exact partitioning are reused.

## Added implementation
src/arc_routing/combined_history.py provides CombinedFixedPlanDP and independent
evaluate_combined: H=sum(km*annual corridor rate)+sum(visits*annual node rate).
Linear and nodal contributions are exported separately, with accepted/pending
visits and unsupported distance. H has assigned-event-equivalents/year, not an
individual crash probability. Required missing or null coefficients raise.

The caller MUST explicitly supply exclude_origin as a boolean. Neither choice
becomes an approved scientific default. A path partition receipt must reproduce
the existing corridor lengths from nonoverlapping arclength intervals; receipts
require source and assignment-policy provenance. This catches overlapping
corridor/intersection travel support; it does not certify statistical event
allocation. Mario must confirm compatibility with his event-mass assignment.
The pre-existing spatial.evaluate_path classifier already treats each ledger
piece as corridor, intersection or unresolved. No such geometry/rule was changed.

DP finalizes an episode only after a verified exit or the tour end. Consecutive
paths retain the actual Episode entry/exit/gate facts. Genuine reentries repeat
cost; an OD boundary does not create an extra visit. A pending gap is not an exit.
Each independent tour resets its origin state. No new fleet/shift coupling.

Continuation identity includes the last physical path AND the complete open-episode
state (including a default for intersections first encountered later). Dominance
uses C,H,duration only within identical states. Future visit classifications and
increments are therefore identical for pruned continuations. At completed tours,
states are closed before partition-level dominance. Held-Karp uses these same
hooks; its exactness remains within the acquired directed multigraph and certified
operational continuations, not the complete road network or all tied geometries.
The conservative uncompressed state may increase label counts; existing explicit
limits still abort rather than returning a truncated exact front. No production
N8/N20 performance claim is made from the small synthetic enumeration.

DPOracle accepts this engine without replacing native sequence neighborhoods.
Its opt-in output identifies the combined objective and separate components.
Legacy corridor-only evaluation remains the default and prior outputs are intact.

## Acquisition: explicit remaining integration boundary
acquisition_path_scores evaluates already acquired paths with the same composer,
units and rates; these are isolated-path preferences, not exact full-tour scores.
An unfinished visit crossing an OD boundary prevents adding isolated-path scores.
Similarly, the accepted visit semantics are not automatically additive on OSRM
CSV segment weights. No proximity-based entry toll or branch splitting was invented.
osrm.dataset(historical_objective='combined') now fails BEFORE external I/O rather
than silently creating corridor-only weights under a combined label. Existing
corridor acquisition and its provisional unsupported guard remain unchanged.
Production combined OSRM acquisition still needs an agreed lossless entry/state
mapping (or an explicitly approved preference approximation); neither is assumed.
This is a genuine open integration dependency, not a completed OSRM implementation.

## PR12 cartographic evidence
The existing local U2/OSM snapshot reproduces1724included/109excluded units
under segment-end counting;38included units have area=yes branches.
Our explicit fitted-to-fitted Euclidean15m query finds479units in329unique pairs,
not the266units stated in the PR prose. Source hashes and selection are saved;
compare Mario's generated cruces_revisar.md before treating the sets as identical.
No assertion of an error in his model or duplication of every nearby unit follows.

[Open focused maps](index.html):12deterministically selected cards, prioritized
by area=yes, number of nearby units and unit ID, without crash counts. CSV covers
all495flagged units;PAIRS.json preserves node IDs, shared ways, distance and literal
level signatures. The maps preserve distinct installations and contain no
automatic merge/exclusion. Existing municipal/OSM geometry only, no field survey.

Concrete checks: node240949599/J-99c83d2bec4a3c36 and node240950216/
J-c8257935d915091c link Plaça de Santa Maria's area way22417155 twice as segment
ends, alongside separate pedestrian links. Node1400723038/J-2a0706432e310946
similarly includes area way126334641 at Pla de la Boqueria/La Rambla. These records
explain why polygon-boundary ends are not automatically physical traffic arms.
They require a branch-definition decision, not an automatic routing correction.

## Focused validation and reproduction
```
python -B -m unittest tests.test_combined_history tests.test_intersection_visits tests.test_path_dp tests.test_path_exact tests.test_rate_integration tests.test_rate_interface
python -B -m scripts.inspect_intersection_branches
```
The first command passed37tests (8new combined-objective tests) in0.744s as reported by unittest; this is synthetic/legacy regression, not a campaign. New tests
compare streamed visits against the unchanged composer over128partitions and
both explicit origin policies; repeated/uncertain/boundary episodes; strict null
rates; overlapping partition rejection; same-last-path/different-open-state trade-offs;
fixed-plan DP and exhaustive tiny orders/paths/partitions; exact solver; oracle
provenance and rejection of unsupported combined OSRM activation before Docker.
The second command only regenerates these inspection artifacts from saved geometry.
The map HTML was opened in Chrome:12SVGcards, no horizontal overflow.

## Still required before experimental activation
1. Reviewed branch definition and reconciliation of the PR12inspection population.
2. Mario's final rate/imputation artifacts and statistical admissibility (D3).
3. Explicit D2 origin policy, event-assignment/partition compatibility and treatment
   of pending visits; proposed additive units alone do not settle these.
4. Combined OSRM acquisition mapping and new-field D1 comparison before adoption.
No definitive/N50campaign, acquisition rebuild or optimization experiment started.
The authorized seeds101/202/303/404/505, pilot101,100iterations/patience20 and
frozen instance-generation seeds remain as recorded in PR13; not reinterpreted here.
