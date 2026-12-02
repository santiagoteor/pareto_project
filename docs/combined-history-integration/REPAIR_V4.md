# Combined-H repair r4 — 2 December 2026

Status: preflight passed; smoke blocked correctly; no N8/N20 optimization launched.
Run-id: `combined-pilot-20261202`. Frozen runtime: `research/runtime-snapshots/combined-pilot-20261202-r4`.

## Measured results

| Evidence / acquired pool | Candidate paths | Admitted paths | Missing directed OD pairs |
|---|---:|---:|---:|
| Preserved original smoke | 89 | 12 | 60 |
| Approved numerical + lineage + final-partition repair, same paths | 89 | 68 | 16 |
| Bounded extra acquisition, independently verified via turns | 121 | 76 | 8 |

OSRM rounded display distance differs from annotation arclength by at most 0.049732 m. Spatial accounting now uses annotation arclength, with strict consistency checks; routing distances, durations, geometries and economic costs remain unchanged. Maximum final partition residual in the same-89 replay: 8.863e-9 m.

Only unique directed physical lineage with identical literal level signatures can supersede weak geometric candidates. Genuine overlapping physical intersections remain distinct; their union interval is counted once for length, while each independently evidenced visit retains its own physical identifier. Final corridor lengths are rebuilt from the accepted partition. Missing/null rates still fail certification. Legacy partial-index callers retain their original classification behavior.

Same-89 recovery evidence includes 468 corridor pieces (5503.005741 m), 262 unique-intersection-lineage proofs (1124.599856 m, INCLUDING 191 previously provisional pieces), and 29 genuine multiple-intersection union pieces (79.398742 m). These are accumulated candidate traversals, not unique road lengths or final-solution kilometres. Remaining same-89 unknown pieces: 94 unnamed pieces, 986.294144 m.

Seventeen supported closed one-customer walks pass full-tour/streaming visit agreement and independent repeated-tour conservation. They are NOT complete eight-customer delivery solutions. Focused regression receipt: 54 tests passed, followed by one newly added prepared-archive preservation test passed separately; no comprehensive rerun or statistical fitting.

## Additional acquisition and remaining blocker

Existing four acquisition preferences were replayed with the corrected transfer (no additional physical paths). OSRM alternatives added six paths; 36 bounded via queries added 26 more. All 26 via paths passed local no-intermediate-waypoint turn witnesses. No matching tolerance, acquisition weight, statistical rate, service point, economic rule, seed or search budget changed.

All eight missing pairs originate at frozen client 1. Of 32 candidate paths from this client, 29 traverse unnamed OSM way49303587 (`tertiary_link`, `noname=yes`, one-way, Vilamarí–Floridablanca; segment P-dd7f9efd0e5c2e9d) and three traverse unnamed way553309956 (`residential`, `noname=yes`, one-way; segment P-41999a77f229d888). Available lineage does not establish a unique existing corridor owner. Proximity or an available rate cannot supply that missing identity. No event or coefficient was assigned to these links.

A final optimistic reachability check finds 15,250 support nodes and reaches incoming predecessor nodes for all other stops. It ignores access and turn constraints and permits single-P boundary candidates: this is NOT legal-route certification and NOT proof of supported global infeasibility. The bounded acquired pool is insufficient; alternative admissible acquisition could still exist. Do not equate the current block with impossible real-world delivery.

## Preserved evidence and continuation

Detailed evidence: `outputs/development/combined-repair-v4/{REPORT,TESTS,REACHABILITY}.json`; acquisition subfolders contain attempts, raw pools, compiled partitions and `via/TURN_CERTIFICATES.json`. The original 89-path raw archive is unchanged. The selected 121-path raw archive SHA256 is `088951c62cac80f51f20bfba32c30063fb470a327901216cf11af056d1869f54`.

The r4 configuration imports that hash-pinned archive, verifies original paths/snaps and does not import optimization results. Original r3 sources/outputs remain in immutable runtime and integration-attempt-03; r4 is frozen. DRIVER.json records preflight=0, smoke=2, no active worker. No N50/five-seed run.

Next step requires a focused decision/evidence concerning the unowned anonymous connectors OR another justified bounded acquisition, not an automatic rate fallback or relaxed spatial match. Any approved correction must use a new frozen amendment; do not edit r4 or bypass smoke. No N8 exact references, D1 comparison or N20 pilot are complete yet.
