# Fixed-plan path DP: development session and scientific handover

1 December 2026. **Isolated development results; definitive methodological adoption pending review.** Read `RESEARCH_CHARTER.md`, `AGENTS.md`, this report and `MARIO_POINT_STATUS.md` before continuing. The previous N50 campaign remains stopped. No manuscript, original instance, historical assignment, acquired path pool or native GLIMS source was changed.

## Main result

The independent path evaluator is implemented and tested. For a fixed customer sequence and tour partition it jointly selects compatible physical paths using nondominated cost/history/duration labels. It handles complete-solution weighted and epsilon evaluations, including minimum historical-bound violation, and contributes feasible nondominated discoveries to the existing archive. Native GLIMS sequence neighborhoods remain heuristic and unchanged. The application remains biobjective delivery planning, not development of a superior metaheuristic or crash prediction.

The session produced **193 sealed search portfolios / 1,521 scalarization jobs**, **nine complete exact N8 references**, one combined enumeration/visit/demand diagnostic and **three isolated low-demand exact references**:206 sealed tasks. Experimental outputs are separate from previous campaigns.

## Quantitative comparison

All pilots use the existing observed2024–2025 partial corridor index and acquired common path pools. B04=Ribera; B08=Antiga Esquerra; B10=Sant Antoni. Paired arms have the same seed, per-job ceiling200distinct complete plans, iteration/patience settings and scalarization allocations. Realized consumption can differ after native stopping. Five N20 seeds:42,101,202,307,509.

|Comparison|Matched pairs|HV greater / equal / lower for right arm|Median right/left search+validation time|
|---|---:|---:|---:|
|N8 baseline → DP,40iterations|9|0 / 9 / 0|0.623|
|N20 baseline → DP,40iterations|45|20 / 25 / 0|0.522|
|N20 baseline → DP,100iterations,three cases|15|5 / 10 / 0|0.557|
|N20 baseline_adaptive → dp_adaptive|15|7 / 8 / 0|0.679|
|N8 Antiga walking baseline_adaptive → dp_adaptive|5|0 / 5 / 0|0.804|
|N20 economic-only DP → multigraph DP|15|12 / 0 / 3|1.357|

HV differences within1e-10 are classified equal in this diagnostic. These descriptive times include archive observation and per-job independent validation; input loading is recorded separately. DP fronts are cached across scalarizations within a worker, not imported from previous optimization results. Peak recorded search-worker RSS was212.89MB. This is not a controlled hardware benchmark or a claim of algorithm superiority. IGD+ uses complete acquired-domain exact N8 references; N20 uses a common empirical union across retained comparable cases/seeds, not ground truth. The original prospective case bounds define the HV reference and normalization. Values are not pooled across modes as safety rankings.

### N8 finite-domain exactness

|Neighborhood|Driving vectors|Cycling vectors|Walking vectors|
|---|---:|---:|---:|
|Ribera|2|1|1|
|Antiga Esquerra|3|31|3|
|Sant Antoni|11|15|1|

Both evaluators cover all nine exact acquired-domain objective fronts within the existing scientific tolerance; normalized IGD+ is at numerical roundoff (at most about3.5e-17). Held–Karp includes customer subsets, incoming physical paths, operational capacity/duration, certified stop continuation, return legs and independent-tour partitioning. It does not certify the full road network or enumerate all equal-objective physical realizations.

Conservative raw exact floating labels are preserved. In Ribera driving, a raw third label has higher cost but only about4e-16 lower H; existing1e-9 scientific dominance removes that apparent compromise in reporting. `EXACT_REFERENCES.csv` distinguishes raw receipt counts from the scientific projection. No exact result or scientific tolerance was overwritten.

Nine exact runs took0.97–5.58s each including loading; maximum exact-worker RSS145.91MB. A separately derived realN5 Sant Antoni driving subset agrees with independent exhaustive enumeration:501plans,3,350feasible physical combinations and7vectors (0.36s). This subset is a correctness diagnostic, not a new experimental instance.

### Search adequacy and epsilon

- Adaptive guidance reached3/3targets in each of five N8 Antiga walking seeds. The previous guide reached2/3 in seed42 even though its case archive and exact reference contained a feasible witness. Adaptive and legacy allocations differ (six versus nine jobs); this is a targeted diagnostic, not an equal-total-budget causal comparison.
- Across the full N20 legacy-guide40iteration matrix, both evaluators reached92/120target positions. The three-case adaptive comparison reached33/45 in each arm. Exact fixed-plan path selection does not remove customer-order exploration limitations. Across all epsilon jobs,162missed jobs have a same-case feasible archive witness. A missed epsilon target must never be reported as an infeasible bound.
- Moving40→100iterations improves HV in8/15matched N20 cases for each evaluator and leaves7unchanged. No case loses HV. The100iteration arms reached up to90iterations; none hit100. However13/135jobs per arm hit the200plan ceiling. Patience/cap/ceiling flags are recorded separately and can overlap. A100maximum with patience20 is supported as a bounded development setting, not demonstrated N50 convergence.
- Multigraph search has lower HV than economic-only search in three pairs. Their seven missing single-path witnesses all belong to complete plans not visited by the corresponding multigraph search. This is a finite-search exploration limitation, not evidence that the larger feasible path domain has an inferior optimum. No witness was injected retrospectively to improve reported fronts.

## Logistics trade-offs and historical support

For N20 Sant Antoni cycling/seed42/DP40, the cost endpoint is41.8768EUR with H=4.55115; the minimum-H endpoint costs56.7033EUR with H=1.93914. Valid linear coverage changes72.74%→62.14%, and unknown length changes2.024→4.991km. The economic premium and lower observed partial index are real modeled outputs, but incomplete support prevents interpreting the latter as a complete-route safety reduction. Antiga cycling similarly changes36.6217→46.4794EUR and H7.93515→2.23179, with coverage75.09%→72.60%.

