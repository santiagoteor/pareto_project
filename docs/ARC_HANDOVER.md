# Estado actual r3 — 5 diciembre2026
Controlador23904(launcher23416),run-id scientific-final-20261205-unified-r3. Worker r2finalizado sin interrupción;preparación N50/B10/cycling6707caminos/2550ODcertificada y preservada. Solo r3está activo;no reanudar r1/r2ni duplicar controlador.
50comparaciones se han reutilizado por equivalencia. Preparación/reserva común N50en curso;no declarar campaña completa. Estados y bloqueos reales:outputs/arc/scientific-final-20261205-unified-r3/PROGRESS.json. Logs en logs/. Comandos:docs/others/scientific-campaign-final/unified-r3/RESUME.md.
Leer charter,AGENTS,DEC-079,POLITICA_UNIFICADA.md. Todos los60resultados originales siguen intactos. Dos dominios N20B04cycling/walking cambian estados de frontera bajo la nueva política y no se presume equivalencia global. No modificar snapshots ni entradas congeladas. Sin cambios de GLIMS,estadística,manuscrito o web.

# Relevo unificado r3 — última instrucción,5 diciembre2026
Leer RESEARCH_CHARTER.md,AGENTS.md,DEC-079y docs/others/scientific-campaign-final/POLITICA_UNIFICADA.md.
Última revisión:scientific-final-20261205-unified-r3;NO reanudar r1/r2.
El controlador r2PID22864se detuvo dejando terminar su worker1904/13088. controlled_handoff.ps1espera su salida y luego inicia un único controlador r3. Consultar docs/others/scientific-campaign-final/unified-r3/HANDOFF_STATUS.json o HANDOFF_ERROR.txt antes de actuar. No duplicar el supervisor/controlador.
Estado r3:outputs/arc/scientific-final-20261205-unified-r3/PROGRESS.json. Comandos:docs/others/scientific-campaign-final/unified-r3/RESUME.md.
18dominios preparados reutilizados porSHAs;50comparaciones originales son equivalentes;dos dominios N20B04cycling/walking cambian resúmenes bajoT(L)común,por lo que no se presume equivalencia global. Todos los60resultados originales y runtimes permanecen intactos. Reservas deterministas conjuntas:44/B10N50y30/B08N50antes de referencias. No modificar snapshots ni inputs congelados.

# Recuperación unificada autorizada — 5 diciembre2026
Leer RESEARCH_CHARTER.md,AGENTS.md,DEC-079 y docs/others/scientific-campaign-final/POLITICA_UNIFICADA.md.
Controlador actual PID22864,launcher23568;no duplicar. Run-id scientific-final-20261205-unified-r2.
Estado:outputs/arc/scientific-final-20261205-unified-r2/PROGRESS.json.
Recuperación y comandos:docs/others/scientific-campaign-final/unified-r2/RESUME.md.
Original60comparaciones y runtime científico previo intactos. Solo se reutilizan resultados con prueba completa de equivalencia;solo se recalculan ámbitos materialmente afectados. No reanudar el controlador original ni tocar el runtime congelado nuevo.

# Campaña científica definitiva — 5 diciembre2026

Autorizada la matriz completa incluido N50;NO reanudar controladores antiguos.
Leer RESEARCH_CHARTER.md,AGENTS.md,DEC-078y docs/others/scientific-campaign-final/PROTOCOLO_EXPERIMENTAL.md.
Run-id scientific-final-20261205;progreso canónico outputs/arc/scientific-final-20261205/PROGRESS.json.
No duplicar controlador. Runtime/configuración congelados;recuperación en docs/others/scientific-campaign-final/RESUME.md.
Los estados restrictivos inferiores son históricos y no anulan esta autorización específica.

# Official consolidation ? 4 December2026

Read RESEARCH_CHARTER.md, AGENTS.md, DEC-077 and docs/OFFICIAL_ROUTING.md.
Controlled comparison is closed:11cases/264jobs. No campaigns are running or newly authorized.
BR-G0/H1/common initialization is now researcher-adopted; independent methods and DP remain.
Current integration status:docs/others/final-integration-20261204/PROGRESS.json.
Old handovers below retain their original chronology and do not authorize resumption.

# Controlled BR-G0 closure - 4 December2026

