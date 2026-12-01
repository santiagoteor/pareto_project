# Parallel integration — 1 December 2026

Read root RESEARCH_CHARTER.md, AGENTS.md and this file before resuming.
Source roadmap: Mario's six-page parallel work plan supplied locally by the
researcher; original PDF and updated collaborator documents are not published.
Calendar dates are not execution gates. Dependency gates D1–D3 are mandatory.

## Allocation
- Santiago: assignment cascade, routing/optimization integration, interfaces,
  execution preparation, reporting and Research Explorer. Dedicated PR branches.
- Mario/Claude: `mario/indice-spf`, `rates/`, SPF/EB fitting and manuscript.
- Human review of PRs precedes integration; no automatic main merge.

## Checkpoint
- Started latest origin/main e77f3d7 on santiago/cascade-assignment; no open
  issues/PRs at initial authenticated check. Pre-existing .editorconfig preserved.
- Point 8 implemented: 4,013 source events; 1,565 unchanged confirmed + 1,534
  recovered by the approved cascade = 3,099 allocated; 914 explicitly excluded.
  Seven focused tests pass and exact conservation holds independently by group.
- Point 9 reused: existing 27/27 regression and cached boundary composer. Do not
  repeat the spatial validation or old campaigns.
- Next: publish the dedicated inventory PR, then synthetic RateBundle integration,
  separate corridor/nodal components, future campaign config, reporting and
  milestone Explorer update. No definitive launch or statistical fitting.

## Scientific gates
D1 DP adoption after new-rate comparison; D2 nodal aggregation/visit policy;
D3 validated final SPF/EB/imputation indicator. Synthetic fixtures cannot enter
production. Existing historical objectives/results and manuscripts unchanged.

## Execution preservation
Original N50 remains stopped; no resume or replacement campaign authorized here.
All new checks use isolated development outputs. Preserve previous checkpoints.
