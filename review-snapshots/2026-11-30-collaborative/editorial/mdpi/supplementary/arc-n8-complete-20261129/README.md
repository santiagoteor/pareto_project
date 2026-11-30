# Complete frozen N8 evidence - 29 November 2026

Scope: all 84 sealed N8 field cases and 84 saved robustness stages from parent20261128T125420Z. N20/N50 are not included as definitive evidence. No routes, historical assignments, fits, budgets or official fronts were changed or rerun. The previous59-case folder is preserved byte-for-byte (PRIOR_SNAPSHOT_HASHES.json).

Main findings:70 positive-premium cases;59 lower coverage;54 greater unassociated/ambiguous length;53 both;64 more total length excluded from the linear index. All reported directional counts survive every physical tie at endpoint vectors.26 cases have such ties. Maximum modeled premium EUR4.2965086667. The70 cases are not independent statistical replicates.

Coverage is valid corridor-index length divided by reported route length. Unknown length excludes identified intersection traversal; total linear omission also includes intersections/invalid denominators. Neither is assigned a zero complete-route contribution. Nodal information stays separate. Endpoint selection minimizes the other objective to break objective ties; a stable physical ID selects a display representative, with full ranges retained.

ROBUSTNESS.csv summarizes existing draws without refitting. All16,800 draws are estimable. Original minimum-index endpoint families survive all200 draws in48 cases; minimum survival3/200 for B08cycling observed2024-2025. Cheapest endpoint survival is partly structural because costs do not change. These are fixed-discovered-portfolio selection frequencies, not safety probabilities.

Files: ENDPOINTS.csv/json (84 cases), ENDPOINT_TIES.csv (all physical endpoint family members), FRONT_SUPPORT.csv (all archived front members), GROUP_SUMMARY.csv, ROBUSTNESS.csv, SOURCES.json (per-case hashes), MANIFEST.json (initial data seal), and publication PNG/SVG figures. FREEZE_MANIFEST.json seals the complete analytical release. Bootstrap source files remain in the computational campaign; only summaries are exported editorially.

Reproduce in a NEW output directory only:

```powershell
.\.venv\Scripts\python.exe -B scripts/analyze_n8_snapshot.py --project . --output outputs/arc/<new-freeze-name>
.\.venv\Scripts\python.exe -B scripts/render_n8_snapshot.py . outputs/arc/<new-freeze-name>
```

Scientific interpretation: representation changes conditional efficient choices; it does not demonstrate better crash prediction, safer complete routes, causal mode rankings or global Pareto optimality. Common-portfolio representation evidence remains separately preserved under article-progress-20261129/common-portfolio.
