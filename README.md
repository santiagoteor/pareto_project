# Vehicles: final scientific campaign

> **V2 para revisión de supervisores, 9 de diciembre de 2026:** empezar por [README_SUPERVISORES.md](README_SUPERVISORES.md). Incluye artículo, suplemento, Overleaf y reproducción secundaria sin optimización. No es una versión aprobada para envío; la documentación histórica siguiente se conserva separada.

> Windows handoff (8 December 2026): start with [README_MARIO.md](README_MARIO.md), [INSTALL_WINDOWS.md](INSTALL_WINDOWS.md) and [VALIDATION_REPORT.md](VALIDATION_REPORT.md). They distinguish the final official consumer from preserved legacy commands and use new directories for reproduction. No new campaign is authorized by installation.

The definitive combined SPF–EB campaign is complete: **27 domains, 135 paired A/B/C comparisons, 9 exact N8 references and 18 preliminary N20/N50 references**. Do not resume historical recovery controllers to analyze these results.

- Scientific direction: [RESEARCH_CHARTER.md](RESEARCH_CHARTER.md).
- Final reproducibility and installation: [docs/scientific-final/REPRODUCIBILIDAD.md](docs/scientific-final/REPRODUCIBILIDAD.md).
- Scientific report: [docs/scientific-final/analysis/INFORME_CIENTIFICO.md](docs/scientific-final/analysis/INFORME_CIENTIFICO.md).
- Analysis notebooks: [notebooks/README.md](notebooks/README.md).
- Interactive final results: [research-explorer/final.html](research-explorer/final.html). Older campaigns remain separate.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-analysis.txt
.\.venv\Scripts\python.exe -B run.py analysis analyze
.\.venv\Scripts\python.exe -B run.py analysis figures
```

Archived analysis needs no OSRM. New acquisition needs the documented OSRM datasets and external dependencies; it is not launched by these commands. New scientific runs use explicit prepared inputs and a new ID: `python -B run.py official --config configs/final-prepared/N8-B10-driving.json --run-id NEW-ID --seed 101 --validate-only`. Remove `--validate-only` only to intentionally start a new experiment; repeat the identical command to resume. These final configurations dispatch to the same approved campaign executor, not the historical fixed-per-job budget path.

No unsupported historical rate becomes zero. H is a historical planning index, not an individual crash probability. Exactness is restricted to the acquired multigraph. Five seeds measure algorithmic variation. Original results, raw inputs and frozen runtimes are preserved.

---

## Historical project documentation (preserved)

# Referencia oficial actual

La implementaci?n aprobada BR-G0/H1/inicializaci?n com?n/DP se documenta en [OFFICIAL_ROUTING.md](docs/OFFICIAL_ROUTING.md). Entrada: `python -B run.py official --config configs/official-routing-B.json --run-id ID --seed 101`. Los comandos y descripciones siguientes se conservan como historia de arquitecturas anteriores; no sustituyen esa referencia. No se ha lanzado la campa?a definitiva.

# pareto_project ? reproducible biobjective last-mile experiments

## Separate arc-based routing architecture ? validated pilot

See [arc routing](docs/ARC_ROUTING.md) and [measured results](outputs/arc/reports/20261128T112807Z/SUMMARY.md). New work uses directed OD alternatives and native GLIMS BR-CWS/ILS, with no predefined complete-tour catalogues. The registered-tour commands below remain available as the preserved older architecture.

```powershell
python -B -m experiments.arc_pilot --size 8
python -B -m experiments.arc_pilot --size 20
```

These create fresh outputs under outputs/arc/, reuse compatible preprocessing only, and do not resume old campaigns. N20 is a bounded driving benchmark gated by an actual N8 arc receipt; N50 is not enabled by this pilot CLI. Native GLIMS still requires temporary square stop-duration arrays; historical objectives remain partial, with nodal diagnostics separate. The supported Lua path preferences alter weights, not travel times or monetary cost.


Private research software for modelled operating cost versus a **partial historical crash-involvement index**, comparing vans (`driving`), cargo bicycles (`cycling`) and walking couriers in Barcelona. The historical index is not an individual crash/injury probability, an exposure-adjusted risk rate or a complete safety score. Nodal/intersection evidence stays separate. No algorithm superiority is claimed.

## What is implemented

- Three neighborhoods: Sant Antoni (B10), Sant Pere?Santa Caterina?la Ribera (B04), and l?Antiga Esquerra de l?Eixample (B08). Ecopol and Vanapedal origins are documented scenario inputs, not certified real operations.
- Frozen validated N8/N20 instances, and reproducible official-address sampling/demand for positive feasible N. Eligibility and immutable per-customer capacity/service restrictions still apply.
- Existing objective-aware **BR-CWS construction plus ILS**, using verified GLIMS biased sampling/destruction helpers. Complete tours must be registered: this is not unrestricted path enumeration. Adaptive weighted sums and integrated epsilon-guided searches are preserved.
- Observed, Poisson, negative-binomial, Gamma-Poisson and KDE representations; each retains its validation/admissibility tests. NKDE is listed in the design but excluded when its required support is not validated.
- Exact finite-domain references only through N10 by default (configurable); independent NSGA-II opt-in. Exact incumbents never seed heuristic search.
- Existing event/bootstrap/coverage robustness, canonical objective validation, checkpoints, atomic output and automatic resource management.
- Compact distinct-evaluation SQLite ledgers and interval-sampled convergence. No duplicated route geometries. Grey evaluated records, red nondominated vectors, thin connecting **guides only**, and distinguishable exact markers. A singleton has no connecting segment.

See [Methodology](docs/METHODOLOGY.md), [configuration reference](docs/CONFIGURATION.md), [reproducibility](docs/REPRODUCIBILITY.md) and [research history/status](docs/RESEARCH_HISTORY.md).

## Distribution status

GitHub publication is pending explicit approval; the repository/release links below are planned destinations, not currently downloadable assets. For local transfer, extract `pareto_project-portable.zip`, enter its directory and follow the environment/setup commands below, omitting `git clone`. Transfer `reference-inputs-v1.zip` separately. Its SHA256 is recorded in `resources/reference-inputs.json`.

The clean Windows installation passed four fresh statistical preparation tasks, two consecutive bounded N20 optimization tasks, checkpoint resumption and seven focused tests. These installation-only budgets do not establish production convergence. Linux remains unvalidated. See `resources/validation.json`.

Dependency download currently requires GitHub read authentication through an existing noninteractive Git credential helper or an environment-only `GITHUB_TOKEN`/`GH_TOKEN`; anonymous access to the pinned source failed in this environment. No token is written to project files. A full native GLIMS installation is unnecessary for these three separately fetched helpers.

## Install ? Windows

Use Python3.12. Get access to this private repository and its `reference-inputs-v1` release from the owner.

```powershell
git clone https://github.com/santiagoteor/pareto_project.git
cd pareto_project
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# Download reference-inputs-v1.zip from the private GitHub release (browser or gh).
.\.venv\Scripts\python.exe -B scripts/prepare_resources.py --archive C:\Downloads\reference-inputs-v1.zip
.\.venv\Scripts\Activate.ps1
python -B run.py run --size 20
```

## Install ? Linux

```bash
git clone https://github.com/santiagoteor/pareto_project.git
cd pareto_project
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -B scripts/prepare_resources.py --archive ~/Downloads/reference-inputs-v1.zip
source .venv/bin/activate
python -B run.py run --size 20
```

Linux execution is **not yet validated**. Most requirements have wheels; Python development/PROJ/GEOS build dependencies are needed only if a supported wheel is unavailable. Figures require Arial, DejaVu Sans or Liberation Sans; Linux can use its distribution?s DejaVu font package.

Setup verifies the input ZIP/member hashes, reconstructs a fresh SQLite index from validated association records and downloads only three hash/AST-pinned public GLIMS source files. GLIMS is **not vendored**, modified, or presented as this project?s contribution. Its clustering is not used for case selection. Original directories, original fitted caches and an OSRM server are unnecessary for the supplied archived N8/N20 tour domains. New generated instances/domains require the already documented local OSRM profiles/endpoints. Public dependency provenance and dataset terms are in [resources/NOTICE.md](resources/NOTICE.md).

The reference bundle is **prepared scientific input**, not optimizer results: registered tours/geometries, spatial association records, event populations, official address pools and economic parameters. No model fits, optimization portfolios or execution checkpoints are distributed. Clean model fitting is reconstructed on first use; compatible fits can subsequently be reused independently of customer count. Full raw-CSV/PBF-to-human-approved-U2 reconstruction is not automated by this package.

## Execute and resume

```powershell
python -B run.py run --size 20
python -B run.py resume --size 20
python -B run.py status --size 20
python -B run.py resume --size 20 --run-id YOUR_RUN_ID
python -B run.py run --size 8 --no-exact
python -B run.py run --size 8 --nsga2
python -B run.py run --config configs/example.json
# Later independent comparison, without repeating BR:
python -B run.py run --size 20 --nsga2 --compare-run outputs/N20/COMPATIBLE_BR_RUN
```

N8/N50 commands are supported examples; this distribution task does not launch them. See `configs/N8.json`, `N20.json`, `N50.json`, `example.json` and `nsga-comparison.json`. Missing physical domains require OSRM preparation and actual feasibility checks; arbitrary positive counts are not promises of unlimited dataset/operational feasibility.

`run` creates an independent directory; `resume` uses only that run?s results/checkpoints, or starts one if none matches. Ambiguous matches require an explicit ID. Completed runs are not overwritten. Ctrl+C stops owned workers safely; repeat the resume command to recover. An unfinished scalar search may restart with its original seed/budget; completed jobs/tasks are verified and reused. Fresh runs never import another run?s optimization results/checkpoints.

```text
src/          science, optimization, spatial, instances, reporting, runtime
experiments/  JSON resolution, orchestration, batch workers and recovery
configs/      defaults, working examples, canonical source integrity
resources/    small manifests/notices; downloaded inputs are ignored by Git
cache/        reusable fitting/physical computations; run-scoped search caches
outputs/      N{size}/{UTC_timestamp}_{neighborhoods}_{algorithms}/
docs/         method, configuration, reproducibility and history
scripts/      setup, acquisition/bundling and saved-result utilities
tests/        focused regressions
raw_data/     immutable original data when supplied locally (not tracked)
research/     preserved local historical evidence (not tracked)
```

Every run prints its absolute output directory. It saves resolved/scientific configurations, code/input hashes and source snapshots, exact instances, task/progress records, logs, checkpoints, per-neighborhood/mode/analysis results, figures, `summary.md`, `summary.csv` and accumulated performance. `outputs/index.csv` is the central catalog. Evaluation records are in `evaluated_solutions.sqlite`, counters in `evaluation_log.json`, dense samples in `convergence.jsonl`; they are generated outputs, not tracked data.

Resource estimates limit parallelism, not execution. Auto mode falls back to one worker and lets the OS page. New work waits/retries under critical available RAM; workers are not killed for exceeding estimated reservations. Actual failures/corrupt artifacts remain explicit and recoverable. Scientific proposals/screening/solver budgets are separate from resource estimates.

## Optional final-only email

Set `GLIMS_SMTP_HOST`, `GLIMS_SMTP_USER`, `GLIMS_EMAIL_FROM`, `GLIMS_EMAIL_TO` outside Git; use `--email --prompt-password` interactively. No periodic email is sent. SMTP delivery remains unverified. The complete GLIMS sender is an optional external dependency; without it the computation still finishes and notification records an error type, not credentials.

## Reading results correctly

Pareto/dominance is per compatible instance, mode, period and historical representation. Do not pool incompatible units or compare different HV references. Cost is modelled economics; historical observations/estimates/unsupported lengths are different quantities. Coverage accompanies every interpretation. Zero observed records is not zero courier risk. A very small exact finite-catalogue front can be genuine; a small retained archive is not evidence that few solutions were evaluated. Logging now retains distinct complete evaluations separately and samples progress without influencing search/RNG. Screenings, proposal attempts, full evaluator calls, repeated calls and unique plans are different counters.

## Validation and limits

Existing validated scientific results remain unchanged. Observational logging was tested against seeded search with identical winners/archives/proposals/screenings. Current clean-install validation outcomes are recorded in `docs/REPRODUCIBILITY.md`; do not infer Linux, full NSGA or full raw-data reconstruction validation from a Windows reference-data run. The local N20 frozen-snapshot attempt failed before optimization and its corrective relaunch is awaiting direct approval; it is not reported as running. No N50 campaign is launched.

Common errors: missing input archive ? run setup; missing external helper ? rerun setup; wrong source/config hash ? use the frozen matching version or a new run, never bypass verification; unknown run ? check `outputs/index.csv`; unavailable OSRM ? use supplied archived domains or install the documented profiles for new instances. Do not manually edit sealed outputs.

Arc refinement and conditional definitive execution: [docs/ARC_REFINEMENT.md](docs/ARC_REFINEMENT.md). Command: `.\.venv\Scripts\python.exe -B -m experiments.arc_campaign --config configs/arc-definitive.json`. Existing source/input hashes and checkpoints are checked on resume. One known N50/Ribera/driving coincident-point case is explicitly blocked, never silently merged.

## Scientific direction and current arc study
Read [RESEARCH_CHARTER.md](RESEARCH_CHARTER.md) before substantive work. It is the single scientific authority shared with the editorial workspace. Planning trade-offs, economic premiums and nondominated delivery alternatives are central; statistical/spatial/search diagnostics support them. Closest precedents: docs/LITERATURE_GAP.md. Current state and exact source-qualified recovery commands: docs/ARC_HANDOVER.md. Current scripts resume only unfinished arc stages; do not use a legacy statistical-008 resume command for this study. Manuscript sources remain in the separate Scientific-Papers editorial repository.

## Shared validated optimization and research companion
Main includes the researcher-authorized DP/epsilon/archive/counter/exact-N8 and intersection-boundary implementations. Native GLIMS and historical campaigns remain preserved. Pending statistical work belongs to Mario/Claude on separate branches; no replacement campaign is active. Start with CLAUDE_REVIEW_HANDOVER.md, RESEARCH_CHARTER.md and docs/DECISIONS.md. Open research-explorer/index.html locally for actual archived routes, playback, representatives and comparison controls; see research-explorer/README.md for regeneration and provenance.
