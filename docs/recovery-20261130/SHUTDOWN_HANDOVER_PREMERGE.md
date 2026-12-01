# Safe shutdown checkpoint -30 November2026 (latest)

The researcher requested shutdown. All identified recovery/waiting/finalization controllers were stopped BEFORE Ctrl+C was sent to worker11884. Its existing KeyboardInterrupt handler saved parent status **interrupted** and exited. No active campaign/controller process remained at verification. Do not interpret older running-state/PID sections below as current. Last recorded parent stage: N50/B08/walking/2023-2025-observed-walking/robustness.

ParentN50 has70search+70robustness stages preserved, including original failed/empty fields. Both B08driving corrections (N20,N50) are complete with10search+10robustness each. Effective source-qualified totals: 238/252usable complete cases; N50 has70usable and14pending. Parent has4remaining N50/B08/walking fields (2023-2025 Poisson, negative_binomial, gamma_poisson,KDE), each needing search+robustness. The queued Ribera N50/B04/driving supplement has10remaining fields; its old failure and all partial outputs are preserved. No results, configs, source identities, caches or checkpoints were deleted/reset/manually rewritten.

Exact lists and evidence: outputs/arc/shutdown-20261130/{CASE_STATUS.csv,CASE_STATUS.json,PENDING_CASES.json,SHUTDOWN_STATUS.json,PROCESSES_BEFORE.json,PROCESSES_AFTER.json,GRACEFUL_SIGNAL.json}. Campaign files were unchanged across two post-exit snapshots. Ctrl+C traceback in the parent stderr is the expected shutdown, not an unexplained scientific failure.

## Resume after restarting the computer
Read root AGENTS.md, RESEARCH_CHARTER.md, this latest handover and CLAUDE_REVIEW_HANDOVER.md first. Verify no existing arc worker/controller is running, then open PowerShell:
```powershell
Set-Location 'E:\UPV\Proyectos\Vehicles\pareto_project'
.\.venv\Scripts\python.exe -B scripts/recover_arc_campaigns.py
```
This uses the existing frozen runtime/configuration, resumes parent checkpoints, then the existing stationary-OD supplement and basic final reports. Keep the computer and this terminal running. Completed stages are skipped; the unfinished case can repeat unsealed computation. Do not run continuity_supplement again: both roots are complete. Never launch a second recovery wrapper concurrently.

Checkpoint roots: outputs/arc/definitive/20261128T125420Z and20261128T190431Z; completed correction roots: outputs/arc/continuity-20261130/N20 and/N50. Each retains CHECKPOINT.json and per-case receipts. Original logs remain outputs/arc/alignment-20261130/drive-20261130T103639-parent.{stdout,stderr}.log; console resume above prints new progress and wrapper updates outputs/arc/recovery-20261129/STATUS.json. Older failure fields/receipts are historical; inspect current status with logs.

Waiting collectors were intentionally stopped, not automatically rearmed. After campaign completion, confirm every required root sealed and inspect exit receipts before restarting read-only final collection. scripts/finalize_aligned_matrix.py reads waiting PIDs from DRIVE_RECOVERY_PROCESSES.json: refresh that receipt with verified current identities (or explicit no-worker values after all workers exit) rather than trusting old/reused PIDs1184/23212 after reboot. Do not overwrite an already sealed analysis. Final destination remains outputs/arc/aligned-matrix-20261130. No replacement scientific campaign is approved; Mario's proposals remain under collaborative review. ResearchExplorer changes are presentation-only.

---
# Earlier handover history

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
