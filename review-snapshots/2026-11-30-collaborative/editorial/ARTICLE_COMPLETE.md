# Integrating Road Safety Considerations into Last-Mile Distribution Planning: A Bi-Objective Optimization Approach Using Open Data from Barcelona

Santiago Tejada, Mario Soto, Angel A. Juan*, Elena Perez-Bernabeu

## Abstract {#sec:abstract}

Integrating road-safety considerations into urban freight planning requires decision-relevant evidence without equating historical crashes with individual accident probability. This study develops a biobjective last-mile distribution framework combining modeled operating cost and a spatial historical crash-involvement indicator using Barcelona open data. Established biased-randomized savings and iterated local search select customer tours, visiting sequences and shared directed physical paths under weighted and epsilon-constrained guidance. Three neighborhoods and van, cargo-bicycle and walking scenarios are examined. The N8/N20 blocks yield 168 usable field cases after ten source-amended continuity evaluations; N50 remains provisional. In Antiga Esquerra cycling, an intermediate choice costs 14.84% more than the cost anchor with a 50.96% lower partial indicator, whereas the minimum-index endpoint costs 25.01% more with a 61.23% reduction. Coverage and unknown travel differ between these choices. Representation controls, cached-bootstrap comparisons and bounded exact references support interpretation, without establishing complete-route safety or global optimality. The framework exposes economic premiums and operating choices relevant to logistics planning while making historical-support limitations explicit.

**Keywords:** last-mile delivery; road-safety considerations; biobjective routing; Pareto trade-offs; historical crash involvement; open data.

## 1. Introduction {#sec:introduction}

Urban last-mile distribution must coordinate customer service, vehicle capacity and street-level travel while controlling operating expenditure. Its planning choices also determine which road environments delivery activity traverses. This creates a practical question for logistics operators and public authorities: what distribution alternatives emerge when historical road-crash involvement is considered alongside cost? Last-mile system design and economic comparisons establish the importance of operating conditions and replenishment arrangements [@R6; @R7; @R1; @R2]. The present study adds a safety-motivated historical descriptor without treating recorded crashes as an exposure-calibrated accident probability.

The decision concerns more than choosing a shortest route. Customers must be allocated to capacity-feasible tours, visits sequenced, and directed physical paths selected between stops. A low-cost tour can traverse a different historical environment from a slightly more expensive alternative serving the same demand. Alternative-path and risk-aware vehicle routing are established research areas [@R45; @R44; @R3]. The contribution sought here is an application-grounded analysis of nondominated delivery choices, not a new metaheuristic or a claim that crash-informed routing has not previously been studied.

Barcelona provides municipal records and documented urban scenarios for this investigation. Three neighborhoods, microhub origins, vans, cargo bicycles and walking are considered separately. Allocation means assigning customers to tours within a scenario; neither microhub locations nor assignment across transport modes is optimized. The economic and service assumptions are explicit, so alternative strategies' premiums can be interpreted within the modeled operation.

The study addresses three linked questions:

1. How can spatial historical crash involvement enter biobjective planning while retaining allocation-to-tour, visit-order and physical-path decisions?
2. Which nondominated cost--historical-involvement alternatives emerge, what economic premiums accompany them, and how do the delivery plans differ across the documented cases?
3. How do historical representation, incomplete support and uncertainty qualify their interpretation?

Shared directed physical paths and established biased-randomized savings/iterated-local-search mechanisms support weighted and epsilon-constrained searches. Pareto alternatives and their operational changes are the central outputs. Statistical admission, common-portfolio controls, coverage comparisons, robustness and small exact references provide supporting checks. The historical descriptor informs planning; improved prediction, actual safety effects and global network optimality are not claimed.

## 2. Related work {#sec:related-work}

### 2.1. Delivery systems and economic boundaries

Cargo-bicycle and truck costs depend on delivery conditions [@R1]. Reviews and courier-service studies identify operational and infrastructure considerations [@R8; @R9]. Walking porters supplied by vans use a different replenishment arrangement from independent microhub-return tours [@R2]. Consolidation and two-echelon studies also include decisions outside the outbound-tour boundary considered here [@R10; @R11]. These precedents motivate explicit assumptions; they do not calibrate the numerical Barcelona parameters.

Barcelona has relevant urban-freight and microhub-routing precedents [@R12; @R13]. The location alone does not establish novelty. The present instances use independently documented administrative areas and official addresses. The unpublished GLIMS clustering procedure is neither executed nor claimed as a contribution.

### 2.2. Multiple objectives and physical paths

Multiobjective vehicle routing and its application-dependent objectives are established research areas [@R38; @R43]. Savings and iterated local search provide conventional construction and improvement mechanisms [@R15; @R16; @R17]. Alternative-path vehicle routing and fixed-sequence arc selection predate this study [@R45]; empirical multigraph formulations have also been studied for routing with time windows [@R44]. The present single-leg substitution is not an exact solution of the general fixed-sequence arc-selection problem. Customer-plan diversity differs from path diversity: identical stop orders can use different physical traversals. Risk-related multigraph routing supplies relevant methodological precedents, although security objectives differ from traffic-crash involvement [@R3; @R28].

Weighted sums and epsilon-constraint methods have different coverage properties [@R18; @R19; @R5]. The inspected full-text sections of Salzman et al. distinguish supported shortest-path solutions from the entire nondominated set [@R41]. Here, neither the acquisition controls nor the local epsilon-targeted search guarantees the unrestricted-network Pareto set.

### 2.3. Historical observations and statistical uncertainty

Crash-frequency modeling requires attention to data characteristics and model assumptions [@R39]. Empirical-Bayes safety estimation motivates regularization of short histories [@R40]; the posterior below remains an internal descriptive model, not an exposure-calibrated safety-performance function. Freight-safety and occupational-delivery research concern related but different populations and outcomes [@R22; @R23]. Neither supplies a courier-specific probability for these instances.

Exposure-informed network screening explicitly models components absent here, including occurrence, severity, and traffic exposure [@R31]. Vulnerable-user hotspot studies have estimated exposure from additional traffic, video, and contextual data [@R20]; reference street length is not a substitute for those measurements. Police--hospital linkage research also documents ascertainment differences across user groups [@R4]. That injury-surveillance evidence motivates caution but supplies neither a Barcelona correction factor nor individual courier risk estimates.

Network-space kernel estimation is a relevant alternative to planar smoothing [@R24]. The implemented kernel is explicitly planar; evaluating it along street axes does not turn it into network KDE. Geographical data quality and segmentation remain relevant [@R25; @R26; @R21]. The application contribution is the construction and interpretation of biobjective delivery choices with documented operating and observation boundaries. This is a directed narrative review, not a systematic review. The bibliography register distinguishes metadata, abstract evidence, and inspected full-text sections.

### 2.4. Closest precedents and research gap

