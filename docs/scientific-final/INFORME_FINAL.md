# Cierre y consolidación científica — 6 diciembre 2026

## Evidencia preservada

27/27 dominios,135/135 comparaciones A/B/C,9 exactos N8 y18 referencias preliminares. Se conservan todos los resultados originales y snapshots r3/r4/r7, incluidas las130 comparaciones anteriores y cinco finales. Se verificaron los hashes de los artefactos sellados durante la exportación; no se repitió optimización, adquisición OSRM, ajuste estadístico ni certificación geométrica.474.088 son referencias de certificados verificadas en32 bases, no soluciones únicas.

## Productos ejecutados

- Implementación canónica en src/ y consumidor official, con despacho de configuración final al ejecutor que conserva el presupuesto2400 incluyendo inicialización. Las configuraciones históricas siguen identificadas como compatibilidad histórica.
- 27 configuraciones preparadas en configs/final-prepared/; no se ejecutaron campañas nuevas.
- Evidencia compacta sin pérdida en evidence.json.gz, con las fuentes y hashes en SOURCE_MANIFEST.json. Se omiten únicamente duplicaciones de exportación, no testigos.
- 1.080 consultas presupuestarias:1.074 admiten solución, seis C a prima0no tienen solución archivada; se conservan vacías.1074selecciones incluyen métricas físicas archivadas y componentes H separados.
- Tablas A/B/C, comparaciones emparejadas, robustez entre semillas,validación exacta y rendimiento en analysis/.64 figuras en SVG/PDF/PNG. Las figuras descriptivas eligen semilla101para todos los escenarios, no resultados favorables.
- Diez notebooks ejecutados desde kernels nuevos en entorno aislado. NOTEBOOK_VALIDATION.json identifica cada archivo.
- Entorno nuevo Python3.12.2, instalación de requirements científicos y gráficos; pip check sin conflictos. Se fijó contourpy1.3.3para conservar numpy1.26.2.53 tests pasan en exportación aislada, más dos tests de despacho final. Esto no equivale todavía a reproducción por otro investigador o validación Linux.
- Nueva entrada Research Explorer: index.html/final.html; metodología anterior conservada en methodology.html y archivo experimental intacto.135 comparaciones, A/B/C, vistas ponderada/epsilon/unión, exactos N8, presupuestos y recorridos físicos bajo demanda; reproductor existente preservado.
- Propuesta editorial inglesa separada en Scientific-Papers/Paper_Vehicles/03_methodology/chatgpt/paper/final-campaign-20261206. No sustituye el manuscrito original, su autoría ni abstract aprobado.

## Resultados principales

Con prima máxima5%, medianas descriptivas de reducción relativa H frente a A: B5,95%, C9,75%. Son medianas de cambios emparejados, no reducciones causales ni clasificación de modos. No restar estas medianas para obtener el beneficio adicional pareado. La única diferencia bruta desfavorable C–B es de 1,58×10⁻⁹ unidades H: se conserva numéricamente, sin interpretarla como pérdida sustantiva.95/135 vistas método–semilla recuperan todos los vectores exactos N8; este denominador incluye la unión C, que no es un tercer optimizador independiente. Tiempo sumado wall_seconds:37.794,10s(10,50h), no tiempo calendario de campaña ni preparación total.

## Estado y pendientes explícitos

La campaña científica está terminada. La consolidación editorial/de distribución tiene pendientes: revisión de coautores del borrador y vínculo estadístico de metadatos; declaraciones editoriales y derechos; respaldo externo real; distribución del paquete pesado completo y validación Linux. La validación final usa un clon real de ded11af y el entorno nuevo;56tests y10notebooks pasan con acceso al proyecto original prohibido. Los ajustes posteriores son de presentación y tablas auxiliares, no del motor científico. La compilación previa del manuscrito MDPI permanece preservada; no se ha integrado ni compilado la nueva propuesta separada.

No se afirma publicación web hasta verificar un despliegue. No hay un respaldo externo: scripts/package_final_analysis.py prepara una copia local con manifiesto, y scripts/package_official_inputs.py empaqueta entradas sin resultados ni checkpoints. Los SQLite grandes permanecen en su sitio y no se versionan.

Estado Git,PRycomprobación web finales se registran en RELEASE_STATUS.json una vez realizadas. No se eluden revisiones ni protecciones. Leer RESEARCH_CHARTER.md,AGENTS.md y ARC_HANDOVER.md antes de continuar. Nunca reanudar r3–r7para producir estos análisis.


### Subproblemas y evidencia exacta
376/405objetivos epsilon alcanzados en sus búsquedas originales:135/135N8,119/135N20,122/135N50. No se acreditan descubrimientos cruzados. Los135subproblemas N8 igualan el coste admisible exacto a precisión numérica (<4e-15EUR). La recuperación del frente global por epsilon5/45no indica fallo de esos subproblemas restringidos. La mediana del beneficio adicional emparejado CvsBa+5%, normalizado por H_A, es4,27puntos porcentuales.


### Estado remoto y distribución final

Código y materiales publicados en la rama santiago/scientific-consolidation-20261206. La creación de PR falla con403(Resource not accessible by integration); abrir el enlace de RELEASE_STATUS.json y pegar PR_BODY.md. Main sigue b4fba0b; no se ha eludido revisión. PR14y16 son ancestros preservados.

Paquete local final: vehicles-final-analysis-20261206-v2.zip;289archivos, CRC ySHA256de cada miembro verificados (PACKAGE_RECEIPT.json). No es respaldo externo ni contiene los9,10GiBde entrada y32bases originales. La publicación web y la compilación MDPI de la propuesta nueva siguen pendientes; la compilación anterior se conserva como evidencia histórica, no se presenta como el nuevo artículo.

El clon limpio probado es ded11af; los commits posteriores añaden únicamente informes, evidencias auxiliares y ajustes de presentación. No hay modificaciones de rates/,GLIMS,instancias,objetivos,semillas,presupuestos ni reglas científicas. El archivo.editorconfigpreexistente queda sin tocar ysin incorporar.
