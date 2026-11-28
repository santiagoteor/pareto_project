# Arc-based biobjective routing (separate pilot architecture)

Status: implementation/pilot validation; not a replacement for preserved campaign results. Researcher authorization: 2026-11-28. No new metaheuristic is claimed.

## Entry points and preservation

- `python -B -m experiments.arc_pilot --size 8 --modes driving`
- `python -B -m experiments.arc_pilot --size 8 --modes cycling walking`
- After an actual successful N8 receipt: `python -B -m experiments.arc_pilot --size 20` (bounded B10 driving benchmark only).
- Configuration: `configs/arc-pilot.json`; new output: `outputs/arc/N{N}/{timestamp}_arc-pilot`.
- New caches only: `cache/arc/`. Old campaign configuration, outputs, checkpoints, fitting caches, OSRM services and external GLIMS remain unchanged. Never resume the old N20 as part of this workflow.
- The first pilot uses frozen B10 instances. All three modes/other neighborhoods remain configurable; a small B10 pilot does not establish results for all Barcelona.

## Physical paths and the installed OSRM

The installed image is OSRM v5.26.0 (actual image ID is recorded). The GLIMS city setup script documents stock /opt/car.lua, bicycle.lua and foot.lua. Profiles, node/way access, hard restrictions, OSM input and travel duration logic are retained. New datasets and loopback-only containers have independent names; only containers created by this architecture are stopped after acquisition.