Accident-related routing is not a new combination of objectives. Masri et al. include accident probability in a stochastic multiobjective VRP [@R47]; Hamad et al. combine link-risk measures in a GIS application [@R48]. Saeidi et al. explicitly combine cost, crash-derived risk and alternative paths in rural inventory routing [@R46]. Urban delivery and collision data also enter the predictive/planning interface of Ejjanfi et al. [@R49].

These studies narrow the contribution. The present article examines urban, mode-specific delivery Pareto choices coupling tour allocation, visit order and shared physical paths, and quantifies their economic premiums under alternative historical descriptions. The distinguishing evidence is the operational comparison with support-qualified interpretation, rather than novelty from Barcelona, multiple objectives or established heuristics. The targeted narrative search does not establish an exclusive first-in-literature claim. The closest-study matrix and consulted-content limits are supplied in the supplementary literature record.

## 3. Problem setting, instances, and data {#sec:study-data}

### 3.1. Reconstructible scenarios

The areas are Sant Antoni (B10), Sant Pere, Santa Caterina i la Ribera (B04), and l'Antiga Esquerra de l'Eixample (B08). Ecopol at Mercat del Ninot is the computational origin for B10 and B08; Vanapedal at Estacio de Franca is the origin for B04. These are documented locations, not assertions of operator participation or vehicle availability.

Official addresses and administrative boundaries provide spatial inputs [@R34; @R35; @R36]. Prepared instances retain source identifiers, seeded sampling and demand-generation code, and hashes. Sizes are 8 customers/60 parcels, 20/150, and 50/375. Demand is synthetic. Earlier records document the nested construction of larger instances, but changed demand and geometry still prevent causal attribution to customer count alone. No instance is regenerated for the present evaluation.

The original Sant Antoni 8-customer, 61-parcel experiment and its 153 alternatives remain separate. Exact results from an earlier complete-tour catalogue apply only to that catalogue. They neither augment the present portfolios nor certify the expanded arc domain.

### 3.2. Event identity and spatial evidence

Official vehicle- and person-involvement records [@R32; @R33] are reconciled by unique year/expedient identifiers before aggregation. Motorized, cycling, and pedestrian groups overlap. Each accident is counted at most once within a group. Participation alone does not identify the installation occupied at impact, and injuries are not attributed to all participating vehicles.

Primary windows are 2024-2025 and 2023-2025. The established representation separates physical street corridors, intersections, and uncertain events. An event is not divided among candidate units. Original OSM lineage, direction, geometry, and available level evidence constrain associations. Sidewalks, carriageways, and cycle facilities retain their identities even where contextual street-environment associations are accepted; equal exposure is not implied.

Current-network geometry and existing assignments are reused. The regional inventory contains 4,013 unique events in 2024-2025: 641 corridor-assigned, 924 intersection-assigned, 1,906 uncertain, 436 unassignable, and 106 outside the current support. For 2023-2025 it contains 6,209 events, including 955 corridor-assigned. The coefficient population has 2,562 eligible corridor units. These are regional inventory counts, not Barcelona-wide totals or counts of events on a route. The 2022 series remains excluded because of geographical incompatibility. The existing sensitivity involving 2021 is qualified, not a homogeneous primary series. Reporting and network changes limit temporal interpretation even when geometry is held fixed.

