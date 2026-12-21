# Auditoría de la programación dinámica — 21 diciembre 2026

## Alcance y conclusión

La implementación inspeccionada evalúa un **plan logístico fijo**: agrupaciones y órdenes ya dados, elección de caminos variables. No es un algoritmo exacto para la búsqueda heurística de planes ni para toda la red vial. La recurrencia y la dominancia son justificables bajo las condiciones indicadas abajo. Las pruebas pequeñas contrastan la implementación real con enumeración; no sustituyen una demostración de todas las reglas geométricas o todos los dominios.

No se ha cambiado código científico, ejecutado OSRM, ajustado modelos, certificado rutas reales ni reoptimizado E1/E2/E3.

## Fuentes exactas

- `src/arc_routing/path_dp.py`: `Label`, `resource_dominates`, `objective_front`, `FixedPlanDP.fixed_tour`, `plan_front`, `select`.
- `src/arc_routing/combined_history.py`: `freeze`, `thaw`, `VisitCost`, `CombinedFixedPlanDP`.
- `src/arc_routing/catalogue.py`: `continuation_valid`, `last_moving`, `tour_continuations_valid`.
- `src/arc_routing/intersection_visits.py`: resúmenes componibles y evaluación de episodios.
- `src/arc_routing/certification.py`: validación independiente; no sustituida por estas pruebas.
- Kernels congelados examinados: `research/runtime-snapshots/scientific-final-20261205-unified-r3/`, `scientific-final-20261205-b04-recovery/`, `scientific-final-20261205-pending-recovery-r4/`, `scientific-final-20261206-logical-od-recovery-r7/`.
- El kernel activo no es byte-idéntico a todos los históricos. El ensayo carga por separado `catalogue.py`, `path_dp.py` y `combined_history.py` de cada snapshot; no atribuye retroactivamente r7 a todos los resultados E1.

## Estado, transición y recursos

Para un tour fijo r=(0,v1,…,vk,0), una etiqueta guarda coste C, indicador H ya devengado, duración t, secuencia de caminos, orden, partes y estado de frontera. La capa j fija qué clientes se han servido. Su carga es la suma de demandas del orden fijo: se comprueba antes de propagar; no necesita variar entre etiquetas.

El estado de continuación es `(último camino no estacionario, frontera de episodios)`, no solamente el cliente actual. La frontera serializa origen, interior/exterior, incertidumbre, pendiente, entrada/salida, pares de brazos, espera, posición y, cuando corresponde, información de circulación/retorno parcial. La contribución del cruce puede cerrarse al salir o al terminar el tour. Se conserva el último camino con movimiento al pasar entre clientes coincidentes; un servicio estacionario no crea desplazamiento ni visita artificial.

Sea z ese estado, p un camino del catálogo para la siguiente transición y δ(z,p) el peaje nodal que se cierra al extenderlo:

L(j+1,z') = ND_(C,H,t) { (C+c(p), H+h_corr(p)+δ(z,p), t+τ(p)) : (C,H,t)∈L(j,z), p compatible, z'=Φ(z,p), t+τ(p)≤Tmax }.

La inicialización incorpora preparación y servicio en duración; el coste inicial factura servicio, no preparación. `travel_cost_eur` añade distancia y trabajo de desplazamiento. Al cierre se agrega `VisitCost.finish`; si se exigen visitas completas, una visita pendiente rechaza el tour, no se imputa cero. Los parámetros de origen son explícitos: en preparación definitiva se usa `exclude_origin=False`.

## Dominancia segura y alcance de la prueba

Una etiqueta a elimina b solo dentro de un mismo estado de continuación cuando Ca≤Cb, Ha≤Hb y ta≤tb, con alguna desigualdad estricta. También se conserva un solo testigo de una terna idéntica dentro del mismo estado.

La eliminación es segura si:

1. Ambas etiquetas están en la misma capa del mismo orden y tienen el mismo conjunto de extensiones futuras.
2. El último camino con movimiento determina toda la compatibilidad física futura relevante.
3. La frontera de episodios contiene toda la información necesaria para calcular futuras visitas y su admisibilidad.
4. Los incrementos de C, H y duración dependen solo de la extensión y el estado conservado, no de información de la historia eliminada.
5. No hay recursos omitidos, horarios dependientes del tiempo, límites de flota o acoplamientos entre tours.