Read docs/others/br-method-closure-20261204/HANDOVER.md and CURRENT_RUN.json.
All11controlled cases/264jobs are complete and certified;no campaign processes remain.
Latest read-only consolidation:docs/others/br-method-closure-20261204/INFORME_FINAL.md.
Do not repeat closed cases,edit its sources,launch N50 or resume older campaigns.
DEC-076 approves H1 repair and experimental common initialization;pool-generation
amendment and independent cold-cache controls are documented. No commit/push/merge.

# Current N8 pilot — actual results, 2 December2026

Read docs/combined-history-integration/N8_ELIGIBLE_RESULTS.md and PILOT_HANDOVER.md. Three driving cases complete; six cycling/walking blocked after bounded recovery. No active pilot processes, no N20/N50. Preserve source-specific results and consult DEC-070/TEC-070 before continuation. Earlier statuses below are historical.

# Latest combined-H pilot status — 2 December 2026

Read docs/combined-history-integration/PILOT_HANDOVER.md and REPAIR_V4.md. Frozen r4 preflight passed; smoke blocked on eight outgoing client1 OD pairs; controller exited, no N8/N20 jobs. No automatic restart or unsupported-rate fallback. Prior campaign handovers below are historical and do not authorize their resumption.

# Combined-H production pilot started — 2 December 2026

Read RESEARCH_CHARTER.md, AGENTS.md, docs/DECISIONS.md and
**docs/combined-history-integration/PILOT_HANDOVER.md** before any action.
Production delivery is now admitted with source/count/denominator/group evidence;
old missing-delivery statements below are historical. Run-id combined-pilot-20261202
is executing from immutable research/runtime-snapshots/combined-pilot-20261202-r3.
Do not duplicate the controller or edit that runtime. Check DRIVER.json for live
stage/PIDs and logs; all scientific path/tour gates remain strict. Initial Windows
filename collision was fixed and its zero-result attempt preserved. No original
benchmark changed. Actual smoke/N8/N20 findings remain pending; no N50 authorized.
The handover contains exact monitor/resume commands and all output locations.
No website edit, production refit or prior experiment rerun in this task.

# PR14 integration closure — 2 December 2026

Read RESEARCH_CHARTER.md, AGENTS.md and «D2 resolved — 2 December 2026» in
docs/DECISIONS.md. Latest main b4fba0b (PR11/12/13/15) is integrated on
santiago/combined-history-integration; manual conflicts resolved, no main merge.
Mario's rates/ source remains byte-for-byte main; only a routing-API exception
assertion in test_rates_junctions was updated for the now-implemented explicit API.
Unique-support OSRM approximation, reverse normalization, literal levels, guard,
alpha0/0.5/0.75/0.9 and episode-based final H remain approved and unchanged.
Prospective configs agree on101/202/303/404/505; pilot101/100iterations/patience20.
Historical seeds, demands, checkpoints and campaigns are untouched.

66focused regressions pass. Full suite:117entries,111passed,2isolated-runtime
skips,4module-import errors due to missing statsmodels in this .venv; no assertion
failures. No production statistical fit, experiment or OSRM build.
Browser checks pass: four method views, exact N8 overlay, witnesses, fixed axes,
zoom/reset, SVG/PNG, tours and repeated playback,1366×768and1920×1080.
PR16's tested Explorer restoration is included without mixing historical partial
and combined archives. Local URL:
file:///E:/UPV/Proyectos/Vehicles/pareto_project/research-explorer/index.html

Material dependency: seven outputs/rates artifacts remain absent (six bundles
and cruces_fisicos.json); statistical_delivery_confirmed remains FALSE. Mario
should provide final artifacts and evidence that longitud_km (axis excluding10m
intersection circles), event assignment, physical P groups/literal levels and
routing ledger partition are compatible. Source delivery is merged, compatibility
is NOT yet established. No imputation, zero fallback or denominator veto restored.
The full statistical regression modules need an environment with statsmodels;
no dependency installed or model refitted here. See MERGE_VALIDATION.json and
CHECKPOINT.json in docs/combined-history-integration/.

After final review/delivery: preflight → smoke → nine exact N8/method comparisons
→ focal D1 N8/B10/driving → conditional nine N20. No N50/full-five-seed campaign.
Prior handovers below are preserved snapshots, not current PR/seed status.

# Current integration handover — 2 December2026

