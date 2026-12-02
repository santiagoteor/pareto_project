# Explorer recovery — 2 December 2026

Scope: presentation only, isolated from the active combined-history checkout.
Base: origin/main b4fba0b (merged PR11/12/13/15). Preserves PR11 shared renderer,
exact-reference matching, neutral labels and manually corrected animation core.
Ports only PR14 combined archive/UI adapters; no statistical or optimizer edits.

## Entry point
`research-explorer/index.html` in the `pareto_project_explorer_recovery` worktree.
No server is required. Main navigation is now «Frentes de Pareto».
Select «Validación preliminar DP · métodos» for four actual archived method views.
Consolidated common portfolios have no reconstructed method membership.

## Compatibility and separation
- route, method and combined archives load together, but objective definitions
  remain separate selectable datasets. Exact legacy references are not reused
  for the combined indicator. Combined witnesses use their own instance_key.
- The existing PR14 exporter is preserved, not executed. It consumes completed
  combined-pilot records only. Current combined archive has zero cases; the UI
  reports absence explicitly, without fallback to legacy values.
- Unknown rates remain unknown. No website code computes rates, branch counts,
  denominators, imputation or episode visits. It displays archived components.
- Combined acquisition remains approximate; full-tour episode evaluation is
  authoritative. Repeated animation and individual tours are unchanged.

## Follow-up after scientific integration (not implemented here)
Review #spf, #metodo, #estado, #propuestas and their notes in content.js/app.js;
these retain dated descriptions from archived evidence. Reconcile final physical
intersection groups/branch counts, corrected corridor lengths, free SPF length
elasticity, EB/imputed/unknown status and final validation with the approved
statistical delivery. Do not relabel old partial-index fronts as combined results.
Future exports must preserve run-specific catalogue/rate identities and both H
components. No new scientific assumptions or definitive-result claims were added.

## Focused validation
`python -B scripts/check_explorer_recovery.py`
Browser checks: four method views/fixed axes, exact overlay, coincident witnesses,
zoom/reset, SVG/PNG export, actual plot-to-route link, individual tour, repeated
playback, explicit empty combined archive, 1366×768 and 1920×1080 without overflow.
Animation core compared byte-for-byte by function against merged PR11.
Raw UI evidence: outputs/development/explorer-recovery/ (ignored outputs).
No experiments, scientific exports, rate calculations or optimizations executed.

## Coordination
No edits in the original combined-history checkout, rates/, scientific source,
configurations or results. Review this Explorer-only branch before integrating;
PR14's website files overlap and must not later overwrite these recovered sources.
