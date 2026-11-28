# Unattended arc execution handover

Parent campaign remains running: wrapper PID9860, computing Python PID5708. Latest observed completed stages: 10 search cases, 9 robustness cases. No completed case was repeated. Authoritative live state: outputs/arc/definitive/20261128T125420Z/CHECKPOINT.json; outputs and figures remain under that root. Logs: outputs/arc/launch-20261128T125418Z/.

Zero-OD fix: 10 real archived-hint routes verify stationary movement; 2 new +6 existing tests pass in frozen runtime. All customers/demands/service operations retained; zero legs preserve incoming direction. Active source hashes AND resumed source-file set verified unchanged. Helper lives under scripts/, not the active arc source glob. Snapshot: research/runtime-snapshots/zero-od-v1; manifest records exact sources. No external GLIMS/data/instance changes.

Supplement queue PID7356 waits for parent9860 before running ONLY N50/B04/driving with the frozen runtime and configs/arc-zero-od.json. Its actual output directory will appear in outputs/arc/zero-od/queue.stdout.log. The parent still records that cell as blocked; the separate supplement supplies it without rewriting parent records. Full-cell execution is pending, not claimed validated by unit tests.

Final report waiter PID21424 waits for queue7356. It then reads both roots, copies publication SVGs, creates consolidated CSV/Markdown with figure/source/config hashes, and explicitly lists missing cases if either execution failed. Final report pointer: outputs/arc/zero-od/FINAL_REPORT.json. Every optimizer already checkpoints, validates reported fronts, writes iteration/discovery figures and runs the existing200-draw robustness procedure. No Codex supervision is required for these queued steps.

Run commands below from E:\UPV\Proyectos\Vehicles\pareto_project. Resume ONLY after the corresponding process has exited; do not launch duplicate workers.

```powershell
Get-Process -Id 9860,5708,7356,21424 -ErrorAction SilentlyContinue
Get-Content outputs/arc/definitive/20261128T125420Z/CHECKPOINT.json
Get-Content outputs/arc/launch-20261128T125418Z/stdout.log -Tail 5
Get-Content outputs/arc/launch-20261128T125418Z/stderr.log -Tail 10
Get-Content outputs/arc/zero-od/queue.stdout.log -Tail 5
Get-Content outputs/arc/zero-od/queue.stderr.log -Tail 10

# Resume parent from unchanged canonical source, if needed:
.\.venv\Scripts\python.exe -B -m experiments.arc_campaign --config configs/arc-definitive.json --resume outputs/arc/definitive/20261128T125420Z

# Restart deferred supplement if its waiter has exited before launch:
.\.venv\Scripts\python.exe -B scripts/run_zero_od_after.py --parent-pid 9860

# Resume a started supplement using its own frozen runtime:
.\.venv\Scripts\python.exe -B scripts/run_zero_od_after.py --parent-pid 9860 --resume "<absolute supplement output from queue.stdout.log>"

# Regenerate read-only consolidated report after both have stopped:
.\.venv\Scripts\python.exe -B scripts/finalize_arc_reports.py
```

No global optimality, complete historical safety or algorithm-superiority claim. The original finite experiments and interrupted campaigns remain intact. Canonical integration of zero-OD semantics can wait until the parent is finished; do not edit its frozen files now.
