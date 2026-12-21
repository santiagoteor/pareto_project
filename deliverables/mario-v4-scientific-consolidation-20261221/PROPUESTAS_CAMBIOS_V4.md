# Proposed amendments to manuscript v4

**For coauthor review only — not incorporated into Overleaf.** Basis: supplied PDF dated 21 December 2026, 20 pages, and the supplement at commit `87fc03d8f4ec51b77f417345a40ab5a010844b4e`. Preserve the supervisor-approved title. These are targeted clarifications, not a replacement manuscript.

## A. Fixed-plan dynamic programming — Section 4.2

**Current anchor:** “labels with the accumulated cost, H and duration”. The paragraph should also identify the last nonstationary path and the complete episode state; being at the same stop alone does not establish interchangeable continuations.

**Proposed text:**

For a fixed logistical plan, customer allocation and visit order are given, while the physical path on each directed leg remains a decision. For tour r=(v0=0,v1,…,vk,vk+1=0), let Pj denote the acquired paths from vj to vj+1. A label at layer j stores accumulated operating cost C, historical involvement H, elapsed tour duration t, the last nonstationary path a, and the intersection-episode boundary state b. Let z=(a,b). The latter records all open episode information required to count subsequent physical intersection visits consistently, including entry, exit and origin/destination conditions.

With Γ(z,p) indicating an archived admissible physical continuation and Φ(z,p) its updated state, the recurrence is

