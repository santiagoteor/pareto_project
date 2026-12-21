# Auditoría Mario / versión 4 — índice

1. `RESPUESTA_A_MARIO_20261221.md`: respuesta principal, decisiones y material enviable.
2. `AUDITORIA_PROGRAMACION_DINAMICA.md`: estados, recurrencia, dominancia, límites y pruebas.
3. `BIBLIOGRAFIA_2025_2026.md` y `REFERENCIAS_PROPUESTAS.bib`: candidatos verificados, sin editar el artículo.
4. `TABLE_COMPARISON.json`: cotejo de 22 CSV y fuentes exactas.
5. `S25_CROSSCHECK.csv` / `.json`: reproducción secundaria de la tabla S25 mediante frentes ya archivados.
6. `PATH_REJECTIONS_27.csv`, `PATH_REJECTION_DETAILS.json`, `ECONOMIC_REJECTED_EXAMPLES.json`: descartes registrados; ausencias y correspondencias parciales explícitas.
7. `EXPORTS.json`, `R3_DIRECTORY_INVENTORY.json`: paquetes y contenido disponible; ningún paquete grande copiado.
8. `DP_TEST_RESULTS.json`, la validación consolidada de la entrega, `PRESERVATION.json`, `CODE_LOCATIONS.csv`: validación y trazabilidad.
9. `remote/`: copias locales de trabajo de documentos/tablas y JS seleccionados, fijadas al commit de Mario. No es un suplemento alternativo ni un repositorio republicado.

## Reproducción de comprobaciones

Desde la raíz de pareto_project, en el entorno existente:

```powershell
.\cache\handoff-validation-20261208\.venv\Scripts\python.exe -B docs/others/mario-v4-review-20261221/test_dp_audit.py
.\cache\handoff-validation-20261208\.venv\Scripts\python.exe -B docs/others/mario-v4-review-20261221/audit_tables.py
.\cache\handoff-validation-20261208\.venv\Scripts\python.exe -B docs/others/mario-v4-review-20261221/audit_s25.py
```

`audit_rejections.py` recorre catálogos raw almacenados con ijson, sin OSRM. No es necesario repetirlo para revisar los CSV ya obtenidos. `audit_sources.py` requiere red para los documentos públicos y PyMuPDF para los PDF recibidos; calcula hashes y directorios ZIP, no vuelve a ejecutar experimentos. `verify_bibliography.py` conserva también fallos de Crossref; dos entradas BibTeX fueron completadas desde fuentes editoriales verificadas. No regenerarlo sin conservar esas adiciones manuales.

Las pruebas no sustituyen una instalación en el ordenador de Mario ni una validación de navegador del Explorer adaptado. No se editaron el manuscrito, el suplemento v2, la web ni resultados E1/E2/E3. La fase inicial no publicó cambios; la consolidación posterior autoriza commit/push limitados, sin merge.
## Entrega consolidada

Punto de entrada: [LEEME_MARIO](../../../deliverables/mario-v4-scientific-consolidation-20261221/LEEME_MARIO.md). La consolidación posterior está autorizada para publicación en la rama de revisión; las restricciones de no publicación de la fase inicial no describen esa fase posterior. Los archivos remote/, PDF/textos de Mario y metadatos externos completos permanecen locales, fuera del commit.
