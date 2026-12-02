# Latest: DEC-071 approved access approximation N8 running

Read RESEARCH_CHARTER.md, AGENTS.md and DEC-071 first. Controller21580(launcher19828), frozen runtime combined-pilot-20261202-r9, output run-id combined-pilot-20261202-access-v1. No new OSRM queries/customers. Existing movement, costs/times unchanged;50mcontextual proxy, mode-specific rates. Portal-to-snap displacement remains explicit rather than an invented physical line. Three prior driving cases preserved. B08cycling completed48exact vectors,48recovered by each DPmethod (651.28s heuristics,88.84s exact). Final read-only reporter launcher22300waits for21580; logs summary-native.*. Per-case jobs/exact/COMPLETE and ACCESS_APPROXIMATION records are saved independently. Check DRIVER.json/logs; never duplicate a live driver. Resume after exit from r9 using -m experiments.combined_access_pilot with PARETO_PROJECT_ROOT and PYTHONPATH as in earlier commands. No N20/N50. Cargo-bike stairs without ramps are genuine potential blockers; do not override.

## Earlier records (preserved)

# Latest: actual N8 results saved; 3complete /6blocked

Read RESEARCH_CHARTER.md, AGENTS.md, DEC-070/TEC-070 and N8_ELIGIBLE_RESULTS.md first. All three driving N8cases have exact and heuristic results; B10baseline/DP comparison complete. Seed101,100iterations/patience20. Same8customers/60parcels per common versioned area instance. Original benchmarks/r4 unchanged. Six cycling/walking cases still lack supported hub connections after bounded alternatives. No N20/N50 launched. No pilot Python processes remain.

Main outputs: outputs/arc/combined-pilot/combined-pilot-20261202-eligible-v2 (r6). Supplement: .../combined-pilot-20261202-eligible-recovery-v1 (r8). See N8_ELIGIBLE_RESULTS.md for exact commands, caveats, audits and files. Source-aware receipts: FINAL_VALIDATION.json and CASE_INDEX.json. Existing infinites in native sparse-arc reversal guides generated warnings; do not overstate heuristic adequacy, although all emitted solutions and exact references passed replay. No scientific replacement/imputation policy authorized.

## Historical handovers (preserved; current status above supersedes PIDs)

# Latest: authorized N8 eligibility pilot running (DEC-070)

Run-id `combined-pilot-20261202-eligible-v1`, frozen runtime `research/runtime-snapshots/combined-pilot-20261202-r5`. Original blocked r4 and all prior instances preserved. Actual controller PID22484 (launcher29788); check DRIVER.json, not stale PIDs. Logs and per-customer audit under `outputs/arc/combined-pilot/combined-pilot-20261202-eligible-v1/`. Do not launch a duplicate. Resume ONLY after this controller has exited, using the same E: root/environment and `-m experiments.combined_eligible_pilot` from r5. Existing accepted customers, raw route queries and COMPLETE/job checkpoints are reused. No N20/N50 launched by this controller.

Three service-point contract tests pass. N8 eligibility requires common multimodal support; exact and heuristic engines use identical final acquired domains. Full historical/operational certification remains strict. See DEC-070 and each area's audit/{SELECTION_RULE,CANDIDATES,ACCEPTED}.json. No favorable historical-rate/cost/outcome selection.

## Earlier records (preserved; superseded by current status)

# Current pilot handover — r4 blocked, 2 December 2026

Read RESEARCH_CHARTER.md, AGENTS.md, docs/DECISIONS.md and REPAIR_V4.md first.
Current status supersedes historical PIDs below: controller 29860 and its workers have exited; preflight passed, smoke stopped (exit 2) on the eight outgoing OD pairs from client 1. No N8/N20 optimization has started. Do not launch a duplicate controller or resume old N50.

Runtime: `research/runtime-snapshots/combined-pilot-20261202-r4`; run-id `combined-pilot-20261202`. Logs: `outputs/arc/combined-pilot/combined-pilot-20261202/logs/smoke.log` and `driver-20261202T162135.{stdout,stderr}.log`. Status: DRIVER.json; checkpoints/archives remain under that run directory. Prior source/output identity is preserved in integration-attempt-03.

The following exact command resumes the SAME frozen gates, but WILL reproduce the current smoke block until supported paths or a separately approved spatial correction are available. It is not a workaround:

```powershell
$P = 'E:\UPV\Proyectos\Vehicles\pareto_project'
$R = "$P\research\runtime-snapshots\combined-pilot-20261202-r4"
$env:PARETO_PROJECT_ROOT = $P
$env:PYTHONPATH = $R
$env:PYTHONDONTWRITEBYTECODE = '1'
Set-Location $R
& "$P\.venv\Scripts\python.exe" -B -u -m experiments.combined_pilot_stages
```

A new accepted correction requires a new frozen runtime/amendment; never modify r4. Original root configuration and previous experiments are unchanged. See REPAIR_V4.md for measured recoveries, unresolved anonymous connectors and the limits of optimistic reachability. Statistical delivery admission remains confirmed, but is not a complete-route certificate.

## Previous handover (historical; current status above takes precedence)

# Authorized combined-H pilot — 2 December 2026

Run-id: `combined-pilot-20261202`. New pilot only; no N50/five-seed run.
Seed101,100ILS iterations/patience20; prospective seeds101/202/303/404/505.
Original benchmarks and historical results are unchanged. No website edits.

