# Resultados, referencias y archivos sellados

E1 oficial:27dominios y135comparaciones A/B/C (N8/N20/N50 × B10/B04/B08 × driving/cycling/walking ×5semillas).9exactos N8 y18referencias preliminares N20/N50. Semillas101/202/303/404/505; preliminares42. No mezclar los pilotos históricos de153soluciones,13añadidas,182armonizadas o las primeras campañas de índices parciales con este indicador combinado.

## Fuente autoritativa por resultado

- docs/scientific-final/SOURCE_MANIFEST.json:6089referencias de archivos, SHA y tamaño.
- evidence.json.gz: frentes, objetivos, reportes y referencias; comprimido sin pérdida. No sustituye geometrías/certificados completos.
- docs/others/scientific-campaign-final/logical-od-recovery-20261206/CONSOLIDATED_COMPLETION.json: combina r3,r4,r7 sin repetir130resultados válidos. FINAL_STATUS, FINAL_CERTIFICATE_AUDIT y FINAL_RESULTS_135 documentan cierre.
- outputs/arc/scientific-final-20261205-unified-r3/, ...pending-recovery-r4/ y ...logical-od-recovery-r7/: ubicaciones originales de dominios/celdas. No asumir una única carpeta raíz para toda E1.
- cache/arc/scientific-final/certificates/:32bases registradas,15.595.675.648bytes según DISTRIBUTION_REQUIREMENTS. `cache` contiene aquí evidencia indispensable, no solo temporales eliminables. No copiar únicamente COMPLETE.json y eliminar SQLite.
- research/runtime-snapshots/ y snapshots originales registrados por cada ejecución: identidad histórica; nunca importar el código vivo actual para fingir replay binario de un runtime anterior.

Inventarios nuevos: audit/SEALED_SOURCES.csv, DOMAINS.csv, CERTIFICATE_DATABASES.csv y CAMPAIGN_DIRECTORIES.csv bajo docs/handoff-20261208/. Este último inventaría directorios históricos, no declara que todos estén terminados o sean científicamente compatibles.

## Fuentes de análisis/publicación

src/reporting/final_analysis.py y final_figures.py generan tablas y64figuras desde evidencia compacta. `scripts/publication_results.py` y exportadores del Explorer leen también procedencias/SQLite: no ejecutarlos en un clon incompleto ni sobre las salidas oficiales para una comprobación.

`paper/vehicles/` contiene LaTeX modular, referencias, figuras vectoriales, suplemento y CSV auxiliares. `scripts/publication_editorial.py` mantiene el texto de la revisión; el título aprobado no se cambia. Figuras de la última revisión: docs/editorial-review-20261208/figures/ y paper/vehicles/figures/. Un SHA de figura regenerada puede variar por metadatos, sin modificación científica.

E2 y E3 están separados en outputs/e2-epsilon-robustness-20261207, outputs/e3-bidirectional-design-20261207 y docs/others equivalentes. Su inicialización heredada/descubrimientos no se atribuyen a E1. Conservar archivos sellados, informes nulos y bloqueos.

El paquete de análisis preparado por scripts/package_final_analysis.py no es un respaldo de todas las bases ni todo research/. La entrega completa debe inventariar/copiar adicionalmente los artefactos pesados y verificar sus hashes en destino; no se ha demostrado una copia externa íntegra en este handoff.
