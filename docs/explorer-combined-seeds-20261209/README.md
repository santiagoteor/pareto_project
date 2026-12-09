# Frente combinado de cinco semillas — 9 diciembre 2026

## Uso
Abrir `research-explorer/index.html`. En «Vista», elegir **Semilla individual** o **Cinco semillas combinadas**. Estrategia A/B/C y método WS/ε/ambos siguen siendo controles separados. En modo combinado se bloquea el selector de ejecución individual; conserva su valor para volver a la vista individual y para identificar la inicialización visible.

La gráfica combinada reúne solamente resultados archivados de 101, 202, 303, 404 y 505 del mismo dominio, estrategia y método. La proyección es estrictamente no dominada con coordenadas originales, antes de cualquier formato visual. Un vector puede conservar varias soluciones físicas y procedencias. Al pulsarlo se cargan sus alternativas coincidentes en el selector único; cada ruta procede de su archivo y semilla reales. El mapa y la animación mantienen una sola ejecución de geometrías en memoria. No se generaron caminos nuevos.

Se distinguen los físicos propios, los físicos/vectores del frente combinado y las referencias externas compatibles visibles. La semilla 42 no se añade a los resultados de las cinco semillas. Una solución previamente certificada en 42 solo puede aparecer como resultado propio si consta también realmente en el archivo de una de las cinco ejecuciones; se conserva entonces esa procedencia de descubrimiento archivada.

Las referencias preliminares y otras referencias del dominio permanecen en la capa separada **Referencias certificadas**. No alteran los contadores propios ni sus métricas. Los tres ε originales se conservan; el selector de subproblema individual se oculta en el combinado, que reúne los resultados admisibles archivados de los tres subproblemas. La inicialización que se puede superponer se identifica expresamente con su semilla individual: no se presenta como inicialización de una nueva búsqueda combinada.

## Identidad y procedencia
Se comprobó la identidad completa de las 135 ejecuciones: una identidad por cada uno de los 27 dominios. Los nuevos recursos conservan el objeto completo del dominio y su digest por ejecución y almacén de certificados: instancia, catálogo, partición, tasas, grupos, índice, reglas, modalidad, años, evaluador, fuentes económicas y dependencia GLIMS. El navegador compara también los objetos completos; un identificador igual con una restricción distinta se rechaza. Si falta identidad o hay discrepancias se bloquea la mezcla con diagnóstico explícito.

El exportador lee COMPLETE y verifica los hashes de los frentes originales; comprueba metadatos y pertenencia a los almacenes SQLite en modo lectura. No calcula C/H ni certifica de nuevo. Cada punto conserva estrategia, método, semilla, archivo y estado de certificación archivada. Las referencias externas verifican la identidad real del almacén, no solo el nombre N/barrio/modo o la referencia HV. Antecedente local: docs/explorer-seed-compatibility-20261209/INFORME.md; el nuevo exportador comprueba por sí mismo los manifiestos y metadatos, sin depender de ejecutar aquella auditoría.

## Métricas
En semilla individual se conserva el cálculo previo del HV propio y de la inicialización, sin referencias externas. En modo combinado se muestran separadamente los **HV históricos archivados de cada semilla**, leídos de INDIVIDUAL_FRONTS.csv. No se calcula ni se atribuye un nuevo HV combinado. Las líneas son guías visuales entre alternativas discretas; no interpolan soluciones factibles. Las cifras se presentan con dos decimales y se conservan completas en detalles y datos.

## Caso prioritario N50/B10/driving
- Semilla 101, ε: 0 resultados propios; sus métricas permanecen en cero.
- Cinco semillas, ε: 5 físicos distintos y 5 vectores no dominados.
- Cinco semillas, WS: 7 vectores no dominados.
- Cinco semillas, ambos: 8 vectores no dominados.
- A y B combinados: un vector por estrategia en este dominio.

Son descripciones de archivos existentes, no nuevas búsquedas ni pruebas de optimalidad global. Las referencias de origen 42 mantienen su capa y no sirven para rellenar retrospectivamente el resultado de 101.

## Recursos y rendimiento
`reporting/seed-identities/` contiene identidades/contadores y métricas; `seed-fronts/` contiene un representante real por vector exacto; `seed-details/` conserva todas sus soluciones físicas y procedencias y se carga únicamente bajo demanda. Los originales de reporting/publication/ y final/ no se modificaron.

Los resúmenes comprimidos por dominio no superan aproximadamente 0,70 MB y los archivos de alternativas coincidentes no superan 87 kB. El conjunto derivado completo ocupa aproximadamente 38 MiB en disco, repartido entre todos los dominios; no se carga completo al abrir la página. EXPORT.json registra tamaños y recuentos por dominio. El cambio de vista N50/driving se midió en la sesión local; el valor final está en browser/VALIDATION.json y no es una comparación científica de tiempos de optimización. Se verifican asimismo N20/walking con numerosos alias, N50/walking y carga directa file://.

## Verificación
- 3 pruebas de portfolios: 27 identidades × cinco semillas; frentes estrictos por grupo; todas las soluciones coincidentes y sus valores originales, sin pérdida ni atribución de 42.
- 5 pruebas de conservación/regeneración del Explorer.
- Pruebas Chrome en browser/VALIDATION.json: ceros, un punto, varios puntos; A/B/C, WS/ε/ambos; rechazo de identidades distintas, incluidas restricciones distintas conservando el digest declarado; rutas de sus semillas, animación, carga diferida de alias, tamaños 1366 y 1920 y apertura local.
- Capturas comparativas: browser/N50-driving-individual.png y browser/N50-driving-combined.png.
- PRESERVATION.json verifica sin cambios el resultado científico consolidado, PDF, reproductor y agregados originales.

## Reproducción de presentación
Desde la raíz, con el entorno ya disponible:

```powershell
python -B scripts/export_seed_sets.py
python -B research-explorer/build.py --reuse-data
python -B -m unittest discover -s research-explorer/tests -p test_seed_sets.py
python -B -m unittest discover -s research-explorer/tests -p test_consolidation.py
$env:PUBLICATION_BROWSER_OUT = "$PWD/docs/explorer-combined-seeds-20261209/browser"
python -B research-explorer/tests/browser_combined_seeds.py
```

La regeneración exige los archivos científicos y almacenes archivados accesibles en las rutas documentadas; abrir el Explorer no requiere Python, SQLite, GLIMS ni OSRM. No se ejecutan optimizadores ni certificadores mediante estos comandos.

## Rechazos conservadores pendientes de trazabilidad
La comprobación completa impide superponer como referencia exacta actual cinco archivos con otra identidad de runtime: N8/B04/cycling, N8/B04/driving, N8/B08/cycling, N8/B08/driving y N8/B10/cycling. Sus archivos originales se conservan; no se ha inferido equivalencia de runtimes por proximidad de objetivos. Para recuperarlos en esa capa habría que aportar su equivalencia/procedencia aprobada, no ejecutar nuevas búsquedas automáticamente. Las referencias exactas cuya identidad sí coincide siguen disponibles.

El antiguo recurso resumido del piloto cooperativo no aporta identidad completa; el control conserva un diagnóstico de rechazo en vez de mezclarlo sin verificar. Sus resultados y el archivo experimental siguen intactos. Esta entrega no adopta cambios científicos ni declara inválidos esos resultados anteriores.

No se modificaron experimentos, objetivos, tasas, artículo, algoritmos, certificados, límites ε ni resultados sellados. Solo commit local; sin push ni merge. Los cambios ajenos previamente en staging permanecen excluidos.
