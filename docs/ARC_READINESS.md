# Arc routing: pre-definitive readiness (2026-11-28)

**Decision: retain the validated arc implementation; do not label or launch definitive experiments yet.** This is a scientific readiness gate, not a resource-admission barrier. No old campaign was resumed. No new optimization, fitting, geometry association, or routing was run for these checks.

## Evidence and scope

Reused 38 completed pilot field cases (28 N8, 10 bounded N20 driving), their acquired physical paths, all saved evaluations and search logs. New read-only analysis: `outputs/arc/readiness/20261128T122140Z/`; independent PBF/log provenance: `outputs/arc/readiness/20261128T121433Z/`. Reproduce finite checks with `.\.venv\Scripts\python.exe -B -m experiments.arc_readiness`. This creates a new evidence folder, not a campaign.

### Acquisition controls: sensitivity on the frozen pool only

Number of directed pairs whose selected available path changes at acquisition alpha=.9, relative to guard600 s/km:

| Pilot | OD pairs | guard0 | guard300 | guard1200 |
|---|---:|---:|---:|---:|
| N8 driving |72|9|0|0|
| N8 cycling |72|21|4|2|
| N8 walking |72|35|0|4|
| N20 driving |420|53|2|8|

At guard600, alpha=.25 instead of.5 changes6/3/7 N8 driving/cycling/walking choices and18 N20 driving choices; alpha=.75 instead of.5 changes1/6/19 and0 respectively. All counts concern **existing candidates**, not new physical paths. Screening uses normalized field, monetary travel coefficient and unsupported length; it does not reconstruct all stock soft road/turn penalties. It cannot establish OSRM acquisition sensitivity, path-set completeness, or changes in optimized fronts. Guard is routing-only impedance, never historical imputation, travel duration or operating cost. No new control values have been adopted.

### Other statistical acquisition fields

Within the same frozen pool, changing from observed2024-2025 to another available non-observed field changes preferred paths in31/32 driving,16/16 cycling,2/12 walking field/alpha screens (maximum22,13,1 directed pairs respectively; sizes differ). See `FROZEN_POOL_MODEL_SCREEN.json`. This justifies checking model-specific acquisition rather than assuming the selector is immaterial. **No additional model-specific OSRM acquisition or paired front comparison has been performed.** The effect on genuinely new paths/fronts is therefore unknown. Common pools across model comparisons remain intact.

### Restriction provenance: correction of earlier statement

The city PBF SHA256 `407dad74926b90f367fdaeb022fe4e38b1deab388e7c00c63cf47516b15d09c7` contains33,761 relations, including3,931 `type=restriction` relations (independent pyosmium). Saved driving preprocessing logs report3,909 parsed restrictions,83 invalid restrictions removed and3,689 constructed restriction-graph entries. These are different processing stages, not an arithmetic identity.

Exact logs: `cache/arc/datasets/{555adf1d0acdd3fcfb,b41644966b7a8ab6c0,e47c7f9c27e500fcf1}/preprocessing.log`; receipts/hash bindings are in the first N8 pilot's `driving_datasets.json`. The cycling/foot inherited stock profiles set `use_turn_restrictions=false`; their zero parser counts were mistakenly generalized to the input. **Driving already retained relation restrictions. No source repair is needed.** No claim of legal-access or loaded-cargo-bike certification follows; short stop witnesses do not certify arbitrary via-way state. Historical receipts remain unchanged; ARC_ROUTING.md and DEC/TEC carry the erratum.

### Search and convergence: substantive unresolved limitation

Analytical lower envelopes over all guide weights in[0,1] identify36 field/OD occurrences of nondominated available paths that no weighted guide can select, across10/38 field cases. These are not36 unique physical paths. A three-point regression fixture proves the mechanism: (C,H)=(0,10),(6,6),(10,0); the middle point is never a weighted winner but is the least-cost epsilon6-feasible alternative.

Of284 epsilon jobs,103 returned above the requested historical bound; none of those individual jobs discovered a bound-feasible solution. Across86 case/epsilon targets,18 were missed by **all** tested guide/seed jobs. Target bounds were derived from weighted-pilot front extrema; this is not proof of domain infeasibility. All feasible observed solutions remain archived; no infeasible return is represented as an epsilon optimum. Source: `GUIDE_LIMITATIONS.json`, underlying `search_jobs.json`.

Pooled curves reach99% of their own observed HV gain after4.84%-93.66% of calls (median30.29%). The reference is fixed per field:1.01 times prospective2N maximum acquired-OD coefficient bounds plus service/+1 constants. It is not a shared comparison scale across fields or newly enriched path pools. Curves concatenate different weights, targets and seeds; they cannot select a defensible per-job convergence budget. Existing pilots used10 native iterations (N8) and5 (N20), not a validated definitive stopping rule.

## Minimum next gate, without architectural redesign

1. Resolve or explicitly accept the epsilon path-choice restriction. Minimal candidate development: fixed-order single-leg path substitution using existing parallel paths, exact in-memory C/H updates and saved continuation/duration checks, with feasibility-first epsilon handling. Preserve native CWS/ILS sequence neighborhoods. This is a **proposal, not implemented or validated**; no exact constrained-optimization claim.
2. Measure per-native-job iteration/improvement histories with the existing GLIMS profiling interface, plus a bounded continuation on a predeclared sentinel case. Freeze normalization/reference for paired comparisons; pooled plateau alone is insufficient. Do not adopt larger arbitrary budgets.
3. Only then run a small predeclared acquisition sensitivity (intermediate weights, guard low/high, alternate admissible selector), reuse compiled datasets and mapping caches, freeze the union common path pool and compare fronts under matched budgets. Current pool screens cannot replace this test.
4. Launch N8/N20/N50 matrix and existing robustness only after these gates; preserve all prior portfolios. No definitive configs, convergence-derived budgets, robustness results or publication tables are claimed here.

Five focused tests pass, including native isolation, integrity/cost bookkeeping, sparse directed arcs, bad continuations, dominance and the analytical guide blind spot. The architecture and pilot reporting remain usable. The current deliverable is **partial readiness evidence with an explicit scientific gate**, not completion of the requested definitive campaign.
