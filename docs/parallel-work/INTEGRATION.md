# Current integration note — 2 December 2026

D2 is resolved: combined H and circulation episodes are approved and implemented
in PR14. Acquisition uses approved unique-support distribution, not entry tolls.
PR12/15 statistical source is merged. Final artifacts and support compatibility
remain a separate gate; no scientific delivery flag is set by this note.
Prospective optimization seeds101/202/303/404/505, pilot101,100iterations/patience20.
Earlier sections are preserved chronological snapshots, including their former
pending-D2 wording. See docs/combined-history-integration/README.md.

# Parallel integration: implemented interfaces and remaining gates

1 December 2026. Research alignment: support construction and interpretation of
cost–historical-involvement Pareto alternatives. No competing statistical model,
manuscript change, replacement campaign or scientific adoption is made here.

## Point 8 delivered independently

PR #2: https://github.com/santiagoteor/pareto_project/pull/2
`resources/weighted-inventory-v1/README.md` documents the derived inventory and
the exact reproduction command. 4,013 identities; 1,565 original confirmed;
1,534 additional weighted allocations (401 single, 666 intersection priority,
467 uniform corridor); 914 exclusions. Exact rational conservation; seven tests.
Indexed Git bytes were checked against the manifest after transport normalization.
The 372 level conflicts are disjoint from 436 originally unassignable and 106
outside cases. Modal groups overlap; 3,099 is assigned distinct-event mass, not
the sum of modal totals. Multiple intersection candidates split uniformly.
No original geometry, classification, historical index or accident input changes.

## RateBundle adapters

`src/arc_routing/rate_integration.py` accepts the existing `vehicles-rates-1`
contract; its status remains validated or explicitly synthetic_test. It provides:

- `acquisition_weights`: same directed transfer, ambiguous-coordinate exclusion
  and single physical-source requirement. Missing coefficients retain unsupported
  fractions; observed zero remains valid support. Literal levels and record
  provenance are retained. The weights influence route preference, not duration.
- `osrm.dataset(..., rate_bundle=...)`: opt-in integration with the existing Lua
  profile machinery. Synthetic bundles are rejected before Docker/I/O by default.
  The resulting weight/provenance identity enters the dataset binding. Existing
  callers and archived datasets remain available. No OSRM dataset was built here.
- Optional `predictor(row)` interface for Mario's future citywide SPF: explicit
  predicted mean, assigned-events/km/year units and provenance. No predictor is
  implemented or fit. Its transfer domain, admissibility and remaining unsupported
  fractions must be validated before real acquisition. It is not a nodal model.
- `build_dp`: passes valid required corridor coefficients to the existing DP;
  missing required coefficients fail instead of becoming zero.
- `evaluate_components`: separate linear and experimental nodal results; complete
  tour visits use `PathVisitIndex`, never sums of legwise visit counts. Accepted
  visits require non-null rates; an absent/null accepted-visit coefficient raises.
  Pending visits remain separate. `combined_objective` stays absent. Point 9's existing 27/27 validation is reused, not repeated.
- `reevaluate_portfolio`: fixed physical paths and costs retained under a new
  supplied field. Every referenced corridor requires a non-null rate; absent/null
  rates abort the entire reevaluation before the CLI writes files or computes a
  Pareto front. Explicit observed zero is valid. This is not a new independent
  search under that field.

The scalar DP is **not** claimed exact for a combined nodal objective. Its current
dominance/pruning state covers additive corridor H and continuation. A nodal
objective would need approved visit policy, compatible open boundary state in
labels and new correctness tests. Merely adding nodes after linear DP pruning
would lose candidates and is deliberately not implemented. D2 blocks activation.

## Units and interpretation of H

For corridor count N, length L km and Y years, r=N/(L·Y) has units
assigned-events/(km·year). For route traversals l in km,
H_L=Σ l·r has units assigned-event-equivalents/year. A repeated traversal repeats
its contribution; H is not a count of distinct crashes encountered by a courier.
Fractional allocation changes N's interpretation to allocated event mass, not its
dimensions. SPF/EB delivery must specify the same target, offsets and units.

