# Integrating Road Safety into Last-Mile Distribution Planning: A Multi-Objective Optimization Approach Using Open Data from Barcelona

**Coauthor review proposal — final-campaign evidence, 6 December 2026.** This new document does not replace ARTICLE_COMPLETE.md, its authorship or approved abstract. Sources: pareto_project/docs/scientific-final; original experiment artifacts remain immutable.

## Proposed abstract

Urban delivery planning commonly minimizes modeled operating cost, while historical crash involvement can provide an additional spatial criterion for comparing feasible distribution alternatives. We study this trade-off in three Barcelona neighborhoods and three delivery modes using municipal open data and acquired directed physical paths. The combined historical objective integrates traveled corridor distances weighted by annual mode-specific SPF–Empirical Bayes rates and physical intersection visits weighted by annual intersection rates. Three strategies distinguish economic planning (A), biobjective physical-path selection under A's fixed customer grouping and order (B), and integrated grouping, order and path planning (C). The final design comprises 27 scenarios with 8, 20 or 50 customers and five optimization seeds per scenario, giving 135 paired comparisons. Under additional cost budgets of 1% and 5%, the descriptive median reductions in H are 5.33% and 5.95% for B and 7.51% and 9.75% for C, respectively. These are paired algorithmic comparisons within the specified design, not estimates of real-world crash reduction. Exact references for nine N8 acquired domains qualify heuristic search adequacy; N20/N50 references are preliminary. The study provides discrete economic–historical-involvement alternatives for logistics planning, while preserving the distinction between historical association, individual crash probability and causal safety effects.

## 1. Introduction

City-logistics and last-mile reviews provide the operational setting [@R6; @R7]. Existing work compares cargo-cycle/truck costs and van–porter arrangements [@R1; @R2], whereas safe-routing reviews establish a broader risk-sensitive routing context [@R3]. These precedents motivate, rather than establish the novelty of, the present applied cost–historical-involvement comparison.

The scientific contribution is an applied decomposition of how historical crash information changes last-mile plans: whether physical-path choice alone offers alternatives to an economic plan and what additional trade-offs emerge when customer groupings and visit orders may change. The contribution is not a new metaheuristic or a validated crash-prediction system. The literature review and verified citation keys must be reused from the authoritative manuscript bibliography before this proposal is integrated. **[COAUTHOR CHECK: integrate the existing verified logistics, alternative-path routing and SPF–EB references; no new references have been invented here.]**

## 2. Problem and historical objective

A solution specifies customer allocation to tours, within-tour order and one acquired directed physical path for every consecutive service transition. It must deliver all parcels within the existing capacities, preparation/service times, maximum tour durations and physical-continuity constraints. Operating cost C is computed by the unchanged GLIMS-derived economic functions, using physical distance and duration; acquisition penalties do not alter reported travel times or costs.

The second objective is

H(S) = Σ_e d_e(S) λ_e + Σ_j n_j(S) ρ_j,

where d_e is traveled corridor distance in kilometers, λ_e an annual modal corridor rate per kilometer, n_j the number of genuine visits to a physical intersection and ρ_j its annual rate. Repeated travel and genuine reentries contribute repeatedly; consecutive path fragments inside one continuous visit do not create extra visits. Logical service identities remain distinct at coincident coordinates, while stationary transitions create no artificial physical travel or visits. Corridor and intersection components remain separately reportable. Unsupported or unknown rates are not treated as zeros.

SPF–EB delivery metadata and coefficients are transcribed, without fitting, in MODEL_PARAMETERS.csv and MODEL_METADATA.csv. **[COAUTHOR CHECK: verify linkage of the statistical metadata exports to the frozen production bundles, distributional parameterization, uncertainty and validation interpretation before adopting this paragraph as final statistical reporting.]** The length coefficient is estimated rather than fixed as an offset; physical intersection grouping and corrected corridor denominators are used as documented in the approved implementation.

Short access fragments may use the approved mode-specific contextual projection to an adjacent supported physical corridor within a 50 m bound. Such contributions are spatial approximations, distinguished from direct OSM-lineage support; they do not justify inventing connectivity or modifying physical OSRM times. Controlled reserve-customer substitutions and coincident-service recovery are traced in the frozen domain records.

The existing statistical validation report finds SPF better than its null comparison in12 temporal/spatial tests by the reported likelihood criterion. EB improves the likelihood comparison against raw history, while raw history has lower MAE in all six temporal comparisons. Fractional event allocations imply quasi-likelihood interpretation; reported paired intervals do not account for spatial dependence, and SPF calibration is not a measured calibration of EB. These qualified findings support a historical planning index, not a claim of improved route-level crash prediction. The source report and complete coefficients are retained in statistical-evidence/ and MODEL_PARAMETERS.csv.

### 2.1. Planning formulation

