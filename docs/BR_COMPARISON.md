# Controlled BR-v2 comparison ?4December2026

Researcher approval:BR-G0 versus BR-T0; seeds101,202,303,404,505;100maximum
iterations,patience20,candidate_limit12. Same construction/reconstruction/local
operators, costs, rates, constraints, scalarizations and prepared domain per case.
No cross-method incumbents or archives; scalarization-independent completed DP
labels may be reused. Experimental certification cache remains0by default.

Cases:A=N20/B04/driving,B=N8/B10/driving,C=N20/B10/walking. A's canonical0.2m
failed independent service for customer14. The explicitly approved fallback
T(L)=min(5,max(1,.01L))m, using physical edge length, passes full singleton-plan
certification. A uses adaptive; B/C canonical0.2. Both variants use exactly the
same rule within a case. No rates, geometries, assignments or physical times changed.
Default endpoint rule remains canonical. Regression covers stationary0, unknown
support, literal levels/area exclusions, genuine reentry and OD composition.

Original3epsilon targets/guides are frozen from previously certified case metadata,
not generated from each new run's endpoint discoveries. Every run uses new output
and source identities. Historical101runs use different active-source/cache setup;
new101runs are explicitly separate, not overwritten. B's existing exact acquired-
domain reference is reused only after identical index and input hashes. Exact cost
for each epsilon is extracted from that reference; unavailable admissible search
results are blank, not infeasibility claims.

Official entry point:experiments.br_comparison stages prepare,worker,coordinate,
report. Frozen runtime and PLAN.json are under the new campaign. Controller skips
sealed cases, compute skips sealed scalarizations; interrupted scalarization restarts
its seed. Partial attempts are preserved, not certified. Sequential processes avoid
multiple large contexts. New tasks stop06:00local; DP cooperative deadline06:45;
controller safety termination06:50; independent guard06:55; final cutoff07:00.
No N50 or general campaign. C follows balanced A/B; C seed101first, then paired
additional seeds only while launch window remains.

RESULTS.csv,EPSILON.csv,AGGREGATES.csv,PAIRED.csv and REPORT.json are generated
from certified results. Case-wise normalization uses common min/range over the
completed pool plus exact reference;HV reference(1.05,1.05).IGD+uses exact B or
explicitly empirical pooled A/C. Interim normalization is provisional. Record
mean/median/sample SD/min/max and paired seed deltas; no five-seed superiority
claim. Unique physical alternatives and exact objective vectors remain distinct.
DP/materialization are subsets of search time; case preparation/consolidation
appear on each method row and must not be summed twice. Job serialization timed
separately. Raw per-job profiles/history remain archived. Reporting caches only
immutable sealed-input summaries, never optimizer solutions.


## Completed A/B controls (preliminary algorithm evidence)

All20variant/seed/case combinations and160scalarizations are complete and certified.
Both variants share identical domain/configuration except distribution and identical
scientific modules for every paired seed (10checks pass). A uses the approved
adaptive fallback; B canonical0.2. Frozen analysis:outputs/arc/br-comparison-20261204/
analysis/AB-validated (corrected report);80input hashes preserved in
analysis/AB-complete/FREEZE.json. C is still executing and is not
silently included in this completed A/B block.

|Case/method|Mean normalized HV BR-G0|Mean normalized HV BR-T0|Reference|
|---|---:|---:|---|
|A weighted|0.794390|0.520859|Common empirical A cohort|
|A epsilon|0.511235|0|Common empirical A cohort|
|B weighted|1.007263|1.007062|Existing exact B acquired domain|
|B epsilon|1.005156|1.004752|Existing exact B acquired domain|

In B,weighted G0recovers5/5exact vectors in all5seeds; T0does so in4seeds
(4/5in the remaining one). Epsilon G0recovers4/5in every seed; T0recovers3/5
twice and4/5three times. Both variants reach all15Btargets. Maximum Brelative
cost gaps against exact epsilon optima:0.351179%G0,0.737505%T0. See EPSILON.csv
for each actual optimum and seed. Mean search times including DP:weighted B
4.177sG0/6.672sT0;epsilon B1.637s/2.480s,excluding preparation/certification/write.
These are observed timings,not algorithm superiority evidence.