Read root RESEARCH_CHARTER.md, AGENTS.md and latest docs/DECISIONS.md first.
PR14 now continues under explicit additive-H, circulation-origin/destination and
approximate OSRM approvals. New runner/config and checkpoint are documented in
docs/combined-history-integration/. Six production rate files are still absent;
no new Barcelona campaign is running. Do not rerun or resume old N50. Mario owns
rates/ and the PR12statistical corrections; no unreviewed statistical merge made.
Use the preserved101pilot/100ILS/patience20configuration only after actual delivery.
Old handovers below are historical and their pending-D2language is superseded.

# Shared validated reference — 1 December2026

The researcher explicitly authorizes consolidation of tested development into **main**. Technical validation does not imply final scientific approval. Read AGENTS.md, RESEARCH_CHARTER.md, docs/DECISIONS.md and this latest section first. Older sections remain historical evidence.

## Starting point for Mario and Claude
Use origin/main after synchronization. Preserve local work before pulling; develop pending statistics on a separate branch, for example stats/mario-spf-eb. Do not edit another contributor's branch. This consolidation does not implement Mario's SPF/EB, imputation or nodal aggregation.

Validated optimization: src/arc_routing/path_dp.py (fixed-plan cost/history/duration labels), dp_search.py (native BR-CWS/ILS adapter, global epsilon, counters and discoveries), path_exact.py (acquired-domain Held–Karp/tour partition), intersection_visits.py (cached boundary composition,27/27tours). Legacy search.py and original campaign source/checkpoints are preserved. No replacement campaign is launched or automatically enabled. Old N50 remains stopped:238/252source-qualified cases complete,14pending; read shutdown receipts before any separately approved recovery.

Mario/Claude own the pending statistical deliverables: actual SPF/EB rates, provenance, period, units, observed/estimated/imputed distinction and validation. RateBundle is a tested import contract only. Keep intersection rates and corridor rates separate until agreement. Do not add a nodal term to H simply because visit counting is validated; joint path selection must respect boundary state. Parcels1–3remain an isolated diagnostic, not replacement demand. See the updated31-point status in docs/development-20261201/MARIO_POINT_STATUS.md.

## Evidence and tools
- Frozen session report/tables: docs/development-20261201/SESSION_REPORT.md and evidence/.193search portfolios,1521scalarization jobs,9exactN8references; no global-road-network optimality claim.
- Intersection follow-up: docs/development-20261201/INTERSECTION_VISITS.md and intersection-visits/;7focused tests and128partition checks.
- Website: research-explorer/index.html; comparison view: research-explorer/development/index.html.370archived fronts and2169physical paths. Representatives do not restrict the generated fronts.
- Focused commands: python -B -m unittest tests.test_intersection_visits tests.test_explorer_representatives; python -B scripts/check_collaborative_explorer.py. These are validations, not campaign launches.
- Main's pre-existing shutdown/progress edits were preserved byte-for-byte in docs/recovery-20261130/ and outputs/development/consolidation-20261201/premerge. A named Git stash retains their original working state. The original untracked.editorconfig remains local.

## Access and collaboration
GitHub visibility was found public and restored to private with explicit researcher permission before synchronization. Owner santiagoteor has admin; Mariosoto709 has write, verified in docs/COLLABORATION_ACCESS_20261201.json. No invitations, account connections or collaborator permissions changed. The connected GitHub app returns404for this private repository, while local authenticated Git/API access is verified. Claude must use an appropriately authorized private-repository connection or Mario's local checkout; no independent Claude account access is assumed. Private visibility cannot recall previously obtained public copies. Updated collaborator PDF/full session instructions remain local under the existing sharing restriction; do not upload them.


---

# Focused follow-up — 1 December2026,10:36CET

Intersection visits: the five previous naive-composition discrepancies are resolved by a separate cached boundary composer.27/27tours match unchanged full-tour certification;7focused tests pass, including128synthetic partitions. See docs/development-20261201/INTERSECTION_VISITS.md and its intersection-visits/ evidence. Prior206results and SESSION_COMPLETE.json remain frozen historical records. No new campaign, objective change or oldN50 restart. Nodal rates/aggregation and optimizer objective integration remain pending. Follow researcher-requested parsimony. This follow-up remains local on development/path-dp-20261201; no commit/push requested for this turn.
# Completed isolated development - 1 December 2026

READ FIRST: AGENTS.md, RESEARCH_CHARTER.md, docs/development-20261201/PROGRESS.md and SESSION_REPORT.md when present. This isolated branch implements the researcher-authorized path-DP pilot; it does not authorize a definitive replacement campaign. Old N50 was safely STOPPED on30November. Older running PIDs below are historical and MUST NOT be resumed automatically. Authoritative shutdown receipts remain outputs/arc/shutdown-20261130 in the main project. Preserve all original results and main's uncommitted handover changes.