Let Ω_m denote complete service plans using the acquired directed paths for mode m, with compatible physical continuations. We minimize (C_GLIMS(S;θ_m), H(S)) over S∈Ω_m. Every customer is served once, each tour satisfies Σq_i≤Q_m and T_t≤T_m^max, and each consecutive service transition selects one acquired physical path. No fixed fleet or single-courier constraint is added. θ_m, capacities, preparation/service times and duration limits are transcribed in OPERATIONAL_PARAMETERS.csv. Weighted search guides plan exploration using normalized C and H; epsilon search minimizes C subject to H≤epsilon. Dominance is componentwise minimization with one strict improvement, keeping physical witnesses distinct from objective vectors. These are expository statements of the existing model, not new constraints.

## 3. Solution methodology

Classical savings and iterated-local-search references are retained [@R15; @R16]; weighted-sum and epsilon-constraint scalarizations follow the established literature [@R19; @R5]. The closed architecture combines geometric BR-G0 CWS/ILS, the corrected H1 candidate treatment, a common prospective initialization, exact biobjective dynamic programming for fixed customer plans and independent weighted-sum and epsilon-constraint searches thereafter. The common initialization uses economic, historical and compromise guidance; it is not selected retrospectively from the final portfolios. A has an economic-search budget of 2,400 queried plans. Each independent C optimizer has its own approved budget of 2,400 queried plans, including initialization, distributed over five weighted jobs (weights 0, 0.25, 0.5, 0.75, 1) or three frozen epsilon targets. The C union thus aggregates two optimizers and is not an equal-total-effort competitor to A. B performs full fixed-plan path DP rather than a customer-plan search. Cache reuse does not enlarge this search budget. Seeds are 101, 202, 303, 404 and 505; the maximum iteration count and patience remain 100 and 20.

Exact N8 results concern the acquired finite path domain and operational model. They do not prove global Pareto optimality over every physically possible city route. All reported fronts preserve method provenance; exploratory discoveries must not be described as admissible solutions to an epsilon target they violate.

For each queried plan, DP retains the complete nondominated physical-path front. Scalarization selects an incumbent for the search trajectory; the certified archive is not restricted to the final scalarization winner. This allows a weighted-guided plan search to retain vectors beyond its scalar optimum. Epsilon results distinguish target-admissible solutions from exploratory discoveries.

## 4. Experimental design

Sant Antoni (B10), Sant Pere–Santa Caterina–la Ribera (B04) and l’Antiga Esquerra de l’Eixample (B08) are crossed with driving, cycling and walking and N8/N20/N50. Demand is 60/150/375 parcels, respectively. The microhubs are Ecopol–Mercat del Ninot and Vanapedal–Estació de França as specified by each frozen instance. These are modeled operational scenarios, not reproductions of a verified commercial operation. Instances, replacements and physical-network recovery records are preserved; customer selection did not use favorable cost or H outcomes.

A searches for an economic plan within the common acquired catalogue and common prospective initialization. It is a modeled economic reference, not an observed operator plan or a proven global cost minimum. Acquisition uses preferences 0, 0.5, 0.75 and 0.9, distinct from optimization scalarization weights. Epsilon fractions 0.25, 0.5 and 0.75 are frozen from exact N8 or preliminary N20/N50 references before the five evaluation seeds; preliminary optimization uses seed 42. B retains exactly A's tours and customer order and computes alternative paths through DP. C jointly explores plans and paths. All share the same scenario inputs, rates, physical domain, operational/economic assumptions and corresponding optimization seed. A mathematical inclusion of feasible choices does not ensure the heuristic C search rediscovers every B alternative. No B witnesses are retrospectively credited to C.

## 5. Results

The final campaign contains 27 prepared domains and 135 completed A/B/C comparisons, nine exact N8 references and 18 preliminary N20/N50 references. All original results are preserved. The audit verified 474,088 certificate references in 32 databases; this is neither a count of unique physical solutions nor a new geometric certification of every solution.

### 5.1. Budget-conditioned trade-offs

For each paired case, the cost allowance is C_A(1+p), p in {0, 0.01, 0.05, 0.10}; among actually archived B or C alternatives, we select the minimum H satisfying that allowance. The analysis contains 1,080 rows. There are 1,074 admissible selections; the six absent selections concern C under the zero-premium allowance. Missing alternatives remain missing.

|Additional budget|B available|B median H reduction|C available|C median H reduction|
|---:|---:|---:|---:|---:|
|0%|135/135|0.00%|129/135|0.00%|
|1%|135/135|5.33%|135/135|7.51%|
|5%|135/135|5.95%|135/135|9.75%|
|10%|135/135|5.95%|135/135|9.75%|

At +5% cost allowance, the median paired reduction is 5.95% for B and 9.75% for C. These two medians must not be subtracted and described as the median additional integrated benefit; the paired B–C differences are provided separately. The only negative raw paired B–C benefit is 1.58×10⁻⁹ H units (N50/B08/walking, seed505, zero-premium allowance). It remains in the tables but is not interpreted as a substantive search-quality loss. By contrast, the six absent C zero-premium selections involve economic gaps of approximately EUR0.018–0.395 above A, rather than numerical H differences. Similar +5% and +10% medians show saturation of these retained portfolios; they do not prove that no better paths or plans exist outside them.

