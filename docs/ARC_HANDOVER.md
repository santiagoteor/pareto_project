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