Final status01:31CET:206sealed development tasks,18tests passed, no relevant process alive. OldN50 remains stopped. See docs/development-20261201/SESSION_REPORT.md and SESSION_COMPLETE.json. Do not restart the old campaign or silently extend the completed session clock.

Development worktree: pareto_project_dp_20261201; data root: pareto_project; output: outputs/development/path-dp-20261201. Experimental cutoff05:11:04CET and hard end05:26:04CET. Development subprocesses are sequential, deadline-limited and Windows JobObject-owned. Never run two coordinators against the same case directory. COMPLETE receipts are sealed and skipped. No updated collaborator PDF or full task text is uploaded pending explicit sharing permission.
# Latest execution handover -30 November2026,13:05CET

READ FIRST: root AGENTS.md, RESEARCH_CHARTER.md, this latest section and CLAUDE_REVIEW_HANDOVER.md. Older sections below are historical snapshots; their PIDs/counts may be superseded. Keep biobjective logistics Pareto alternatives central. Mario's PDF and DOCX are under collaborative scientific review, NOT an approved replacement methodology or campaign. Do not change demand, models, objectives, assignment, node aggregation, search budgets or path rules on that basis.

## Minimal health check completed
Parent wrapper1184/20816 and scientific process23720/11884 are alive. Worker11884 CPU rose from5755.75 to5767.58seconds during two lightweight checks, working set about1.96GB. Parent stderr is0bytes; checkpoint JSON parses. N50 parent has57search+57robustness stages and7acquisition cells; last sealed fieldB08/cycling/2024-2025-observed. Last checkpoint12:51CET; later tasks can run for minutes without a new sealed checkpoint. Stage counts are not usable portfolios. No restart, interruption or duplicate execution occurred.

Both separate B08driving continuity supplements N20 andN50 have10search+10robustness stages COMPLETE. Original failed records remain preserved. The Ribera stationary-OD supplement still has its old28November failure checkpoint and no completed stages; the existing recovery wrapper is designed to run it after the parent. Do not confuse that historical failure with a new parent failure. Do not launch it concurrently.

Existing collectors: matrix7924/9740; source-aware finalizer10904/16312; sensitivity PowerShell27428. The finalizer waits for parent1184; continuity23212 has already completed. No collector has been restarted. Do not edit scripts/finalize_aligned_matrix.py, submission_matrix.py, submission_comparisons.py or submission_robustness.py while their existing source-guarded processes are waiting.

## Files and preservation
Root: E:/UPV/Proyectos/Vehicles/pareto_project
- Parent: outputs/arc/definitive/20261128T125420Z/{CHECKPOINT.json,config.json,sources.json,summary.json}; per-case COMPLETE.json/search/robustness artifacts.
- Stationary-OD: outputs/arc/definitive/20261128T190431Z; wrapper updates outputs/arc/recovery-20261129/STATUS.json after campaign exits.
- Separate completed corrections: outputs/arc/continuity-20261130/{N20,N50}; runtime research/runtime-snapshots/continuity-20261130.
- Active parent logs: outputs/arc/alignment-20261130/drive-20261130T103639-parent.{stdout,stderr}.log.
- Source-aware final index destination: outputs/arc/aligned-matrix-20261130/{MANIFEST.json,CASES.csv}; source-specific lineage and completeness must be reviewed before final conclusions.
- Older collector destination: outputs/arc/submission-evidence-20261129; preserve its original scope and source identities.
- Frozen current article:84usableN8+84usableN20, including10explicit N20replacements. All168 pooled controls complete. N50 is not yet silently incorporated.
- Review snapshotc211d34069ad23ad65151e2e4499094a809dd790; latest published review handover before this update8ba1b0465e7d5b31b5e7b908dabc4dca7c5350f2.240remote snapshot blobs verified previously; do not repeat this verification routinely. Claude's private-repository access remains unverified.
- Authoritative editorial sources remain Scientific-Papers/Paper_Vehicles/03_methodology/chatgpt/paper/{ARTICLE_COMPLETE.md,references.bib}; review exports are not independently editable manuscripts. Current24page MDPI proof and sources already compile; native Overleaf and declarations remain pending.

