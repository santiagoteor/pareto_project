# Latest collaborative integration handover — 1 December 2026
Read RESEARCH_CHARTER.md, AGENTS.md and docs/parallel-work/PROGRESS.md first.
Point8inventory delivered in PR#2. Remaining tested synthetic interfaces and
Explorer updates are on santiago/integration-rates for a separate stacked PR.
Mario/Claude own rates/ and manuscript; D1–D3 remain pending. No new definitive
campaign, oldN50resume or nodal objective activation. Previous review evidence
below remains historical and unaltered. Current technical details are in
docs/parallel-work/INTEGRATION.md; checkpoint in docs/parallel-work/CHECKPOINT.json.

---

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

# Collaborative scientific review — Mario, Claude and researchers

Read this snapshot before suggesting a replacement methodology. **No new methodology is approved by publication of this review.** The original purpose is biobjective urban last-mile planning: operating-cost versus historical crash-involvement Pareto alternatives, premiums and operational changes using Barcelona open data. It is not algorithm superiority, crash prediction or an individual-safety guarantee.

## Exact versions and entry points

- Private repository and branch: [santiagoteor/pareto_project,main](https://github.com/santiagoteor/pareto_project/tree/main).
- Frozen review commit: **c211d34069ad23ad65151e2e4499094a809dd790**. [All review files](https://github.com/santiagoteor/pareto_project/tree/c211d34069ad23ad65151e2e4499094a809dd790/review-snapshots/2026-11-30-collaborative).
- Computational implementation/source baseline: **2e9153b46f0a6ba7e19d5ccde53f77c4a8fbfd6d**; earlier charter/continuity correction **a158716**. [Scientific source](https://github.com/santiagoteor/pareto_project/tree/2e9153b46f0a6ba7e19d5ccde53f77c4a8fbfd6d/src), [campaign configuration](https://github.com/santiagoteor/pareto_project/blob/2e9153b46f0a6ba7e19d5ccde53f77c4a8fbfd6d/configs/arc-definitive.json).
- Sole authoritative [RESEARCH_CHARTER.md](https://github.com/santiagoteor/pareto_project/blob/c211d34069ad23ad65151e2e4499094a809dd790/RESEARCH_CHARTER.md); root charter remains editable only under its approval rules, not in the editorial export.
- [Current Markdown manuscript](https://github.com/santiagoteor/pareto_project/blob/c211d34069ad23ad65151e2e4499094a809dd790/review-snapshots/2026-11-30-collaborative/editorial/ARTICLE_COMPLETE.md).
- [Compiled24-page proof](https://github.com/santiagoteor/pareto_project/blob/c211d34069ad23ad65151e2e4499094a809dd790/review-snapshots/2026-11-30-collaborative/editorial/vehicles_mdpi.pdf), [MDPI source,figures,tables,supplements](https://github.com/santiagoteor/pareto_project/tree/c211d34069ad23ad65151e2e4499094a809dd790/review-snapshots/2026-11-30-collaborative/editorial/mdpi), [bibliography](https://github.com/santiagoteor/pareto_project/blob/c211d34069ad23ad65151e2e4499094a809dd790/review-snapshots/2026-11-30-collaborative/editorial/references.bib).
- [Independent proposal assessment](https://github.com/santiagoteor/pareto_project/blob/c211d34069ad23ad65151e2e4499094a809dd790/review-snapshots/2026-11-30-collaborative/METHODOLOGICAL_ASSESSMENT.md), [original proposal/response files](https://github.com/santiagoteor/pareto_project/tree/c211d34069ad23ad65151e2e4499094a809dd790/review-snapshots/2026-11-30-collaborative/collaborator-inputs).
- [Editorial decisions](https://github.com/santiagoteor/pareto_project/blob/c211d34069ad23ad65151e2e4499094a809dd790/review-snapshots/2026-11-30-collaborative/METHODOLOGICAL_DECISIONS.md), [computational decisions](https://github.com/santiagoteor/pareto_project/blob/c211d34069ad23ad65151e2e4499094a809dd790/docs/DECISIONS.md), [qualified literature gap](https://github.com/santiagoteor/pareto_project/blob/c211d34069ad23ad65151e2e4499094a809dd790/docs/LITERATURE_GAP.md).
- [Experimental status](https://github.com/santiagoteor/pareto_project/blob/c211d34069ad23ad65151e2e4499094a809dd790/review-snapshots/2026-11-30-collaborative/EXPERIMENT_STATUS.json), [hash manifest](https://github.com/santiagoteor/pareto_project/blob/c211d34069ad23ad65151e2e4499094a809dd790/review-snapshots/2026-11-30-collaborative/MANIFEST.json), [validation/model exports](https://github.com/santiagoteor/pareto_project/tree/c211d34069ad23ad65151e2e4499094a809dd790/review-snapshots/2026-11-30-collaborative/evidence).

The authoritative editable manuscript and bibliography stay in Scientific-Papers/Paper_Vehicles/03_methodology/chatgpt/paper/. This repository contains an explicitly dated immutable **review export**, not an independently maintained manuscript. Cite commit and filenames in comments. Native Overleaf/pdfLaTeX and author declarations/release rights remain pending. No raw microdata, full caches, GLIMS implementation or credentials are published. Hash verification establishes snapshot identity, not independent scientific replay.

## Current configuration and actual status

Three neighborhoods(B10SantAntoni,B04Ribera,B08AntigaEsquerra); driving/cycling/walking; frozenN8/N20/N50 clients and synthetic60/150/375packages. Service is at archived OSRM snaps, not verified postal-door access. GLIMS costs/capacity/duration/preparation/service rules remain unchanged. Shared directed physical OD alternatives retain path/continuation identity. Native BR-CWS/ILS plus one-leg path substitution; weighted and integrated epsilon searches;40maximum iterations,20patience,five seeds.6model labels are configured, but NKDE is inadmissible; six models are **not** all active. Both historical windows remain separate in the current campaign. Partial linearH and nodal information remain separate; unknown support is not an estimated zero.

Frozen manuscript:84usableN8 and84usableN20 cases. Ten N20 continuity-corrected replacements have distinct provenance; failed originals are retained. Current pooled controls cover all168 usable fields; fronts change15/84N8 and80/84N20. These are retained-union sensitivity results, not global optima. Original N50 was running at capture with57search and57robustness stages; counts are executions, not usable portfolios. Corrected N50/B08/driving separately completed10search+10robustness. Ribera stationary-OD supplement remains queued behind the original parent, with its older failure record retained. Final source-aware matrix and N50 synthesis are unfinished. No process was stopped, restarted or duplicated for this review. Live checkpoints can advance after this dated snapshot.

## Decisions to discuss, not silently implement

1. **Estimand/support:** accept partial observedH with explicit bounds, or approve a separately validated model-assisted objective? How admit unsupported geometries and unknown levels? A rate for every meter is not a validated complete-route safety measure.
2. **Statistical specification:** NB OSM covariate aggregation/admission, shape versus overdispersion, EB posterior versus predictive/parameter uncertainty, temporal transfer, and whether fractional uncertain-event allocation has a coherent likelihood. Existing length-only fits cannot certify this proposal.
3. **Intersections and optimization:** unique physical junctions and visit-episode boundary rules before node/linear aggregation; exact compatible-state pathDP and global epsilon across tours; boundedN8references and search adequacy before budget/demand changes. No automatic100mwindow, newNSGA-IIcompetition or campaign replacement.

The PDF's N20empty-cell assertion is outdated. Its free-length test, per-path intersection additions, guaranteed equal-budget front improvement, quasi-likelihood-to-conjugateEB step, two-line cost estimate and service/parking claims need correction or evidence; see the assessment. New1–3package demand changes the scientific instances and cannot overwrite the frozen ones. Literature supports an incremental urban empirical planning contribution, not first crash-informed VRP.

## Access check

Git transport access by the current operator does not establish Claude's connector permissions. The connected GitHub app returned404 for a known existing private file during preparation; its access is **not verified**. After publication the operator verifies remote objects through authenticated Git separately. Claude/Mario must test an immutable link in their own authorized GitHub connection. No visibility change, invitation or external message has been sent.

Transport provenance: initial export8d25b1f and initial handoverb12620d remain preserved. Commitc211d34 restores exact original frozen bytes under snapshot-local -text attributes; scientific text and data are unchanged.

## Latest execution handoff -30 November2026,13:05CET
Read the new top section of docs/ARC_HANDOVER.md before acting. ParentN50 remains active with57search/57robustness stages; workerCPU advances and stderr is empty. Both continuity supplements are complete. Existing reporting chain stays alive. Mario proposals remain under review; no replacement campaign is approved. Root AGENTS.md and RESEARCH_CHARTER.md remain mandatory. Recovery commands and all output/log locations are in the execution handover.
