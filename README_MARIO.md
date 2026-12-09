# Transferencia de Vehicles / Pareto Project

Fecha de revisión: 8 diciembre 2026. Consultar primero RESEARCH_CHARTER.md y AGENTS.md. Esta entrega no autoriza nuevas campañas. La rama de transferencia es `santiago/handoff-windows-20261208`; no se ha publicado remotamente. Un clon de main no debe presumirse idéntico a esta entrega local.

## Primer día

1. Obtener la copia exacta de esta rama y registrar `git rev-parse HEAD`. No mezclarla con snapshots históricos.
2. Seguir [INSTALL_WINDOWS.md](INSTALL_WINDOWS.md): entorno nuevo, dependencias fijadas y recursos separados. Para tablas/figuras no hacen falta OSRM ni GLIMS.
3. Verificar evidencia compacta y reproducir análisis en una carpeta nueva mediante [REPRODUCIBILITY.md](REPRODUCIBILITY.md).
4. Para ejecución, recibir el ZIP base y los inputs preparados; validar N8 y ejecutar el smoke de instalación. Ver los requisitos que siguen BLOCKED en [VALIDATION_REPORT.md](VALIDATION_REPORT.md).
5. Revisar [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md), especialmente los 29 objetivos epsilon no recuperados. No cambiar resultados ni completar frentes con testigos externos.
6. Solo si se decide expresamente una nueva ejecución, usar un run-id propio y [CAMPAIGNS.md](CAMPAIGNS.md). No reactivar los coordinadores r3–r7.

## Mapa de lectura y código

- `src/arc_routing/`: arquitectura científica vigente (BR-G0, H1 corregido, inicialización común, DP y certificación); `experiments/official_routing.py` delega A/B/C en `campaign_execution.py` para schema scientific-final-v1.
- `src/spatial/`, `src/science/`, `rates/`: soporte histórico/estadístico; no constituyen una invitación a reajustarlo.
- `configs/final-prepared/`: 27 configuraciones con entradas y hashes. `configs/official-routing-A/B/C.json` son casos del antiguo contraste algorítmico, no las estrategias A/B/C de la campaña final.
- `src/reporting/final_analysis.py`, `final_figures.py`, `final_extra_figures.py`: análisis reproducible desde archivos compactos.
- `scripts/publication_editorial.py`, `publication_review_figures.py`, `publication_review_vector_pdf.py`: fuentes de la revisión editorial actual; no ejecutarlas sobre archivos sellados para una mera comprobación.
- `paper/vehicles/`: manuscrito y suplemento MDPI. PDF revisado: `main-revised.pdf`; el antiguo main.pdf se conservó porque estaba abierto en un visor. `paper/vehicles-overleaf.zip` contiene la revisión bajo main.pdf.
- `research-explorer/index.html`: aplicación local. `application.template.html`, `build.py`, `publication-view.js`, `front-guides.template.js` y `route-explorer.js` preservan interactividad. La plantilla/generador son canónicos.
- `docs/scientific-final/`: evidencia final compacta E1. `docs/others/` conserva E2/E3 y revisiones independientes, sin mezclarlas con E1.
- `outputs/`, `cache/`, `research/`, `raw_data/`, `external/`: NO se incluyen normalmente en Git. Su ausencia impide reproducir algunas capas; un clon no equivale al respaldo completo.

Inventarios verificables: [DATA_MANIFEST.md](DATA_MANIFEST.md), [RESULTS_MANIFEST.md](RESULTS_MANIFEST.md) y `docs/handoff-20261208/audit/*.csv`. `SOURCES.csv` enumera las fuentes revisadas, no solo una selección narrativa.

No se afirma reproducción por un investigador independiente hasta que Mario repita la instalación en su PC. El informe separa pruebas realizadas en Windows aislado de dependencias pendientes.

## Copia local exacta sin publicación remota

Recibir estos cuatro archivos desde exports/ del origen: mario-project-source-20261208.zip, reference-inputs-v1.zip, mario-final-prepared-inputs-20261208.zip y mario-glims-helpers-20261208.zip. El recibo exports/MARIO_TRANSFER.json contiene hashes y alcance; no es un respaldo íntegro de todas las campañas históricas.

```powershell
Expand-Archive C:\TRANSFER\mario-project-source-20261208.zip -DestinationPath C:\Vehicles\pareto_project
Set-Location C:\Vehicles\pareto_project
# Continuar con py -3.12 -m venv .venv e INSTALL_WINDOWS.md.
```

El ZIP de código conserva bytes de los archivos versionados y un HANDOFF_SOURCE.json con commit y SHA. No contiene .git, credenciales, entornos, caches ni resultados pesados. Para trabajar con Git, usar el repositorio y la rama cuando se autorice su publicación; esta entrega no se ha subido.
