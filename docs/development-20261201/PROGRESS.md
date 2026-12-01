# Isolated path-DP development session

Started00:26CET,1December2026. Hard end05:26CET; no experiments after05:11CET. Clock record:SESSION_CLOCK.json. Branch:development/path-dp-20261201. Main remains unchanged; oldN50 stays stopped.

Implemented fixed-plan DP, optional nativeGLIMS adapter, globalepsilon handling, adaptive guide function, evaluation counters, exact compatible-state Held-Karp+tour partitioning, read-only comparison reporter. SixDP and twoexact tests passed; all9N8 paired pilots and all9N8 exact references completed. FirstN20Antiga cycling pair completed; fullN20 pilot currently running under Windows-owned JobObject watchdog. No approximate label truncation: guards fail safely.

Code/source milestones committed and development branch pushed. See outputs/development/path-dp-20261201/{N*,analysis/COMPARISONS.csv,analysis/SUMMARY.md}. Per-job and per-case receipts skip completed work. Core budget200distinctcompleteplans perjob, seed42, iterations40/patience20;3weights and3epsilon targets with2legacyguides isolate evaluator changes. Actual use differs after native stopping. Partial guide calls/native screens remain heuristic.

Mario updatedPDF read locally. Auto-review rejected uploading the collaboratorPDF and full task text; neither is in Git. Optional sharing approval asked asynchronously. Code and derived results are authorized independently. Point8 updatedPDF specifies onlycascade assignment, but no speculativeSPF, uncertain redistribution, imputation or nodal combination was implemented.

Next: completeN20matrix; replicate selected or allpairedcases with additional seeds without repeatingseed42; exerciseadaptive guide;40/100 and singlepath/multigraph bounded ablations; direct realN5 exact-vs-brute check; visit-boundary diagnostics/rateimport interfaces as time permits. UpdateResearchExplorer with separately labeled development results. Commit/push finalderivedsmalltables and handover; leave no sessionworkers alive.