In A,G0reaches only3of15epsilon targets,T0none. Empty admissible portfolios have
HV0(mathematically empty dominated volume),not historical H0; IGD+is undefined
and omitted,with sample sizes explicit. This is a material independent-epsilon
search limitation,not proof that the targets are infeasible. Weighted results and
other searches are never transferred to repair those failures.

Provisional recommendation from A/B:prefer BR-G0 as the operational candidate
for further evaluation,because observed approximation quality is at least as good
and search times lower in this limited design. Retain T0as the comparator until C
is assessed. Do not claim statistically conclusive superiority or adopt a definitive
campaign configuration automatically. Epsilon target attainment remains a limitation.

Memory fields are process high-water RSS through each job,not method-isolated
incremental peaks. DP/materialization are included in search times. The independent
final publisher produces canonical counts,numeric normalization bounds,exact epsilon
gaps,all numeric aggregates and paired-domain receipts under analysis/validated-
comparison after the controller closes. The running frozen reporter remains unchanged.


### Reporting convention clarification

Canonical vector counts are read from the certified COMPLETE.json metadata and
use the existing greedy maximum-coordinate tolerance1e-9 distinct_vectors function,
not decimal rounding. Exact numerical counts remain separate. The archive itself
never uses this tolerance grouping for acceleration. Empirical IGD+reference sets
are deduplicated by exact objectives so repeated attainment by different seeds or
methods cannot weight a point multiple times. Earlier AB-complete remains archived;
its duplicate-weighted empirical IGD+is superseded by AB-validated. Objective values,
HV,exact B references,epsilon cost gaps and optimizer outputs are unchanged.

The active frozen runtime r2continues unaffected. Current canonical reporting code
is used only by the independent final publisher after the controller closes. Final
source-checked analysis appears in analysis/validated-comparison. Raw root reports
are live telemetry; use the validated analysis for scientific interpretation.

Resume while the authorized window remains,ONLY after checking that no current
controller or workers are alive:

```powershell
Set-Location 'E:/UPV/Proyectos/Vehicles/pareto_project/research/runtime-snapshots/br-comparison-20261204-r2'
$env:PARETO_PROJECT_ROOT='E:/UPV/Proyectos/Vehicles/pareto_project'
$env:PYTHONHASHSEED='101'
& 'E:/UPV/Proyectos/Vehicles/pareto_project/.venv/Scripts/python.exe' -B -m experiments.br_comparison --stage coordinate --root 'E:/UPV/Proyectos/Vehicles/pareto_project/outputs/arc/br-comparison-20261204'
```

This skips sealed cases and scalarizations. Do not use changed root source to resume
frozen jobs. After07:00a new authorized execution window and explicit deadline
amendment are necessary. Check ACTIVE.json,STATUS.json,GUARD.json and the logs;
old .errfiles retain the documented first import-failure attempt. Current results
are identified by COMPLETE.json/IDENTITY.json,not stale error text.


## Initial mandatory matrix complete

The frozen initial-ABC analysis contains22cases/176certified scalarizations:
A/Bboth distributions×5seeds andCboth distributions×seed101.11paired-domain,
configuration and scientific-source checks pass. Existing Bexact references were
copied after equivalence checks,not recomputed. Source manifest88hashes and the
Spanish assessment are in analysis/initial-ABC.

C101qualifies the A/Brecommendation:triangular has higher normalizedHV
(weighted1.047688vs1.008494;epsilon0.996998vs0.938140),lower empiricalIGD+,
and reaches the same3/3epsilon targets. Its search is slower(276.767svs166.996s)
but end-to-end faster(1466.151svs1874.699s),owing to different certification/
serialization effort. N20has no exact reference. This single paired seed does not
establish a general winner; further already-authorized Cseeds remain running.
Keep G0provisionally preferred from complete A/B,but defer a unique definitive
choice until those data are reviewed. No additional algorithm development is proposed.
