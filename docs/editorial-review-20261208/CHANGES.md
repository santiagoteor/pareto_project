# Comparación editorial y visual

| Elemento | Versión anterior | Revisión actual |
|---|---|---|
| Título | Enfatizaba directamente el compromiso coste–H | Título exacto aprobado por el supervisor: Integrating Road Safety into Last-Mile Distribution Planning: A Multi-Objective Optimization Approach Using Open Data from Barcelona |
| Pregunta | Presentación muy centrada en descomposición técnica | Integración de información histórica de seguridad vial en última milla y compromisos C–H; A/B/C sigue siendo la contribución experimental central |
| Explorer inicial | Capas y HV expuestos simultáneamente | Archivo C no dominado de la ejecución e inicialización real; capas externas y dominadas desactivadas; HV y procedencia en métricas avanzadas |
| Nombres | Frente empírico del dominio; testigos externos | Frente no dominado conocido; soluciones de referencia, con explicación y procedencia conservadas |
| Límites ε | Valores y líneas originales | Mismos valores y líneas; explicación explícita de máximo H permitido |
| Figura 2 | N20/Ribera/driving con coincidencias difíciles de distinguir | N20/Sant Antoni/walking, ejemplo cartográfico ya designado; paneles A/B/C con ejes comunes, sin superposición de estrategias |
| Figura 3 | Coincidencias poco legibles | Cuadrado exacto, círculo WS y cruz ε anidados en las coordenadas reales, sin jitter |
| Figura 4 | Nueve paneles N50 densos | Tres paneles por tamaño con medianas e IQR ya validados; detalle completo original en el suplemento |
| Manuscrito | 11 páginas; detalle secundario dentro de metodología/resultados | 10 páginas; introducción, discusión y conclusiones orientadas a planificación; suplemento de 2 páginas con detalles y limitaciones de validación |

## Conservación

No se han modificado C, H, datos, tasas, instancias, umbrales, certificaciones, algoritmos ni resultados. Se mantiene la interpretación anual de H, los componentes de corredor/intersección, el coste laboral sin preparación y los límites operativos originales. Las seis ausencias C sin sobrecoste, los 29 objetivos ε no recuperados y los distintos presupuestos de búsqueda siguen explícitos.

La simplificación del Explorer es de presentación: mapas, recorridos, selección individual de tours, reproducción repetida, filtros y exportaciones permanecen. La inicialización no se sustituye por un testigo externo. Los datos de todas las capas y los valores de HV son los mismos.

La versión anterior se conserva en Git y en manuscript-before.zip y explorer-before.zip. BEFORE.json registra su identidad y las entradas protegidas. Los resultados científicos originales permanecen en sus ubicaciones selladas.

## Reproducción editorial

1. `python -B scripts/publication_review_figures.py` genera SVG y PNG desde fuentes archivadas.
2. Ejecutar `scripts/publication_review_vector_pdf.py` con el entorno PDF ya existente produce PDF vectorial.
3. Establecer PUBLICATION_REPORT_DIR en esta carpeta y ejecutar `scripts/prepare_publication_manuscript.py`; publication_editorial.py conserva la revisión en futuras regeneraciones.
4. Compilar main.tex y supplementary.tex con el motor local existente o XeLaTeX/BibTeX.
5. Ejecutar `scripts/review_editorial_pdf.py` con el entorno PDF para renderizar todas las páginas.
6. `python -B scripts/package_publication.py --report-dir docs/editorial-review-20261208` genera el ZIP Overleaf y los recibos de esta revisión.
7. `python -B research-explorer/build.py --reuse-data` regenera solo presentación. La prueba browser_publication.py admite PUBLICATION_BROWSER_OUT para separar sus evidencias.

Estos pasos no ejecutan simulación, optimización, DP, certificación física nueva ni ajuste estadístico.
