# Cierre de presentaci?n B ? 8 diciembre 2026

## Completado
- A: Figura 2 aplica la proyecci?n estrictamente no dominada sobre los objetivos finales archivados de B, sin redondear para decidir dominancia. N20/B10/walking/101: 203 referencias originales / 202 vectores exactos; vista de 198 referencias / 197 vectores. Todas las alternativas y certificados originales se conservan.
- B: misma proyecci?n en el Explorer, identificada por dominio y semilla a partir del archivo completo. Las alternativas dominadas permanecen accesibles mediante la capa opcional. Se conservan mapas, selecci?n de tours y animaci?n.
- C: C y H se muestran con dos decimales en ejes, tablas principales y resumen de selecci?n. El detalle conserva los valores exactos archivados. Los l?mites epsilon se dibujan en sus coordenadas originales; la etiqueta abreviada incluye el valor exacto al pasar el cursor. Sin cambios en datos, c?lculos, restricciones, certificados o m?tricas HV.
- D: PDF recompilado (10 p?ginas), Figura 2 inspeccionada visualmente en p?gina 6, sin colisi?n de etiquetas. T?tulo del supervisor conservado. ZIP Overleaf actualizado con las fuentes y el nuevo PDF.

## Entregables
- PDF: paper/vehicles/main-B-nondominated.pdf. Se usa un nombre nuevo para preservar los PDF anteriores abiertos en el visor.
- ZIP: paper/vehicles-overleaf.zip (contiene el nuevo PDF como main.pdf).
- Explorer: research-explorer/index.html, apertura local directa.
- Fuentes reproducibles: scripts/publication_review_figures.py, scripts/export_front_guides.py, research-explorer/front-guides.template.js y componentes JS compartidos.

## Validaci?n
- 44 comprobaciones de navegador correctas, incluidos caso B afectado, casos N8/N50, rutas, tours, animaci?n repetida, zoom y exportaci?n; evidencia en browser/VALIDATION.json.
- 5 regresiones de conservaci?n y regeneraci?n correctas. Tras normalizar finales de l?nea hubo una primera discrepancia del hash del recurso generado; la regeneraci?n actualiz? ese identificador y la repetici?n pas? ?ntegra. No se modific? ning?n dato cient?fico.
- PRESERVATION.json verifica hashes id?nticos de evidence.json, EPSILON_ORIGINAL.csv, aggregates.json y route-explorer.js.
- BUILD_VALIDATION.json y OVERLEAF_MANIFEST.json registran compilaci?n e integridad del paquete.
- Persisten avisos anteriores de la plantilla (lineno/codificaci?n, versi?n PDF y un p?rrafo underfull), sin referencias indefinidas, caracteres ausentes ni desbordamientos detectados.

## Preservaci?n y alcance
No hubo simulaciones, cambios metodol?gicos ni cambios en src/, rates/, experimentos, resultados sellados o configuraciones cient?ficas. Las copias anteriores del PDF y ZIP permanecen en esta carpeta local (previous.pdf y previous-overleaf.zip). Los 19 archivos E2/E3 previamente en staging quedan fuera de este commit. No hay push ni merge. No quedan tareas A?D pendientes.