## Monitoring and recovery
From PowerShell in the computational root:
```powershell
Get-Process -Id 1184,20816,23720,11884,7924,9740,10904,16312,27428 -ErrorAction SilentlyContinue | Select-Object Id,CPU,WorkingSet64
Get-Content outputs/arc/alignment-20261130/drive-20261130T103639-parent.stderr.log -Tail 8
Get-Content outputs/arc/alignment-20261130/drive-20261130T103639-parent.stdout.log -Tail 1
Get-Content outputs/arc/definitive/20261128T125420Z/CHECKPOINT.json
```
Do not start any recovery while the wrapper or its scientific descendants are alive. PIDs can be reused after a reboot; verify command/start time before concluding a process is the original. If all related scientific workers have genuinely exited and completion receipts show unfinished stages, use the existing frozen-source recovery:
```powershell
.\.venv\Scripts\python.exe -B scripts/recover_arc_campaigns.py
```
This resumes original parent then stationary supplement from checkpoints; it is not a fresh campaign. Both continuity roots are already complete: do not rerun their searches. Existing finalizer should run automatically after parent/wrapper exits. Only if it has exited without writing its frozen MANIFEST and all required roots are complete:
```powershell
.\.venv\Scripts\python.exe -B scripts/finalize_aligned_matrix.py
```
If process identities changed after another interruption, inspect/update the existing waiting-PID receipt safely before restarting a dead collector. Never run two collectors against the same destination or overwrite a sealed manifest. An incomplete manifest is evidence of unfinished/failed roots, not permission to fabricate completion.

## Outstanding work for next session
1. Let parent and queued stationary supplement finish; inspect exit receipts and source-aware matrix for missing/empty cells, then summarize finalN50 robustness without changing current scientific configuration.
2. Keep finalN50 evidence separate from current168case manuscript freeze until source-aware completion and scientific interpretation are reviewed. Reuse existing summaries; do not repeat sealed experiments.
3. Discuss the independent proposal assessment with Mario/Claude before approving revised methodology. No replacement campaign is authorized.
4. Finish final numerical synthesis, human affiliations/declarations/release decisions and nativeOverleaf check. Do not reinterpret historicalH as individual risk or complete-route safety.

Only documentation was changed for this handoff. Live docs/ARC_EXTENSION_PROGRESS.json and unrelated .editorconfig remain unstaged. Preserve all existing results, logs, checkpoints, frozen runtime sources and previous commits.

---
# Earlier handover history (preserved below)

# Arc recovery and research handover - 29 November 2026

Current recovery wrapper PID 5168; inspect its descendants rather than assuming a fixed child PID. It resumes only unfinished parent stages, then the already-started stationary-OD supplement, then final read-only reporting. Original sources and completed results remain preserved. Old PIDs 9860/5708/7356/21424 are historical and no longer the active chain.

Roots: parent outputs/arc/definitive/20261128T125420Z; supplement outputs/arc/definitive/20261128T190431Z. Expected admissible matrix: 252 field cases (242 parent + 10 supplement), each with search and robustness. NKDE is excluded by existing admission. The supplement fills the parent's blocked N50/B04/driving cell; do not erase its blocked record.

Recovery provenance: each root/source_amendments/20261129-distance/ contains the previous manifest, recovery source ZIP and explicit amendment. Runtime snapshots: research/runtime-snapshots/distance-parent-20261129 and distance-supplement-20261129. Only positive scalar distance residuals verified against every annotation/geometry interval are recorded as unknown; no crash information or costs are invented. Canonical scientific source remains untouched. Root CHECKPOINT.error can retain a historical exception; read current status and logs together.

Run from E:\UPV\Proyectos\Vehicles\pareto_project:

```powershell
Get-Process -Id 5168 -ErrorAction SilentlyContinue
Get-CimInstance Win32_Process -Filter "ParentProcessId=5168" | Select-Object ProcessId,CommandLine
Get-Content outputs/arc/recovery-20261129/stdout.log -Tail 4
Get-Content outputs/arc/recovery-20261129/stderr.log -Tail 10
Get-Content outputs/arc/definitive/20261128T125420Z/CHECKPOINT.json
Get-Content outputs/arc/definitive/20261128T190431Z/CHECKPOINT.json
# STATUS.json appears only after a resumed campaign exits:
Get-Content outputs/arc/recovery-20261129/STATUS.json -ErrorAction SilentlyContinue
# ONLY if the wrapper and its children have exited, resume the same frozen runtimes:
.\.venv\Scripts\python.exe -B scripts/recover_arc_campaigns.py
# After both campaigns have exited, the reporter may safely be rerun independently:
.\.venv\Scripts\python.exe -B scripts/finalize_arc_reports.py
```