Keep the nodal component independent. Do not equate observed zeros, missing support, imputed values or actual accident probabilities. The Ribera N8 cycling singleton with observed zero retains these limitations.

## Other focused findings

- **Path diversity:** in N20, OD pairs with multiple archived paths range17.38–62.86% for walking,18.57–39.05% for driving and78.10–90.00% for cycling. Directed identities and existing continuation certificates are retained. The economic-only ablation uses original acquisition attempts when merged summary tags omit the economic label. Its15initial pre-search tag-lookup failures and exact source were archived; all15retries completed after two focused provenance tests. No arbitrary cheapest-path substitute or network query was used.
- **Visits:** full-tour certification and the proposed sum of per-leg visits excluding origins agree in22/27endpoint-witness tours. Five tours differ at nine unit/tour records; both undercount and overcount occur. `VISIT_DIFFERENCES.csv` identifies the units and pending counts. Retain complete-tour certification. An origin-exclusion shortcut alone is not a validated compositional visit rule.
- **Alternative demand:** synthetic seeded1–3parcel vectors remain separate. Exact N8 walking diagnostics yield Ribera19parcels/1tour/2vectors, Antiga14/1/5 and Sant Antoni22/2/2; all replay checks pass. At N50 totals98,90,95 require at least2bike tours at original capacity60. Capacity lower bounds do not prove actual N20/N50 tour counts or empirical demand realism.
- **Former continuity failure:** the existing separately certified B08 driving amendment already completed10search+10robustness stages for both N20 and N50. Development N20 uses that amended catalogue; original failed evidence remains unchanged. No old N50 work was resumed.
- **Future rates:** `RateBundle` validates period, modal group, source, units, nonnegative finite means and per-unit provenance; missing coefficients never silently become zero or mean rates. Corridor, intersection and predicted contributions remain separate. No speculative SPF/EB, uncertain-event redistribution, imputation or nodal objective was activated.

## Validation and integrity

Eighteen focused tests passed during the session:6DP,2independent exact/brute,6existing arc regressions,2rate-import and2acquisition-provenance tests. Every reported search/exact solution was replayed independently for deliveries, capacity, per-tour duration, directed OD identity, continuation, original GLIMS costs and H. Maximum complete-receipt replay discrepancies:2.85e-14EUR and1.43e-14H (rounded-up bounds).

Focused integrity checks cover206sealed receipts and referenced frozen catalogues/instances. Fourteen byte-addressed source objects recover all recorded source requirements, including intermediate versions; zero missing. See `analysis/INTEGRITY.json` and `frozen_sources/INDEX.json`. No migration audit, statistical refit, new OSRM query or definitive campaign was performed. Raw exact receipts and failed-attempt evidence are preserved.

## Reproduction and locations

- Code/worktree: `E:/UPV/Proyectos/Vehicles/pareto_project_dp_20261201`.
- Branch: `development/path-dp-20261201`; milestones `be530c3`, `ce43cda`, `c955f55`, followed by the final evidence commit in branch history. No merge to main.
- Data/interpreter: `E:/UPV/Proyectos/Vehicles/pareto_project` and its `.venv/Scripts/python.exe`.
- Outputs: `outputs/development/path-dp-20261201` under the data project. Each case retains TASK/INPUTS/SOURCES, job receipts, histories, source ZIP where applicable, front, SVG, logs, EXIT and COMPLETE.
- Configuration: `configs/path-dp-session.json`; exact historical PowerShell commands: `COMMANDS.ps1`. The session clock is a real execution limit, not a timestamp to silently extend for later runs.
- Read-only analysis: `report_path_dp.py`, `summarize_path_dp.py`, `path_dp_diagnostics_report.py`, `path_dp_sensitivity_report.py`, `seal_path_dp_evidence.py` in `scripts/`.
- Main tables: `analysis/COMPARISONS.csv`, `PAIRED.csv`, `EXACT_REFERENCES.csv`, `JOB_TERMINATION.csv`, `EPSILON_ATTAINMENT.csv`, `PATH_DIVERSITY.csv`, `ENDPOINT_COVERAGE.csv`, `VISIT_DIFFERENCES.csv` and sensitivity JSONs. SVGs are in the same folder.
- Local Explorer: `research-explorer/index.html` links to `research-explorer/development/index.html`. Its new evidence is separate from unchanged original `data.json`, manuscript PDF and previous proposal snapshot. Browser checks cover1366×768light/dark,1920×1080light and390×844; point inspection, exact overlays, absent-case handling and no page overflow pass.

## Handover to Mario and Claude

Recommend reviewing and retaining the independent DP evaluator and finite-domain exact reference. Do not infer universal heuristic dominance from the paired results. Review `MARIO_POINT_STATUS.md` for all31points.

Pending scientific agreements: Mario's actual SPF/EB rate delivery and units; any corridor/intersection/imputation combination; reliable compositional node visits; whether1–3parcel demand is justified; and definitive search budgets including N50 adequacy. Current pilot epsilon anchors intentionally reuse common saved weighted-run endpoints to control comparisons; production anchor generation and any adaptive-price scheme need explicit subsequent design/testing. No NSGA-II or replacement definitive campaign was launched.

The updated PDF and full session instructions remain local. Automated approval review rejected their upload as potentially sensitive collaborator material; code and derived results are published independently. Do not upload those originals without explicit permission.

Final completion time, clean process status and synchronization are recorded in `SESSION_COMPLETE.json` and the final handover section. Earlier N50 checkpoint/recovery commands are historical, not instructions to restart it.