For intersection annual rate q, H_J=Σ visits·q has nominal units
assigned-events/year. Nominal dimensional agreement does not justify summing H_J
and H_L: visit definition, spatial partition, origin policy and estimand require
D2. Reporting keeps both separate, with pending visits and missing coefficients.

**KDE is different.** `historical_models.axis_kde_rate` averages a planar Gaussian
intensity along the reference axis, in events/(km²·year). Integrating traversal km
gives events/(km·year), not corridor count-model H units. No street width is
invented. The new RateBundle corridor adapter rejects incompatible KDE units;
legacy KDE results remain untouched and must be compared within their own field.
The same-portfolio evaluator separately accepts the existing KDE coefficient label
`estimated-assigned-events/km^2/year` and reports its distinct route units;
acquisition/DP adapters do not silently admit KDE as a count-model field.

`historical_interpretation.interpretation` adds reporting-only absolute/percentage
cost premium and H reduction, H normalized to 100 at the minimum-cost reference,
and partial H per total travel km. Ratios with zero reference are missing with
explicit flags. It checks scenario, mode, years, representation, units and support
version. Coverage and unknown travel accompany the descriptor. Per-km partial H
is not an exposure-normalized rate. Representatives reuse the existing validated
Explorer rule (minC, minH, normalized interior), not a new optimization objective.

## Prepared campaign, not an executable approval

`configs/parallel-rates-prepared.json`: original frozen N8/N20/N50, B04/B08/B10,
three modes, seeds 42/101/202/307/509, 100 ILS iterations/patience20, native
GLIMS sequence neighborhoods and fixed-plan DP. Original demand, capacity,
preparation/service/duration and cost conventions preserved. Four acquisition
preferences α=0,0.5,0.75,0.9 retain the common path-set policy. `guard_300` and
`gamma_selector` are omitted; previous configurations/paths remain intact. The
existing 600s/km unsupported impedance is retained until validated predictions
actually cover those fractions; it is not an imputed crash coefficient.

Do not pass this prepared config to the legacy campaign runner. Actual rates,
D1–D3 approval and an explicitly RateBundle-aware orchestrator remain necessary;
the new file has placeholders and an execution guard description. No definitive
campaign, old N50 resume, 2023 reassignment or statistical fit was launched.

## Focused computational evidence

Synthetic integration tests cover acquisition support/provenance, rejected
synthetic dataset activation before external I/O, callback units, repeated
traversals, missing/zero, separate tour-composed nodal values, DP import, retained
portfolio costs, field compatibility and normalized reporting. They are software
tests, not validated scientific coefficients. Existing point 9 data are reused.

One bounded saved fixed plan, N50/B10/cycling, existing observed2024–2025 field:
7 tours; 161 feasible labels/objective vectors; 1,561 generated/848 pruned labels;
109 continuation checks. DP evaluation 0.1020s, source loading 159.84s, peak RSS
519,069,696 bytes (~495MiB). Existing generic loader reads every path body; that
cost is paid once, not per move. No worker was stopped; the controller check found
the naturally completed process. This single fixed-plan result does not establish
N50 full-search adequacy, new-rate growth or campaign wall time. It does show why
preloading/reusing existing caches matters. Full100-iteration new-field estimates
are not defensible until Mario supplies rates (label growth is field dependent).

## Reproducible commands

From repository root (new output directories only):
```
python -B -m unittest tests.test_assignment_cascade tests.test_rate_interface tests.test_rate_integration
python -B -m experiments.reevaluate_rate_bundle --bundle BUNDLE.json --catalogue catalogue.json --portfolio front.json --mode cycling --years 2024 2025 --scenario B10 --support-version SUPPORT_HASH --out outputs/development/NEW_REEVALUATION
```
The reporting CLI produces components, rows CSV/JSON, representatives, SVG and
hash manifest. Synthetic fixtures require `--synthetic-test` and are labelled in
the figure/manifest. Nodal evaluation requires the cached visit index through the
library; the CLI marks it not evaluated, never invents visits from aggregate data.
No optimization is performed. Do not rerun sealed N50 feasibility output.