Do not launch another recovery wrapper concurrently. No fresh full campaign is needed. Completed stages are skipped by existing checkpoints and source checks remain active. Final report pointer: outputs/arc/zero-od/FINAL_REPORT.json. A failure is logged, not silently converted to completion.

The frozen publication analysis is outputs/arc/article-progress-20261129 (59 search/58 robustness cases); do not rerun its analyzer into this location after new cases arrive. Scripts are read-only with respect to official campaign results. The common-portfolio and sentinel receipts are diagnostic, not replacements for official fronts. Editorial source: Scientific-Papers/Paper_Vehicles/03_methodology/chatgpt/paper/ARTICLE_COMPLETE.md. Its 59-case scope intentionally differs from current live progress. Larger-instance/robustness synthesis and author declarations remain unfinished. Full-text and metadata reading limits are explicit; prior Claude reviews unavailable. No global optimality, complete-route safety or algorithm-superiority claim.

## Scientific consolidation checkpoint - 29 November 2026
The new separately sealed publication analysis is outputs/arc/article-n8-complete-20261129: all84 N8 search and84 robustness cases. Previous article-progress-20261129 remains untouched; its59-case manuscript and package are archived in the writing repository. Endpoint family ties, valid support, unassociated length and identifiable intersection omission are reported separately. Existing bootstrap draws were summarized, not rerun:34 of70 positive-premium minimum-index families survive every draw. The English manuscript and a compiled17-page MDPI Tectonic proof are in the writing workspace; PDF_REVIEW.json records actual visual review. Native Overleaf/pdfLaTeX is still unverified. No new scientific configuration, model or experiment is introduced.

Current collection receipt: outputs/arc/recovery-20261129/RESEARCH_HANDOVER.json and COLLECTED_SEALED_CASES.csv. These record completed N20 and partial N50 evidence without treating the unfinished full matrix as definitive. The existing wrapper5168 and child17180 remain the execution chain; do not start duplicate recovery. Source/configuration commands above remain unchanged. No final safety or scalability conclusion follows from the N8 freeze alone.

## Submission-readiness checkpoint
Do not interrupt wrapper5168/child17180. Existing post-campaign read-only matrix collector PID17872 waits for5168; sensitivity collector PID2488 waits for17872 and reuses prior completed summaries. These collectors never launch optimization, routing or fitting. Receipts/logs: outputs/arc/submission-evidence-20261129/{FINAL_COLLECTOR,SENSITIVITY_COLLECTOR}.json and *collector*.log. Final analytical output: outputs/arc/submission-final-20261129. Their source hashes are checked before deferred execution; do not edit their running/waiting code.

Critical distinction: N20 has84 completed execution records but only74 nonempty feasible portfolios. Ten B08driving fields are uncertified at customer8. This is documented by TEC-053 and is not repaired or automatically treated as a valid empty front. A legacy final-report complete_matrix flag counts expected reports; the new MANIFEST distinguishes all_executions_accounted_for from all_cases_have_feasible_portfolios. N50 is still running. No completed experimental case was repeated.

Read-only results/current-controls: outputs/arc/submission-evidence-20261129. Current manuscript includes complete N8/N20 blocks with empty outcomes explicit; no final N50 inference. Reproduction/disclosure material remains a review candidate until full matrix, scientific disposition, author declarations and release rights are resolved. Final sources and checks are in the writing repository; no external account connection or manuscript publication is performed.


## Alignment and external-drive recovery -30 November2026 (latest)
Read RESEARCH_CHARTER.md first. It is the sole authoritative charter; both repositories' AGENTS.md point to it. Original proposal is verbatim in docs/ORIGINAL_PROPOSAL.md; closest precedents/gap in docs/LITERATURE_GAP.md. Current work remains biobjective last-mile planning and Pareto operating choices, not primarily statistical representation research.

The external-drive disconnection terminated all prior Python workers. Reconnected files/checkpoints were inspected;14 key JSONs and all frozen source hashes were valid, plus70 continuity-runtime hashes. One complete UUID-named deletion temp was preserved and not silently promoted. No arc SQLite database was identified in the interrupted output directories. The parent and isolated correction were resumed without duplicating a live process. Current PIDs and log stamp: outputs/arc/alignment-20261130/DRIVE_RECOVERY_PROCESSES.json. Parent1184; correction23212; matrix7924; sensitivity27428. Never start another copy while these are alive.

