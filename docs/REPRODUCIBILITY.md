# Procedimiento oficial actual

La implementaci?n aprobada BR-G0/H1/inicializaci?n com?n/DP se documenta en [OFFICIAL_ROUTING.md](OFFICIAL_ROUTING.md). Entrada: `python -B run.py official --config configs/official-routing-B.json --run-id ID --seed 101`. Los comandos y descripciones siguientes se conservan como historia de arquitecturas anteriores; no sustituyen esa referencia. No se ha lanzado la campa?a definitiva.

# Reproducibility and installation evidence

## Inputs and dependencies

Install from the private repository with Python3.12 and pinned requirements.txt. Download the reference-inputs-v1 ZIP from the private release and run scripts/prepare_resources.py --archive PATH. ZIP/member SHA256, original instance bytes, body/annotation/order contracts and mapper identities are verified. Setup rebuilds SQLite from5040 validated spatial-association records; it does not use the original machine?s database. No fitted models, search results or checkpoints are provided. Fits are reconstructed if missing; customer count alone does not change fitting identity.

The input bundle supplies prepared N8/N20 complete-tour domains and official eligible address pools; N50 input clients are included, but missing route domains require OSRM preparation. Inputs are Barcelona CC-BY-4.0 / OSM ODbL derivatives with attribution. The approved U2 associations are data, not a claim that all human decisions can be regenerated automatically from raw CSV/PBF.

GLIMS is not vendored. resources/glims-dependency.json pins the public repository, commit, whole-file hashes and function AST hashes for the exact functions used. Their ASTs match the approved local implementation. Setup downloads source files separately into ignored external/. No open-source GLIMS license is asserted. Full native GLIMS/OSRM is optional for supplied archived domains; new routing requires existing city/mode profiles and access/loaded-cargo limitations remain.

## Execution and outputs

The root CLI supports run/resume/status with size/config/run-id, optional no-exact and NSGA. Each new run gets outputs/N{N}/{timestamp}_{neighborhoods}_{algorithms}/. Fresh executions never import optimization/checkpoint state. Compatible fits/physical inputs may be reused; search caches are run-specific. Completed files are verified before skipping. Interrupted scalar jobs without atomic completed results can replay; completed jobs are not repeated.

Source/config/input hashes and snapshots are saved. `summary.csv` keeps units and case labels. Per-case `evaluated_solutions.sqlite` stores compact distinct plan/objective/provenance records, not geometries; `evaluation_log.json` counters and `convergence.jsonl` samples distinguish recorded populations, repeats, archived solutions and interrupted incompleteness. Sampling is configurable. An epsilon-infeasible record can still be an operationally feasible solution; solver failure is not an infeasibility proof.

Reference point: R_j=1.01*N*max_tour(f_j)+1, fixed prospectively within a case. HV is not pooled across incompatible units/windows or references. Grey points, red nondominated markers and thin connecting guides depict only logged data; a singleton has no segment. Exact references remain distinguishable. Axis margins avoid overlap.

## Runtime and notifications

Resource estimates control concurrency only; sequential fallback and critical-pressure retry are automatic. RSS/time are monitored, not arbitrary kill caps. Actual worker failures and corrupt seals remain errors. Ctrl+C safely checkpoints/stops owned workers; resume with the same configuration and run ID. Optional stop-file requests are used by local background operations. No periodic email; SMTP credentials are held only by the final-notification process and not serialized.

For background work, use a frozen code/config version and keep it unchanged. Do not edit a running campaign?s source. The local snapshot launch encountered a location-proof defect before optimization, and its correction/relaunch is currently blocked pending direct approval. No active N20 or completion is claimed.

## Checks actually performed

- Existing root consolidation: real consecutive N8 tasks, active-search interruption/resumption, preserved completed file hashes and exact-front equality; these historical results remain unchanged.
- New logger: seeded search winners, nondominated archives, proposals, distinct counts and screenings matched with logging on/off.
- Public GLIMS helper/cost function AST equality checked against the approved native implementation.
- Fresh Windows environment and isolated reference-data execution: four fresh model preparation tasks, two consecutive bounded N20 optimization tasks (169.25 seconds together; measured peak RSS 708,218,880 bytes), checkpoint resumption and seven focused tests passed. See resources/validation.json. This is not a full-budget production N20 campaign.
- Linux execution, real SMTP delivery and full new arbitrary-size domain generation are not claimed as tested.

`python -B -m unittest discover -s tests` runs focused tests. Installation smoke configuration uses N20 with explicitly small validation-only budgets, not the production campaign. The clean validation runner can deny access to the original project root via PARETO_FORBIDDEN_ROOT. All historical evidence remains excluded under research/ on the owner?s machine; no manuscript files are published.
