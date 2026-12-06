# Integraci?n final ? 4 diciembre 2026

INFORME_FINAL.md resume arquitectura, evidencia, l?mites y estado. CHECKS.md contiene la matriz de comprobaciones. FUNCTION_EQUIVALENCE.json conserva la equivalencia AST. BENCHMARK_REUSE.json es la medida acotada de reutilizaci?n; los otros benchmarks son pruebas preliminares. PROGRESS.json e INTEGRATION.json identifican ejecuci?n y pendientes. El ZIP/SQLite son auxiliares locales ignorados, no c?digo ni resultados oficiales.

Entrada oficial y clon limpio: ../../OFFICIAL_ROUTING.md. No se requiere ning?n m?dulo de esta carpeta para ejecutar la implementaci?n.

Reproducir el benchmark acotado en otra carpeta vac?a (no repetir el archivo validado):

```powershell
$env:PYTHONHASHSEED='101'
$env:PYTHONPATH=(Get-Location).Path
python -B docs/others/final-integration-20261204/benchmark_reuse.py --output E:\TEMP\nuevo-benchmark
```

No es una campa?a de b?squeda. El ?mbito y l?mites de cada medida est?n en el JSON.
