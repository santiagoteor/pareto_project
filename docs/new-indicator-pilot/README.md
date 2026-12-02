# Current integration status — 2 December 2026

D2 is resolved; the boundary-aware combined objective and approved approximate
OSRM acquisition are implemented on PR14. PR11/12/13/15 are merged into main.
Prospective seeds101/202/303/404/505 supersede the earlier prepared list; only
pilot101is authorized now, with100iterations/patience20. Frozen instances,
instance-generation seeds and historical campaigns remain unchanged.
See configs/combined-rates-pilot.json and docs/combined-history-integration/.
Final artifacts and denominator/event-assignment/support compatibility must be
confirmed before the staged smoke/N8/D1/N20 pilot. No experiments run in this merge.
The remainder below preserves earlier delivery snapshots; its pending-D2 and
unmerged-PR statements are historical, not current.

# New-indicator pilot: blocked before execution

## Researcher authorization preserved
N8 smoke test, nine exact N8 neighbourhood–mode references and paired heuristics,
then nine bounded N20 cases if N8 succeeds. Optimization seeds 101, 202, 303, 404, 505
(those of configs/parallel-rates-prepared.json); initial pilot 101;100maximum ILS iterations, patience20. No N50. Frozen instance
generation seeds, customer demand, previous results and campaign seeds unchanged.
The request JSON is not executable and must not be passed to the legacy runner.

## Update — 2 December 2026: rate gates resolved
Corridor and intersection rates, with their imputation rule, are delivered in PR #12 (44a7f1d) and PR #15 (1dbbd52).
Bundles are status validated; generate them locally with `rates/run_spf.py`, `rates/run_junctions.py` and
`rates/validation.py` (outputs/ is not in git). No corridor outside the fit has length > 0, so no corridor was
imputed and the 675 outside the fit stay unknown. D1-D3 and the combined objective are still to be recorded and
wired (D2 in PR #14). The sections below describe the state at main b1bb63e, when this PR was opened.

## Verified delivery at main b1bb63e
Corridor SPF/EB, intersection SPF/EB and quick statistical validation are merged.
`rates/run_spf.py:rate_bundle` explicitly emits mean:null/kind:unknown for excluded
corridors, not imputed rates. Its report still says imputation is pending.
No outputs/rates directory is present locally; consequently no production bundle
coverage audit can be performed. No model was rerun to manufacture a final delivery.

`rates/run_junctions.py:report` explicitly says scientific adoption is pending
D1–D3, combined_objective is not implemented, and corridor/intersection rates
are not summed. docs/parallel-work/INTEGRATION.md still records the three gates.
The new remote mario/ramas-cruces branch at83a92b5 corrects branch counting but
is not merged; it is not an imputation delivery or a formal gate resolution.

## Integration boundary
`src/arc_routing/rate_integration.py:build_dp` imports required corridor rates only;
nodal evaluation is a separate full-tour diagnostic. Its module explicitly says
nodal terms are not part of scalar DP pruning. `acquisition_weights` accepts an
optional predictor but supplies none; the provisional unsupported guard is not
an imputed historical coefficient. Existing missing/null-rate failures must remain.

The latest researcher instruction authorizes the conditional experimental stages;
it does not specify the still-missing imputation policy, corridor/nodal aggregation
or origin-visit treatment. These cannot be inferred from RateBundle status validated.
No acquired graph, rate, source algorithm, old checkpoint or Explorer was changed.

## Minimal unblock
1. ~~Provide/merge final corridor and intersection rate artifacts, with imputation
   provenance, support and period; explain exclusions that must remain unknown.~~ Resolved by PR #12 and PR #15.
2. Record D1–D3, especially the scalar historical objective and origin/visit policy.
3. Wire the approved objective through acquisition, evaluation and DP, then execute
   the authorized staged pilot with checkpointing and original operational rules.

No smoke, exact or N20 job was launched. Hence there are no new objective values,
fronts, computational times or campaign readiness claims to report. Hashes and
the exact resume location are in CHECKPOINT.json. Prior Explorer work remains on
santiago/explorer-method-comparison, PR11, without merging it into main.