## Delivery and admission
Original rates.zip SHA256:
`08510a3ec1c84b8b9dff170a75eed69e43831fd5d56292a9ea80d5bf0b737fae`.
All59files + original ZIP + manifest preserved in outputs/rates/.
Only root bundles selected. inputs.json's five hashes match routing sources.
Cascade weights reproduce corridor/intersection count CSVs; no model refit.
147estimated legacy-flag-false corridors admitted by delivered rates;
23corrected exclusions have unknown coefficients and zero assigned event mass.
Geometric overlap replay matches383.13639046423157m across59corridors.
1833J map to1496P; literal signatures and source identity checked.
Strict path partition, unknown-rate rejection and complete-tour visits still
apply to every acquired path: input admission is not a route certificate.
See DELIVERY_COMPATIBILITY.json and outputs/rates/delivery/COMPATIBILITY.json.

statsmodels0.15.0 and only missing dependencies installed; no existing package
upgraded. Integration tests:53pass,5prepared-path skips,0errors (58entries).
Prepared statistical code uses resources/data, while this machine's validated
routing data remain in research/experiment; hashes match. No data relocated.

## Current execution and logs
Authoritative status: outputs/arc/combined-pilot/combined-pilot-20261202/DRIVER.json.
Controller actual PID30308, launcher30260; smoke worker launcher30504,
actual Python worker30520 at the last check. PIDs may change between stages.
DRIVER.json records the current child launcher. LAUNCH.json records log names.
logs/{preflight,smoke,n8,n20}.log append across resumes.
logs/driver-20261202T125454.{stdout,stderr}.log are current controller logs.
RUNTIME_SOURCES.json preserves frozen sources and environment versions.
Per-case: N8|N20/B10|B04|B08/driving|cycling|walking/:
INSTANCE_PROVENANCE.json, instance.json, datasets.json, transfer.json,
catalogue-raw.json, catalogue.json, SUPPORT.json, partition.json, PREPARED.json,
jobs/, attempts/, exact.json, method-fronts/, front.json, COMPLETE.json or BLOCKED.json.
Run-level RUN.json guards source/config/rate identity; PROGRESS.json and DRIVER.json
record progress. No old optimization checkpoints imported.

## Controlled initial technical correction
The first smoke stopped before acquisition: Windows treated INSTANCE.json and
instance.json as the same filename. Original benchmark bytes never changed.
One-line fix uses INSTANCE_PROVENANCE.json; focused regression passes.
First attempt/runtime retained in integration-attempt-01/ and the original
runtime folder. CONTROLLED_AMENDMENT.json records why zero-result RUN identity
was preserved and replaced. Active immutable runtime is the -r2 folder below.
Do not patch that folder or reuse the earlier runtime.

## Monitor (PowerShell)
```powershell
$P = 'E:\UPV\Proyectos\Vehicles\pareto_project'
$O = "$P\outputs\arc\combined-pilot\combined-pilot-20261202"
Get-Content "$O\DRIVER.json"
Get-Content "$O\logs\smoke.log" -Tail 30
Get-Content "$O\PROGRESS.json" -ErrorAction SilentlyContinue
Get-ChildItem "$O\N*\*\*\COMPLETE.json" -ErrorAction SilentlyContinue
```
To follow a running stage: `Get-Content "$O\logs\smoke.log" -Tail 30 -Wait`.
Use n8.log or n20.log when DRIVER.json advances. Initial preprocessing may take
minutes without a new checkpoint. Check actual process CPU, not launcher CPU.

## Resume only after the existing controller has stopped
```powershell
$P = 'E:\UPV\Proyectos\Vehicles\pareto_project'
$R = "$P\research\runtime-snapshots\combined-pilot-20261202-r3"
$env:PARETO_PROJECT_ROOT = $P
$env:PYTHONPATH = $R
$env:PYTHONDONTWRITEBYTECODE = '1'
Set-Location $R
& "$P\.venv\Scripts\python.exe" -B -u -m experiments.combined_pilot_stages
```
This uses the SAME run-id and frozen config. It skips completed smoke and sealed
jobs/cases. Locks prevent simultaneous controllers/workers. A smoke failure stops
all later stages. N8 blocked cells remain blocked; matching successful N8 is
required independently before each N20. Unknown rates/support are never bypassed.
For a single stage after inspection, from the same frozen directory/environment:
```powershell
& "$P\.venv\Scripts\python.exe" -B -u -m experiments.combined_rates_pilot --config "$R\configs\combined-rates-pilot.json" --stage n8 --run-id combined-pilot-20261202
```
No full campaign or extra seeds are authorized. Do not resume old N50.

## Coordination
PR14 remains open; final review requested from Mario. No reviews were recorded
at delivery inspection. The researcher explicitly authorized this staged pilot;
no PR merge was performed. Final empirical readiness is conditional on actual
smoke/N8 certifications, not on synthetic tests or this delivery receipt.

## Minimal acquisition identity repair
The blocked smoke lacked context._arc_transfer_identity, normally assigned by
the legacy callers. prepare now binds the actual transfer identity before acquire.
One focused regression passes. Attempt02and immutable-r2are preserved; active
runtime is-r3. All prepared OSRM datasets/caches are reused, no scientific change.
Use DRIVER.json/LAUNCH.json for current PIDs; earlier fixed PIDs are historical.

Audit-only canonical correction after r9freeze: nodal projection offset now records actual footprint distance. r9 uses0placeholder for that diagnostic field; NODE_OFFSET_FIELD_NOTICE.json explains it. H, assignments, travelled metres and results unaffected; do not edit the frozen runtime.
