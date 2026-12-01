# Weighted accident inventory — point 8

Derived from the existing reference U2 assignments, not a new spatial association.
Researcher-authorized cascade, 1 December 2026. Mario/Claude own subsequent fits.

| Stage | Unique events / exact allocated mass |
|---|---:|
| Source 2024–2025 | 4,013 |
| Original confirmed | 1,565 |
| Single candidate | 401 |
| Multiple candidates, intersection priority | 666 |
| Multiple corridor candidates, uniform | 467 |
| Total allocated | 3,099 |
| Original unassignable / outside | 436 / 106 |
| Remaining physical-level conflicts | 372 |

Keep original confirmed assignments with weight one. Exclude original outside and
unassignable cases first, then remaining level conflicts. Deduplicate candidate
IDs, not geometries. Use the single candidate; otherwise prefer intersection
candidates and divide uniformly among them; absent intersections divide uniformly
among corridors. Several candidate intersections are not silently merged or
arbitrarily selected. Every included event has exactly one unit of total weight;
excluded events have zero assigned mass and an explicit exclusion reason.

`EVENT_INVENTORY.csv` retains one row per accident and original uncertainty.
`EVENT_WEIGHTS.csv` retains exact rational allocations. `WEIGHTED_COUNTS.csv`
contains all 5,197 units, two years and five overlapping participation groups.
Group `all` is the distinct-event population; motorised/cycling/pedestrian must
not be summed to infer unique events. No injury-to-vehicle attribution is made.
`UNITS.csv` retains original nodes, literal signature and corridor denominators.
`source_*.json` are minimal reproducible inputs, without original person records
or geographic coordinates. `MANIFEST.json` hashes inputs, implementation and
outputs. Original input paths describe local provenance, not runtime requirements.

From repository root:
```
python -B -m unittest tests.test_assignment_cascade
python -B -m experiments.prepare_weighted_inventory --events resources/weighted-inventory-v1/source_events.json --units resources/weighted-inventory-v1/source_units.json --out outputs/development/cascade-reproduction
```
Output must be new/empty. Compare table hashes with the frozen manifest; source
path metadata in a newly produced manifest naturally differs.

**Statistical limits:** weights are fractional assigned-event mass, not physical
confirmation, exposure or probabilities. A zero is zero allocated records in
this conditional inventory. Mario/Claude must select a valid likelihood for
fractional counts. Invalid corridor denominators remain flagged, not repaired.
Only this existing 2024–2025 reference population is included; 2023 extension and
SPF/EB fitting are not silently supplied. Existing campaign objectives and
assignments are unchanged. D1–D3 remain pending.
