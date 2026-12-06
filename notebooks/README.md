# Análisis científico reproducible

Instalar `requirements-analysis.txt`. Ejecutar 00 con Run All; 01–09 consultan distintas vistas del mismo paquete y no dependen de estados de celdas ocultos. Cada notebook arranca desde raíz o notebooks/. Los cálculos están en src/reporting/final_analysis.py y final_figures.py.

Entrada compacta versionada: docs/scientific-final/evidence.json y SOURCE_MANIFEST.json. No requiere OSRM, GLIMS ni SQLite para analizar frentes archivados. No basta para recrear geometrías o volver a optimizar: esos recursos se distribuyen separadamente con hashes. 01 documenta el estado de evidencia, pero no sustituye el informe estadístico original ni inventa coeficientes ausentes. 09 no afirma haber generado todas las geometrías web.

00 y 08 regeneran figuras en analysis/FIGURAS_ARTICULO; no resultados oficiales. Los demás leen las tablas derivadas por 00. Ejecutar 00 primero tras un clon limpio; se validará cada notebook en kernel nuevo. SVG/PDF/PNG, sin interpolaciones. Las figuras de semilla101 se seleccionan por regla previa para todos los escenarios, no por resultados favorables.
