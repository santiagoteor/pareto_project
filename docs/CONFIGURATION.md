# Configuration reference

Root `configs/default.json` supplies defaults. `--config PATH` recursively overrides dictionaries; lists replace lists. CLI size/NSGA/no-exact override their selections. Explicit run IDs prevent ambiguous resume. Configured budgets are not silently adjusted to available RAM.

|Key|Default|Meaning / constraints|
|---|---|---|
|`size`|`8`|Positive customer count / available pool and operational feasibility|
|`neighborhoods`|`["B10","B04","B08"]`|Registered default; explicit JSON override is recorded|
|`modes`|`["driving","cycling","walking"]`|Registered default; explicit JSON override is recorded|
|`historical_periods`|`["2024-2025","2023-2025"]`|Registered default; explicit JSON override is recorded|
|`models`|`["observed","poisson","negative_binomial","gamma_poisson","kde","nkde"]`|Registered default; explicit JSON override is recorded|
|`algorithms.br_ils`|`true`|Registered default; explicit JSON override is recorded|
|`algorithms.nsga2`|`false`|Registered default; explicit JSON override is recorded|
|`algorithms.exact`|`true`|Registered default; explicit JSON override is recorded|
|`algorithms.exact_threshold`|`10`|Registered default; explicit JSON override is recorded|
|`demand.source`|`"validated_if_available"`|Registered default; explicit JSON override is recorded|
|`demand.seed`|`20261118`|Registered default; explicit JSON override is recorded|
|`demand.packages_per_customer`|`7.5`|Registered default; explicit JSON override is recorded|
|`seeds`|`[42,101,202,307,509]`|Registered default; explicit JSON override is recorded|
|`scientific.weights`|`[0.0,0.05,0.1,0.15,0.2,0.25,0.3,0.35,0.4,0.45,0.5,0.55,0.6,0.65,0.7,0.75,0.8,0.85,0.9,0.95,1.0]`|Registered default; explicit JSON override is recorded|
|`scientific.epsilon_intervals`|`8`|Registered default; explicit JSON override is recorded|
|`scientific.maximum_epsilon_targets`|`16`|Registered default; explicit JSON override is recorded|
|`scientific.adaptive_weights`|`true`|Registered default; explicit JSON override is recorded|
|`scientific.maximum_adaptive_weights`|`12`|Registered default; explicit JSON override is recorded|
|`scientific.exploration.rounds`|`[{"proposals":{"8":50,"20":50,"50":50},"screenings":20000,"seeds":[42]},{"proposals":{"8":150,"20":150,"50":150},"screenings":60000,"seeds":[101,202]},{"proposals":{"8":400,"20":400,"50":400},"screenings":150000,"seeds":[307,509]}]`|Registered default; explicit JSON override is recorded|
|`scientific.exploration.minimum_relative_hv_improvement`|`1e-06`|Registered default; explicit JSON override is recorded|
|`scientific.exploration.stagnant_rounds`|`1`|Registered default; explicit JSON override is recorded|
|`scientific.extended_rounds`|`[{"proposals":{"8":800,"20":800,"50":800},"screenings":300000,"seeds":[701,907]}]`|Registered default; explicit JSON override is recorded|
|`scientific.validation.spatial_folds`|`4`|Registered default; explicit JSON override is recorded|
|`scientific.validation.purge_km`|`0.1`|Registered default; explicit JSON override is recorded|
|`scientific.validation.bandwidths_km`|`[0.05,0.1,0.2]`|Registered default; explicit JSON override is recorded|
|`scientific.quadrature_relative_tolerance`|`1e-05`|Registered default; explicit JSON override is recorded|
|`scientific.bootstrap_replicates`|`200`|Registered default; explicit JSON override is recorded|
|`scientific.bootstrap_seed`|`20261125`|Registered default; explicit JSON override is recorded|
|`scientific.maximum_event_deletions`|`64`|Registered default; explicit JSON override is recorded|
|`scientific.exact_label_limit`|`20000`|Registered default; explicit JSON override is recorded|
|`scientific.solver_seconds`|`10`|Registered default; explicit JSON override is recorded|
|`scientific.exact_epsilon_samples`|`3`|Registered default; explicit JSON override is recorded|
|`scientific.future_catalogue_request_cap`|`60`|Registered default; explicit JSON override is recorded|
|`scientific.network_queries`|`0`|Registered default; explicit JSON override is recorded|
|`scientific.exact_n8_robustness`|`true`|Registered default; explicit JSON override is recorded|
|`scientific.maximum_exact_plans`|`100000`|Registered default; explicit JSON override is recorded|
|`scientific.blas_threads`|`1`|Registered default; explicit JSON override is recorded|
|`scientific.solver_threads`|`1`|Registered default; explicit JSON override is recorded|
|`nsga2.evaluations`|`100000`|Registered default; explicit JSON override is recorded|
|`nsga2.seconds`|`300`|Registered default; explicit JSON override is recorded|
|`nsga2.population`|`24`|Registered default; explicit JSON override is recorded|
|`nsga2.seeds`|`[42,1042,2042,3042,4042]`|Registered default; explicit JSON override is recorded|
|`execution.workers`|`"auto"`|Registered default; explicit JSON override is recorded|
|`execution.headroom_mb`|`1536`|Registered default; explicit JSON override is recorded|
|`execution.memory_mb`|`3072`|Registered default; explicit JSON override is recorded|
|`execution.batch_size`|`2`|Registered default; explicit JSON override is recorded|
|`notifications.enabled`|`false`|Registered default; explicit JSON override is recorded|
|`notifications.prompt_password`|`false`|Registered default; explicit JSON override is recorded|
|`logging.enabled`|`true`|Registered default; explicit JSON override is recorded|
|`logging.evaluation_interval`|`250`|Registered default; explicit JSON override is recorded|
|`logging.seconds_interval`|`5`|Registered default; explicit JSON override is recorded|

`demand.total_packages` is optional and must be an integer>=N. `demand.source` is `validated_if_available` or `generated`. Neighborhoods: B10/B04/B08; modes: driving/cycling/walking; periods:2024-2025/2023-2025; models:observed/poisson/negative_binomial/gamma_poisson/kde/nkde (admissibility still applies). CLI workers:auto,1,2,3,4,6,8. Logging intervals must be positive.

For arbitrary N, existing proposal-budget bands through8/through20/otherwise50 are used; current standard proposal values agree across those bands. The standard seed list fills registered round slots. Exact is enabled only if selected AND N<=threshold. `--no-exact` also disables exact robustness enumeration.

`--nsga2 --compare-run PATH` requests a later independent comparator and does not repeat BR. Source, instance, representation and budget compatibility must be checked; it does not inject old optimization results into a new search.

`installation-validation.json` deliberately has small validation-only proposal/screening budgets and one neighborhood/mode. It is not the production N20 design and must not be presented as a research result. Production N20 uses unchanged default.json.
