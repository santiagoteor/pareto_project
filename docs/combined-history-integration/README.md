# Approved combined historical objective: integration and pilot handover

Updated2December2026 on santiago/combined-history-integration, PR14. Supersedes
the pending-method status of the earlier PR14 snapshot; that commit and all its
evidence remain preserved. Scientific approvals are recorded ONLY in docs/DECISIONS.md.
Mario owns rates/; no statistical model, imputation or unreviewed statistical PR
has been edited/merged. Existing campaign data, configurations and seeds are intact.

## Approved scientific rules and implemented behavior
H = sum(corridor km × annual corridor rate) + sum(visits × annual node rate).
Unit: assigned-event-equivalents/year. Linear and nodal contributions are exported
separately. There is no relative scientific weight between these components;
optimization still has only economic cost and H, not an exposure/severity objective.

The opt-in circulation visit policy counts positive circulation, including initial
origin episodes and entered destination episodes. Stationary membership adds none.
Consecutive OD paths retain boundary state; verified exit/reentry adds a visit;
unknown gaps do not establish exits. Each independent tour resets state. Public
combined RateBundle/build_dp APIs apply this policy with exclude_origin=False.
Legacy Episode/visit policy and corridor-only APIs remain available for old results.

CombinedFixedPlanDP compares resources only within equal continuation states.
The acquired-domain exact solver uses the same boundary-aware hooks. Empty closed
states identical to the shared outside state are dropped; unfinished evidence is
not dropped. Strict tour closure rejects unresolved visits, retaining rejection
statistics. An exact label guard raises rather than reporting a truncated optimum.
Full-tour certification remains separate from the streaming increments used by DP.

CombinedGuideOracle reuses the native guided/substitution baseline; the existing
substitution loop now offers a certification hook to replace its provisional guide
increment with the composed H. DPOracle uses the same isolated-path guide values
and actual combined DP evaluation. No new customer-sequence algorithm is introduced.

## Spatial partition and uncertainty
The unchanged U2/context classifier supplies corridor/intersection membership.
Disjoint interval receipts must reproduce corridor lengths; intersection metres
are neither corridor charges nor automatically unsupported travel. Candidate-only
intersection intervals with exactly one unit stay PROVISIONAL until the unchanged
ordered-gate composer resolves the full tour. Open OD ends are not rejected before
that composition. Multiple candidates and unsupported geometry remain unresolved.

prepare/compile_catalogue preserves the raw acquired catalogue and explicitly
records unusable alternatives, distances and missing OD pairs. A supported route
may use other available physical paths; an affected scenario is isolated if no
certifiable alternative exists. Pending visits and unsupported distance prevent
complete historical certification. Required optimization/evaluation rates always raise. Acquisition alone can retain explicit missing-rate fractions under its positive guard; coefficients remain null and those paths still need strict final certification.
No rate or installation identity is inferred from proximity. No unknown is zero.
The spatial partition is not a statistical proof: Mario's final event-assignment
and denominator compatibility must still be confirmed in his delivery.

## Approved approximate OSRM acquisition
For each intersection J, L_J is the summed length of UNIQUE physical intersection
support in the existing transfer. Reverse edges share L_J; physical source and
literal level signatures remain distinct. The preference density is rate_J/L_J.
Corridor rate densities and these node densities are combined on disjoint fractions.
A simple traversal of a subset of J support pays at most one annual J rate, rather
than a full rate for every edge. Repeated edges can repeat preference charges;
this intentionally approximate quantity is NOT the final episode-based objective.

One common positive median density normalizes a modal bundle across all four
preferences. Existing Lua uses distance × normalized density with its previous
60-second conversion and600s/km unsupported impedance. These are acquisition
parameters, never statistical imputation, travel duration or operating cost.
alpha0retains purely economic acquisition;0.5/0.75/0.9are preserved. Stock access,
turn logic and duration assertions are unchanged. Strict transfer identities,
profile/PBF/rate/source hashes create separate cached datasets; original GLIMS
containers and old datasets are not modified. No dataset has yet been rebuilt.

Limitations: support-rich/complex intersections can have weaker preference density;
individual traversals generally pay a fraction of a node rate; repeated edges and
origin/OD boundaries do not reproduce full-tour visits in these weights. Unknown
geometry still uses an explicit guard. All acquired paths and tours must therefore
be evaluated independently with approved circulation semantics. Meaningful path
diversity has been demonstrated ONLY in a labelled two-path synthetic fixture;
actual OSRM diversity remains an empirical pilot check after rate delivery.

