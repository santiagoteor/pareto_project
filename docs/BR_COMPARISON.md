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
