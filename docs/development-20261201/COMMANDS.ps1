# Exact commands used in this bounded session. Existing COMPLETE cases are skipped.
# This is a historical reproduction record, not authorization for a new campaign.
# The fixed session clock expires on 1 December 2026 at 05:11:04 CET for experiments.
# Never silently extend that clock or overwrite sealed case directories.
$taskProject = 'E:/UPV/Proyectos/Vehicles/pareto_project'
$taskCode = 'E:/UPV/Proyectos/Vehicles/pareto_project_dp_20261201'
$taskPython = Join-Path $taskProject '.venv/Scripts/python.exe'
$env:PARETO_PROJECT_ROOT = $taskProject
$env:PYTHONPATH = $taskCode
Set-Location -LiteralPath $taskCode
$taskClock = 'docs/development-20261201/SESSION_CLOCK.json'

& $taskPython -B -m experiments.path_dp_study --clock $taskClock --size 8 --plan-limit 200
& $taskPython -B -m experiments.path_dp_study --clock $taskClock --size 8 --exact --plan-limit 200
& $taskPython -B -m experiments.path_dp_study --clock $taskClock --size 20 --plan-limit 200 --seeds 42 101 202 307 509
& $taskPython -B -m experiments.path_dp_study --clock $taskClock --size 8 --cases B08:cycling --diagnostics --plan-limit 200
& $taskPython -B -m experiments.path_dp_study --clock $taskClock --size 8 --cases B08:walking --variants baseline_adaptive dp_adaptive --plan-limit 200 --seeds 42 101 202 307 509
& $taskPython -B -m experiments.path_dp_study --clock $taskClock --size 20 --cases B08:cycling B10:driving B08:walking --variants baseline_adaptive dp_adaptive --plan-limit 200 --seeds 42 101 202 307 509
& $taskPython -B -m experiments.path_dp_study --clock $taskClock --size 20 --cases B08:cycling B10:driving B08:walking --iterations 100 --plan-limit 200 --seeds 42 101 202 307 509
& $taskPython -B -m experiments.path_dp_study --clock $taskClock --size 20 --cases B08:cycling B10:driving B08:walking --variants dp_single --plan-limit 200 --seeds 42 101 202 307 509
& $taskPython -B -m experiments.path_dp_low_demand --clock $taskClock

# These are read-only scientific summaries / local presentation regeneration.
& $taskPython -B scripts/report_path_dp.py
& $taskPython -B scripts/summarize_path_dp.py
& $taskPython -B scripts/path_dp_diagnostics_report.py
& $taskPython -B scripts/path_dp_sensitivity_report.py
& $taskPython -B scripts/seal_path_dp_evidence.py
& $taskPython -B scripts/export_path_dp_explorer.py
& $taskPython -B research-explorer/build.py --reuse-data
& $taskPython -B scripts/check_path_dp_explorer.py

# Focused tests (already passed; unnecessary to repeat unless sources change):
# & $taskPython -B -m unittest tests.test_path_dp tests.test_path_exact tests.test_arc_routing tests.test_rate_interface tests.test_path_dp_acquisition