## Statistical delivery and current preflight
Latest integrated main is b4fba0b, including merged PR11/12/13/15. Mario's
statistical implementations are preserved verbatim, not refitted. This local
checkout still has no outputs/rates production bundles or physical-group file.
Corrected denominator/event allocation/routing support compatibility remains
required evidence; merging model code does not establish that compatibility.
The final delivery confirmation in configs/combined-rates-pilot.json is FALSE;
it must be set only after checking Mario's actual rates/support/assignment delivery.
This is a material dependency, not a renewed request to approve H or origin visits.

Production rate dimensions, source, group, period and coefficient-kind provenance
are checked when merging bundles. A malformed/missing modal delivery is isolated;
independent confirmed modes may proceed. Complete scientific support is checked
against the actual acquired domain before any solution is certified.

## Staged, resumable commands (PowerShell, project root)
```
.\.venv\Scripts\python.exe -B -m experiments.combined_rates_pilot --stage preflight
```
Current expected outcome: blocked, six rate artifacts plus the physical-group map; no OSRM or optimization.
AFTER the final files/compatibility are verified and the configuration confirmed:
```
.\.venv\Scripts\python.exe -B -m experiments.combined_rates_pilot --stage smoke --run-id combined-pilot-20261202
.\.venv\Scripts\python.exe -B -m experiments.combined_rates_pilot --stage n8 --run-id combined-pilot-20261202
.\.venv\Scripts\python.exe -B -m experiments.combined_rates_pilot --stage n20 --run-id combined-pilot-20261202
```
Repeat the SAME command/run-id to resume; completed job JSONs and complete cases
are reused without rerunning. RUN.json guards source/config/rate identities.
SMOKE.json must exist before N8; matching N8validation must pass before each N20.
Interrupted incomplete jobs may restart deterministically; completed ones do not.
No old optimization result/checkpoint is injected. Frozen benchmark instance bytes
are copied with original hashes and generation seeds, independently of optimization.

Only pilot optimization seed101is active; authorized future seeds are101,202,303,
404,505. Both methods have identical instances, paths, economics, constraints,
corresponding seeds,100maximum ILS iterations and patience20. Existing five weights
and three epsilon fractions/two guides are preserved; their different job counts
are recorded, not represented as an equal-total-effort competition. Only the predeclared N8/B10/drivingcase runs the focused baseline-versus-DP
adoption comparison. The other N8cases and all N20cases use DP, avoiding an
unnecessary algorithm competition. In the paired case, baseline and DP use the same targets; epsilon misses are not infeasibility certificates.
Guide scales are shared prospective acquired-coefficient bounds, not old optima.
N8exact vectors define its common epsilon range; N20uses the common new weighted
endpoint range. Exact solutions are not injected into heuristic archives.
No N50 or definitive five-seed campaign is authorized or enabled.

Results go only to outputs/arc/combined-pilot/<run-id>/N<size>/<area>/<mode>/:
raw/usable catalogues, partition/support diagnostics, source/rate/config identity,
instance hashes, datasets/preprocessing time, per-job seconds, peak RSS, native
histories, front.json, method-fronts/, exact.json, PROGRESS/COMPLETE/BLOCKED.json.
Reported heuristic vectors must be consistent with the acquired-domain exact
reference. Cost and operational certification reuses the original validator with
an explicit historical-evaluator callback; its legacy default is unchanged.

## PR12 exceptions: bounded review, not a new cartographic project
Physical approaches are approved. Proximity does not authorize merging units,
and area=yes contours are not automatically physical arms. Existing inspection
reproduces1724included/109excluded units and38area cases (38/1724=2.20%).
The discrepancy is RESOLVED directly from the same PAIRS.json:329pairs,
266distinct first-column IDs and479distinct IDs across BOTH columns. The earlier
266count was an asymmetric endpoint count, not a different spatial population.
Mario's updated junction_review.py documents this, independently confirmed here.
The alternative-population checks230/323/479/525remain historical exploration;
no further audit or researcher decision is required to settle this count.

