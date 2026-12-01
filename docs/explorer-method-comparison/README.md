# Research Explorer: method comparison and reporting preparation

## Scope and scientific status
Presentation/reporting only. No optimizer, spatial association, statistical model,
rate, instance, original objective or sealed result was changed. Main was fetched
at ad3141c, containing corridor-SPF work from PR5/6. The prior neutral-presentation
cleanup existed in PR7, not main; its validated commit was reused on the new
santiago/explorer-method-comparison branch. No pending PR was automatically merged.
Internal collaboration history stays in the original repository documentation.

## Existing evidence actually used
193 completed validation portfolios (N8/N20), read from retained per-job fronts.
16,526 retained solution appearances;568additional physical path payloads reused
from local archives, zero missing geometries. Original global fronts are checked
against the union of complete job archives and preserved. No routing queries or
historical reevaluation. Job `epsilon: null` identifies a weighted-sum search;
a specified epsilon identifies an epsilon search in the actual worker contract.
Acquisition-profile alpha values are never used to assign method membership.

177 portfolios include archived jobs from both methods.16have no epsilon jobs;
their missing method is explicit, not reconstructed. An executed method with an
empty archive is also distinct from an unexecuted method. Empty archives do not
prove global or epsilon infeasibility. Stored feasible discoveries may originate
from a job that did not achieve its assigned epsilon target. Three weighted jobs
versus six epsilon jobs are common: the comparison is descriptive, not an
equal-effort or algorithm-superiority claim. Metadata preserve seeds and budgets.

The legacy cross-representation common portfolios do not retain complete method
attribution for every discovered witness. Returned-job IDs alone cannot recover
that attribution. Their original plots remain available with method-specific
controls disabled and an explanation. No membership is inferred from objectives.

## Main explorer
Conjunto → Validación preliminar DP · métodos. Select an archived configuration.
Four views: epsilon only; weighted only; both with shared/exclusive vectors;
combined nondominated union. Each method is nondominated separately first, then
the union is nondominated. Existing1e-9dominance/equality tolerance is retained.
Coordinates are never averaged or jittered; exact individual values remain in
the solution inspector/exports. Shared vectors have one marker and retain all
method/solution associations, including geometry links. Axes use the same domain
across the four views of a selected case, including zoom state.

The comparison page reuses the same renderer for evaluator comparisons and a
method-comparison mode. Existing filters, exact references and route playback are
retained. A view change is not a new experiment or a new objective definition.

## Scientific plotting
Shared pareto-plot.js/css: compact Okabe–Ito method colours, circle/square markers,
single purple diamond for coincident vectors, exact-value tooltips, optional thin
discrete guides, pan/zoom/reset, standalone SVG and3000×1680PNG export. Guides do
not assert intermediate feasible solutions. SVG embeds its own scientific font
family, labels, units and case identity. Both themes are supported. Main frames
retain the original cost and partial historical values; nodal terms stay separate.

Count-model corridor rates are events/(km year); integrated route H is assigned
event-equivalents/year. Planar KDE coefficient and route units differ and remain
separate. Neither is individual accident probability or complete-route safety.

## SPF explanations
SPF_EVIDENCE.json records exact source-code hashes and merged PR5/6/8/9/10 references.
NB2, offset length×years, road type/oneway/cycle covariates, HC0 fractional-count
quasi-likelihood and removal of speed from the default model are explained.
Three converged models and the documented k/ranking sensitivity figures are
labelled as reported merged-work evidence, not locally reproduced fits. The
local outputs/rates/spf_models.json is absent. No coefficients were invented.
Since that initial inspection, main b1bb63e (PR8–10) has been merged into this
feature branch. Corridor EB, intersection SPF/EB and quick temporal/spatial
validation are now implemented. RateBundle status `validated` is a technical
format/admission label, not scientific adoption. Numerical results in the UI
are explicitly attributed to merged-work reports, not locally repeated fits.
Length-offset diagnostics, branch semantics, calibration and transfer to routes
remain open. No new rates were substituted into existing route fronts and no
linear/nodal sum was adopted. SPF_EVIDENCE.json records the current source hashes.
The historical NB/Gamma–Poisson results retain their original identities.

## Reproducible commands (repository root)
```
python -B -m scripts.export_method_comparison
python -B -m scripts.export_method_report
python -B research-explorer/build.py --reuse-data
python -B -m scripts.export_path_dp_explorer --reuse-data
python -B -m scripts.check_method_plots
```
The first two read saved results only. They require the original archived files
at their recorded locations; the bundled website itself needs no OSRM or GLIMS.
Do not rerun searches or fits to update a presentation. Runtime assets are copied
by the existing build when exporting elsewhere. Updated neutral labels are in
the templates and shared sources, not patched into generated pages alone.

## Reporting outputs and pending work
reporting/archived_method_comparison.csv contains real archived counts per case.
reporting/schema.json defines comparison identities and separate linear/nodal,
coverage, costs, budget and provenance fields. definitive_results_template.csv
contains headers only: zero fabricated definitive rows. Available result sizes
are8and20; no newN50data are claimed. Future adapters must require compatible
instance/path pool/field/support/economic/budget identities before comparisons.

Browser validation: pure dominance fixture includes a method-local point that
becomes dominated in the union; four actual views have fixed axes; shared vectors
have one marker and all route associations; zoom/reset, individual tours, hidden
route playback, both real plot-to-route links and SVG/PNG exports pass. Two focused
generation tests pass. No general computational validation campaign was repeated.
See VALIDATION.json and outputs/development/explorer-method-plots-20261201/ for
the raw UI receipt, screenshots and example exports. Examples remain preliminary.

## Archived exact N8 overlay
Nine exact acquired-multigraph references remain in the original route archive.
The main method explorer and the existing method-comparison plot now overlay
those references when instance, acquired-catalogue and historical-field hashes
and units match. export_exact_references.py reads only archived INPUTS/COMPLETE
records; it records source hashes and links28compatible retained method cases.
The dp_single reduced-domain variant is excluded. No original archive is changed.

Each reference includes all archived exact objective vectors and witness geometries.
Exactness concerns fixed acquired directed paths, certified customer continuations
and original operational constraints; not every road-network path or all tied
physical realizations. A reference is not included in heuristic dominance sets.
The four method views retain fixed axes including the reference domain. Recovery
counts are vector matches at the existing1e-9tolerance, not hypervolume or an
inferred guarantee about unobserved solutions. Missing exact references are explicit.

Focused browser validation confirms9references/28compatible cases, exact-witness
route access, coincident vector selection, four views and exports. The displayed
N8 Antiga Esquerra cycling case recovers31/31exact vectors in each method. This
case does not establish recovery in every archived configuration.
Regenerate the metadata with `python -B -m scripts.export_exact_references`, then
use the existing presentation-only build commands above. No experiments are run.
