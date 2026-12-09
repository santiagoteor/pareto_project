# Corrección puntual de figuras — 8 de diciembre de 2026

- Figura 1 rediseñada en inglés, vectorial (PDF y SVG): datos → objetivos C/H → estrategias → comparación. La flecha A→B conserva agrupaciones y orden; C optimiza agrupaciones, orden y caminos. Verificada a tamaño de lectura en la página 4.
- Figuras C–H y Explorer: guías finas detrás de los puntos, sobre conjuntos no dominados separados por método y semilla. No se conectan dominadas, referencias externas con descubrimientos propios ni duplicados numéricos. Las coordenadas, puntos seleccionables y métricas se conservan. Se retiró el antiguo contorno escalonado combinado.
- Los pies y la explicación interactiva aclaran que las líneas no representan alternativas intermedias factibles. Las coincidencias conservan acceso a sus soluciones y rutas.
- Fuentes canónicas actualizadas. `scripts/export_front_guides.py` reconstruye la procedencia gráfica de las muestras multisemilla desde el archivo existente; `research-explorer/build.py --reuse-data` regenera la interfaz sin recalcular evidencia científica.
- PDF final: `paper/vehicles/main-revised.pdf` (10 páginas). `main.pdf` sigue bloqueado por un visor de Windows y se conserva intacto. El ZIP de Overleaf contiene la compilación revisada bajo `main.pdf`, comprobada byte a byte; los fuentes recompilan normalmente. No hace falta cerrar ningún proceso de investigación.
- Se eliminó únicamente el salto de página forzado antes de Discussion para evitar una página casi vacía. El título del supervisor y el contenido científico se mantienen.
- Verificación: 37 comprobaciones Chrome (rutas, tours, repetición de animación, zoom, exportación, carga local, 1366×768 y 1920×1080), cinco regresiones de preservación, revisión visual del PDF y comprobación de citas/referencias. Sin errores de desbordamiento ni glifos ausentes. Persisten los avisos previos del motor sobre lineno/versiones PDF y un párrafo underfull.
- Datos científicos, límites epsilon, agregados y reproductor manual: hashes idénticos. Sin simulaciones, cambios metodológicos ni publicación remota. El ZIP previo queda en `previous-manuscript.zip`.

## Reproducción editorial

```powershell
.\.venv\Scripts\python.exe -B scripts/export_front_guides.py
.\.venv\Scripts\python.exe -B research-explorer/build.py --reuse-data
.\.venv\Scripts\python.exe -B scripts/publication_review_figures.py
# Convertir SVG a PDF con el entorno PDF ya disponible:
# python scripts/publication_review_vector_pdf.py
$env:PUBLICATION_REPORT_DIR = "$PWD/docs/figure-correction-20261208"
.\.venv\Scripts\python.exe -B scripts/prepare_publication_manuscript.py
# Compilar main.tex con XeLaTeX/BibTeX o Tectonic.
# Con el PDF anterior abierto, usar --outdir docs/figure-correction-20261208/compiled.
.\.venv\Scripts\python.exe -B scripts/package_publication.py --report-dir docs/figure-correction-20261208 --compiled-main paper/vehicles/main-revised.pdf
```