Con estas condiciones, toda continuación factible de b puede copiarse desde a con objetivos y duración no mayores. Inducción sobre capas: cada prefijo factible está representado o dominado por un representante con las mismas posibilidades de continuación. Al cerrar el tour, se obtienen sus vectores no dominados, dentro del catálogo y reglas fijados. La suficiencia geométrica universal de los resúmenes no queda demostrada por una batería finita: se apoya en el diseño de composición y sus pruebas independientes, y debe exponerse como condición del argumento, no como propiedad de cualquier red.

### Varios tours

`plan_front` suma los frentes por producto cartesiano y aplica ND en (C,H): F(S)=ND(F(r1)⊕…⊕F(rm)). Cada tour ya cumple capacidad y duración. No existe un límite de duración total de la flota; por ello eliminar etiquetas por C/H al combinar tours es correcto. Si se añadiera ese recurso global, esta poda dejaría de estar justificada sin ampliar el estado. Las reducciones por lotes de 4096 elementos aplican ND exacta, no truncado por tamaño.

### Continuidad, empates y precisión

- La compatibilidad se verifica antes de extender. El estado incluye el último camino con movimiento y la frontera; no basta con extremos coincidentes.
- `CombinedFixedPlanDP.insert` separa fronteras incluso al agregar la última capa. Tras cerrar el tour, no hay futuro compartido con el siguiente tour.
- La dominancia y la deduplicación de objetivos usan los float completos; no el formato visual de dos decimales. No usan una tolerancia positiva para declarar un recurso no peor.
- La duración admite el margen implementado de 1e-8 minutos. La selección ε también usa 1e-8 en H. Son reglas numéricas diferentes de la dominancia, que deben declararse si se describe la implementación al detalle.
- Se comprimen testigos físicamente diferentes con objetivos/recursos equivalentes; la garantía concierne a vectores, no a enumerar todas las geometrías empatadas.
- Las salvaguardas de tiempo/etiquetas lanzan errores de evaluación incompleta, no devuelven un frente truncado como exacto. Los cambios r4 separaron contadores acumulados y protección por evaluación; no cambiaron la recurrencia.
- IEEE-754 no es aritmética real exacta: una primera comparación con coeficientes aleatorios detectó diferencias de asociación de sumas del orden de 1.8e-15 y duplicados numéricos casi coincidentes. Se documenta, no se interpreta como una pérdida material de H ni se cambia E1. Las pruebas combinatorias usan después coeficientes sintéticos exactamente representables; la comparación adicional tolera 1e-12 exclusivamente en el test.

## Pruebas ejecutadas

`test_dp_audit.py`, ejecución final: 2 pruebas, OK, aproximadamente 0.94 s de cuerpo de pruebas. Incluye 24 comparaciones de frentes contra enumeración exhaustiva: cuatro kernels × tres situaciones de capacidad/duración × dos políticas de origen. Además comprueba etiquetas con intercambio coste/duración y reutiliza pruebas de composición en todas las particiones de un episodio, reentradas/origen, fronteras diferentes con el mismo último camino y tasas ausentes/nulas. `DP_TEST_RESULTS.json` conserva el detalle.

Las pruebas son sintéticas y no representan simulaciones del artículo. No se hicieron nuevas certificaciones físicas. La auditoría no demuestra por muestreo exactitud global, ni recalcula los nueve dominios exactos.

Desde la raíz del proyecto:

```powershell
.\cache\handoff-validation-20261208\.venv\Scripts\python.exe -B docs/others/mario-v4-review-20261221/test_dp_audit.py
```

## Texto propuesto para el suplemento — no integrado

For a fixed customer grouping and visit order, path selection is solved by a layered label dynamic program over the acquired directed path catalogue. Labels retain operating cost, historical involvement, elapsed tour duration, the last nonstationary path and the intersection-episode boundary state. Dominance is applied only between labels with identical continuation states and no greater cost, involvement or duration. Under state-sufficient, additive extension rules, every feasible extension of a dominated label is reproducible from its dominating label; induction over the fixed sequence therefore preserves all nondominated objective vectors. Complete tour fronts are combined by nondominated Minkowski sums because operational limits apply to individual tours rather than fleet-wide summed duration. This guarantee is conditional on the catalogue and evaluation rules; it does not establish optimal customer plans or completeness over the road network.

## Recomendación

Puede enviarse a Mario la recurrencia, las condiciones de dominancia y las pruebas. Mantener tres garantías separadas: (i) evaluación condicional de un plan fijo, (ii) búsqueda heurística no exacta de planes, (iii) catálogo finito no exhaustivo de caminos. No presentar una cita bibliográfica como demostración de la implementación propia. Revisar humanamente la suficiencia del estado y la redacción sobre precisión numérica antes de incorporar una afirmación matemática definitiva.