[Existing12maps](index.html), CASES.csv, PAIRS.json and input hashes remain intact.
Area examples include Plaça de Santa Maria and Pla de la Boqueria/La Rambla,
where polygon ends can masquerade as arms. Mario retains ownership of statistical
branch covariates/refits. Isolated cases do not block unrelated routing development.
Their actual optimization impact is NOT inferred from the2.20%unit fraction.
New-path, travelled-distance, feasible-solution and Pareto denominators do not yet
exist; SUPPORT.json and per-tour rejection stats will record them during the pilot.

## Validation and Research Explorer
59 focused tests include real native GLIMS search on a labelled tiny synthetic
instance with the approved101/100/20settings, completed-job resumption without
rerunning it, full scalarization/reporting, streaming composition, exact independent
tiny enumeration, origin/destination circulation, zero movement, missing rates and
partition conservation. TEST_RECORD.json records the final exact test count/time.
The prior27-tour evidence remains unchanged and is reused, not re-audited/refitted.

```
python -B -m unittest tests.test_combined_pilot tests.test_approved_combined tests.test_combined_history tests.test_intersection_visits tests.test_path_dp tests.test_path_exact tests.test_rate_integration tests.test_rate_interface tests.test_explorer_generation
python -B -m scripts.export_combined_explorer
python -B research-explorer/build.py --reuse-data
python -B -m scripts.check_combined_explorer
```
Explorer now explains the approved H, components, visits and acquisition proxy.
The combined-data loader consumes only real completed job/exact archives and
retains actual method provenance. New fronts/instances/geometries have separate
keys; old data.json/route-data.js remain unchanged. Current combined-case count
is ZERO. The original figures retain their original partial H; the combined
selector explicitly reports unavailable results. Individual tours and repeated
playback pass at1366×768and1920×1080; player core functions are unchanged.
The previous shared method-plot improvements remain preserved on PR11; no pending
PR was merged solely for this update. No real pilot performance/front is claimed.

## Delivered physical-intersection contract (prepared, not a statistical adoption)
The updated statistical branch preserves each Jidentifier but copies its physical
Pgroup rate to all members. Summing those copies would duplicate H. The routing
consumer therefore requires the explicit delivered cruces_fisicos.json mapping;
it never extracts identity from prose, groups by distance, averages inconsistent
rates, or modifies the statistical mapping. Equal copied rates become ONE canonical
Pcoefficient, while original Jrecords/provenance remain preserved. A circulation
index composes membership over the delivered group's existing nodes and evidence.
One continuous episode through two Jmembers charges Ponce; a genuine departure
and reentry can charge again. Literal-level mixing and mismatched rate/index
identities fail explicitly. This behavior is covered by a synthetic two-member test.

Final per-kilometre rates, including supplied predicted/imputed records, determine
statistical eligibility in the opt-in acquisition/evaluation path. The old U2
reference denominator flag cannot veto a supplied valid rate; it remains unchanged
for legacy campaigns. No missing rate becomes eligible and no denominator or
imputation is estimated by routing. Mario still must confirm the corrected
longitud_km/partition/event-assignment compatibility in the actual delivery.

A native run lock prevents duplicate writers; incomplete attempts are checkpointed
separately and can restart, while completed jobs are immutable resume boundaries.
Exact failures retain stats without an optimality claim. Both methods use actual
archived provenance; numerical reporting retains existing1e-9dominance/equality.

### Proportionate missing-rate acquisition
Combined OSRM acquisition explicitly enables guarded missing support only with
its positive600s/kmguard. Unknown statistical fractions are recorded separately,
not given zero rates or interpolated. The helper is strict by default; optional
prediction is restricted to delivered geometric-support density, not invented
annual node rates. Final evaluation, DP, exact certification and portfolio-front
construction still refuse required missing/null coefficients. Thus an isolated
unestimable unit need not prevent all profile preprocessing; affected candidate
paths/tours are identified before scientific comparison. The opt-in circulation
policy also ignores explicitly rejected membership evidence, rather than inventing
phantom visits. Legacy visit semantics remain unchanged.

## Focused merge closure
D2 entry: «D2 resolved — 2 December 2026» in docs/DECISIONS.md.
PR11 shared Pareto renderer and exact references coexist with PR14 combined
archives; templates, route adapters and animation are preserved from the tested
PR16 recovery. Use scripts/check_explorer_recovery.py for the combined UI check.
Local URL: file:///E:/UPV/Proyectos/Vehicles/pareto_project/research-explorer/index.html
Prepared configs agree on101/202/303/404/505 (pilot101); no past seed changed.
No campaign, OSRM rebuild or production model fit was performed in this merge.
