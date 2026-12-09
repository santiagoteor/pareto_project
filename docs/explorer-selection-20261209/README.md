# Selección de soluciones — 9 diciembre 2026

Cambio exclusivamente de presentación, reversible y limitado al Explorer.

- Estrategia A/B/C separada del método WS/ε/ambos. A es la referencia económica y B la DP con agrupación y orden fijos: su archivo no aporta un desglose por esos métodos y se muestra «No aplica (A/B)».
- Un único selector de soluciones propias para el mapa sustituye los botones representativos, el selector duplicado y la elección independiente de frente del mapa.
- Lista completa de alternativas disponibles en la vista, identificadas por método y solución; los ejemplos mínimo coste, compromiso y mínimo H se etiquetan en esa lista cuando existen. Solo se muestra una ruta seleccionada.
- Pulsar un punto propio del gráfico sincroniza ruta y selector, también en la capa opcional de dominadas. Las referencias externas mantienen su procedencia y no entran en la lista de soluciones propias.
- Con cero soluciones se desactiva el selector y se oculta la ruta previa. La vista agregada de semillas exige elegir una semilla o pulsar su punto para consultar recorridos.
- Se preservan el reproductor corregido, los tours, objetivos exactos, umbrales, HV y certificados. route-explorer.js no se ha modificado.

Fuentes canónicas: application.template.html, solution-selection.js, publication-view.js, application.css y build.py; index.html se regenera mediante `python -B research-explorer/build.py --reuse-data`.

Validación: 35 comprobaciones en Chrome (A/B/C, WS/ε, conjuntos cero/uno/varios, selección directa y desde lista, rutas, tours, repetición y tamaños de pantalla), comprobación final focalizada y 5 regresiones de conservación/generación. Véanse browser/VALIDATION.json, browser/FINAL_CHECK.json y PRESERVATION.json. No se ejecutó optimización ni se alteraron datos, artículo o archivos sellados.

El cambio permanece en la rama de transferencia existente, con commit local y sin push ni merge. Los archivos E2/E3 previamente en staging quedan fuera del commit.
