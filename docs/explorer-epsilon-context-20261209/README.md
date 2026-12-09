# Referencias certificadas en vistas ε escasas — 9 diciembre 2026

## Alcance e inventario
Cambio exclusivamente de presentación, con exportaciones científicas existentes e inmutables. INVENTORY.csv contiene las 45 combinaciones de Sant Antoni: N8/N20/N50, driving/cycling/walking y semillas 101/202/303/404/505. Hay 41 vistas con varios vectores, tres vacías (N50/B10/driving, semillas 101/303/404) y una con un solo vector (misma combinación, semilla 202).

## Comportamiento
En las vistas ε de Sant Antoni con cero o un vector propio no dominado se activa por defecto la capa existente de referencias. Se proyecta únicamente el frente certificado del dominio ya exportado, con dominancia sobre coordenadas completas, excluyendo los físicos encontrados por la búsqueda ε seleccionada y vectores idénticos al propio. Se comprueban caso y referencia congelada, y se exige procedencia de certificación. La compatibilidad científica original procede de publication_results.py: identidad de la base de certificados frente a COMPLETE.cache_domain y comprobación de cada certificado antes de exportar. No se repite certificación.

La capa usa rombos huecos discretos, una línea fina de guía y la leyenda «Referencia certificada, no encontrada por esta ejecución». Se conserva la inicialización real y se destacan los puntos propios. Las referencias no entran en el selector de rutas propias ni en sus resultados o HV. La procedencia y los valores exactos se consultan pulsando el punto. La capa se puede ocultar mediante el control existente; no se añadieron nuevos controles.

Los tres límites ε originales siguen siendo 260.001701688033, 260.65625605336396 y 261.3108104186949 en N50/B10/driving. Su testigo C=63.93985000000002, H=259.34714732270197 satisface los tres; procede de A-cost, semilla 42. No se atribuye a la búsqueda ε de 101, que conserva cero resultados y HV cero.

## Validación
- 53 comprobaciones de Chrome: cuatro vistas escasas, casos N8/N20/N50 con varios puntos, testigo exacto, umbrales, no dominancia, aislamiento de procedencias, HV propio invariante al ocultar referencias, detalles exactos, animación y mensajes con fixtures de archivo vacío/incompatible.
- 5 regresiones de conservación y regeneración correctas; git diff --check correcto.
- PRESERVATION.json demuestra hashes idénticos para los 45 archivos de selección B10, nueve archivos de dominio, reproductor, evidencia científica y PDF.
- Capturas comparativas en browser/*-before.png y *-after.png. «Before» desactiva la capa y «after» la activa sobre los mismos objetivos, sin recrear experimentos.

## Rendimiento medido, no estimado
En esta comprobación local las cuatro vistas N50/driving tardaron aproximadamente 0.11–0.33 s desde el cambio hasta el gráfico disponible. Se dibujan como máximo cinco referencias. N20/walking y N50/walking (sin carga automática de referencias) tardaron 6.84 y 7.77 s al cargar sus geometrías archivadas. Al final de la secuencia el heap JS usado fue aproximadamente 553 MiB; corresponde a toda la sesión y sus archivos de rutas, no al coste aislado de esta capa. No se ha refactorizado la carga de geometrías.

## Reproducción
Desde la raíz: `.\.venv\Scripts\python.exe -B docs/explorer-epsilon-context-20261209/inventory.py` reproduce el inventario leyendo archivos existentes. `python -B research-explorer/build.py --reuse-data` regenera la presentación. Las comprobaciones Chrome están en research-explorer/tests/browser_epsilon_references.py; PUBLICATION_BROWSER_OUT permite dirigir las capturas a una carpeta separada.

No se modificaron tasas, algoritmos, métodos de búsqueda, resultados sellados, artículo ni datos exportados. No hubo simulaciones, OSRM, push ni merge. Los cambios se guardan en un commit local y los archivos ajenos previamente en staging permanecen excluidos.