![N8 case-study areas, documented origins and fixed customer postal locations. Outlines use the frozen municipal boundary source; panels have separate metric scales. Postal coordinates do not certify door access.](figures/alignment-20261130/F_STUDY_AREAS.png){#fig:study-areas width=100%}

## 4. Biobjective formulation and historical fields {#sec:formulation}

### 4.1. Decisions and cost

For mode $m$, the stop multigraph contains the depot and customers. Each directed pair has a finite acquired path set $\mathcal P_{ijm}$. A solution $P$ specifies tours and the path selected for each successive pair. Each customer receives its complete demand exactly once. Repeated physical traversal contributes repeatedly to distance, duration, and the spatial index. Stationary service retains its customer, demand, time, and cost but adds no traveled-length term; this does not assign zero accident probability to service activity.

Let $d_\ell$ denote kilometers and $t_\ell$ travel minutes for selected leg $\ell$. With kilometer coefficient $\kappa_m$, hourly labor $w_m$, service minutes $s_m$, and $N$ customers, the reused cost is

$$C_m(P)=\kappa_m\sum_{\ell\in P}d_\ell+\frac{w_m}{60}\left(\sum_{\ell\in P}t_\ell+Ns_m\right).$$

The inherited function excludes preparation from charged labor, although preparation remains in tour duration. No acquisition weight, final-meter charge, facility cost, or new penalty enters monetary cost. The boundary covers outbound delivery rather than upstream replenishment and fixed-fleet investment.

For tour $r$, parcel demand cannot exceed $Q_m$, and

$$p_m+s_m|r|+\sum_{\ell\in r}t_\ell\leq480\ \mathrm{min}.$$

Multiple independently prepared tours are allowed without assuming a particular fleet size or one courier's aggregate workday. Reported solution duration is summed tour time, not necessarily elapsed time for a single worker.

Table: Fixed inherited operational and economic assumptions.

| Parameter | Driving | Cycling | Walking |
|---|---:|---:|---:|
| Capacity, parcels | 300 | 60 | 20 |
| Preparation per tour, min | 15 | 5 | 5 |
| Service per customer, min | 5 | 5 | 5 |
| Maximum tour duration, min | 480 | 480 | 480 |
| Distance coefficient, EUR/km | 0.25 | 0.42 | 0 |
| Labor, EUR/h | 12 | 12 | 12 |

These are inherited scenario assumptions. Parcel mass, dimensions, and loaded-cargo-bike maneuverability are not established by parcel capacity.

### 4.2. Corridor index and support

For corridor $s$, let $L_s$ be reference kilometers, $T$ observed years, and $n_{smT}$ uniquely assigned modal-group events. The observed coefficient is $\rho^{\rm obs}_{smT}=n_{smT}/(L_sT)$. With valid associated traversal kilometers $\ell_{ps}$ and representation $k$,

$$H_{mkT}(P)=\sum_{p\in P}\sum_{s\in\mathcal S_{\rm valid}}\ell_{ps}\rho^{(k)}_{smT}.$$

Count-based $H$ has assigned-event-equivalent/year units. It is neither a distinct-crash count encountered by the route, an accident probability, nor crashes prevented. Repeated traversal contributes repeatedly. Historical motorized involvement is not van-specific; cycling involvement is not cargo-delivery-specific.

Zero confirmed records on an eligible corridor differ from absent support. Ambiguous intervals, unsupported installations, invalid denominators, and intersections receive no inferred corridor coefficient. Their lengths remain explicit; the complete-route historical quantity is not known. Coverage is valid linear support divided by reported route length, not traffic exposure. Annotation lengths underpin the historical calculation; OSRM-reported distance underpins cost. Positive nominal distance absent from independently verified annotations remains unlocated support, not a corridor allocation.

For reporting, unassociated or ambiguous distance $U(P)$ is distinguished from total distance excluded from the linear index, $E(P)=D(P)-L_{\rm valid}(P)$. The latter also contains identifiable intersection traversals and any invalid-denominator intervals. Consequently, $E$ is not synonymous with unknown geometry, and improved percentage coverage need not reduce absolute unknown travel. Neither quantity is added as a penalty or imputed historical coefficient.

### 4.3. Alternative representations

Poisson and negative-binomial models share the mean structure

$$\mu_s=TL_s\exp(\beta_0+\beta_1z_s),\qquad z_s=\frac{\log L_s-\overline{\log L}}{\operatorname{sd}(\log L)}.$$

Negative-binomial variance is $\mu_s+\mu_s^2/k$; Poisson variance is $\mu_s$. The routing coefficient is $\exp(\beta_0+\beta_1z_s)$. Length-time offsets are observation scales, not vehicle- or pedestrian-kilometer exposure. These parsimonious models do not isolate a causal street-design effect.

Gamma-Poisson places a fitted Gamma$(a,b)$ prior, with rate parameter $b$, on corridor intensity. Its known-corridor posterior mean is

$$\rho_s^{\rm GP}=\frac{n_s+a}{TL_s+b}.$$

This regularization uses assigned historical events and does not justify extrapolating to an unassociated installation. Numerical convergence, parameter-boundary, and observed-information checks determine admission; passing them does not establish individual-risk calibration.

Planar Gaussian KDE uses projected coordinates in kilometers. The corridor coefficient is mean annual planar intensity along its reference axis, with events/km$^2$/year units. Multiplication by traversal kilometers gives events/km/year, unlike the count-index units. Raw index values, slopes, and hypervolumes are therefore not pooled across KDE and count representations. No network KDE is substituted without a validated topology and kernel-mass certificate.

Four spatial folds use 0.5-km cells and geometric purging. The registered minimum purge is 0.1 km; KDE uses at least three times the largest candidate bandwidth, with candidate bandwidths 0.05, 0.1, and 0.2 km. Bandwidth selection uses held-out assigned-event locations, not routing outcomes. Forward tests use earlier years only, with KDE bandwidth selected again inside the training period. Count likelihood and conditional location-density scores have different targets and are not ranked on one numerical scale. For count models, admission requires eligible finite spatial/forward records and rejects a field if all recorded log-score gains against the homogeneous Poisson benchmark are negative beyond numerical tolerance. It does not require improvement in every fold. KDE admission uses its separate conditional location-density target and training-only bandwidth selection, without a Poisson count-score comparison. These gates are not evidence of universal predictive superiority. All representations use the uniquely corridor-assigned training population, not all uncertain or intersection events.

### 4.4. Separate intersection information

A nodal diagnostic aggregates annual modal-group counts over validated intersection visits. Entry, exit, and reentry episodes are reconstructed from ordered traversals; vertices and fragments are not visits. Co-located service operations do not imply repeated physical intersection entries. Nodal information is not added to $H$ using an arbitrary coefficient.

## 5. Solution methodology and experimental design {#sec:solution-method}

### 5.1. Shared physical alternatives

The existing driving, cycling, and walking profiles provide mode-specific routing. Driving retains relation-based turn restrictions; inherited cycling and walking profiles do not parse these relations. This is a profile limitation, not evidence that the source lacks restrictions. OSRM supports efficient street routing [@R27], but an itinerary does not certify door access, legal loaded-cargo-bike circulation, or every unexposed internal graph state. Service points are archived network-adjusted locations; postal displacement is retained. Existing cycling pushing-bike segments are recorded without an unvalidated penalty.

Independent weighting profiles acquire economic-priority, balanced, and historical-priority paths. Artificial historical weights influence routing preference, not actual durations or monetary cost. An explicit unsupported-support impedance discourages avoiding known support during acquisition without estimating missing crash intensity. A predeclared sensitivity contributes an intermediate weight, lower guard, and alternate admissible selector to the frozen union. Duplicate paths are retained once; three distinct alternatives are not forced. These controls are not validated social preferences.

One pool is shared across all fields and periods within each combination of size, neighborhood, and mode case. It is not all admissible road paths. Selector-dependent acquisition can still constrain attainable trade-offs. Physical lineage, direction, installations, and available levels remain traceable; OSRM internal edges are not equated with physical corridors.

### 5.2. Native sequence search and path substitutions

Native GLIMS biased-randomized savings and ILS sequence/partition neighborhoods are reused through isolated interfaces. This reuses code, not unpublished clustering as a contribution. Coefficients are prepared in memory; spatial processing and routing queries do not occur inside neighborhood moves.

Weighted targets use normalized cost and historical guides. Epsilon-targeted search prioritizes operational feasibility and historical-bound compliance. Among violating candidates, reducing violation takes priority over cost. A missed bound is not called infeasible or an exact constrained optimum.

The fixed-order neighborhood substitutes an existing path for one leg, updating cost and historical involvement incrementally. It checks capacity, complete tour duration, and saved directional continuation witnesses. Customer orders, quantities, and service operations remain unchanged. Feasible nondominated discoveries are retained even if the current scalar guide rejects them. Dominated trial payloads may be omitted from the retained portfolio, with work still recorded in counters.

Single-leg descent can miss jointly beneficial changes. Native additive guide screens can also omit feasible assignments. Reported final solutions preserve selected paths and receive independent monetary and historical-aggregation checks. Their acceptance does not establish complete legal-access or loaded-cargo-bike certification.

### 5.3. Budget and archive interpretation

Dominance is evaluated separately by size, neighborhood, mode, window, and field, using tolerance $10^{-9}$ in each objective. Distinct vectors differ from physically or operationally distinct plans with identical objectives. Archives are **exploratory fronts conditioned on the observed spatial support**, not global Pareto certificates.

The initial definitive budget uses seeds 42, 101, 202, 307, and 509; weighted targets 0, 0.25, 0.5, 0.75, and 1; and three equally spaced epsilon targets between weighted-archive historical extrema, with guides 0.25 and 0.75. A 40-iteration cap and 20-iteration stagnation stopping are applied. Native construction and perturbation defaults remain in the supplementary resolved configuration. A representative N20 continuation had unchanged best values between caps 5 and 40, while some short N8 jobs improved at cap 10. This justifies a bounded practical setting, not universal convergence. Per-job histories and cap diagnostics remain available. Hypervolume has a fixed prospective reference within a compatible field; absolute values are not compared across unlike units or cases.

Endpoint comparisons retain all physical solutions sharing an objective vector within the established tolerance. The minimum-cost endpoint breaks monetary ties by the lower historical objective; the minimum-index endpoint breaks historical ties by the lower cost. A stable physical identifier selects a representative only for display. Coverage and distance ranges over the entire endpoint family are retained, and a directional finding is called tie-invariant only if it holds for every cross-endpoint pairing. This is reporting of saved solutions, not a new search or acceptance rule.

### 5.4. Controlled portfolio and support comparisons

For each completed size--area--mode--window group, retained feasible solutions from all admitted representations are pooled by their existing physical/plan identity. Original monetary values and selected paths are preserved. Existing coefficients are evaluated on this same finite union for every representation. This supplies a controlled comparison and can reveal discoveries missed by a separate search; it does not replace the original archives or enumerate all feasible delivery plans.

Coverage conditions are diagnostic subsets of that union. Let $a$ denote a physical member of the independently discovered case minimum-cost endpoint vector (not necessarily the pooled cheapest choice), $q$ valid linear coverage, $U$ unassociated/ambiguous length, and $E$ total linear omission. Condition A retains $P$ if $q(P)\ge q(a)$ and $U(P)\le U(a)$. Condition B additionally requires $E(P)\le E(a)$. All distinct support signatures among endpoint ties are evaluated. These reference-based conditions avoid a newly chosen percentage cutoff, but do not match exposure, common street sets, or unknown crash contributions. They are not proposed operational constraints or replacements for either objective.

### 5.5. Reference and feasibility checks

A separate subset-label calculation provides a numerical exact reference for the primary observed N8 walking cases. Frozen demands are 6, 11, 8, 8, 6, 10, 7, and 4 parcels; the four smallest sum to 23, exceeding walking capacity 20. Every feasible one-, two-, or three-customer ordered tour and its acquired physical-path combinations can therefore be considered. Per-tour duration and saved continuation certificates are enforced. A nondominated-label recurrence over customer subsets explores all tour partitions; independent tours have no shared fleet/shift constraint in this model. Decimal aggregation is checked against the original cost function and coefficient sums. Exactness is restricted to these acquired-path domains and recorded feasibility rules, with objective comparison tolerance $10^{-9}$, not the unrestricted street network.

Saved service-point witnesses, demand conservation, capacities, complete tour durations, direction, and monetary aggregation are independently checked on the common pools. A failed continuation is not repaired by proximity or by a different statistical field. Archive flags and completed execution stages are distinguished from the existence of a feasible final portfolio.

### 5.6. Software, assistance, and evidence boundary

OSRM routing, stored geometry, OSM lineage, instance hashes, source snapshots, configurations, seeds, and coefficients are retained. The supplementary resource manifest identifies the computational versions and separates frozen original archives from analytical controls. Codex (OpenAI) assisted implementation, numerical checks, source verification, drafting, and figure code. Numerical plots are rendered deterministically from recorded values. Researcher confirmation of tool/version disclosure, authorship, data-release rights, and final approval remains required. No preregistration beyond the recorded internal protocols is asserted.

![From municipal records and shared directed paths to nondominated delivery alternatives. Statistical and support checks qualify the planning interpretation.](figures/alignment-20261130/F_METHOD.png){#fig:method width=100%}

### 5.7. Focused acquisition and neighborhood checks


The predeclared acquisition perturbations contributed 19, 18, and zero paths outside the original cycling pool. After overlaps, the union expanded from 166 to 191. Repeated physical identities passed distance/duration checks. With matched native iteration and seed budgets, observed and Gamma-Poisson vector counts changed from 11 to 15 and from 49 to 53. Shared-reference hypervolume gains were approximately 0.030% and 0.011%. Their magnitudes depend on the prospective reference, not practical safety benefit. More points alone do not establish useful improvement or algorithm superiority.

The documented unsupported weighted-path fixture is recovered by substitutions. In the paired Gamma-Poisson cycling pilot, epsilon-feasible returns improved from 6/12 to 12/12. This addresses the identified limitation in those tests without proving that all earlier missed bounds were feasible. Extra path evaluations and CPU time are measured; matched native budgets do not mean equal total computation.

## 6. Computational results and Pareto trade-offs {#sec:results}

### 6.1. Experimental scope and neighborhood--mode results

The design contains 252 admitted field cases across three sizes, three areas, three modes and two windows. All 84 N8 cases are usable. The original N20 executions yield 74 usable cases; a separately archived continuity correction completes the remaining ten with unchanged instances, costs, historical coefficients and search budgets. The consolidated N20 block therefore contains 84 usable cases from 94 executions, including the ten preserved failed originals. The N50 block remains provisional and is not used for final numerical size comparisons.

| Size | Planned field cases | Search executions | Nonempty feasible portfolios | Estimable saved bootstrap draws |
|---|---:|---:|---:|---:|
| N8 | 84 | 84 | 84 | 16,800 |
| N20 | 84 | 94 | 84 | 16,800 |
| N50 | 84 | In progress | Pending | Pending |

Table: Completed N8/N20 evidence and the unfinished N50 scope. N20 includes ten failed original executions and ten source-amended replacement runs; no unique field case is counted twice.

The N8 endpoint table reports the observed 2024-2025 cases. Endpoint support fractions span 39.4%-81.6% at minimum cost. The table describes conditional portfolios, not a safety ranking: modal event groups, network permissions, delivery geography, and support differ. The complete nine-panel observed figure and full-precision case tables are supplementary.

| Area / profile | Vectors | Minimum cost, EUR | Endpoint premium, EUR | Index at min. cost / min. index | Valid support, % |
|---|---:|---:|---:|---|---|
|B10 / driving|11|14.886|2.517|23.06 / 18|77.2 / 74.3|
|B10 / cycling|15|19.114|3.159|2.124 / 0.5606|66.7 / 68.3|
|B10 / walking|1|37.620|0.000|5.663 / 5.663|62.5 / 62.5|
|B04 / driving|2|12.646|0.538|3.5 / 2.501|48.3 / 48.0|
|B04 / cycling|1|15.108|0.000|0 / 0|39.4 / 39.4|
|B04 / walking|1|20.718|0.000|1.739 / 1.739|46.9 / 46.9|
|B08 / driving|3|12.628|0.389|29 / 26|81.6 / 81.8|
|B08 / cycling|31|17.181|4.297|2.212 / 0.8576|72.2 / 70.5|
|B08 / walking|3|22.161|1.822|4.14 / 3.249|76.5 / 74.1|

Table: Original independently discovered N8 observed-2024-2025 endpoint comparisons. Index units: assigned-event-equivalents/year. Paired values give minimum-cost then minimum-index endpoints. Premium is their cost difference, not the cost of preventing an accident. Physical endpoint ties and their support ranges are retained in the supplementary tables.

![Observed2024-2025 N8 delivery trade-offs. Grey shows the original field-specific retained feasible portfolio; red shows distinct nondominated vectors on the common retained union. Panel scales differ; thin lines are discrete visual guides, not feasible interpolation.](figures/alignment-20261130/F_REPRESENTATIVE_PARETO.png){#fig:cost-history width=100%}

### 6.2. Economic premiums across completed cases

Seventy of 84 cases have a positive modeled cost premium at the minimum-index endpoint. The maximum is EUR 4.297 in Antiga Esquerra cycling under observed 2024-2025 involvement: cost rises from EUR 17.181 to EUR 21.478 while the partial index falls from 2.2122 to 0.85762. Valid coverage decreases from 72.2% to 70.5%, and unassociated/ambiguous distance increases from 752 to 1,051 m. These endpoints do not establish a lower complete-route historical burden.

| Profile | Cases | Premium > 0 | Lower coverage | More unknown length | Max. premium, EUR |
|---|---:|---:|---:|---:|---:|
| Driving | 30 | 22 | 18 | 18 | 2.517 |
| Cycling | 30 | 28 | 27 | 28 | 4.297 |
| Walking | 24 | 20 | 14 | 8 | 1.822 |

Table: N8 endpoint-support diagnostics. Unknown length denotes unassociated or ambiguous traversal. The two support columns count positive-premium cases only and are invariant across physical ties at the endpoint vectors. Counts are descriptive; shared records and overlapping windows preclude treating them as independent trials.

Across the 70 positive-premium cases, 59 have lower valid coverage, 54 have more unassociated or ambiguous distance, and 53 have both. In 64, absolute length excluded from the linear objective increases. The last count includes intersection distance, which may be geometrically identified and have separate nodal information; it must not be described as wholly unknown. Twenty-six of 84 cases have physical ties at an endpoint vector. Taking all those ties into account does not change the signs behind the 59 and 54 counts.

Percentage coverage and absolute unknown travel can disagree. In Sant Antoni cycling, cost increases from EUR 19.114 to EUR 22.273 while the observed partial index decreases from 2.12372 to 0.56056. Coverage rises from 66.7% to 68.3%, yet unknown distance rises from 1,304 to 1,593 m. Conversely, Antiga Esquerra driving has slightly higher endpoint coverage and slightly less unknown length, while total length excluded from the linear objective increases by about 80 m, predominantly through additional intersection traversal. The separate quantities answer different questions.



These results identify an interpretation limit rather than a causal explanation of every front improvement. A lower partial objective can coincide with more travel whose contribution is not evaluated. The observed difference cannot determine the direction of an unmeasured contribution, and the optimization does not establish a complete-route safety preference. Geometric coverage and event-location uncertainty are also separate: an eligible corridor with zero assigned records can have nearby events whose locations remain uncertain.

Across the consolidated 84 usable N20 cases, 79 have a positive endpoint premium; 74 of these have lower valid coverage and 72 more unknown distance at the minimum-index endpoint. The maximum premium remains EUR 14.989. These directional counts retain physical endpoint ties and include the ten explicitly source-amended driving cases. They describe the retained case portfolios, not population-level safety effects.

The corrected N20 Antiga Esquerra observed2024-2025 driving common portfolio illustrates a smaller premium: cost rises from EUR 28.689 to EUR 29.027 (EUR 0.339, 1.18%) while the partial descriptor falls from 46.993 to 33.993 (27.66%). Valid support changes from 80.4% to 80.0%, whereas unknown travel decreases from 0.502 to 0.487 km. Distance decreases from 11.655 to 11.232 km but total duration rises from 143.875 to 146.097 min; the higher modeled cost therefore does not require a longer physical journey. Pooling adds a cheaper, higher-descriptor alternative to the independently discovered front. This is a case-specific comparison, not a causal size effect.

### 6.3. Representative strategies and operational changes

All three N8 cycling/walking neighborhoods and Sant Antoni driving were exported for illustration under observed2024-2025 coefficients on common retained portfolios. Minimum-cost and minimum-index endpoints are supplemented by the available nondominated solution closest to their cost midpoint, with a stable identity tie-break. This is a presentation rule, not a preferred operating policy.

Antiga Esquerra cycling's cost anchor is EUR 17.181. An intermediate strategy adds EUR 2.549 (14.84%) and lowers the partial descriptor by 50.96%; the minimum-index endpoint adds EUR 4.297 (25.01%) and lowers it by 61.23%. The intermediate choice has greater valid support and less unknown travel than the cost anchor, whereas the minimum-index endpoint has lower support and more unknown travel. The strongest descriptor reduction and the clearest support comparison therefore identify different alternatives.

Table: Representative common-portfolio cycling choices relative to each scenario's minimum-cost alternative (B08: Antiga Esquerra; B10: Sant Antoni; Mid-cost: nearest available cost-midpoint compromise; Min. H: minimum-index endpoint). Percentage descriptor reductions have nonzero denominators. Full precision, plans and physical identities are supplementary.

| Area | Choice | Premium, EUR | Premium, % | H drop, % | Valid, % | Unknown, km |
|---|---|---:|---:|---:|---:|---:|
|B08|Mid-cost|2.549|14.84|50.96|74.2|0.682|
|B08|Min. H|4.297|25.01|61.23|70.5|1.051|
|B10|Mid-cost|1.544|8.08|68.43|71.3|1.276|
|B10|Min. H|3.159|16.53|73.60|68.3|1.593|

Sant Antoni cycling has an intermediate compromise at EUR 20.658, compared with EUR 19.114 at minimum cost. Its minimum-index choice costs EUR 22.273. Although valid support rises from 66.7% to 68.3% between the cost and minimum-index endpoints, unknown travel rises from 1.304 to 1.593 km. Absolute unknown length and relative coverage are both necessary alongside the premium.

All eight customers remain in one tour in these selected cycling and driving examples: allocation between tours does not change. Sequence and path decisions nevertheless matter. Antiga Esquerra changes from 8--4--6--5--1--3--7--2 to 7--2--3--5--6--8--1--4. Sixteen directed service arcs are added or removed; one common stop pair changes its physical path. Sant Antoni cycling changes two physical paths on common stop pairs; Sant Antoni driving changes its visit order and service arcs without changing the path on any common pair. These are complementary decision mechanisms. Customer allocation remains an active decision in capacity-constrained scenarios but is unchanged in these one-tour illustrations.

Walking also changes customer allocation between tours. In Antiga Esquerra, the four-tour cost anchor costs EUR 22.161 and groups customers as {2,7}, {3}, {5,6} and {1,4,8}. The minimum-index choice retains four tours but uses {2,7}, {1,3}, {4} and {5,6,8}. It costs EUR 23.983, a premium of EUR 1.822 (8.22%), with a 21.52% lower observed descriptor. Valid support falls from 76.5% to 74.1% and unknown travel rises from 1.088 to 1.145 km. This case demonstrates an allocation response as well as the sequence/path responses of the single-tour examples, under the inherited 20-parcel walking capacity. The full visit orders and physical identities are supplementary.

![Saved physical paths of the Antiga Esquerra cycling cost and historical-index endpoints, on the same metric scale. The premium, descriptor and coverage refer to the same complete delivery alternatives.](figures/alignment-20261130/F_PHYSICAL_ALTERNATIVES.png){#fig:physical-alternatives width=100%}

Ribera cycling supplies a meaningful singleton: the common-portfolio observed descriptor is zero at its cost anchor, with 39.4% valid linear support. No percentage reduction from zero is defined, and this is not evidence of a crash-free route. Maximizing the number of plotted points is not the scientific objective.

### 6.4. Historical representations and comparable portfolios

The controls cover 36 nonempty N8/N20 group-windows and all 168 usable field cases, including the two explicitly source-amended driving groups. Each comparison uses its corresponding independently discovered case front as baseline; failed originals are retained separately. Across these cases, the common finite union changes the objective-vector set relative to the original separate search in 15/84 N8 and 80/84 N20 cases. Thus common physical paths alone did not remove exploration effects. These diagnostic fronts are reported separately; original search results and costs remain unchanged.

The earlier Ribera cycling control remains a worked example. On its identical 9,370-solution portfolio, all five original vector sets are reproduced. This case therefore demonstrates representation-dependent ordering without a changed portfolio, whereas the wider comparison identifies both representation and search-discovery sensitivity.

| Representation, 2024-2025 | Vectors on common retained portfolio | Premium at minimum index, EUR | Route-index units |
|---|---:|---:|---|
| Observed | 1 | 0.000 | event-equivalents/year |
| Poisson | 8 | 0.622 | event-equivalents/year |
| Negative binomial | 18 | 1.327 | event-equivalents/year |
| Gamma-Poisson | 6 | 0.242 | event-equivalents/year |
| Planar KDE | 18 | 1.422 | events/km/year |

Table: Exact finite-set comparisons over the shared retained portfolio, not exact optimization of the full routing domain.

The five-panel representation comparison is supplementary; its units are not a shared safety scale.

The observed minimum-cost Ribera cycling route has partial index zero and 39.4% valid linear support. Zero refers to the observed contribution on evaluated corridors. It neither establishes absence of crashes elsewhere nor a safe complete route. Fitted fields produce nontrivial trade-offs on the same physical alternatives. The result supports representation sensitivity, not a claim that one field best predicts future safety.

The observed window comparison is also descriptive: Sant Antoni driving has 11 vectors and a EUR 2.517 endpoint premium in 2024-2025, versus 10 vectors and EUR 1.079 in 2023-2025. Sant Antoni cycling changes from 15 vectors/EUR 3.159 to 18/EUR 2.633. Annualization does not remove differences in observation years, and heuristic sampling remains a possible contributor; these are not causal period effects.

## 7. Sensitivity, robustness and scientific validation {#sec:sensitivity}

### 7.1. Coverage-conditioned interpretation

| Completed block | Usable field cases | Front changes on common pool | Pooled minimum lost under A | Pooled minimum lost under B |
|---|---:|---:|---:|---:|
| N8 | 84 | 15 | 60 | 64 |
| N20 | 84 | 80 | 79 | 80 |

Table: Diagnostic controls on all 168 usable source-qualified portfolios. A requires non-worsening valid coverage and unknown length relative to a saved minimum-cost endpoint; B additionally limits total linear omission. Loss means no solution in the conditioned finite subset attains the unconditioned minimum historical index. Counts hold for every saved endpoint-support signature.

The lowest pooled descriptor value is unavailable under condition A in 60 N8 and 79 N20 cases. Condition B increases those counts to 64 and 80. This establishes sensitivity to these explicit support conditions within the retained unions. It does not prove that an improved index was caused by missing data, that the conditions are scientifically optimal, or that no unobserved feasible route could satisfy them. Intersections remain separate; their length is not imputed or given an arbitrary historical weight.

The supplementary control figure reports these diagnostics separately from delivery Pareto plots.

![N8 support changes and conditional bootstrap stability. Panel (a) compares endpoint coverage and unassociated/ambiguous distance in the 70 positive-premium cases. Panel (b) gives the frequency with which at least one physical member of the original minimum-index endpoint family remains nondominated in each case's 200 saved fixed-portfolio draws. Colors identify transport profiles; horizontal offsets in panel (b) separate cases, not numerical estimates.](figures/arc-n8-complete-20261129/F_N8_SUPPORT_STABILITY.png){#fig:n8-support width=100%}

### 7.2. Conditional robustness of delivery trade-offs

The established fixed-portfolio procedure uses 200 within-year event-resampling draws, identity-selected event deletions, annual fields, applicable bandwidth sensitivity, and support diagnostics. Failed refits remain unestimable. The bootstrap conditions on each year's recorded total: its selection frequencies describe the retained portfolio and resampling mechanism, not posterior probabilities of global optimality or complete crash risk. It does not capture unknown reporting mechanisms, exposure, topology error, or structural temporal change. Old exact finite-tour enumeration is not transferred to the new domain.

All 84 N8 robustness stages are complete, containing 16,800 saved bootstrap draws, all estimable. At least one physical member of the original minimum-index endpoint vector remains nondominated in every draw in 48 cases, including 34 of the 70 positive-premium cases. Frequencies in the other cases range down to 3/200 (1.5%) for Antiga Esquerra cycling, observed 2024-2025. Sant Antoni cycling and driving under the same window retain their minimum-index endpoint families in 29/200 and 37/200 draws. The previously discussed Ribera examples remain stable, but they are not representative of all N8 cases.

For the consolidated N20 block, 34 of 84 minimum-index endpoint families survive all 200 draws; four of these belong to the ten corrected cases. The lowest frequency remains zero. These summaries use source-qualified case-specific retained portfolios, not the common union. Their frequencies are conditional stability descriptions, not global-optimality probabilities. Cross-size comparisons also differ in demand and geometry.

The saved identity-selected deletion checks contain 5,376 estimable perturbations for N8 and 4,736 for the 74 original usable N20 cases. None yields the sufficient certificate that the original cheapest endpoint family dominates every original minimum-index endpoint member. This pairwise check is not a full Pareto-stability test and is not exhaustive over event deletions. Retrospective annual fields are estimable in 207/213 N8 and 182/188 N20 records; the original minimum-index family remains efficient in every estimable annual field in 59 and 38 cases, respectively. Six distinct cases exhibit pairwise endpoint-dominance reversal at a saved bandwidth. These fixed-portfolio sensitivities neither refit a new primary model nor substitute for forward validation. The unresolved 2021 stress compatibility is excluded from primary comparisons.

In the original case-portfolio checks, the minimum-cost endpoint family survives every draw in every case. This is partly structural: costs are held fixed, so a uniquely cheapest solution cannot be dominated by a more expensive one merely by resampling its historical coefficient. That result is not independent evidence of historical reliability. Minimum-index endpoint survival describes competitive status within each retained portfolio; it is not the probability that the same path would be globally optimal or safer in operation. Poisson endpoint survival is uniformly 100%, whereas observed, Gamma-Poisson, and KDE results vary. Model-induced regularity must not be confused with predictive accuracy.

Preprocessing, optimization, and validation/reporting time remain separately recorded. N8 evidence alone cannot establish larger-instance scalability. A separately selected late-improving sentinel (Ribera walking, Gamma-Poisson 2023-2025, seed 101) reproduced the first 40 best scores, stopped at iteration 60 under 20-step stagnation, and added no vectors after cap 40. This is one diagnostic, not a universal convergence certificate. N50 completion and the usable scope of the N20 block remain a separate evidential gate; partial outputs do not support final size effects. The stationary-transfer supplement preserves distinct customers and service operations at coincident service points.

The common-portfolio check reuses the same 200 cached observed2024-2025 cycling fields, without refitting, on all three N8 areas. Minimum-index endpoint families remain efficient in 200/200 draws for Ribera (9,370 retained solutions), 3/200 for Antiga Esquerra (14,480) and 29/200 for Sant Antoni (12,941). Cached-field linkage reproduces sampled original draw scores within 2e-15. This aligns the uncertainty comparison with the shared retained portfolios, but remains conditional on recorded totals, fixed costs and the saved union rather than global search.

### 7.3. Search adequacy and independent references

| Walking area, N8 observed 2024-2025 | Feasible ordered physical tours | Tour combinations counted by subset recurrence | Reference vectors | Recovered by saved archive |
|---|---:|---:|---:|---:|
| Ribera | 352 | 181,733 | 1 | 1 |
| Antiga Esquerra | 1,439 | 5,333,376 | 3 | 3 |
| Sant Antoni | 2,514 | 481,583,808 | 1 | 1 |

Table: Independent acquired-path reference. Tour combinations are counted without materializing them all; tour-order permutations are removed by a canonical subset recurrence. They are not counts of distinct street geometries. Independent cost/coefficient replay error is below $4\times10^{-15}$. These three small walking references do not certify other modes, fields, sizes, or the unrestricted road network.

All five reference vectors are present in the saved heuristic archives. However, only 25/30 epsilon-search jobs in the three-vector Antiga Esquerra case return within their requested bounds, although the reference establishes a feasible solution for each target. Successful pooled discovery and reliable attainment by every individual scalarized search are different claims.

The saved last-per-job archive histories give median per-seed attainment of 100% of the final case's vectors for N8, but 28.3% for the original 74 usable N20 cases. These are original-run recorded-archive diagnostics with incomplete final-event logging, not exact per-seed evaluation traces or global-optimum recovery rates; corrected search logs are preserved separately. Eight N8 jobs and 76 N20 jobs accept an improvement at the 40-iteration cap. Together with the common-pool changes, these findings support caution about search adequacy. No search budget or original outcome is altered retrospectively.

An additional independent enumeration examines available paths at the fixed cost-anchor orders for N8 Sant Antoni driving and Antiga Esquerra cycling. All 4 and 2,592 combinations are feasible and yield 2 and 5 fixed-order vectors. Every reference vector is equal to or dominated by the saved common-portfolio front, and independent GLIMS cost replay agrees within 1e-8 EUR. These are fixed-order path-choice references, not exact joint allocation/order solutions. Their results are not injected into search archives.

### 7.4. Statistical admission and sensitivity boundaries

Twenty-eight of 36 planned mode--period--model fields are admitted. Six network-kernel fields are excluded for lack of validated network/mass certificates. Negative-binomial and Gamma-Poisson walking fields for 2024-2025 fail the existing finite spatial/temporal validation gate. Complete parameters, standardizations, covariance-derived coefficient errors where available, exclusion reasons, and fold-level scores are supplementary.

| Model | Spatial records | Median gain | Negative gains | Forward records | Median gain | Negative gains |
|---|---:|---:|---:|---:|---:|---:|
| Poisson | 24 | 0.001107 | 5 | 9 | 0.000493 | 0 |
| NB | 20 | 0.019947 | 1 | 8 | 0.002498 | 1 |
| GP | 20 | 0.013997 | 0 | 8 | 0.006741 | 1 |

Table: Existing validation records for admitted count fields only (NB: negative binomial; GP: Gamma-Poisson). Entries are unweighted medians of recorded natural-log-score gains per held-out corridor. Positive gain denotes lower mean negative log-likelihood than the homogeneous Poisson benchmark. Records share data and folds; they are not independent replications. KDE uses a different conditional-density score and is excluded from this numerical comparison.

Admission plainly does not imply improvement in every fold. All six KDE fields select 0.2 km, the upper end of the predefined candidate grid; no optimal bandwidth beyond that grid is established. Planar smoothing is not boundary-corrected over the finite region. These are limitations of interpretation, not grounds for post hoc tuning to the routing results.

### 7.5. Operational qualifications and affected-case supplement

The original Antiga Esquerra N20 driving executions lack a certified continuation at customer 8. A subsequent full-route witness preserves both selected legs exactly at the unchanged service point, showing that the short certificate rejects at least one admissible continuation. The same point occurs in N50. An isolated correction admits only individually matched full-path pairs; unmatched pairs remain invalid. All ten corrected N20 fields and their robustness stages are complete, with nonempty portfolios and 2,000 estimable bootstrap draws. Original failures and replacements have distinct source identities in the consolidated case index. The N50 affected-case supplement remains pending.

## 8. Discussion and practical implications {#sec:discussion}

### 8.1. Interpreting the operating-cost compromises

The primary finding is a menu of complete delivery strategies with explicit premiums, not a prediction of crashes. Customer allocation between walking tours, visiting sequences and physical-path choices all respond to the historical objective in the documented examples. The corrected N20 driving case also shows that a lower descriptor need not require a large monetary increment. These alternatives permit budget-based planning discussions while leaving unmeasured historical contributions unresolved.

The controlled comparisons separate a descriptor effect from a discovery effect. The Ribera example holds both the portfolio and monetary values fixed; the wider unions show that many N20 case archives change when cross-representation discoveries are made available. The controlled Ribera comparison answers a narrow but substantive question: historical representation can alter the efficient alternatives even when the physical portfolio and monetary objective are held fixed. A positive scalar rescaling of one historical objective would preserve dominance on that portfolio. The observed singleton versus multiple fitted-field vectors is therefore more than a change of plotting units. It reflects different relative contributions across traversed streets. Length-related means, corridor-specific shrinkage, and spatial smoothing operationalize sparse evidence differently.

This finding matters for the interpretation of cost premiums. The premium is the modeled opportunity cost of moving to a lower value of the chosen descriptor within the retained routing domain. It is neither a willingness-to-pay estimate nor a price per avoided accident. Changing the descriptor changes what the optimization regards as an improvement. Model choice is consequently part of the substantive decision specification, rather than a cosmetic post-processing choice. The study does not identify which representation best predicts crashes: its validation targets and missing exposure do not support that conclusion.

The fitted fields also encode identifiable structural assumptions. In the Poisson and negative-binomial mean models, equal-length corridors receive equal fitted rates even if their own assigned counts differ; the Gamma-Poisson posterior retains that local count information. These properties help explain what the representations mean, without identifying the empirical cause of every front difference. A regular, stable ordering can reflect a restrictive model structure rather than greater knowledge of street-specific safety.

The 168 usable N8/N20 cases share records, fitted parameters, networks, and overlapping windows; they are not independent safety experiments. Source-qualified pooled comparisons cover all 168 usable cases; original failures and amended baselines remain distinct in the provenance. Shared acquired paths hold one domain component constant, while the common retained union controls another; neither control makes that union exhaustive. The matrix describes these conditional empirical results, not a universal ordering of models.

### 8.2. Coverage and uncertainty qualify the trade-offs

The prevalence of declining coverage or greater unknown length at minimum-index endpoints is central to the result, rather than an appendix-level data-quality caveat. A partial objective cannot distinguish alternatives according to historical contributions that are not observed on their traversals. Optimizing its known part can therefore return choices whose full interpretation is unresolved. The present diagnostics do not prove that missing support caused an index decrease, but they preclude treating the decrease as demonstrated improvement over the whole journey.

The reference-conditioned subsets corroborate this caution without inventing unknown intensities. They show that many minimum-descriptor values require choices outside a non-worsening-support subset of the saved alternatives. They do not identify an exposure-matched risk difference and should not be adopted as new operational constraints merely because they change the front.

Both relative and absolute support measures are needed. A longer route can improve its coverage fraction while adding unknown kilometers, as Sant Antoni cycling demonstrates. Total length omitted from the corridor objective also includes identifiable intersection passages. Reporting it as entirely unlocated would overstate geometric uncertainty; silently treating it as part of the corridor index would change the objective. The independent nodal component preserves that distinction without an arbitrary combination coefficient.

The bootstrap adds a second qualification. Minimum-index endpoint stability varies markedly even within a fixed discovered portfolio, while minimum-cost stability is partly guaranteed by the unchanged monetary ordering. Stable zero-count examples cannot establish safety because resampling recorded events cannot create observations on originally zero-count units or resolve uncertain locations. Shrinkage stabilizes an assigned-history model; it cannot identify an unassociated installation. None of these procedures substitutes for traffic-exposure or reporting evidence.

### 8.3. Implications for operators and public authorities

For an operator, the output is a set of complete delivery alternatives with explicit premiums, service sequences and physical paths. In Antiga Esquerra cycling, the intermediate choice requires a smaller modeled premium than the minimum-index endpoint and offers a clearer historical-support comparison. A planner can assess that compromise against a budget without accepting an arbitrary monetary valuation of the descriptor. Neither endpoint is prescribed as a safer operating policy.

For public authorities, the analysis shows how municipal crash information enters a concrete freight-planning question and where better observation would improve interpretation. Consistent junction locations, modal-infrastructure information and verified service access would help distinguish operational choices from unsupported comparisons. These scenarios do not justify redistributing activity between neighborhoods or favoring one mode on individual-safety grounds. Capacity, access, service arrangements and historical participation groups differ.

The sequence/path responses demonstrate that safety-motivated planning involves more than distance detours. Shared physical paths make the alternatives traceable; representation and support checks show which interpretations remain conditional. This is the application contribution. An algorithm competition or a new crash predictor is not required to establish it.

### 8.4. Scope of scientific and operational inference

The supported contribution is a reproducible analysis of how historical representation, support, and conditional uncertainty affect empirical routing trade-offs. It is not a new metaheuristic or an intervention evaluation. Historical involvement groups differ by mode; cycling includes conditional pushing, economic coefficients are scenario assumptions, and service points are network-adjusted rather than accredited door-access points. The findings cannot rank modalities by individual safety or attribute neighborhood differences causally to urban morphology.

Capped search, guide screens, single-leg descent, and finite path acquisition can miss nondominated alternatives. Straight segments in the figures connect discrete vectors only as visual guides. Earlier finite-tour exact results do not certify this expanded domain. The finite walking reference is encouraging for its limited domain, but it cannot offset the wider N20 discovery sensitivity or expand certification beyond the saved profiles. The complete N50 matrix and its affected-case supplement are required before size-dependent patterns can be finalized. These limits leave a clear positive conclusion: delivery trade-offs and economic premiums are empirically identifiable within the documented domain, but their policy meaning depends jointly on the historical assumptions and the observation support.

## 9. Conclusions {#sec:conclusions}

Historical crash involvement can be integrated with operating cost in biobjective last-mile planning that retains allocation to tours, visit sequences and physical-path choice. The Barcelona scenarios yield discrete economic premiums and concrete operational changes. These are exploratory fronts conditioned on observed spatial support, not unrestricted-network Pareto certificates.

Antiga Esquerra cycling illustrates an intermediate strategy costing 14.84% more than its cost anchor with a 50.96% lower partial descriptor; the minimum-index endpoint costs 25.01% more with a 61.23% reduction. Their support differs, and a Ribera singleton with zero descriptor does not establish zero risk. The contribution is the transparent set of operating choices, rather than the number of efficient points.

Representation controls and robustness qualify this planning evidence. They show that historical assumptions and search discovery influence the retained trade-offs. Small independent references and physical/cost checks support bounded credibility without demonstrating heuristic superiority or actual safety effects. Complete N50 conclusions and its affected-case supplement remain pending. Completing larger instances and the source-amended cases will determine whether these planning patterns persist; cross-size conclusions remain provisional until then.

## Publication declarations {#sec:declarations}

**Contributions, funding, conflicts, ethics applicability, and correspondence:** researcher confirmation required. No declarations are inferred.

**Data/code availability:** the computational repository is authoritative for implementation and results. Official datasets and OSM retain source/license attribution [@R37]. Release permissions, archival version, resource manifests, and an approved access procedure remain to be finalized; a private repository is not public reproducibility.

**AI assistance:** Codex assisted software, analysis, source checking, and English drafting. Authors must verify and disclose the actual assistance and accept responsibility. 

## References

Stable keys resolve against the single authoritative `references.bib`, rendered by both LaTeX projects. Consult `bibliography/REFERENCE_REGISTER.json` for reading and verification limits. Existing levels of reading were not upgraded. Verification records distinguish abstract/metadata evidence from inspected full-text sections; no unavailable full text is treated as read.