## Pending joint scientific decisions

1. D1: adopt DP after the agreed new-rate comparison, not solely old-field pilots.
2. D2: nodal visit/origin policy and combination; current separate diagnostic only.
3. D3: Mario/Claude validated SPF/EB, fractional-count treatment, prediction
   transfer and any imputation. Neither a bundle schema nor a synthetic test
   certifies statistical validity or individual crash probabilities.

Original collaborator PDFs remain local. All unpublished source changes are on
Santiago's own PR branch; no main merge or Mario/rates/manuscript change.

Final focused suite:21tests passed; synthetic reporting CLI and gated legacy
configuration checks passed. Old27tour validation was not repeated. The prepared
principal model remains a D3placeholder; old full-model campaign configuration
is not silently inherited as a newly approved design.

## PR #4 review correction — 1 December 2026

Source: Mario/Claude review6131881438, requested changes, read directly on GitHub.
`evaluate_components` and portfolio reevaluation now require a supplied non-null
rate for every referenced corridor, consistent with `corridor_rates`/`build_dp`.
When nodal evaluation is requested, accepted visits also require their node rate.
No zero, mean or incomplete-coefficient fallback is returned. The reporting CLI
evaluates before creating outputs, so missing/null rates cannot produce a new
Pareto front. Pending visits and geometry without U2 support retain their separate
uncertainty; complete required coefficients do not establish complete-route risk.

The legacy historical partial-index implementation and all old results remain
unchanged. This stricter adapter is not retroactively applied to old portfolios.

**Why acquisition differs:** OSRM acquisition explores physical paths using a
preference impedance, not a certified historical objective. Until Mario provides
admissible imputed rates, the existing unsupported-fraction guard remains explicit
and provisional (600s/km in the prepared configuration). It changes routing
preference only; it is not an estimated crash coefficient, actual duration or
operating cost. Acquiring a guarded path does not make it evaluable: if it later
references a unit without a valid supplied rate, definitive evaluation raises.
The review notes655unknown corridors in the proposed #5bundle; no imputation or
statistical fit is added here. D1–D3 remain required for a definitive campaign.

**Host settings:** the prepared configuration uses `glims_root: ../../GLIMS`,
resolved against the project root (preserves the current local resource location).
Override with an absolute JSON path or `PARETO_GLIMS_ROOT`. This OSRM/data resource
root is distinct from the existing pinned economic dependency's `GLIMS_ROOT`,
which may point at a legacy code snapshot without OSRM data. Cost behavior and
dependency validation are unchanged. `CHROME_EXECUTABLE` overrides the executable
used by all three Explorer browser checks; otherwise Chrome/Chromium is found on
PATH or at existing Windows installation locations. No browser installation.

PowerShell examples (replace locations for the destination machine):
```
$env:PARETO_GLIMS_ROOT = 'D:/research/GLIMS'
$env:CHROME_EXECUTABLE = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
python -B -m unittest tests.test_rate_interface tests.test_rate_integration tests.test_rate_strictness tests.test_host_paths tests.test_explorer_generation
```
On Linux use `export PARETO_GLIMS_ROOT=/data/GLIMS` and, if needed,
`export CHROME_EXECUTABLE=/usr/bin/chromium`. Paths change deployment only, not
scientific settings.24focused tests pass, including missing/null corridor and
nodal rates, CLI no-output-on-error, confirmed zero, and configurable host paths.
No experiment was launched. The manually supplied player remains byte-identical;
its canonical-source/export preservation and generation tests remain in place.
PR#2 is merged (46d6088); PR#4 can target main without merging Mario's branch.