The original parent has43 N50 search cases sealed at recovery. The isolated continuity correction has3 N20 searches sealed; no completed search is replayed. Exact complete-path witnesses show the short certificate was too restrictive:343 explicit path pairs at customer8 are certified, not an entire terminal class. N50/B08 driving contains the same point; the correction worker waits for its original catalogue. Original failed results remain in place. Correction outputs: outputs/arc/continuity-20261130/N20 and /N50; source snapshots: research/runtime-snapshots/continuity-20261130. Run only affected B08 driving fields with original budgets; no new path acquisition or service relocation. Main recovery and Ribera stationary supplement remain separate.

Reporting validation complete: three common-pool cycling bootstrap cases reuse200 cached fields; surviving minimum-H families200/3/29. Two fixed-order references (not full-order optima) enumerate4 driving and2592 cycling paths; all2/5 vectors are covered/dominated by saved common fronts. The initial new-validator preparation-cost error was rejected by GLIMS replay, preserved as invalid, and corrected; official economics never changed. New publication exports and records: outputs/arc/alignment-20261130. The writing workspace realign_manuscript.py reads the preserved before-realignment.zip; avoid rerunning it after manual manuscript refinements unless intentional.


## Latest completed block -30 November2026
The corrected N20/B08/driving block is fully complete:10 searches and10 robustness stages, all nonempty and all2,000 draws estimable. Frozen summary: outputs/arc/alignment-20261130/corrected-N20. Combined N20 has84 usable cases from94 executions (ten failed originals plus ten explicit replacements).79 cases have positive premiums;74 lower coverage and72 greater unknown length;34 minimum-H families survive all200 draws. Original controls remain158 cases and are not silently expanded. The manuscript reports these distinctions.

Original N50 remains running. Correction controller23212 now waits for the original N50/B08/driving catalogue before strictly certifying only existing path pairs. Source-aware final index PID10904 waits for parent1184 and correction23212, then reads sealed source-specific reports into outputs/arc/aligned-matrix-20261130. It never reruns science or overwrites the manuscript. Original matrix7924 and sensitivity27428 collectors remain separate. Current root source changes are outside the active frozen runtimes. Do not start duplicate wrappers. Resume commands after all previous related workers exit: .venv/Scripts/python.exe -B scripts/recover_arc_campaigns.py and .venv/Scripts/python.exe -B -m scripts.run_continuity_supplement. Their checkpoints skip sealed cases. Update waiting-PID receipts when recovering controllers after another external interruption.

Current common-portfolio controls are complete for all168 N8/N20 usable cases, not only the earlier158-case freeze. The ten repaired comparison positions are source-qualified in corrected-common/CONSOLIDATED_COMMON.csv. Current N20 front changes80/84, A/B minimum-loss counts79/84 and80/84; all N8 control counts unchanged. Original source outputs remain preserved. N50 controls/final interpretation await completion; do not extrapolate these counts to N50.


## Recuperación N50/B04 aislada — 5 diciembre2026
El r3 activo no se modifica. Consultar docs/others/scientific-campaign-final/b04-recovery/RESUME.md y HANDOFF_STATUS.json antes de actuar. HTTP400 driving recuperado sin hints manteniendo puntos; walking31 certificado con alternativa física, sin sustitución. Dos dominios N50/B04 (driving/walking) se ejecutarán en snapshot nuevo solo tras finalizar la familia r3. Cycling/N8/N20 quedan fuera. No duplicar supervisores/controladores. Salidas:outputs/arc/scientific-final-20261205-b04-recovery; resultados N50 completos aún pendientes.


## Recuperación DP/arranque r4 — 5 diciembre2026
Consultar docs/others/scientific-campaign-final/dp-start-recovery/RESUME.md y COORDINATOR_STATUS.json antes de actuar. El nuevo coordinador espera al r3 y al supervisor B04 existentes; no detener ni duplicar procesos. Corrige el límite acumulativo por escalarización y el requisito singleton que contradecía el testigo de preparación.33tests y frentes reales N8/N20/N50 equivalentes; fallback B04/cycling certificado. Recuperación automática solo de N50 pendientes, con reutilización de etapas y celdas compatibles. Snapshot y salidas:scientific-final-20261205-pending-recovery-r4. No repetir N8/N20 ni modificar estadística/web/GLIMS. La finalización global estará en CONSOLIDATED_COMPLETION.json (27dominios/135celdas).