### 5.2. Exact validation and algorithmic variability

Across the nine N8 cases and five seeds, weighted sum recovers every exact vector in45/45 case–seed views, epsilon-constraint in5/45, and the nondominated union in45/45. The union is not an independent optimizer. Three constrained targets need not recover the complete unconstrained frontier; these counts do not alone rank the methods. VALIDACION_N8.csv reports coverage, IGD+ and endpoint gaps against common frozen references. Physical witnesses sharing an objective vector are distinguished from distinct vectors.

The original independent epsilon jobs attain 376/405 targets:135/135 for N8,119/135 for N20 and122/135 for N50. For all135 N8 jobs, the best attained cost matches the acquired-domain exact admissible cost to numerical precision (maximum absolute gap below4×10⁻¹⁵ EUR). Thus incomplete recovery of the unconstrained global frontier by epsilon does not indicate failure of these N8 constrained subproblems. The29 missed larger-instance targets are recorded as search outcomes, not proofs of infeasibility; no cross-discovered solution is credited as an independent epsilon attainment. See SUBPROBLEMAS_EPSILON.csv.

At the5% budget, the median paired additional H reduction of C relative to B, normalized by each case’s H_A, is4.27 percentage points. This is computed from paired differences, not from subtraction of the two marginal medians.

### 5.3. Computational effort

The sum of sealed per-cell wall_seconds is 37,794.10 s (10.50 h). This excludes some loading/preparation and is not elapsed campaign duration. Per-job reporting separates search, nested DP, pool retrieval and certification/storage where available. Nested DP time must not be added again to total search. Timing comparisons are conditioned on cache order and machine load; cumulative process RSS is not necessarily isolated job memory.

### 5.4. Figures and detailed evidence

Publication SVG/PDF/PNG files show each scenario at the predeclared seed 101, preserving all scenarios rather than selecting favorable outcomes. Separate figures compare A/B/C, weighted and epsilon fronts with exact N8 references, and all five seeds under discrete budget allowances. The complete 27-scenario and five-seed tables form the supplement. No interpolation of feasible solutions is shown.

## 6. Discussion

B isolates what can change through physical routing without reorganizing deliveries. C evaluates the additional opportunity offered by changes in customer grouping and order. The results support an operational interpretation in terms of economic premiums and changes in a historical planning index. They do not demonstrate accident prevention or a causal neighborhood/mode effect. Reductions in H can be discussed jointly with unchanged or altered tours, but differences in support and modal statistical populations constrain absolute comparisons.

The study is a reproducible application of established search and dynamic programming, rather than a metaheuristic competition. Exact small-domain references qualify search adequacy. Preserving absent C zero-premium alternatives and tiny numerical differences without exaggeration is important: the larger integrated feasible domain does not turn finite-budget search into a global optimizer. Five seeds measure algorithmic variation on each fixed instance, not urban sampling uncertainty.

## 7. Limitations

The domain consists of acquired paths, customer instances are synthetic, service locations are network-adjusted and physical accessibility/legal cargo-bicycle feasibility is not certified solely by OSRM. H lacks complete comparable modal exposure denominators and is not an individual accident probability. Unknown coefficients are not assigned zero. Seed variability is not uncertainty in the estimated historical rates; it does not propagate coefficient uncertainty. Model coefficients and external validation must be reviewed with the statistical coauthor. Publication rights and long-term distribution of large inputs and physical archives remain to be settled. The original 61-parcel Sant Antoni and previous partial-index experiments remain distinct historical evidence and are not pooled with this definitive combined-H campaign.

## 8. Conclusions

The final design provides 135 paired comparisons separating economic planning, path-only change and integrated planning. Discrete budgets reveal opportunities to lower the historical involvement index under modest modeled cost allowances, with variation and occasional heuristic shortfalls retained transparently. The principal output is a set of feasible cost–historical-involvement alternatives for planning, not a claim of measured real-world safety improvement.

## Data, code and supplementary availability (proposal)

Code consolidation is prepared on santiago/scientific-consolidation-20261206; final commit and PR status must be inserted after remote verification. Compact evidence, source hashes, analysis modules, notebooks and tables are under docs/scientific-final and notebooks in pareto_project. Large archived domains, SQLite and snapshots are preserved locally and require a verified external distribution package before a public reproducibility claim. No external backup has been claimed. Author contributions, funding, conflicts, ethics/data declarations and the final author-approved abstract remain unchanged in the authoritative manuscript and require confirmation before submission.

## Bibliography integration

Citation keys refer to the unchanged authoritative `../references.bib`. Reading/verification status remains in the existing bibliographic records. This proposal introduces no new bibliographic entries and does not claim a systematic literature review or unverified novelty.
