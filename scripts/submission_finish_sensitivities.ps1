param([int]$WaitForPid = 17872)
$ErrorActionPreference = 'Stop'
Wait-Process -Id $WaitForPid -ErrorAction SilentlyContinue
$analysisHash = (Get-FileHash -LiteralPath scripts/submission_robustness.py -Algorithm SHA256).Hash.ToLowerInvariant()
if ($analysisHash -ne '99e87cd0b700789cfa222089d48cdcd4b32e43a9bce77baf1a8dca2225d3d9be') { throw 'Reporting source changed while waiting; no silent recomputation' }
& ./.venv/Scripts/python.exe -B -m scripts.submission_robustness --out outputs/arc/submission-final-20261129/robustness --reuse outputs/arc/submission-evidence-20261129/robustness-sensitivities --sizes 8 20 50
if ($LASTEXITCODE -ne 0) { throw 'Saved sensitivity consolidation failed' }