## Recuperación final de escritura r5 — 5 diciembre2026
R4 sigue activo e intacto. Consultar docs/others/scientific-campaign-final/atomic-write-recovery/COORDINATOR_STATUS.json y RESUME.md. La recuperación r5 espera a toda la familia r4 antes de seleccionar N50 pendientes; nunca duplica celdas completas ni ejecuta N8/N20. Snapshot/salidas:scientific-final-20261205-atomic-recovery-r5. Corrige temporales compartidos/WinError5 con commit robusto,8tests Windows aprobados. No borrar temporales únicos conservados por errores persistentes. Estado final135/27en CONSOLIDATED_COMPLETION.json de esa carpeta. No modificar estadística, costes, algoritmos ni web.


## Tras reinicio — 6 diciembre2026 (consultar primero)
R4 activo:familia observada13228/22548/22720/3248/9268/25852, N50/B10/walking202. NO lanzar el antiguo r5:su setup entró prematuramente y falló por startup hashseed. Snapshot y comando corregidos preparados como r6, aún sin procesos; esperar a terminar r4. Consultar docs/others/scientific-campaign-final/reboot-coordination-20261206/INFORME.md y RESUME.md. Nuevo guard:descubrimiento CIM actual+estado terminal+locks nativos; intérprete hijo iniciado conhashseed101.12tests y contraste real de índice pasan. Las copias parciales r5 están preservadas y verificadas; no se adoptan como fuentes nuevas. No repetir resultados válidos ni modificar r4/estadística/reglas.


## Recuperación final OD r7 — 6 diciembre2026 (continuación actual)
R4 terminó. R6 no se ejecutó. Antes de continuar consultar docs/others/scientific-campaign-final/logical-od-recovery-20261206/RESUME.md y COORDINATOR_STATUS.json. R7 recupera únicamente N50/B04/driving/preliminar42 y cinco semillas. Deduplicación de geometría confundía ID logísticos de puntos coincidentes; corrección certificada con mismo C/H,0consultasOSRM. Los otros26dominios y130celdas se conservan; no repetirlos. Snapshot/salidas:scientific-final-20261206-logical-od-recovery-r7. Conservar fallos históricos. Final27/135se verificará en CONSOLIDATED_COMPLETION.json y FINAL_CERTIFICATE_AUDIT.json. No duplicar procesos ni modificar GLIMS/tasas/reglas/web.


## Cierre global verificado — 6 diciembre2026
27/27dominios,135/135comparaciones,9/9exactos y18/18preliminares. No reanudar r3/r4/r5/r6/r7ni repetir semillas. Solo se ejecutaron las5pendientes B04/driving. Evidencias ytabla única:docs/others/scientific-campaign-final/logical-od-recovery-20261206/FINAL_STATUS.json,FINAL_CERTIFICATE_AUDIT.json,FINAL_RESULTS_135.csv. Se verificaron474088referencias en32bases. El exit1original corresponde solo al exportador de contadores0; informe regenerado sin tocarCOMPLETE, parche reproducible separado enreporting-patch/. Snapshots y130resultados anteriores preservados. Costes, tasas, instancias, reglas yalgoritmos intactos.


## Consolidación científica final — 6 diciembre2026
La campaña27/135 está cerrada; no reanudar r3–r7. Continuar desde docs/scientific-final/PROGRESS.md,INFORME_FINAL.md y RELEASE_STATUS.json, leyendo charter/AGENTS. Análisis derivado:1.080 consultas presupuestarias,64 figuras,10notebooks; todas las soluciones y tasas originales preservadas. Consumidor final usa campaign_execution con presupuesto2400 incluyendo inicialización. Rama santiago/scientific-consolidation-20261206. Web principal final y material metodológico anterior separados. Revisiones pendientes no autorizan alterar modelos ni repetir ciencia. No respaldo externo ni validación Linux declarados. Propuesta editorial separada, no reemplaza ARTICLE_COMPLETE.

Consolidación publicada en santiago/scientific-consolidation-20261206(55182d6); PRno creada por403deGitHubApp. Enlace manual ytexto en docs/scientific-final/RELEASE_STATUS.json/PR_BODY.md. Main intacto. Clon realded11af pasa56tests+10notebooks,sin acceso original. No reanudar ciencia. Recursos pesados pendientesde distribución externa;32SQLiteinventariados,sin copiar. Weblocal completa135celdas;18checksChrome. Revisión editorial yPRson próximos pasos,no nueva campaña.