\[
 L_{j+1}(z')=\operatorname{ND}_{C,H,t}\{(C+c_p,\ H+h^{corr}_p+\delta(b,p),\ t+\tau_p):
 (C,H,t)\in L_j(z),\ p\in P_j,\ \Gamma(z,p),\ z'=\Phi(z,p),\ t+\tau_p\le T_{max}\}.
\]

Preparation and service initialize elapsed duration; service labour initializes cost. Capacity is checked from the fixed customer set of each tour. The function δ accounts for intersection contributions closed by an extension; remaining accepted contributions are added at tour completion. Unresolved episodes are rejected under the complete-support policy. Stationary service transfers retain individual customer identities and service requirements, while preserving the previous moving path for physical-continuation checks.

Within an identical layer and continuation state, a label is discarded only if another has no greater C, H and t and is strictly better in at least one of these quantities, or if the resource/objective triple is identical. This rule is safe provided that equal states admit the same future continuations and determine the same future objective increments. Every extension of a dominated label then has a no-worse counterpart from its dominator; induction over layers preserves nondominated objective vectors. Complete tour fronts are combined by nondominated Minkowski sums, F(S)=ND(F(r1)⊕…⊕F(rm)), since the operational duration bound applies to each tour and there is no fleet-wide summed-duration constraint.

This argument is conditional on state sufficiency, the acquired catalogue and the fixed evaluation rules. It does not imply exhaustive enumeration of physically distinct tied routes, exact optimization of customer grouping/order, or completeness over the road network. Floating-point comparisons retain original numerical precision; resource and epsilon feasibility use the implementation's stated numerical tolerances. The 24 synthetic comparisons against exhaustive path combinations provide regression evidence, not a universal mathematical proof.

**Sources:** `src/arc_routing/path_dp.py` (Label, fixed_tour, plan_front, resource_dominates); `combined_history.py` (VisitCost, CombinedFixedPlanDP); `catalogue.py` (last_moving, continuation_valid); four frozen kernels listed in `DP_TEST_RESULTS.json`. Exact symbol lines are indexed in `CODE_LOCATIONS.csv`.

**Citations for review:** Garaix et al. (2010), fixed-sequence path selection; Ben Ticha et al., multigraph routing (existing bibliography); Ren et al. (2025), DOI 10.1016/j.artint.2024.104260; Ahmadi et al. (2025), DOI 10.4230/LIPIcs.ESA.2025.97. These support the algorithmic context, not a proof of our particular episode implementation.

## B. Catalogue provenance and attrition — Section 4.1 and Limitations

**Current text to review:** the description of four nominal acquisition preferences and of paths excluded for missing historical coefficients. Do not equate that nominal query scheme with every effective reused catalogue.

**Proposed text:**

The experimental domains reuse acquired directed physical paths and compatible archived computations. The nominal acquisition preferences were π∈{0,0.5,0.75,0.9}; however, provenance records in reused pools also include earlier acquisition preferences, such as a different unsupported-support guard and a gamma–Poisson selector. All retained paths are evaluated under the same frozen E1 historical and operating definitions within their domain, irrespective of how a path was originally acquired. Acquisition preferences are not the weighted-sum optimization coefficients.

Recorded preparation receipts identify 1,242 rejected candidate paths across seven N50 domains; another N50 domain records no new rejection. At least 274 recorded rejects carry the economic-priority acquisition label (π=0). These counts concern recorded candidate paths, not travelled solution distances. They do not prove that the minimum-operating-cost feasible alternative was removed for any particular OD pair, since other retained paths may provide alternatives and the acquisition preference is not a network-wide cost-optimality certificate. Historical attrition records are incomplete: N8/N20 preparation receipts preserve previously validated partitions rather than all earlier rejections, and the final N50/B04/driving recovery has no complete final SUPPORT receipt. Therefore, a complete rejection proportion across all acquisition stages cannot be reported from these receipts alone.

Path exclusion for insufficient historical support restricts the feasible acquired domain and may affect the alternatives available to the optimizers. The exact N8 references are exact only for that acquired domain and its operational model; neither those references nor the heuristic fronts establish optimality over the entire street network.

**Sources:** `PATH_REJECTIONS_27.csv`, `PATH_REJECTION_DETAILS.json`, `ECONOMIC_REJECTED_EXAMPLES.json`, per-domain SUPPORT/MANIFEST paths, `configs/arc-definitive.json`. Twelve rejected IDs were not matched to the raw copies examined; economic counts for those domains remain lower bounds. Do not convert missing records to zero.

## C. Cycling interpretation — Sections 6.3, 7 and 9

**Current anchor:** “check how the selected routes use cycling infrastructure”. This future-work statement is appropriately cautious. Any stronger explanation linking lower H to greater cycle-lane use should remain unconfirmed.

**Proposed text:**

The larger relative historical-index reductions observed in cycling describe the studied instances and their modal coefficients; they do not establish that the selected routes are safer or that cycling infrastructure causes lower crash involvement. The SPF covariate indicates the presence of cycling infrastructure on a corridor, not the share of a delivery route physically travelled on a designated facility. Its fitted cycling coefficient is positive (1.367821109639282), an association in a crash-frequency model without traffic-exposure denominators, not evidence that infrastructure increases or reduces individual crash probability. Comparing infrastructure use would require an explicit definition distinguishing a street containing infrastructure from the specific installation traversed, path-level geometric/OSM evidence, and separate treatment of unclassified length. That percentage has not been measured in the archived 5%-allowance selections and is not inferred here.

**Sources:** E1 `analysis/MODEL_PARAMETERS.csv`, row corridor/cycling/carril_bici; `RESULTADOS_PRESUPUESTOS.csv`; archived path schemas. The v4 already treats the measurement as future work. Chen et al. (2025), DOI 10.1016/j.compenvurbsys.2025.102271, is a contextual citation, not evidence for the Barcelona result.

## D. Estimands and inference — Sections 5.3 and 6.2

**Current anchors:** “4.14 percentage points” and “A two-sided Wilcoxon signed-rank test”. Keep the existing estimand, clarify its distinction from the 135-pair summary.

**Proposed text:**

For each domain d and optimization seed s, let R_X,ds=100(H_A,ds−H_X,ds)/H_A,ds for the admissible selection at a 5% cost allowance. The within-pair benefit is Δ_ds=R_C,ds−R_B,ds. Its median over 135 pairs is 4.270355635687209 percentage points. The primary domain-level estimator first computes D_d=median_s Δ_ds and then median_d D_d, giving 4.1448915134913396 percentage points across 27 domains. These are different summaries; neither is obtained by subtracting the marginal median reductions of B and C.

The domain-resampling percentile interval is 2.0140636834162216–8.053169295461139 percentage points. The conditional signed-rank calculation has 23 positive nonzero domain summaries, four zeros and two-sided p=2.384185791015625×10^−7. Shared geography, rates and design features can induce dependence across domains, and five optimization seeds are algorithmic repetitions rather than independent demand samples. Consequently, these tests and bootstrap intervals are exploratory descriptions conditional on the benchmark, not population-level causal evidence.

**Sources:** original `RESULTADOS_PRESUPUESTOS.csv`; v2 `PAIRED_5PCT_135.csv`, `DOMAIN_AGGREGATES_27.csv`, `DOMAIN_STATISTICS.json`; identical translated tables checked in `TABLE_COMPARISON.json`.

## E. Post-hoc robustness and endpoint separation — Sections 6.4, 6.6 and Supplement S10

**Current text to review:** references to Table S25 and reductions under cost allowances. Do not describe the post-hoc recombination as additional independent optimization.

**Proposed text:**

Table S25 contains secondary, post-hoc selections from retained E1 portfolios. The method-only comparisons and common-reference variants do not rerun searches or change original objectives. When one A is used as the common reference within a domain, the corresponding fixed-plan B front is taken from the run that produced that A; C portfolios are assessed against the common cap without transferring discoveries between the original searches. The selection rule and deterministic tie-breaks are documented with the supplementary reproduction script.

A solution selected under a 5% cost allowance minimizes H among archived alternatives satisfying C≤1.05C_A, subject to the stated numerical feasibility convention. This is not generally the unrestricted minimum-H endpoint. The median selected C premium is EUR 0.8124353333333367, or 2.15695027229712%, relative to A; it is not automatically a premium relative to B.

Of the 405 original epsilon subproblems, 376 attained their bound and 29 did not. Compatible certified witnesses found elsewhere demonstrate that those missed targets are not established infeasibilities; they remain external evidence and are not credited as successes or discoveries of the original epsilon searches. No E2/E3 pilot output enters these E1 summaries.

**Sources:** `S25_CROSSCHECK.csv`/`.json`, `audit_s25.py`; `COMPARACIONES_EMPAREJADAS.csv` describes unconstrained endpoints whereas `RESULTADOS_PRESUPUESTOS.csv` describes budget selections; `EPSILON_ORIGINAL.csv` and `SUBPROBLEMAS_EPSILON.csv` retain original attainment/provenance.

## Editorial disposition

Incorporation, wording and citation selection require Mario/coauthor review. No manuscript, numerical result, rate, threshold or sealed archive was changed. Do not add a blanket “validated” claim: domain-wide geometric state sufficiency, historical hardware identity and complete attrition coverage remain separately qualified.