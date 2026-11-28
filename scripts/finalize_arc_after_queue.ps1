param([int]$QueuePid)
Wait-Process -Id $QueuePid -ErrorAction SilentlyContinue
Set-Location 'E:\UPV\Proyectos\Vehicles\pareto_project'
& '.\.venv\Scripts\python.exe' -B scripts/finalize_arc_reports.py
exit $LASTEXITCODE
