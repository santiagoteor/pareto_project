# N8 controlled eligibility pilot — actual results, 2 December 2026

Status: **3/9 configurations completed;6/9blocked after bounded recovery. N8 matrix is NOT complete. No N20/N50 launched.**

Main run: `combined-pilot-20261202-eligible-v2` (r6); bounded blocked-mode supplement: `combined-pilot-20261202-eligible-recovery-v1` (r8). Both controllers exited. Original `combined-pilot-20261202`/r4 and all benchmarks remain preserved.

## Completed experiments

| Area / mode | Exact vectors | Weighted + DP recovered | Epsilon + DP recovered | Heuristic time (s) | Exact time (s) | Supported paths |
|---|---:|---:|---:|---:|---:|---:|
| B10/driving | 5 | 4 | 4 | 146.06 | 5.44 | 81 |
| B04/driving | 3 | 3 | 3 | 65.59 | 4.77 | 76 |
| B08/driving | 1 | 1 | 1 | 18.64 | 1.83 | 86 |

B10 includes the required focused baseline-versus-DP comparison: each method/variant recovers4of5exact vectors under seed101/100maximum iterations/patience20. The missing exact endpoint is C=15.036358333333334 EUR, H=112.49137398666704 annual assigned-event equivalents. No claim that every epsilon target is reached. B04 recovers all3exact vectors; B08 has one objective vector, not an extended trade-off curve. Exactness concerns the acquired supported multigraph, not the whole road network.

40completed optimization jobs plus3exact references were checked:149solution-validation receipts (not149distinct solutions). Each verifies complete deliveries, capacity/duration, OSRM continuation witnesses, actual physical paths, GLIMS cost replay and combined historical replay. All emitted retained results are fully certified on the delivered support; unknown contributions were not assigned zero. Node and corridor components remain separate in saved solutions. All three area instances have8customers/60parcels and identical bytes across their three modes. Original benchmark hashes verified.

The r6 controller elapsed752.56s including eligibility/acquisition/validation and optimization. Per-case PREPARED seconds (4.06/6.32/4.18s) cover cached-domain compilation/preparation, NOT shared OSRM dataset preprocessing or customer selection. Shared twelve-dataset preprocessing occurred in r5 and was reused unchanged. Do not report the case preparation time as total preprocessing.

## Eligibility audit

Initial joint-mode r5 selector tested63candidates and admitted none; it was stopped before optimization because it prevented independently valid driving cases. Its audits/datasets/source snapshot remain preserved. New common instances use original-first then deterministic SHA256-ranked reserves, with no rate magnitude/cost/optimization-outcome selection. Driving-independent service is the explicitly documented fallback criterion; each mode independently undergoes the same certification gate. This conditions the sample on driving support and does NOT prove multimodal access.

- B10: kept7original addresses, replaced1; tested9, excluded1. Audit under `audit/B10/`; original instance and source hash preserved.
- B04: kept6original addresses, replaced2; tested14, excluded6. Audit under `audit/B04/`; original instance and source hash preserved.
- B08: kept6original addresses, replaced2; tested10, excluded2. Audit under `audit/B08/`; original instance and source hash preserved.

Sparse supported OD arcs are permitted, with absent arcs rejected as infeasible. Exact DP already handles absent arcs; the native adapter now returns an explicit infeasible sentinel rather than crashing or inventing a zero value. No feasible objective uses that sentinel. Five focused service/missing-arc tests pass.

## Remaining six configurations

The supplement makes at most64alternative queries per blocked mode (four approved preferences times16depot directed pairs), reusing cached physical data. No full288query sweep is attempted unless all depot pairs acquire support. All six still lack every depot/customer direction after this bound; no optimization is fabricated. B04 has supported INTERNAL cycling/walking paths, but no certified hub connection. This is a finite acquired-domain result, not a proof of global physical infeasibility. Changing additional customers has not resolved the shared origin-support issue.

| Area / mode | Raw union paths | Supported paths | Missing depot pairs |
|---|---:|---:|---:|
| B10/cycling | 214 | 0 | 16/16 |
| B10/walking | 167 | 0 | 16/16 |
| B04/cycling | 150 | 28 | 16/16 |
| B04/walking | 86 | 20 | 16/16 |
| B08/cycling | 212 | 0 | 16/16 |
| B08/walking | 160 | 0 | 16/16 |

Existing early-fragment evidence for the first acquired B10 pool: all29cycling origin paths share unresolved segmentP-d4e40cf228f9fe8d (at least3.820251m early unknown); all20walking origin paths share that segment plusP-8bfd429a02b4c890 (at least9.055053m early unknown). No new spatial interpretation is adopted. Supplement paths remain subject to the same rules.

Further full multimodal execution requires justified support at the fixed microhub service connections or another genuinely supported acquired path. Customer replacement alone has not supplied it. Do not shift the hub, relax association, replace rates or ignore these contributions without an authorized correction. N20 gate not satisfied.

## Numerical/search limitation

Native GLIMS ILS emitted inf-minus-inf warnings in its reversal guide on absent arcs. Retained solutions and exact references pass full replay; these warnings are NOT an H/cost certificate failure. They may suppress some heuristic proposals, so do not claim search completeness or a definitive baseline/DP advantage. Exact finite-domain references expose the missing heuristic vector. Preserve these runs; any future guide correction needs a separately traceable runtime and focused check. No external GLIMS code modified.

## Files and continuation

- `SUMMARY.csv`, `FINAL_VALIDATION.json`, `CASE_INDEX.json` in the main run.
- Per completed case: `exact.json`, `front.json`, `method-fronts/`, `jobs/`, `instance.json`, `catalogue.json`, `partition.json`, `SUPPORT.json`, `figures/pareto.svg`.
- Audit: original bytes/provenance, eligible pool hash, deterministic candidate order, CANDIDATES.json, ACCEPTED.json and final instance.
- Supplement: `ACQUISITION.json`, `catalogue-raw.json`, `SUPPORT.json`, `BLOCKED.json` and preserved logs.
- Runtime source/config manifests under each run and immutable snapshots r5/r6/r7/r8. r7 only failed startup due missing Path import; r8 fixes that import before first acquisition.

Both controllers are stopped naturally. These exact commands skip sealed parent results and reuse caches, but will not resolve known blocked support by themselves:

```powershell
$P = 'E:\UPV\Proyectos\Vehicles\pareto_project'
$env:PARETO_PROJECT_ROOT = $P
$R = "$P\research\runtime-snapshots\combined-pilot-20261202-r6"
$env:PYTHONPATH = $R
$env:TEMP = "$P\outputs\arc\combined-pilot\combined-pilot-20261202-eligible-v2\tmp"
$env:TMP = $env:TEMP
Set-Location $R
& "$P\.venv\Scripts\python.exe" -B -u -m experiments.combined_eligible_pilot
# Blocked-mode supplement only; does not repeat completed driving:
$R = "$P\research\runtime-snapshots\combined-pilot-20261202-r8"
$env:PYTHONPATH = $R
Set-Location $R
& "$P\.venv\Scripts\python.exe" -B -u -m experiments.combined_eligible_recovery
# Read-only consolidation from canonical project root:
Set-Location $P
& "$P\.venv\Scripts\python.exe" -B -m scripts.summarize_eligible_pilot
```

Metadata clarification: frozen r6 INSTANCE_PROVENANCE retains an inherited original-benchmark seed label. The actual deterministic reserve procedure is authoritative in audit/SELECTION_RULE.json; PROVENANCE_CLARIFICATION.json records this without changing frozen records. Canonical future metadata now names that rule explicitly. Optimization seed101is unchanged.
