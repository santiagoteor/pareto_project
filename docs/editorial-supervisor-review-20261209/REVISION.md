# Revisión editorial limitada — 9 diciembre 2026

## Entrega
PDF revisado: `paper/vehicles/main-supervisor-review.pdf`, 12 páginas. Fuentes en `paper/vehicles/`. No se sobrescribió ningún PDF anterior.

## Archivos y cambios
- `main.tex`: referencias suplementarias provisionales mediante una macro central.
- `sections/01.tex`: pregunta y vacío aplicado más explícitos, reduciendo repeticiones.
- `sections/02.tex`: antecedentes críticos de última milla, decisiones logísticas/caminos, multiobjetivo e información histórica; bibliografía existente, incluida R44.
- `sections/03.tex`: referencias específicas a construcción estadística y tablas de parámetros.
- `sections/04.tex`: separación OSRM/OSM, adquisición del catálogo, optimizador y evaluación definitiva H.
- `sections/05.tex`: nueve referencias exactas N8 frente a 18 preliminares, semillas, límites originales y presupuesto por método.
- `sections/06.tex`: tabla compacta N8/N20/N50 al 5 %, interpretación descriptiva, distinción entre archivos físicos y frentes estrictamente no dominados; referencias de admisibilidad y comparaciones emparejadas; menos protagonismo computacional.
- `sections/08.tex`: referencias específicas a validación y limitaciones.
- `supplementary/statistical-and-validation-notes.tex`: detalle de contabilidad computacional trasladado desde el texto principal. Suplemento ampliado externo intacto.

## Bibliografía
R27 ya existía: Luxen y Vetter (2011), *Real-time routing with OpenStreetMap data*, ACM SIGSPATIAL, pp. 513–516, DOI 10.1145/2093973.2094062. Metadatos comprobados en https://dblp.org/rec/conf/gis/LuxenV11.html . No se duplicó la entrada ni se atribuyeron al artículo los perfiles particulares del proyecto.
Se consultaron también el resumen editorial de Ben Ticha et al. (2017), https://doi.org/10.1016/j.cor.2017.06.024 , y el resumen accesible de Garaix et al., https://www.sintef.no/globalassets/project/vip08/abstractvipfeillet.pdf . No se afirma una nueva lectura íntegra de esos trabajos. La bibliografía no se modificó.

## Referencias suplementarias provisionales
Las secciones S1–S9 y Figura S1 existen en el PDF ampliado local, pero el paquete definitivo no está integrado. Todas las menciones nuevas mediante `\suppref` imprimen `(provisional)`.
- S2: instancias y elegibilidad.
- S3: construcción de H y estadística.
- S4: adquisición/evaluación y método; S4–S5: límites ε.
- S5: admisibilidad original y procedencia de testigos.
- S6: comparaciones emparejadas y presupuestos.
- S7/Figura S1: detalle N50 por barrio y modo.
- S8: inicialización y esfuerzo computacional.
- S9: convenciones de archivo, precisión y limitaciones; también referencia S3/S9 en Limitations.
Al integrar el ZIP definitivo, confirmar la correspondencia final y retirar la marca provisional cambiando la macro central. Los CSV citados existen. Los datos por tamaño proceden de `docs/scientific-final/analysis/TABLAS_ARTICULO/BY_SIZE.csv`, sin repetir el análisis. Revisar la inclusión de esta tabla y de `RESULTADOS_PRESUPUESTOS.csv` en el suplemento definitivo; no se han añadido ni modificado copias ahora.

## Verificación
Tectonic existente, sin instalaciones. Sin errores LaTeX, citas indefinidas, referencias cruzadas indefinidas ni cajas desbordadas. Persisten un párrafo underfull y advertencias previas de lineno/versión PDF de las figuras; no se observa pérdida de texto. Revisadas las 12 páginas en vista conjunta y la tabla nueva a tamaño de lectura.
Título y frontmatter idénticos. Cifras 5,95 %, 9,75 % y 4,27 puntos porcentuales conservadas; no se restaron medianas para obtener el efecto emparejado. Los 29 testigos externos no se atribuyen a éxitos ε originales. Se conservan las cinco semillas y el máximo de 2.400 planes distintos por método, incluida inicialización.
Hashes de evidencia, manifiesto del análisis y archivos finales E1 sin cambios. No hubo optimizaciones, consultas OSRM, cambios de datos, E2/E3, web ni resultados. No se ha resuelto por edición ninguna cuestión científica pendiente de compatibilidad entre runtimes.

Esta entrega se publica únicamente en una rama de revisión autorizada, sin merge. Los cambios staged de otras tareas quedan excluidos del commit editorial. Compilaciones intermedias, cachés, copias temporales y resultados protegidos no se incluyen.