CSV segment updates were rejected: v5.26 requires an integer speed in column 3 and recalculates duration, even when column 4 supplies an independent weight rate. Sources: [CSV parser](https://github.com/Project-OSRM/osrm-backend/blob/v5.26.0/src/updater/csv_source.cpp), [updater](https://github.com/Project-OSRM/osrm-backend/blob/v5.26.0/src/updater/updater.cpp).

Supported alternative: [Lua process_segment](https://github.com/Project-OSRM/osrm-backend/blob/v5.26.0/docs/profiles.md). force_split_edges ensures segment callbacks; stock handlers temporarily see the stock weight-name so their routability/access logic is retained. Only weight is changed; segment and turn durations are not overwritten. A Lua assertion checks that each segment duration remains unchanged. Identical acquired physical paths are checked for matching distance/duration across preferences.

For alpha=0/0.5/0.9, routing weight is a convex mixture of the stock-profile economic impedance and a normalized observed-history selector. Economic impedance uses stock routing weight plus distance converted to equivalent labor seconds using the unchanged km/hour costs. Thus alpha=0 retains stock soft road/turn preferences; it is not a certificate of globally minimum GLIMS monetary cost. Actual GLIMS cost is always recalculated from unchanged path distance and travel duration, service, and preparation conventions.

The history selector is frozen observed 2024–2025 within each mode. Its median-positive normalization and 60-second scale are acquisition controls, not a new scientific objective. A separately declared 600 seconds/km unsupported-linear-support guard applies only to routing preference; it is not an estimated accident rate, not a cost, and not a travel time. Intersections lack the corridor linear field and retain that distinction. These controls need sensitivity assessment before definitive path-set selection. No unknown historical objective contribution is imputed by the guard.

## Spatial/statistical reuse

The original HistoricalEvaluator.interval_ledger and CorridorContext.classify transfer full directed original OSM segments to U2 with unchanged evidence, tolerances, levels, contours and denominators. Multiple original elements at the same coordinate key are excluded from Lua transfer, not merged. Profile access remains the responsibility of the original OSRM profile; matching is contextual, not equal exposure for pavement/cycle lane/carriageway.

Route endpoints and partial intervals use the same canonical mapper, once per distinct acquired path. All model comparisons within a case use the same acquired physical path set. Fields use existing sealed admissible model.json rates and unit IDs; missing/rejected fits are exclusions, never refitted or silently substituted. Observed fields can be reconstructed only with existing population/count functions. KDE field units retain the existing axis-integration convention; NKDE is excluded unless an admissible validated field exists.

Supported zero observations, missing associations, invalid denominators and intersections remain separate. The objective is the same partial sum of traversed unit km times stored model rates. Unsupported length never acquires a valid zero observation. Participation is modal-group involvement, not courier-specific probability; no exposure/severity objective or causal claim is introduced.

## Conventional routing and the GLIMS adapter

Durable data are directed pair dictionaries with one or more physical paths, full geometries, annotations, distances, unchanged durations, costs, lengths by unit and endpoint witnesses. Duplicate physical alternatives are retained once; three preferences need not produce three alternatives. Arbitrary customer orders and tour partitions are no longer restricted to previously registered complete tours.

Native GLIMS CWS/ILS functions are reused through their original Python code objects with isolated global dictionaries. Initial CWS enables its existing biased randomization; ILS uses its existing destroy/rebuild and local search. External GLIMS files and module globals are not rewritten. A lazy matrix-indexing adapter exposes selected directed OD coefficients. **Native GLIMS explicitly converts the stop-duration view to a temporary (N+1)^2 array and uses square subarrays for freed clients.** No persistent square physical-network matrix is required, but this native interface has quadratic temporary work; completely matrix-free GLIMS would require a later interface change. This limitation is not hidden.

Weighted targets select among available paths, then run the native search. Epsilon targets use native construction guides and a full-plan historical-excess penalty in the isolated ILS scoring helper, not only a post-hoc filter of the old finite portfolio. Local move screening still uses additive guides. Epsilon search is heuristic, not an exact constrained solver; a missed target is not infeasibility proof. Both reported objectives remain separate unpenalized values.

Customer completeness, capacity, per-tour preparation/service/duration, GLIMS economics and stop continuation are enforced. Small precomputed continuation probes require directed annotated node-pair matches; endpoints alone are insufficient. They are OSRM profile witnesses, not legal-access or loaded-cargo-bike certification. In particular, complex via-way restriction state and undisclosed parallel internal edges are not globally certified by a short endpoint witness; these remain operational-validity limits requiring targeted evidence before a definitive deployment claim. Selected path IDs are retained in final plans; no default-route replacement occurs.

Search uses in-memory path/route/plan caches: no HTTP, SQLite or GIS calls inside moves. All feasible discovered full solutions are kept, not only final scalar winners. Nondominance reuses framework.dominates. Hypervolume uses a fixed prospective case reference based on at most 2N OD legs and the acquired maximum coefficients; it is not compared across incompatible models/units/modes.

## Validation/reporting scope

Focused tests: asymmetric/missing arcs, native GLIMS isolation, delivery integrity, cost/epsilon bookkeeping, rejection of unsupported continuations and Pareto dominance. N8 is an actual pilot; N20 is separately bounded and gated. Model loading/setup, path preprocessing and optimization have distinct timing fields. RSS and traced Python memory are distinguished; OSRM container/host memory is not inferred from Python tracing.

Saved paths and proposed solutions contain geometry/annotation provenance. Final front validation recalculates cost with the actual GLIMS function, composes the selected ledgers and runs unchanged nodal visit rules once per reported tour. Nodal contributions remain separate. Full-route index is null; partial index and valid/unknown/intersection/invalid length are explicit. Fronts are heuristic and conditioned on observed/estimated valid support, not safety probabilities or complete global Pareto certificates.

Existing finite-domain N8, 153/13 and harmonized 182 experiments are historical references only. Search domains, path acquisition and computational budgets differ; identical fronts or algorithm-superiority conclusions are not expected. No manuscript is rewritten by this pilot.

Actual execution status: `docs/ARC_ROUTING_PROGRESS.json`; quantitative tables and source snapshots are in the named new output directory.


## Completed focused validation (2026-11-28)

The N8 pilot completed 28 admissible field cases over driving/cycling/walking; the bounded N20 driving benchmark completed10. Canonical costs and selected paths were validated on every reported front. Independent postprocessing verified all226 historical objective totals from saved selected-path/unit coefficients, with1e-8 absolute tolerance. Table vector equivalence uses the existing1e-9 tolerance; raw exact-float counts in original receipts are preserved and are not the authoritative distinct-vector counts. Future runner output now uses the same tolerance grouping and also runs the independent coefficient check directly. These reporting/assertion corrections do not change search decisions or reported objective values.

Measured result tables,38 Pareto/convergence panel pairs, OD coefficients and226 check records: outputs/arc/reports/20261128T112807Z/. No routing, GIS processing or model fitting was repeated to create this report. Case source snapshots preserve the exact executed code; source-only final assertion/count corrections are not misrepresented as another experiment.

Development attempts are retained: precision3 clipped44 long weights and was abandoned before optimization; a nearest-point policy failed and was replaced with the already archived validated service-point CSV/table plus dataset-local hints; duration-profile extraction required explicit rate/turn-weight fallback, matching OSRM5.26's original behavior. Body cache metrics are mode-scoped; geometries/coefficients remain reusable. Correct car datasets were reused, not rebuilt.

CORRECTION (focused PBF/log check, 2026-11-28): the input contains 33,761 relations, including 3,931 restriction relations. Driving logs report 3,909 parsed restrictions, 83 invalid restrictions removed and 3,689 constructed restriction-graph entries (different processing-stage counts, not a subtraction identity). Zero restriction counts belong to cycling/foot extraction, where inherited stock profiles disable turn-restriction processing; they do not describe the input. No source-data repair is needed. Original profile access/oneway/available restriction handling is preserved; complete legal or loaded cargo-bike feasibility is NOT established. Short stop-continuation witnesses cannot certify hidden parallel internal edges or arbitrary via-way state. Costs retain the GLIMS independent-OD/stop-service convention rather than silently introducing additional turn/manoeuvre costs at service stops.

Within each native scalarization, the adapter selects the cheapest available OD path under its guide. It does not enumerate all combinations of parallel paths, and nonlinear epsilon-constrained optima may be missed. This remains a conventional heuristic, not a new metaheuristic or exact multigraph solver. The observed2024?2025 acquisition selector also restricts every model's attainable path set; comparison is conditional on that shared set. Guard/selector sensitivity, inherited modal restriction handling and matrix-free native interfaces are future methodological questions, not changes adopted here.
