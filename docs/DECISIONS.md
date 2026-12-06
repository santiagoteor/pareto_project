# Registro de decisiones metodológicas

Registro único y acumulativo de `Paper_Vehicles/03_methodology/chatgpt/experiment/`.
Fecha de incorporación inicial: **2026-11-17**. Responsable de las aprobaciones científicas: investigador.

Las DEC-001–DEC-004 proceden de la instrucción explícita del investigador que solicita este registro. Las TEC se recuperan de los archivos citados, sin atribuirles aprobación científica definitiva. La fecha de incorporación no es la fecha original de implementación. Autorizar un piloto o una ejecución exploratoria no equivale a validar su metodología para el artículo; tampoco superar pruebas técnicas.

## Decisiones científicas aprobadas

### DEC-001 — Variable científica de interés

- **Estado: APROBADA.** Fuente: instrucción del investigador, incorporada el 2026-11-17.
- **Decisión:** el objetivo original es minimizar la probabilidad de que el repartidor **o su vehículo participe en un accidente durante la distribución urbana**, independientemente de que existan lesiones.
- **Distinción:** participación en accidentes y gravedad de sus consecuencias son variables diferentes. La gravedad no forma parte del objetivo principal; puede estudiarse por separado.
- **Justificación documentada:** definición y aclaración explícitas del investigador; no se añade una justificación empírica retrospectiva.
- **Alternativa excluida del objetivo principal:** sustituir participación por gravedad o por probabilidad de lesión. No se declara descartado el estudio secundario de consecuencias.
- **Consecuencia:** describir el objetivo científico en términos de participación. Las referencias anteriores a lesiones en documentos/resultados históricos no redefinen la decisión vigente y no se reescriben en esta tarea.
- **Límite:** esta variable científica no es directamente estimada por los recuentos ni por los proxies actualmente calculados (DEC-002 y DEC-003).

### DEC-002 — Indicador operativo de seguridad vial

- **Estado: APROBADA.** Fuente: instrucción del investigador, incorporada el 2026-11-17.
- **Decisión:** utilizar un índice de siniestralidad histórica diferenciado por modalidad como aproximación al objetivo científico.
- **Justificación documentada:** elección explícita del investigador como aproximación operativa; no se presume una validación estadística o causal ya realizada.
- **Límite obligatorio:** el índice **no representa una probabilidad de accidente**. El proxy parcial existente no es una medida validada del recorrido completo.
- **PENDIENTE:** fórmula definitiva y agregación de corredores e intersecciones; aprobación de los supuestos y criterios con los que se compararían recorridos completos.
- **Alternativas no adoptadas:** presentar el proxy parcial como probabilidad; sumar automáticamente componentes lineales y nodales. No se afirma que se haya elegido entre todas las formulaciones posibles.
- **Consecuencia:** está aprobada la familia de aproximación histórica por modalidad, no una fórmula concreta ni una frontera coste–riesgo definitiva. Mantener diferenciados los componentes mientras no se apruebe su formulación.
- **Trazabilidad técnica actual:** TEC-006–TEC-009; [evaluador contextual](src/context_history.py) y [comparaciones por grupo](src/group_comparisons.py).

### DEC-003 — Exposición al tráfico

- **Estado: APROBADA.** Fuente: instrucción del investigador, incorporada el 2026-11-17.
- **Decisión:** no incorporar por ahora intensidades de tráfico ni denominadores de exposición.
- **Justificación declarada por el investigador:** no ha encontrado datos suficientemente completos, homogéneos y comparables por vía y modalidad, especialmente para bicicletas y peatones. Se registra su justificación; esta tarea no realiza una búsqueda nueva para verificarla.
- **Alternativa no adoptada por ahora:** incorporar esos denominadores o inventar exposición modal para suplir su ausencia.
- **Consecuencia:** no inferir probabilidades, tasas de riesgo individual ni relaciones causales a partir de recuentos históricos. Normalizar por longitud de calle y periodo no produce una tasa por vehículo-km o persona-km.
- **Límite:** el índice describe historia territorial/participación, sin calibración de exposición. La ausencia de exposición queda como limitación reconocida, no como una tarea obligatoria que contradiga esta aprobación.
- **Revisión posible:** si aparecen datos adecuados, registrar propuesta y aprobación explícita antes de incorporarlos; conservar esta justificación original y los resultados de la etapa sin exposición.

### DEC-004 — Trazabilidad metodológica

- **Estado: APROBADA.** Fuente: instrucción del investigador, incorporada el 2026-11-17.
- **Decisión:** mantener este registro único y acumulativo de decisiones metodológicas.
- **Contenido requerido:** justificación, alternativas descartadas cuando consten, limitaciones y consecuencias para la formulación científica; referencias a la implementación/evidencia y estado de aprobación.
- **Justificación documentada:** mandato explícito de trazabilidad del investigador. No se atribuye a una norma o referencia no aportada.
- **Consecuencia:** separar decisiones científicas aprobadas, propuestas pendientes y elecciones técnicas implementadas. No crear registros metodológicos paralelos innecesarios ni convertir documentación de código en aprobación científica.
- **Cambio futuro:** actualizar los registros afectados conservando el contenido/justificación anteriores y una entrada de cambio con fecha, fuente, alcance y aprobación. No reutilizar IDs ni borrar silenciosamente decisiones sustituidas.
- **Integración:** [skill local existente](.agents/skills/barcelona-historical-pilot/SKILL.md); alcance exclusivo del experimento, sin modificaciones a skills globales.

### DEC-005 — Tramos desconocidos

- **Fecha de registro:** 2026-11-17. **Estado: APROBADA PARA EVALUACIÓN.** Fuente: solicitud adjunta del investigador «auditoría espacial U2 y consolidación de decisiones metodológicas».
- **Decisión/cuestión:** comparar A) índice solo sobre tramos con información espacial respaldada y B) estimación explícita de la contribución desconocida. Ninguno es la formulación definitiva.
- **Justificación:** explorar el problema de soporte incompleto documentado en TEC-008/TEC-009, sin convertir ausencia de información en seguridad.
- **Alternativas consideradas:** A y B; no se adopta imputación cero ni se presenta un proxy parcial como medida completa.
- **Consecuencias:** habilita la evaluación metodológica de ambos enfoques, no cambios de resultados ni implementación de estimadores en esta tarea.
- **Limitaciones:** A puede comparar soportes diferentes; B introduce incertidumbre y supuestos que deben validarse.
- **Referencias:** [comparaciones existentes](outputs/sant-antoni-group-comparisons/pairs.json), [context_history.py](src/context_history.py), `EventGroups.describe` y `full_route_proxy`.

### DEC-006 — Métodos candidatos de estimación

- **Fecha de registro:** 2026-11-17. **Estado: APROBADA PARA EVALUACIÓN.** Fuente: misma solicitud adjunta del investigador.
- **Decisión/cuestión:** comparar A) promedio histórico zonal diferenciado por grupo modal y B) estimación con corredores de características viales comparables.
- **Justificación:** alternativas explícitamente propuestas por el investigador para estudiar la contribución desconocida de DEC-005; no se presupone su capacidad predictiva.
- **Alternativas consideradas:** A y B, sin adoptar todavía ninguna ni inventar exposición.
- **Consecuencias:** la eventual evaluación debe ocultar corredores completos, con separación espacial y sin fugas de información entre entrenamiento y validación. **No implementar ahora un modelo de imputación.**
- **Limitaciones:** aun una validación favorable no demuestra que los corredores conocidos representen a los desconocidos; deben examinarse sesgo de selección y extrapolación.
- **Referencias:** DEC-003/DEC-005 y [clasificación histórica disponible](outputs/sant-antoni-context-history/event_classification.json). No hay un estimador aprobado o implementado por esta decisión.

### DEC-007 — Tratamiento de intersecciones

- **Fecha de registro:** 2026-11-17. **Estado: APROBADA PARA EVALUACIÓN.** Fuente: misma solicitud adjunta del investigador.
- **Decisión/cuestión:** comparar A) un índice combinado de corredores e intersecciones y B) indicadores separados.
- **Justificación:** alternativas expresamente comunicadas; los componentes existentes tienen unidades y reglas diferentes.
- **Alternativas consideradas:** A y B. No sumar automáticamente el proxy lineal actual y los accidentes nodales únicos.
- **Consecuencias:** justificar unidades/ponderaciones, evitar doble contabilización de eventos y considerar visitas repetidas al mismo cruce. Ninguna combinación queda adoptada como definitiva.
- **Limitaciones:** solapamientos geométricos, asignaciones inciertas y diferencias entre recuentos únicos y carga por recorridos; véanse TEC-007/TEC-011. Las zonas de 100 m siguen **PENDIENTES**, no aprobadas (DEC-010).
- **Referencias:** [spatial.py](src/spatial.py), `visits`/`evaluate_solution`; [context_history.py](src/context_history.py), `evaluate_solution`.

### DEC-008 — Comparación entre modalidades

- **Fecha de registro:** 2026-11-17. **Estado principal: APROBADA.** Fuente: misma solicitud adjunta del investigador.
- **Decisión:** realizar inicialmente análisis de optimización separados para furgoneta, cargobicicleta y reparto a pie.
- **Estado adicional: APROBADA PARA EVALUACIÓN.** Estudiar posteriormente si existe una base científica para comparaciones conjuntas.
- **Justificación:** distinción y secuencia expresas del investigador; los grupos modales y coberturas actuales no constituyen una escala de probabilidades comparables.
- **Alternativas consideradas:** análisis separados inicialmente frente a un análisis conjunto posterior condicionado a evidencia; no se adopta la comparabilidad probabilística de valores absolutos.
- **Consecuencias:** organizar futuros análisis por modalidad; esta decisión no autoriza ejecutar optimización en la presente tarea documental.
- **Limitaciones:** los índices de grupos superpuestos describen poblaciones distintas y no miden riesgo individual de repartidores.
- **Referencias:** TEC-002/TEC-009; [group_comparisons.py](src/group_comparisons.py), `MODE_GROUP`.

### DEC-009 — Alcance de las comparaciones

- **Fecha de registro:** 2026-11-17. **Estado: APROBADA.** Fuente: misma solicitud adjunta del investigador.
- **Decisión:** utilizar dos niveles: A) las 95 parejas de caminos frente a su plan logístico padre y B) el conjunto de 153 soluciones, distinguiendo planes logísticos y variantes de recorrido.
- **Justificación:** alcance analítico explícitamente solicitado, manteniendo la diferencia entre diversidad logística y diversidad de caminos.
- **Alternativas consideradas:** ambos niveles son complementarios; no se sustituye automáticamente el análisis emparejado por un ranking global.
- **Consecuencias:** el análisis global coste–siniestralidad queda condicionado a disponer de un indicador metodológicamente defendible. No declara una frontera definitiva ni autoriza recalcular las soluciones ahora.
- **Limitaciones:** soporte desconocido cambiante, grupos y coberturas distintos, y fórmulas/agregación pendientes de DEC-002/DEC-007.
- **Referencias:** [153 soluciones](outputs/sant-antoni-multigraph-paths/solutions.json), [95 parejas](outputs/sant-antoni-group-comparisons/pairs.json), TEC-009/TEC-010.

### DEC-010 — Hipótesis de intersecciones de aproximadamente 100 metros

- **Fecha de registro:** 2026-11-17. **Estado: PENDIENTE.** Fuente: propuesta del investigador incluida en la solicitud adjunta; se autoriza analizarla conceptualmente, no adoptarla ni modificar geometrías.
- **Cuestión:** delimitar aproximadamente 50 m antes y 50 m después del centro de un cruce, siguiendo ejes viales.
- **Justificación disponible:** propuesta a contrastar; no se ha aportado calibración que demuestre que 50/100 m identifiquen mejor la ubicación de accidentes.
- **Alternativas consideradas conceptualmente:** alcance de 50 m por rama de eje; ventana de 100 m por trayectoria; límites topológicos o truncados por puntos medios de distancias sobre la misma red/nivel; agrupación de cruces realmente conectados. Ninguna alternativa está elegida.
- **Consecuencias si se evaluara:** definir centro y ramas, tratamiento de cruces a menos de 100 m, áreas exclusivas y estratos físicos; recalcular coherentemente denominadores lineales, asociaciones y visitas solo con autorización posterior. No mantener indicadores antiguos como si el soporte no hubiera cambiado.
- **Limitaciones:** una estrella de k ramas de 50 m tiene aproximadamente 50k m de eje, no 100 m totales; una trayectoria solo mide 100 m si su entrada/salida cruzan el centro y alcanzan ambos límites. En cruces próximos las ventanas se solapan, y firmas vacías no acreditan nivel común. Mayor cobertura no demuestra localización más correcta.
- **Referencias:** [territory.py:64](src/territory.py#L64), `build_units` (actualmente buffers de 10 m, no ventanas de 100 m); evidencias geométricas de la inspección acotada al final de este registro.
- **Actualización diagnóstica 2026-11-17:** se mantiene **PENDIENTE DE APROBACIÓN**. La competencia por solapamientos afecta al 4,61 % de los metros anotados de la colección; no equivale a ejes duplicados. Primero debe estudiarse la identidad topológica de cruces y la exclusividad semántica de unidades. Una ventana de 50 m por rama podría representar aproximación al cruce, pero no corrige por sí misma duplicación de unidades, metadatos de nivel ausentes ni localización insuficiente. No se adopta ni implementa; véase el diagnóstico de impacto incorporado en este registro.
- **Revisión individual posterior, 2026-11-17:** recuperadas y documentadas las 42 parejas con nodos, caminos, ways, instalaciones incidentes e incidencia en accidentes/visitas; comprobados además 78 nodos y 11 relaciones de giro en el PBF local. Clasificación conservadora: 0 unificaciones justificadas, 0 separaciones físicas certificadas, 42 indeterminadas. La conexión OSM está acreditada, no la identidad o independencia de los complejos físicos. No se autoriza ni implementa una corrección; DEC-010 continúa **PENDIENTE** de aprobación de una modificación concreta. Véase la revisión individual al final del registro.

### DEC-011 — Selección multiobjetivo exploratoria sobre la colección fija

- **Fecha de registro:** 2026-11-17. **Estado: APROBADA**, exclusivamente para el alcance exploratorio de la solicitud adjunta «Implementación del análisis de Pareto — Sant Antoni» del investigador.
- **Decisión:** analizar únicamente las 153 soluciones existentes (34 driving, 47 cycling, 72 walking), separadamente por modalidad, comparando suma ponderada y ε-restricción como métodos de selección del conjunto finito.
- **Justificación:** autorización explícita para examinar compromisos coste–proxy histórico ya disponible sin generar rutas, modificar costes ni esperar una fórmula definitiva de riesgo completo. La participación histórica sigue siendo distinta de gravedad o exposición individual.
- **Alternativas consideradas:** suma ponderada del coste y lineal normalizados; mínimo coste sujeto a techo del proxy lineal. Nodal conservado aparte. No se aprueba suma lineal/nodal, imputación, comparación de índices absolutos entre modalidades o búsqueda nueva de rutas.
- **Consecuencias:** denominar los resultados **Frente exploratorio condicionado al soporte espacial observado**; conservar todas las soluciones empatadas y documentar tolerancias y sensibilidades. La autorización permite esta comparación de descriptores parciales, no modifica la salvaguarda `dominance.py` para dominancia científica con indicadores completos.
- **Limitaciones:** frente observado de un conjunto finito, no frontera óptima del problema de rutas. Menor proxy parcial no demuestra menor siniestralidad del recorrido completo. Los cambios de soporte, niveles desconocidos, candidatos y solapamientos U2 permanecen.
- **Referencias:** [observed_pareto.py](src/observed_pareto.py), [configuración](config/observed-pareto.json), [salida y reproducción](outputs/sant-antoni-observed-pareto/README.md).
- **Estados conservados:** DEC-005/DEC-006/DEC-007 continúan APROBADAS PARA EVALUACIÓN; DEC-010 continúa PENDIENTE. Ninguna fórmula definitiva ni corrección espacial queda aprobada mediante DEC-011.

### DEC-012 — Evaluación histórica 2021–2025, geometrías y estimadores retenidos

- **Fecha de registro:** 2026-11-17. **Estado: APROBADA PARA EVALUACIÓN.** Fuente: solicitud adjunta «evaluación de la base histórica 2021–2025 y representación espacial» del investigador.
- **Alcance:** inspección de diez CSV originales, vistas derivadas de participación/asignación, pruebas geométricas en memoria, comparación de promedio zonal, corredores OSM comparables y hexágonos auxiliares mediante validación espacial. No adopta una serie histórica homogénea, una nueva geometría U2, un multigrafo definitivo ni imputaciones de tramos desconocidos.
- **Justificación:** evaluar disponibilidad, comparabilidad, incertidumbre y capacidad de estimación antes de cambiar el experimento. Se mantienen DEC-005/006/007 en evaluación y DEC-010 pendiente.
- **Alternativas:** A) bandas/círculos actuales; B) franjas y polígonos de cruces adaptados; C) hexágonos auxiliares. No se presume que rectángulos eliminen solapamientos ni que hexágonos identifiquen calles. El desarrollo de modelos de diagnóstico para corredores test ocultados está autorizado por esta tarea; no constituye permiso para rellenar las rutas desconocidas.
- **Consecuencia:** 153 soluciones, costes, U2, asignaciones oficiales e indicadores Pareto permanecen congelados. Las vistas históricas y predicciones de holdout se guardan separadas y no alimentan automáticamente el pipeline oficial.
- **Limitaciones:** CRS/geocodificación, cambio de estructura de personas en2024, red OSM actual aplicada retrospectivamente y selección de eventos/corredores confirmados. Evaluar no garantiza representatividad de los desconocidos.
- **Referencias:** [script diagnóstico](src/historical_geometry_diagnostic.py), [comprobaciones complementarias](src/check_historical_spatial_evidence.py), [tablas y método](outputs/historical-spatial-evaluation/README.md), evidencia cuantitativa al final de este registro.

### DEC-013 — Transferibilidad a tramos desconocidos y revisión de alternativas archivadas

- **Fecha de registro:** 2026-11-17. **Estado: APROBADA PARA EVALUACIÓN.** Fuente: solicitud del investigador de cerrar la evaluación del indicador antes de generar rutas.
- **Alcance:** base2024–2025 y U2 actuales; caracterizar desconocidos de las153 soluciones, evaluar existencia/calidad de comparables y revisar procedencia, descartes, identidad y alternativas archivadas. Un escenario adicional de selección ponderada/ε solo estaba condicionado a estimaciones suficientemente justificadas; no se cumple ese requisito espacial y no se calcula.
- **Justificación:** un buen MAE de corredores conocidos ocultados no acredita transferibilidad a intervalos cuya unidad espacial sigue sin identificarse.
- **Alternativas:** mantener descriptores observados parciales; investigar predicción de desconocidos si primero puede definirse un objetivo espacial defendible. No confundir cantidad desconocida con asociación desconocida ni atribuir a un corredor eventos de intersección incierta.
- **Consecuencias:** observados se conservan, estimado de ruta queda null y desconocidos permanecen separados. No se adopta imputación OSM ni un frente completo, y no se cambia ningún estado previo de DEC-005/006/007/010/011/012.
- **Referencias:** [transfer_and_archive_diagnostic.py](src/transfer_and_archive_diagnostic.py), [diagnóstico](outputs/transfer-and-route-archive-review/README.md), [calidad condicional](outputs/transfer-and-route-archive-review/conditional_candidate_quality.json), evidencias complementarias al final de este registro.

### DEC-014 — Posible piloto adicional de recorridos

- **Fecha de registro:** 2026-11-17. **Estado: PENDIENTE.** Propuesta, no autorización de generación.
- **Cuestión:** considerar hasta30 rutas adicionales por modalidad, solo si aportan diversidad real y tras aprobación. No es cuota, necesidad demostrada ni permiso para producir30 soluciones completas; precisar tours/recorridos frente a soluciones con varios tours antes de fijar el presupuesto.
- **Justificación:** el archivo conserva16 alternativas parciales no ensayadas como tour (2 driving,6 cycling,8 walking), pero no soluciones completas nuevas validadas. Solo6 planes por modalidad recibieron variaciones de caminos; otros12/10/18 planes actuales no las recibieron.
- **Alternativas:** primero verificar las16 alternativas archivadas sobre un padre compatible, sin cambiar asignación/orden; después, si hiciera falta, ampliar diversidad a planes actuales no diversificados mediante perfiles OSRM y puntos de paso justificados. No repetir semillas que solo cambien etiquetas ni seleccionar caminos por siniestralidad favorable.
- **Consecuencias:** recomendación actual: **cero rutas nuevas ahora**. Si se aprueba un piloto, validar tour completo (giros, snapping, tiempos, capacidad), mantener costes GLIMS y deduplicar secuencias dirigidas, asignación y pasadas de servicio. Un camino parcial puede no generar ninguna solución nueva o factible.
- **Limitaciones:**16 candidatos no equivalen a16 soluciones recuperables; no prometer un número final. La mención preliminar a «30 soluciones completas» en el README automatizado del diagnóstico no amplía la cota de rutas comunicada por el investigador ni aprueba esa interpretación; prevalece esta decisión pendiente.
- **Referencias:** [alternativas parciales archivadas](outputs/transfer-and-route-archive-review/unused_pair_paths.json), [path_diversity.py](src/path_diversity.py), `max_shapes_per_leg`/validación de tours.
- **Autorización posterior específica:** DEC-015 aprueba únicamente validar los16 caminos parciales archivados, máximo una solución completa candidata por camino y resultados separados. No aprueba la ampliación general de hasta30 rutas por modalidad ni incorporación definitiva al conjunto153; esa parte de DEC-014 sigue pendiente.

### DEC-015 — Piloto controlado de los 16 caminos parciales archivados

- **Fecha de registro:** 2026-11-17. **Estado: APROBADA**, para implementar y ejecutar exclusivamente el piloto solicitado explícitamente por el investigador en esta tarea.
- **Decisión:** evaluar2 candidatos driving,6 cycling y8 walking, como máximo una solución completa por candidato, sobre planes existentes sin cambiar clientes,61paquetes, asignación a tours, orden o servicio. Sant Antoni, ámbito, Ecopol y tres perfiles actuales permanecen.
- **Justificación:** comprobar si alternativas ya archivadas aportan recorridos completos válidos y distintos; la autorización no depende de que se obtengan16 ni permite búsquedas adicionales.
- **Alternativas/criterio de descarte:** validar el tour entero mediante el perfil OSRM correspondiente; no concatenar por coincidencia de extremos, no aceptar cambios de los demás tramos, no forzar candidatos que no encajen. Clasificar integrado/válido, duplicado, incompatible/inválido o no evaluable con motivo.
- **Consecuencias:** costes nuevos mediante funciones/parámetros GLIMS existentes; métricas históricas por metodología vigente con lineal/nodal y desconocidos separados. Comparar153 frente a153+piloto con suma ponderada/ε por modalidad sobre el lineal observado. No modificar el conjunto153 ni su Pareto, ni adoptar seguridad completa o imputación.
- **Límites:** máximo16 candidatas completas, no16 aceptaciones ni permiso para30 por modalidad. Resultados nuevos separados y **pendientes de revisión para cualquier incorporación definitiva o ampliación posterior**. No se aprueban cambios de U2, perfiles, asignaciones históricas, gravedad o exposición.
- **Referencias:** [archived_path_pilot.py](src/archived_path_pilot.py), [configuración](config/archived-path-pilot.json). La ejecución y sus resultados se registrarán en el historial sin alterar aprobaciones científicas anteriores.

## Decisiones técnicas recuperadas

**Estado de catálogo vigente: DECISIÓN TÉCNICA IMPLEMENTADA; validación científica: PENDIENTE.** La formulación original «IMPLEMENTADA / PENDIENTE DE VALIDACIÓN CIENTÍFICA» se conserva en el historial. La normalización de estados no añade aprobación científica. Las alternativas indicadas como no adoptadas están documentadas en los módulos/resultados enlazados; no constituyen una revisión retrospectiva de todas las alternativas científicas.

### TEC-001 — Identidad única y relación de tablas de accidentes

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica: PENDIENTE.**

- **Qué se implementó:** identidad `(año, expediente)`, serializada como `año|expediente`; agregación de vehículos y personas por accidente antes de relacionar atributos. Rechazo de identidades repetidas/inconsistentes; conjuntos de IDs para recuentos.
- **Motivo documentado / alternativa no adoptada:** evitar multiplicación por uniones muchos-a-muchos y por filas de vehículos/personas. No atribuir cada lesión a todos los vehículos implicados.
- **Reproducción/evidencia:** [accident_attributes.py](src/accident_attributes.py), `read_groups`/`event_record`; [context_history.py](src/context_history.py), `EventGroups`; [eventos enriquecidos](outputs/sant-antoni-accident-participation/events_enriched.json) y [conservación](outputs/sant-antoni-context-history/event_conservation.json).
- **Limitaciones/consecuencias:** la identidad del accidente no identifica por sí sola personas o vehículos individuales. Posibles duplicados de filas sin ID individual y faltantes permanecen documentados; no se certifica una atribución individual de lesión.

### TEC-002 — Participación no excluyente por usuarios

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica: PENDIENTE.**

- **Qué se implementó:** grupos `motorised`, `cycling`, `pedestrian`; `unclassifiable` cuando no consta ninguno de los tres. Un evento puede estar en varios grupos, una sola vez dentro de cada grupo; `all` es el total único, no la suma de los grupos. Faltantes parciales se conservan aparte.
- **Motivo documentado / alternativa no adoptada:** describir implicación sin forzar exclusividad ni usar participación como evidencia de instalación física.
- **Reproducción/evidencia:** [accident_attributes.py](src/accident_attributes.py), `vehicle_class`/`event_record`; [context_history.py](src/context_history.py), `EventGroups`; [clasificación](outputs/sant-antoni-context-history/event_classification.json) y [tabla por año/grupo/certeza](outputs/sant-antoni-context-history/events_by_year_group_certainty.json).
- **Limitaciones/consecuencias:** `motorised` incluye carretera, VMP con motor y ferrocarril documentados; no equivale a furgonetas. Ciclismo no identifica reparto con cargobicicleta; peatón no identifica profesión. «No clasificable» significa falta de grupo documentado, no ausencia real de participación. La gravedad no se usa para ponderar estos grupos (DEC-001).

### TEC-003 — Localización de accidentes en corredores/intersecciones U2

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica: PENDIENTE.**

- **Qué se implementó:** unidades de corredor e intersección separadas; como máximo una asignación contabilizable por accidente. Se conservan conjuntos de candidatos y estados incierto, no asignable o fuera del soporte. Conflictos de coordenadas/nivel y fronteras impiden imponer una asignación única.
- **Motivo documentado / alternativa no adoptada:** no forzar el segmento más próximo ni distribuir un accidente entre varios candidatos; conservar incertidumbre cuando la evidencia no permite elegir.
- **Reproducción/evidencia:** [support.py](src/support.py), `allocation`/`assign_events`; [soporte U2 congelado](outputs/sant-antoni-installation-correspondence/support/units.geojson); [asignaciones heredadas](outputs/sant-antoni-accident-participation/events_enriched.json), `spatial_assignment`; [conservación contextual](outputs/sant-antoni-context-history/event_conservation.json).
- **Limitaciones/consecuencias:** U2 es un soporte provisional de interpretación, no evidencia de la instalación exacta. La autorización histórica de un prototipo U2 no constituye adopción definitiva para el artículo. La capa contextual posterior no reasigna accidentes ni resuelve automáticamente candidatos. Los 136 eventos «no asignables» conservan candidatos, pero no asignación confirmada.

### TEC-004 — Asociación de recorridos OSRM con U2 e índice persistente

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica: PENDIENTE.**

- **Qué se implementó:** correspondencias por intervalos observables de anotaciones OSRM; namespace por modalidad, datos/perfil, soporte y código; nodos dirigidos, distancia y extremos para parciales. Se conservan linaje, contexto, ambigüedad y ausencia de correspondencia, así como repeticiones. Los fallos de caché reutilizan el mapeador canónico.
- **Motivo documentado / alternativa no adoptada:** reutilizar correspondencias sin confundir perfiles ni suponer que nodos anotados son IDs universales de arcos internos; no sustituir validez semántica por porcentaje de cobertura.
- **Reproducción/evidencia:** [osrm_index.py](src/osrm_index.py), `IntervalIndex`/`IndexedHistoricalEvaluator`; [spatial.py](src/spatial.py), `interval_ledger`; [decisión técnica de integración](outputs/sant-antoni-osrm-u2-index/integration_decision.json).
- **Limitaciones/consecuencias:** no es un volcado completo del multigrafo OSRM ni prueba de equivalencia entre redes modales/instalaciones. «Aceptado» puede incluir `context_accepted`, no solo identidad de instalación. Las claves preservan lo observable y no resuelven linaje múltiple, niveles o geometrías desconocidas por sí solas.

### TEC-005 — Capa contextual adicional y niveles no especificados

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica: PENDIENTE.**

- **Qué se implementó:** capa separada e inmutable respecto al índice anterior. En pendientes se exige calle explícitamente nombrada coincidente, eje completo no duplicado, firma literal de nivel coincidente, alineación ≥0,95, distancia al eje ≤18,25 m, contención en límites U2 con tolerancia geométrica de 0,25 m y un único corredor elegible. No se promueven relaciones rechazadas, contornos o intersecciones pendientes.
- **Motivo documentado / alternativa no adoptada:** medir entorno de calle sin exigir equivalencia de acera, calzada o carril bici; no asociar calles diferentes por cercanía. Los parámetros proceden de las reglas previas, no de una nueva calibración científica.
- **Reproducción/evidencia:** [context_history.py](src/context_history.py), `CorridorContext`; [config/context-history.json](config/context-history.json); [pruebas de asociación](outputs/sant-antoni-context-history/context_proofs.json) y [formulación documentada](outputs/sant-antoni-context-history/RESULTADOS.md).
- **Limitaciones/consecuencias:** las 423 asociaciones adicionales tienen firmas totalmente no especificadas. Igualdad de firmas vacías no demuestra igualdad de nivel ni equivale a nivel cero. Sensibilidad: excluir esas asociaciones nuevas; el soporte vuelve al anterior. Esta exclusión no elimina los niveles desconocidos heredados. La proximidad/alineación contextual no calibra exposición individual.

### TEC-006 — Proxies lineales históricos exploratorios

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica: PENDIENTE.**

- **Qué se implementó:** con `N[u,g]` accidentes confirmados únicos del grupo en corredor `u`, `K[u]` km de referencia, `L[s,u]` km recorridos asociados y `T=2` años:
  - Densidad del conjunto tocado: eventos confirmados únicos de corredores distintos / (`T × suma K[u]`), eventos/(km de referencia·año).
  - Proxy parcial integrado: `P[s,g] = suma_u L[s,u] × N[u,g] / (K[u] × T)`, eventos históricos/año como descriptor. Repeticiones y parciales afectan `L`; no duplican identidades de accidente.
- **Motivo documentado / alternativa no adoptada:** normalizar por longitud/periodo y describir recorridos conservando repeticiones; excluir denominadores de referencia inválidos y mantener `full_route_proxy = null`, sin atribuir cero a huecos.
- **Reproducción/evidencia:** [context_history.py](src/context_history.py), `EventGroups.describe`; [soluciones evaluadas](outputs/sant-antoni-context-history/solutions.json); [fórmulas y unidades](outputs/sant-antoni-context-history/RESULTADOS.md).
- **Limitaciones/consecuencias:** tocar una parte incorpora el contexto completo del corredor para la densidad del conjunto; la integral es parcial, dependiente de soporte, segmentación y periodo. No es probabilidad, tasa por exposición, accidentes esperados o evitados. **Estas fórmulas implementadas no son la fórmula definitiva aprobada en DEC-002.**

### TEC-007 — Componente nodal y visitas

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica: PENDIENTE.**

- **Qué se implementó:** episodios de visita con evidencia ordenada de entrada/salida y tratamiento de origen/destino, retorno, reentrada y tramos pendientes; reutilización de visitas archivadas en el análisis contextual. Recuento único de accidentes por grupo en intersecciones con visitas confirmadas, número de visitas y pendientes por separado; normalización descriptiva por intersección distinta y año.
- **Motivo documentado / alternativa no adoptada:** no contar vértices/fragmentos como visitas independientes, ni multiplicar accidentes por visitas o sumarlos automáticamente al lineal.
- **Reproducción/evidencia:** [visits.py](src/visits.py); [spatial.py](src/spatial.py), `visits`/`ordered_gate_pairs`/`evaluate_solution`; [context_history.py](src/context_history.py), `evaluate_solution`.
- **Limitaciones/consecuencias:** visitas pendientes y localizaciones inciertas siguen sin confirmarse. El componente nodal no tiene las mismas unidades que el lineal. La definición final de su aportación al índice y su agregación siguen pendientes (DEC-002).

### TEC-008 — Cobertura e incertidumbre explícitas

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica: PENDIENTE.**

- **Qué se implementó:** conservación de metros anotados OSRM entre corredores, intersecciones y parte desconocida; cobertura anterior y contextual separadas, con cobertura exclusiva de corredores además. Candidatos de accidentes como conjuntos; unión por solución/grupo para evitar doble cómputo entre candidatos lineales/nodales. Sensibilidad a asociaciones nuevas con nivel no especificado y comparación con soporte anterior.
- **Motivo documentado / alternativa no adoptada:** evitar que desconocido se convierta en cero y que un aumento de cobertura se interprete como mejora semántica; no imponer un porcentaje objetivo como criterio científico de aceptación.
- **Reproducción/evidencia:** [context_history.py](src/context_history.py), `evaluate_solution`/`mode_summary`; [regresión](outputs/sant-antoni-context-history/regression.json) y [tabla153](outputs/sant-antoni-context-history/table_153.json).
- **Limitaciones/consecuencias:** cobertura es disponibilidad de asociación, no probabilidad ni exposición. Los conjuntos candidatos pueden solaparse y sus márgenes no son sumables; no constituyen un límite superior completo del recorrido. La ganancia contextual depende de una definición distinta de asociación, no de nuevas asignaciones de accidentes.

### TEC-009 — Comparación de 95 parejas y grupo por modalidad

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica: PENDIENTE.**

- **Qué se implementó:** `driving → motorised`, `cycling → cycling`, `walking → pedestrian`; 95 variantes comparadas con su padre de igual plan logístico entre las 153 soluciones. Costes, distancias y duraciones archivados; deltas lineales del grupo, nodal separado, cobertura, metros desconocidos y sensibilidad. Se comparan multisets de intervalos desconocidos con dirección y repeticiones; tolerancia `1e-10` solo para igualdad numérica, no umbral científico.
- **Motivo documentado / alternativa no adoptada:** solicitud explícita de explorar participación histórica específica por modalidad y aislar diversidad de caminos del cambio de plan. No deducir seguridad del recorrido completo a partir de un proxy parcial menor ni sumar lineal/nodal.
- **Reproducción/evidencia:** [group_comparisons.py](src/group_comparisons.py), `MODE_GROUP`/`paired`/`unknown_signature`/`sensitivity_status`; [config/group-comparisons.json](config/group-comparisons.json); [tabla única](outputs/sant-antoni-group-comparisons/table.html) y [datos de las parejas](outputs/sant-antoni-group-comparisons/pairs.json).
- **Limitaciones/consecuencias:** 84 diferencias no nulas conservan signo y 11 empates permanecen al excluir niveles nuevos, pero las 95 parejas cambian la composición desconocida. Esa estabilidad no valida una comparación completa. Grupos superpuestos y de distinta definición impiden una escala común de seguridad entre modalidades. La correspondencia grupo–modalidad es una elección exploratoria autorizada, no una calibración de probabilidad para repartidores ni validación de la fórmula final.

### TEC-010 — Congelación de soluciones, identidad de caminos y costes

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica: PENDIENTE.**

- **Qué se implementó:** 58 planes distintos más 95 variantes de caminos, sin deduplicar por nombre de algoritmo; identidad efectiva conserva entregas, geometrías/intervalos dirigidos y repeticiones. Puntos de paso sin entrega conservan piernas y anotaciones nativas. Costes y restricciones proceden de GLIMS; análisis posteriores reutilizan las 153 filas congeladas y comprueban regresión/manifiestos.
- **Motivo documentado / alternativa no adoptada:** no confundir diversidad logística con geométrica, inventar conectividad al fusionar parciales ni valorar desvíos con métricas del camino original. No añadir conceptos de coste ni modificar repositorios externos.
- **Reproducción/evidencia:** [solution_collection.py](src/solution_collection.py), `physical_identity`; [path_diversity.py](src/path_diversity.py), `preserve_shape`/`execute_paths`; [logistics.py](src/logistics.py); [regresión de parejas](outputs/sant-antoni-group-comparisons/regression.json).
- **Limitaciones/consecuencias:** alternativas OSRM no enumeran todos los caminos factibles ni exponen todos los arcos internos. Factibilidad por paquetes/tiempos no prueba masa, volumen, flota o disponibilidad real de Ecopol. Conservar resultados no valida científicamente sus supuestos económicos u operativos.

### TEC-011 — Construcción efectiva de U2 y límites de la partición geométrica

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica: PENDIENTE.** Recuperación del código y geometrías actuales, sin modificarlos.
- **Qué se implementó:** `physical_segments` corta ways en extremos, nodos compartidos por varios ways y nodos repetidos; conserva way/nodos/etiquetas. `build_units` forma grafos **simples no dirigidos** por nombre normalizado y firma literal (`layer`, `level`, `bridge`, `tunnel`), excluyendo áreas, vías sin nombre y tipos no elegibles como ejes.
- **Extremos:** puertas donde confluyen varios nombres con la misma firma, o grado distinto de 2 en ese grafo. Las cadenas unen extremos pasando por nodos de grado 2. Un terminal sin cruce no se convierte en intersección. No se fija un corte cada 100 m; tampoco se corta obligatoriamente por cambios de cualquier atributo distinto del nombre/firma. Un cambio de way no implica necesariamente un nuevo corredor.
- **Geometrías:** intersección = buffer poligonal de radio 10 m de un nodo de puerta/ramificación, recortado al dominio, con ID por nodo/firma. Corredor = buffer del eje de 18 m por lado, extremos planos, recortado al dominio y restando la unión de intersecciones de la misma firma. Longitud de referencia = eje intersectado con la superficie residual del corredor.
- **Justificación documentada:** construir soporte territorial previo a las rutas/accidentes, conservar linaje, no fabricar intersecciones en terminales ni fusionar nodos próximos por distancia. **No consta calibración científica de los valores 10 m y 18 m.**
- **Alternativas no adoptadas en el código actual:** segmentos uniformes de 100 m, intersecciones de 50 m por aproximación, agrupación automática de nodos cercanos. No se certifica que se hayan comparado científicamente.
- **Consecuencias/limitaciones:** no es una teselación disjunta: pueden solaparse corredores entre sí e intersecciones entre sí. Se detectan ejes coincidentes para invalidar denominadores, no para reparar todas las superficies. Un `nx.Graph` puede colapsar aristas paralelas con el mismo par de nodos dentro de un grupo; el linaje múltiple se conserva en `source` y `duplicate_axis`, pero no equivale a conservar un multigrafo completo de circulación en U2. Las instalaciones físicas y perfiles OSRM son capas diferentes; no se modifica ninguna en esta inspección.
- **Reproducción:** [territory.py](src/territory.py), `physical_segments` (línea 41), `build_units` (64), cortes (46–53), agrupación/puertas (66–75), buffers (90–100), resta y denominadores (104–121). [Soporte congelado](outputs/sant-antoni-installation-correspondence/support/units.geojson), [ejes](outputs/sant-antoni-installation-correspondence/support/axes.geojson), [segmentos](outputs/sant-antoni-installation-correspondence/support/segments.geojson). `correspondence.py` copia estas geometrías y refina relaciones, no redefine sus límites.

### TEC-012 — Métodos de selección, normalización y tolerancias del frente observado

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica del indicador: PENDIENTE.** Implementación dentro de DEC-011.
- **Qué:** minimización de coste y proxy lineal del grupo correspondiente. Dominancia con tolerancias absolutas 1e-9 EUR y 1e-9 unidades del proxy; empates conservados. Min–max por modalidad/escenario; rango ≤ tolerancia del objetivo se trata como constante y se normaliza a cero.
- **Suma ponderada:** `lambda*z_coste+(1-lambda)*z_lineal`, lambda de 0 a 1 con paso 0,01 y pesos testigo derivados analíticamente de los intervalos de selección. Se comprueban extremos y puntos medios; tolerancia de empate de puntuación 1e-12. Los pesos son parámetros exploratorios, no preferencias científicas aprobadas.
- **ε-restricción:** cada valor distinto de proxy presente define un techo; seleccionar todos los mínimos de coste tolerantes entre las soluciones factibles. No se sustituye ese recorrido por una cuadrícula gruesa. Empates de puntuación o pesos extremos pueden seleccionar mínimos débiles fuera del frente; se identifican y no inflan el recuento de ND recuperadas.
- **Justificación/alternativas:** evitar artefactos puramente numéricos, pérdida de empates y confusión entre puntos no soportados y omisiones de una cuadrícula de pesos. No se adopta tolerancia como umbral científico ni se usa una preferencia ponderada validada.
- **Consecuencias y límites:** normalización dependiente de la colección y escenario; resultados descriptivos parciales. No se modifica `dominance.py` ni se certifica seguridad global. Pruebas sintéticas de puntos no convexos/colineales, empates, extremos, rangos nulos, recuperación ε y reproducibilidad; comprobación de las 153 identidades y costes archivados.
- **Referencias:** [observed_pareto.py](src/observed_pareto.py), `dominates`, `normalize`, `weight_intervals`, `analyze`, `epsilon_winners`; [pruebas específicas](tests/test_observed_pareto.py); [selecciones CSV](outputs/sant-antoni-observed-pareto/method_selections.csv).

### TEC-013 — Sensibilidad de contexto nuevo frente a contexto heredado sin nivel

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica del indicador: PENDIENTE.** Sensibilidad solicitada en DEC-011, no revisión de geometría.
- **Qué:** tres escenarios: proxy contextual existente; exclusión de asociaciones NUEVAS con firma física vacía, reutilizando el valor archivado; exclusión además de las piezas heredadas `context_accepted` con los cuatro campos layer/level/bridge/tunnel vacíos. La contribución heredada se obtiene de metros ya archivados y recuentos confirmados existentes por unidad/grupo y dos años, sin reasignar eventos ni cambiar costes. Se informa contribución retirada y metros de cada clase.
- **Justificación/alternativas:** excluir solo las nuevas asociaciones no elimina el contexto heredado con nivel no especificado. Separar ambas pruebas evita presentar esa sensibilidad incompleta como exclusión de todo el contexto desconocido.
- **Consecuencias:** los metros retirados pasan a soporte sin descriptor en el escenario, no a peligrosidad cero; el nodal permanece separado. No se eliminan linajes OSM confirmados solo porque carezcan de etiquetas de nivel, ni se homologa firma vacía a nivel cero.
- **Limitaciones:** no es un escenario sin toda incertidumbre, no incluye imputación y no resuelve representatividad ni solapamientos. Cambiar pertenencia al frente bajo exclusión no prueba que la cobertura por sí sola cause las diferencias.
- **Evidencia observada:** frente inicial driving/cycling/walking = 3/3/24 soluciones; suma ponderada recupera 2/3/24 y ε recupera 3/3/24. Excluir solo contexto nuevo no cambia pertenencia. Excluir también el contexto heredado cambia los tamaños a 3/2/21; driving retiene sus tres miembros, cycling conserva uno, incorpora otro y pierde dos; walking pierde tres. Se preservan identidades distintas con vectores empatados.
- **Referencias:** [observed_pareto.py](src/observed_pareto.py), `load_inputs`/`build`; [tabla153](outputs/sant-antoni-observed-pareto/solutions_153.csv), [frentes por escenario](outputs/sant-antoni-observed-pareto/observed_front.csv), [cambios, intervalos y 95 parejas](outputs/sant-antoni-observed-pareto/summary.json).

### TEC-014 — Validación espacial diagnóstica de estimadores históricos

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica y adopción: PENDIENTES.**
- **Qué:** cinco folds por bloques de300m EPSG25831 con hash fijo; cada corredor completo y todos sus años quedan en un fold. Se purgan ejes train a menos de100m de cualquier eje test. Son parámetros de validación, no ventanas de cruce DEC-010. No se ajustan con los errores observados.
- **Métodos:** zonal = suma recuentos confirmados train/(años × km train); comparables = mismo cociente en cinco vecinos OSM, usando log longitud, extremos, orientación, sentido único y clase de vía, normalizados solo con train; hex local = cociente en corredores train cuyos centroides están en el hexágono objetivo o su primer anillo, lado150m. Los hexágonos no transfieren identidad de accidente/calle ni conectividad/nivel.
- **Justificación:** comparar propuestas de DEC-006 con separación espacial, sin usar etiquetas test en ajuste/normalización. No se evalúa contra probabilidades o toda la siniestralidad real, sino contra recuentos confirmados por corredor ocultado.
- **Alternativas y límites:** se muestran soporte nativo y común; no comparar errores de subconjuntos distintos. Los valores por año son validaciones espaciales anuales, no predicción temporal futura. Tamaño de bloque/purga/hex y k siguen requiriendo sensibilidad, y la ventaja numérica no es significación estadística.
- **Consecuencia:** predicciones solo para corredores conocidos temporalmente ocultados; ninguna imputación sobre tramos desconocidos, asignación oficial o indicador de ruta. Las ausencias de predicción se mantienen ausentes.
- **Referencias:** [validate_estimators](src/historical_geometry_diagnostic.py), [folds](outputs/historical-spatial-evaluation/spatial_folds.csv), [predicciones](outputs/historical-spatial-evaluation/validation_predictions.csv), [errores](outputs/historical-spatial-evaluation/validation_scores.csv), [pruebas](tests/test_historical_geometry_diagnostic.py).

### TEC-015 — Aplicabilidad espacial y deduplicación de archivos previos

- **Fecha de registro:** 2026-11-17. **Estado: DECISIÓN TÉCNICA IMPLEMENTADA. Validación científica de imputación: PENDIENTE.**
- **Qué:** diagnóstico sin HTTP ni rerouting que caracteriza causas/tipos/etiquetas de cada pieza desconocida y distingue candidatos J, corredor único no confirmado, varios corredores o falta de unidad; denominadores inválidos aparte. Para candidatos válidos se reutiliza el holdout purgado2024–2025 y las características/normalización train de TEC-014. Contar ≥5 corredores de igual highway principal, sentido y firma literal es disponibilidad numérica para k=5, no criterio científico de aceptación.
- **Motivo:** impedir que la existencia de un predictor numérico promueva una asociación espacial no acreditada o mezcle componente nodal con densidad lineal. No se fija un umbral arbitrario de distancia de características ni se rellena desconocido con cero.
- **Archivo:** identidad física comprobada con geometría dirigida, entregas/demanda y distancia anotada acumulada de servicio, independiente de algoritmo/IDs y orden global de tours. Repartir una anotación por un punto sin entrega no crea diversidad real. Revisión de versiones históricas del resultado, registros de intentos y detalles anidados `baseline/`, sin sustituir ningún resultado.
- **Límites:** secuencias observables no exponen arcos internos OSRM o equivalencia de instalaciones no observables. Predicciones de candidatos conocidos ocultados no son estimaciones asignadas a intervalos de ruta. Metadatos sin detalle completo y escenarios con otro origen no se incorporan como soluciones Ecopol.
- **Referencias:** [script](src/transfer_and_archive_diagnostic.py), `candidate_category`, `tour_signature`, `solution_signature`; [pruebas](tests/test_transfer_and_archive_diagnostic.py); [valores observados/estimados/desconocidos](outputs/transfer-and-route-archive-review/solutions_observed_estimated_unknown.json).

## Evidencias de inspección espacial acotada — 2026-11-17

Lectura de geometrías existentes, transformadas de WGS84 a EPSG:25831 para medir; no reconstrucción U2 ni reevaluación de las 153 soluciones. Las coordenadas siguientes se expresan **(longitud, latitud)**. El ámbito es el núcleo Sant Antoni de `domain.geojson`, propiedad `kind=neighborhood`; selección determinista por IDs y criterios descritos, no por recuentos de accidentes.

1. **Intersección sencilla:** `J-0d3b75de251f990c`, nodo OSM `6833338776`, **(2.1643486, 41.3760691)**, Comte Borrell / Marquès de Campo Sagrado. Cuatro corredores incidentes: `C-5e14028e41de8593` (114,167 m de referencia), `C-52ed0e5e400ccf78` (95,701 m), `C-a10f140440ebf0c4` (114,876 m), `C-cabb7dc71125e693` (111,671 m). Polígono de buffer de 10 m, área **313,654849 m²**; nodo de intersección de igual firma más próximo a **115,089203 m**. Selección: primer ID con cuatro corredores, dos nombres, cada referencia >30 m, polígono dentro del núcleo y otro nodo de igual firma a >20 m. Estos criterios seleccionan un ejemplo, no son reglas nuevas de construcción o validación científica. No se selecciona aquí un accidente; unidades incidentes no significan candidatos de un accidente concreto.
2. **Intersecciones próximas:** par más próximo de igual firma dentro del núcleo que comparte corredor: `J-71dcabc1c0de9e7e` / nodo `11367386984`, **(2.1506671, 41.3761841)**, y `J-ad15fb3496e89a8f` / nodo `11367386983`, **(2.1506496, 41.3761708)**, entorno Gran Via / Llançà. Centros separados **2,078973 m**; sus polígonos se solapan **272,182423 m²**. Comparten `C-50aaa51f00bac092`, cuya longitud de referencia residual es **0 m**: la resta de zonas de intersección consume ese eje corto. Regla aplicada: nodo/firma distintos producen IDs distintos, sin fusión por proximidad. Firma `[null,null,null,null]` en ambos, sin nivel físico confirmado. Son dos unidades U2, no prueba de dos cruces físicos independientes. No se inventan asignaciones de accidentes a ellas.
3. **Accidente incierto:** `2024|2024S000111`, **(2.15742623, 41.38128146)**, calle registrada Corts Catalanes. Estado heredado `uncertain`, sin conflicto de coordenadas ni de firma. Candidatos U2 y distancia del punto a su polígono: `C-3797bb76cce2b8b9` **2,587734 m**, `C-3e93c94f788021a7` **2,677655 m**, `C-764a60aa32bc794c` **1,937953 m**, `C-997075ac71908266` **0,559031 m**, `C-bf34263f0e034d9a` **0 m**. Solo este último contiene el punto, a **8,622562 m** de su borde, pero hay cinco unidades dentro de la tolerancia de vecindad de 5 m. Segmento físico más próximo registrado: `P-f02c57d37c60fc9b`, **1,834556 m**. `allocation` exige una sola primaria **y** un solo candidato: la subdivisión no elimina la ambigüedad. Selección: primer evento del listado heredado incierto dentro del núcleo, con varios candidatos y sin conflicto de firma.

Fuentes para reconstruir ejemplos: [units.geojson](outputs/sant-antoni-installation-correspondence/support/units.geojson), [segments.geojson](outputs/sant-antoni-installation-correspondence/support/segments.geojson), [dominio/núcleo](outputs/sant-antoni-territorial-network/support/domain.geojson), [coordenadas/candidatos físicos del accidente](outputs/sant-antoni-territorial-network/support/assignments.json), [estado único heredado](outputs/sant-antoni-accident-participation/events_enriched.json). Buscar los IDs, no posiciones de filas. Los datos sí permiten reconstruir estos tres ejemplos; no se infiere la instalación real del accidente.

**Solapamientos comprobados en las 1.524 unidades actuales:** contando pares con misma firma literal y área común >1e-6 m², **150 pares intersección/intersección**, **2.894 pares corredor/corredor** y **0 pares corredor/intersección**. Son conteos de pares, no número de unidades afectadas ni área de unión; firmas distintas se excluyen de esta comprobación, sin homologarlas. La falta de solapamiento mixto verifica la resta implementada, no una partición exclusiva dentro de cada clase. El bloqueo de asignaciones múltiples y los conjuntos de IDs evitan confirmar un accidente en varias unidades, pero pueden aumentar la incertidumbre; no arreglan los solapamientos.

**Extensión frente a tolerancias:** buffer de unidad J = 10 m, polígono aproximado (área no exactamente π·100), recortable por dominio; no ventana longitudinal de 100 m. En el escenario archivado de referencia, radio de candidatos físicos = 20 m y margen de vecindad/frontera = 5 m; otras sensibilidades cambian radio/margen, no el buffer geométrico. La regla de visitas usa tolerancias de 0,2 m para testigos de nodos/extremos y el refinamiento contextual 0,25 m para precisión geométrica: tampoco son extensión de la intersección. `support.assign_events` lee los parámetros del archivo histórico `reproducible-pilot-v1/config.json` mediante `history`; no hay que confundirlos con `territory_margin_m=300` del dominio logístico.

**Hipótesis de 100 m, no implementada:** precisar si son 50 m por cada rama de red, por eje o por trayectoria. Si cruces conectados están a distancia de red d<100 m, ventanas de 50 m desde ambos extremos se solapan en esa conexión; dividir en el punto medio o truncar a d/2 evita ese solapamiento concreto, pero deja alcances desiguales. Una asignación exclusiva por distancia de red requeriría desempates y conectividad/nivel comprobados; no agrupar nodos de nivel desconocido como si fueran un estrato confirmado. La agrupación topológica de intersecciones complejas es otra alternativa pendiente. Ampliar zonas puede cambiar etiquetas sin mejorar localización: debe contrastarse con evidencia independiente. Restarlas de los corredores cambia sus km válidos y puede eliminar corredores cortos; el nodal cambia sus eventos y episodios de visita. No sumar componentes ni reutilizar denominadores antiguos tras un cambio así. Véanse DEC-007/DEC-010.

## Pendientes de validación o aprobación científica

1. **Fórmula final del índice por modalidad y tratamiento/agregación de intersecciones:** DEC-002 aprobó el enfoque; DEC-007 autoriza evaluar alternativas, no adopta las fórmulas TEC-006/TEC-007 ni coeficientes de combinación.
2. **Comparabilidad con soporte incompleto:** DEC-005/DEC-006 autorizan evaluar soporte respaldado frente a estimación y dos métodos candidatos, sin escoger formulación final ni implementar imputación ahora. El soporte desconocido cambia en todas las parejas actuales; no hay umbral de cobertura aprobado.
3. **Validez de U2 y de las asociaciones contextuales:** parámetros espaciales, niveles no especificados, sensibilidad a segmentación/periodo, visitas y localizaciones inciertas; la aprobación del prototipo no resuelve estas limitaciones.
4. **Validez del vínculo entre participación y modalidad de reparto:** reconocer composición de grupos, subregistro y falta de identificación profesional; no inferir probabilidad, causalidad ni equivalencia entre instalaciones. DEC-003 mantiene por ahora excluida la exposición, sin exigir obtenerla como condición tácita de avance.

Estas entradas pendientes no son nuevas decisiones científicas ni autorizan ejecuciones adicionales. La presente tarea solo crea el registro e integra su lectura/mantenimiento en la skill; no modifica rutas, costes, accidentes, código de evaluación ni resultados.

## Historial acumulativo de cambios

|Fecha|Registros afectados|Cambio y fuente|Efecto sobre resultados|
|---|---|---|---|
|2026-11-17|DEC-001–DEC-004|Incorporación de las cuatro decisiones aprobadas explícitamente por el investigador en la solicitud de este registro.|Ninguno; aclaración científica vigente, sin recalcular ni reescribir históricos.|
|2026-11-17|TEC-001–TEC-010 y pendientes|Recuperación acotada de elecciones existentes con referencias de código/evidencia; estado implementado y pendiente de validación científica.|Ninguno; no se ejecuta el experimento.|
|2026-11-17|DEC-001–DEC-004|Reconfirmación en la solicitud adjunta; se conserva formulación/justificación originales.|Ninguno.|
|2026-11-17|DEC-005–DEC-009|Nuevas decisiones comunicadas por el investigador: evaluación de soporte desconocido, métodos y agregación; modalidades separadas inicialmente y dos niveles de comparación. DEC-008 distingue aprobación principal y evaluación posterior conjunta.|Ninguno; autorización de evaluación no equivale a adopción ni ejecución en esta tarea.|
|2026-11-17|DEC-010, TEC-011 y evidencias espaciales|Hipótesis de 100 m pendiente; recuperación de construcción, buffers, solapamientos y tres ejemplos verificables. No se modifican geometrías/asociaciones.|Ninguno.|
|2026-11-17|TEC-001–TEC-010|Normalización del estado original «IMPLEMENTADA / PENDIENTE DE VALIDACIÓN CIENTÍFICA» a «DECISIÓN TÉCNICA IMPLEMENTADA», manteniendo validación científica pendiente y fecha explícita por entrada.|Ninguno; no añade aprobación científica.|
|2026-11-17|DEC-010, evidencias de TEC-003/TEC-005/TEC-007/TEC-008/TEC-011|Diagnóstico solicitado de solapamientos, conectividad local OSM, accidentes candidatos y metros de recorridos archivados. DEC-010 continúa pendiente. Las propuestas de corrección no se implementan ni se consideran aprobadas.|Ninguno; solo actualización de este registro.|
|2026-11-17|DEC-010 y revisión individual de 42 parejas|Comprobación caso a caso y lectura puntual de etiquetas de nodos/relaciones del PBF. Se preservan las conclusiones previas como hipótesis; no se certifican unificaciones ni separaciones sin evidencia de identidad física suficiente.|Ninguno; solo registro documental.|
|2026-11-17|DEC-011, TEC-012 y TEC-013|Autorización explícita y ejecución de selección exploratoria coste–proxy lineal sobre las153 soluciones fijas; suma ponderada, ε-restricción y sensibilidades contextual nueva/heredada. Se mantienen los estados de DEC-005/006/007/010.|Nuevos derivados en sant-antoni-observed-pareto, sin sobrescribir resultados previos ni modificar rutas, costes, geometrías, asociaciones o accidentes.|
|2026-11-17|DEC-012 y TEC-014|Evaluacion historica2021-2025, prototipos de forma y multigrafo, validacion espacial purgada de tres estimadores. Anomalia geografica2021 documentada; no se adopta la serie ampliada ni imputacion.|Ninguno sobre resultados oficiales; nuevos diagnosticos separados y seis pruebas especificas.|
|2026-11-17|DEC-013, DEC-014 y TEC-015|Evaluacion de transferibilidad y archivo: no se estima sobre rutas ni se calcula otro frente.153 soluciones distintas; variantes antiguas ya representadas y16 caminos parciales no validados. Ampliacion pendiente.|Ninguno sobre rutas, costes, U2 o Pareto; nuevo diagnostico separado.|

Para cada nueva decisión usar un ID nuevo. Para revisar una existente conservar su formulación/justificación anterior en este mismo registro, señalar sustitución o revisión y añadir al historial fecha, fuente de aprobación, alcance y archivos/resultados afectados. Cuando no exista justificación documental, escribir «no documentada» en vez de inventarla.

## Diagnóstico de impacto de solapamientos — 2026-11-17

**Estado de esta entrada:** evidencia diagnóstica solicitada, sin nueva decisión científica ni cambio de implementación. DEC-010 sigue PENDIENTE. No se han modificado geometrías, asociaciones, indicadores, rutas, costes o resultados congelados; no se han ejecutado nuevas rutas, optimización o imputación. La skill local ya exige consultar y mantener este registro, por lo que no necesita otro cambio para esta evidencia.

### Alcance y método reproducible de lectura

- Soporte completo Sant Antoni–Ecopol: **982 corredores y 542 intersecciones** en [units.geojson](outputs/sant-antoni-installation-correspondence/support/units.geojson), [axes.geojson](outputs/sant-antoni-installation-correspondence/support/axes.geojson) y [segments.geojson](outputs/sant-antoni-installation-correspondence/support/segments.geojson). No solo el núcleo del barrio.
- Geometrías almacenadas en WGS84 transformadas a EPSG:25831 para medir; pares no ordenados contados una sola vez mediante índice espacial; intersección de área >1e-6 m² como tolerancia numérica de positividad, no criterio científico. La clasificación principal usa igualdad literal de las cuatro etiquetas de firma, sin equiparar vacío a cero. Las diferencias de firma se auditan aparte.
- Pares de corredores: prioridad excluyente de clasificación = ejes iguales; aristas OSM de eje comunes; coincidencia longitudinal geométrica sin aristas comunes; nodo OSM común sin eje compartido; alineación tangencial local absoluta ≥0,95 (mismo/diferente nombre); cruce geométrico sin nodo común; otras bandas próximas. Arista física identificada por par de nodos no ordenado solo para detectar referencia común, no para alterar dirección de circulación. Alineación se mide con tangentes alrededor del punto medio del eje, hasta 5 m a cada lado (o longitud/4 si es menor), conforme al patrón de `parallel_metrics`; no prueba paralelismo persistente de toda la calle.
- Pares de intersecciones: comprobar caminos entre sus nodos en un **multigrafo físico temporal de diagnóstico**, usando aristas OSM originales de firma idéntica, no contornos de áreas ni elementos explícitamente no operativos. Cada arista debe estar contenida en la unión de los dos polígonos J con tolerancia geométrica heredada de 0,25 m. No se crean enlaces por proximidad ni se reproducen restricciones de OSRM; este camino prueba conectividad física candidata, no permiso modal. Clasificar además nombres incidentes compartidos. Los componentes de parejas candidatas solo sirven para diagnóstico, no fusionan unidades.
- Accidentes: leer las 1.391 identidades y estados heredados de [events_enriched.json](outputs/sant-antoni-accident-participation/events_enriched.json) y coordenadas/candidatos físicos de [assignments.json](outputs/sant-antoni-territorial-network/support/assignments.json). Comprobar pertenencia geométrica y bloqueos con los parámetros archivados de referencia (20 m y 5 m); **no ejecutar `assign_events` ni guardar nuevas asignaciones**.
- Recorridos: leer `routes[].ledger` de los 58 detalles en [colección logística](outputs/sant-antoni-solution-collection/solutions.json) y los 95 detalles adicionales en [colección de caminos](outputs/sant-antoni-multigraph-paths/solutions.json); alinearlos pieza a pieza con [associations/](outputs/sant-antoni-context-history/associations/), conservando tours, intervalos y metros. No llamar al router, recalcular el evaluador ni reconstruir el índice. Una pieza compite por solapamiento si al menos dos evidencias no rechazadas pertenecen a un par solapado de igual firma; se cuentan sus metros **una sola vez**, aunque haya varios pares.
- Visitas: reutilizar exclusivamente `historical.nodal_component` de las soluciones originales. Medir si una solución tiene visitas confirmadas a ambos miembros de una pareja candidata; no inferir por ello que son episodios duplicados ni sumar de nuevo accidentes.

### Corredores: clasificación de los 2.894 pares

|Clase medida, excluyente|Pares|Interpretación limitada|
|---|---:|---|
|Nodo OSM común, sin aristas de eje compartidas|2.155|Compatible con bandas anchas alrededor de conexiones/ramificaciones; no evidencia de duplicación longitudinal.|
|Alineación local ≥0,95 y mismo nombre, sin nodo común ni eje compartido|113|Instalaciones/calzadas paralelas o cadenas distintas candidatas; no homologar exposición ni declarar duplicación.|
|Alineación local ≥0,95 y distinto nombre, sin nodo común ni eje compartido|126|Bandas de calles/segmentos diferentes próximos; el criterio es geométrico local, no certificación de paralelismo completo.|
|Otras bandas próximas, sin nodo común ni eje compartido|500|Competencia de superficies por proximidad/forma; requiere revisión semántica para decidir si es indebida.|
|Ejes geométricamente iguales|0|No se detecta duplicación exacta de eje.|
|Aristas OSM positivas de eje compartidas, o coincidencia longitudinal geométrica sin aristas comunes|0|No se detecta referencia longitudinal común en estos pares.|

**No se pueden declarar 2.894 errores ni 2.894 proximidades legítimas certificadas.** Sí se mide que ninguno duplica un eje y que 2.155 (74,46 %) comparte nodos, compatible con el efecto de las bandas de 18 m fuera de polígonos J de 10 m. No se ha probado que todos los límites resultantes sean semánticamente adecuados.

Los 2.894 pares tienen la misma firma por definición de la auditoría anterior; no pueden clasificarse como diferencias **explícitas** de nivel entre ellos. Fuera de ese conjunto hay **44 pares corredor/corredor de distinta firma**: 1 con valor explícito incompatible en un campo informado en ambos, y 43 con firmas diferentes pero sin ese conflicto explícito (información parcial u otras diferencias literales). Hay además 14 pares corredor/intersección de distinta firma sin conflicto explícito en campos informados en ambos. No se mezclan con el recuento principal ni se presupone que las firmas incompletas representen igual nivel.

Ejemplos verificables: `C-41a35b2e6f3930a3` / `C-5e8c3fdbe76055de`, Carrer d'Aragó, ejes separados 29,706636 m, clasificados como alineación local y mismo nombre; `C-e7b48755bd084554` / `C-5edb8995422249a2` comparten nodo, pero no aristas de eje. Estos ejemplos no establecen equivalencia entre instalaciones.

### Intersecciones: duplicación exacta frente a posible cruce físico común

|Evidencia sobre los 150 pares solapados|Pares|
|---|---:|
|Camino OSM local y al menos dos nombres incidentes compartidos|42|
|Camino OSM local, pero menos de dos nombres incidentes compartidos|102|
|Sin camino OSM demostrado dentro de la envolvente local|6|
|Polígonos de intersección idénticos entre unidades distintas|0|

Las 42 parejas más respaldadas forman **37 componentes candidatos con 78 unidades**, no 37 cruces físicos confirmados. Las 150 parejas tienen firma `[null,null,null,null]`: conectividad física OSM local sí comprobable en 144 parejas, pero nivel físico no acreditado mediante etiquetas explícitas. Los 6 casos sin camino local no prueban desconexión global; el criterio está restringido a su envolvente existente. Las 102 parejas con menos nombres comunes pueden ser puertas diferentes de un mismo complejo o cruces próximos legítimos: no se decide automáticamente.

Ejemplo de pareja candidata: `J-f80d7facae0c856d` / `J-868194c81da6c13f`, nombres Aragó y Comte Borrell compartidos, centros a 11,128730 m y camino OSM local de 11,367205 m. Hay conexión y coherencia de nombres, pero no certificación independiente de identidad del cruce. **Duplicaciones geométricas exactas detectadas: 0; duplicaciones semánticas genuinas certificadas: no determinadas.** No equivale a afirmar que no haya sobrerrepresentación de cruces.

### Accidentes potencialmente afectados: medición y estimación condicionada

De los **550 inciertos**:

- **290** tienen entre sus candidatos alguna pareja geométricamente solapada de igual firma; no significa que el punto esté en el área de solapamiento de esa pareja.
- **171** están realmente dentro de más de una unidad y presentan un par solapado de igual firma.
- **131** tienen una sola unidad contenedora y varias próximas: la competencia puede proceder de la tolerancia de vecindad, no de doble pertenencia exacta.
- **96** presentan conflicto de firma literal y **396** están cerca de algún borde original. Son bloqueos potencialmente superpuestos, no categorías sumables; la proximidad a borde no prueba por sí sola que el borde sea correcto.
- **57** tienen competencia entre candidatos solapados, al menos una primaria y ningún otro bloqueo detectado con las comprobaciones anteriores. Es un conjunto de revisión, **no 57 casos resolubles ni un límite superior validado**: la competencia puede corresponder a calles/instalaciones realmente diferentes.
- **40** solo tienen múltiples candidatos J. De ellos, **11** sitúan todos sus candidatos en un mismo componente de las 42 parejas topológicas candidatas; en **5** no se detecta otro bloqueo original y en **6** subsisten bloqueos. Una fusión hipotética puede cambiar bordes: estas cifras no predicen automáticamente el resultado de una nueva regla.

Los cinco casos condicionales son `2024|2024S001489`, `2024|2024S001585`, `2024|2024S002076`, `2024|2024S002701` y `2025|2025S000891`. Cuatro tienen la pareja `J-1d577b87cd4d6e04` / `J-81755876d64af1f2` (Avinguda de Roma / Comte d'Urgell); el restante (`2024S002701`) tiene `J-e50e6cbf53c65cfa` / `J-f1c34385c9ec5968` (Avinguda de Roma / Calàbria). **Estimación condicionada:** podrían revisarse como localización en un único cruce si se confirmara independientemente esa identidad, sus límites y su estrato; no se resuelven ni reasignan ahora. No hay número positivo de resoluciones demostradas por eliminar duplicados exactos, pues no se detectan tales duplicados.

Los **136 no asignables** tienen una única primaria corredor y discordancia entre el nombre registrado de calle y la regla nominal del corredor; 19 presentan además conflicto de firma. Fusionar duplicados no corrige por sí solo esa información. No se detectan conflictos de coordenadas entre las 1.391 identidades de esta colección, lo que no certifica exactitud posicional ni representa accidentes excluidos por no tener coordenadas válidas. Estas mediciones no eliminan la incertidumbre de nivel, geocodificación o instalación.

### Distancia de recorridos afectada

|Modalidad y número de soluciones|Metros anotados (km)|Competencia por solapamiento (km)|% de todos sus metros|De esa competencia, sigue desconocida en capa contextual (km)|De esa competencia, asociada contextualmente (km)|% de su soporte contextual asociado que procede de esa competencia|
|---|---:|---:|---:|---:|---:|---:|
|driving, 34|283,412|10,255|3,618 %|9,466|0,789|0,298 %|
|cycling, 47|366,746|13,048|3,558 %|9,684|3,363|1,115 %|
|walking, 72|862,899|46,493|5,388 %|39,965|6,527|0,971 %|
|Colección, 153|1.513,057|69,795|4,613 %|59,116|10,679|0,862 %|

Son **metros sumados sobre soluciones alternativas y pasadas repetidas**, no longitud de red única ni exposición de una operación simultánea. Las dos últimas longitudes particionan la competencia medida, no todo el soporte desconocido.

En la capa estricta archivada, **0 m aceptados** tienen simultáneamente dos evidencias no rechazadas competidoras de este tipo: la regla requiere una sola opción utilizable. Eso no significa que la geometría no se solape. Incluyendo otras unidades geométricas rechazadas por la evidencia física, el 10,090 % / 13,029 % / 8,528 % de los metros estrictamente asociados de driving/cycling/walking toca superficies solapadas; **no deben etiquetarse como asociaciones incorrectas** solo por esa superposición.

Los 10,679 km con competencia previa y asociación contextual actual son decisiones semánticas únicas según las reglas existentes, no identidad de instalación demostrada ni duplicación automática de metros. Las sumas conservan cada pieza una vez. Una corrección de unidades podría cambiar longitud evaluable, km de referencia y recuentos por unidad, afectando el proxy lineal incluso sin modificar la ruta; no se cuantifica ni recalcula aquí ese indicador hipotético.

### Posible efecto nodal y límites de la evidencia

De las 42 parejas candidatas de cruce físico, **5 parejas distintas** tienen ambos miembros visitados con confirmación en alguna solución. Esto ocurre en **32 de 34 soluciones driving**, **30 de 47 cycling** y **0 de 72 walking** para este criterio específico. Hay 34 incidencias pareja–solución en driving y 60 en cycling, no 94 episodios duplicados certificados. No se puede concluir que walking carezca de otros problemas de intersección.

Estos datos muestran posible fragmentación del mismo complejo en varias unidades, pero los componentes nodales archivados no bastan para certificar que todas esas visitas deban fusionarse. Debe conservarse orden por tour, puertas de entrada/salida, retornos y reentradas. Cada accidente confirmado mantiene una única unidad; no se ha detectado por esta medición duplicación de su identidad entre unidades. Cambiar el número de intersecciones distintas sí puede modificar normalizaciones nodales y la interpretación de visitas aun sin duplicar eventos.

### Propuesta mínima, no implementada ni aprobada como corrección

1. **Validar identidad de cruces antes de fusionar:** revisar primero las 42 parejas con camino OSM local y dos nombres comunes, especialmente las 5 parejas visitadas y las 2 vinculadas a los cinco accidentes condicionales. Definir complejos por conexiones físicas y calles incidentes, con puertas externas y niveles preservados. No fusionar por distancia, por cierre transitivo de cercanía ni por igualdad de firmas vacías. Mantener casos indeterminados como candidatos.
2. **Separar identidad física de huella de asignación:** conservar instalaciones, ways, sentidos y accesos; construir, solo tras aprobación, una relación instalación → corredor/cruce físico único. Para bandas de calles incidentes, delimitar una zona de cruce coherente con sus puertas y huellas exclusivas dentro del mismo estrato validado. Para paralelas legítimas conservar instalaciones distintas; decidir si comparten contexto de calle sin equiparar exposición. No resolver calles diferentes con una regla de vecino más próximo sin validación.
3. **Tratar competencia geométrica y tolerancias por separado:** revisar bandas residuales y bordes cercanos sin colapsar ejes que no son duplicados. Propagar conjuntos de candidatos donde no exista evidencia suficiente. Tras cualquier cambio autorizado, validar de nuevo asignaciones, denominadores y visitas, con regresión de identidades, metros y costes. No transferir automáticamente recuentos o referencias por simple cambio de ID.
4. **Solo después evaluar alcance de aproximación al cruce:** una ventana de 50 m por rama podría capturar maniobras/colas/accesos que queden fuera del nodo físico, pero requiere una hipótesis científica independiente. No arregla niveles desconocidos ni discordancias nominales; puede consumir corredores cortos, crear nuevos solapamientos y mover carga del lineal al nodal. Compararla con límites topológicos y distancias de red truncadas entre cruces conectados, sin adoptar 100 m ni combinar componentes por defecto. DEC-010 permanece pendiente.

**Archivos y funciones que habría que revisar en una intervención posterior autorizada:**

- [territory.py](src/territory.py), `build_units` (línea 64; puertas, complejos, geometrías y denominadores); `physical_segments` (41) solo si se comprobara un problema de linaje, no para borrar instalaciones paralelas legítimas.
- [support.py](src/support.py), `assign_events` (197), `allocation` (74) y `count_envelopes` (38), para nueva identidad/huella y conservación de eventos, sin convertir candidatos en asignaciones por defecto.
- [spatial.py](src/spatial.py), `interval_ledger` (50), `visits` (86), `ordered_gate_pairs` (130) y `evaluate_solution` (151); [visits.py](src/visits.py), `episodes` y `classify_visit`, para no duplicar visitas a un complejo ni perder reentradas.
- [correspondence.py](src/correspondence.py), `ParallelProofs` (23) y `execute_correspondence` (149), y [context_history.py](src/context_history.py), `CorridorContext` (60), para relaciones hacia las unidades aprobadas y compatibilidad de niveles.
- [osrm_index.py](src/osrm_index.py), `support_binding`, `IndexedHistoricalEvaluator` y `open_configured_index`: cualquier soporte nuevo exigiría namespace y copia de índice correspondientes, no editar la base congelada. Configuraciones y denominadores deberán quedar trazados, sin tocar costes GLIMS ni perfiles.

Las prioridades anteriores son propuestas, no una aprobación de nuevos criterios científicos. Se han inspeccionado y medido los derivados existentes; no se ha aplicado ninguna de estas correcciones.

## Transferibilidad a desconocidos y revisión de archivos de rutas — 2026-11-17

**Evidencias de DEC-013/DEC-014/TEC-015, sin generación ni imputación.** Solo2024–2025 y soporte actual. Se preservan todos los costes y153 resultados. Siete pruebas correctas, incluida identidad de archivos anteriores y conservación de descriptores no completos. No se crea otro Pareto porque el requisito de estimación defendible no queda satisfecho.

### Disponibilidad numérica frente a aplicabilidad espacial

Longitudes sumadas sobre soluciones alternativas y pasadas repetidas, no km de red única ni exposición:

|Modalidad|Sin asociación espacial km|Con candidatos J/frontera km|Varios corredores km|Un corredor candidato no confirmado km|Sin unidad candidata km|Km defendiblemente estimados de ruta|
|---|---:|---:|---:|---:|---:|---:|
|driving|18,486|9,178|6,560|1,914|0,833|0|
|cycling|65,054|38,072|2,146|14,375|10,460|0|
|walking|190,869|42,649|26,738|91,476|30,006|0|

Son clases excluyentes antes del redondeo. Hay además0/0,160/0,726km de asociación a corredores con denominadores inválidos, respectivamente; no se mezclan con desconocido de asociación ni se les inventa longitud de referencia.

- En walking,133,998km desconocidos corresponden a footway y26,698km a contornos de área. En cycling,27,794km a cycleway y10,991km a footway. Estas descripciones de instalaciones se solapan con las clases de candidatos, no se suman como causas independientes. No extrapolar automáticamente un modelo de ejes a aceras/carriles ni confundir participación con exposición modal.
- Hay2/25/48 corredores candidatos únicos de driving/cycling/walking;2/25/46 tienen características/holdout válidos. Las longitudes con al menos cinco comparables de igual highway/sentido/firma en train son1,914/14,375/89,711km. Las firmas vacías siguen sin acreditar nivel común y los accesos se conservan; no se construye conectividad nueva.
- El MAE condicional de recuentos confirmados, sobre esas unidades candidatas conocidas temporalmente ocultadas, es0,332651/0,196613/0,291225 por grupo correspondiente. No son errores contra accidentes verdaderos de los intervalos desconocidos. La referencia global previa comparable era0,373967/0,093594/0,108327 sobre otro soporte de728 corredores: en cycling/walking la selección candidata tiene mayor error, sin que esta comparación descriptiva sea prueba estadística; driving solo tiene2 unidades, evidencia muy escasa.
- Tener vecinos OSM no confirma cuál calle/intersección recorre una pieza, no resuelve su nivel ni permite normalizar un corredor inválido. Un candidato geométrico único puede seguir fallando nombre, alineación, linaje o reglas de instalación. Esos fallos son precisamente la razón de no asociarlo en U2 actual.

**Resultado:** ninguna pieza desconocida se promueve a estimación de ruta. `estimated_route_component=null`, `estimated_route_m=0` (ningún metro imputado, no riesgo cero), `full_route_proxy=null`; observados y nodal se conservan. La cobertura numérica de un predictor sobre candidatos no equivale a cobertura de predicción espacial defendible. Quedan sin resolver candidatos J, múltiples calles, contornos, niveles, linajes y denominadores. No se han cambiado reglas para conseguir un porcentaje deseado.

### Diversidad logística frente a diversidad física

|Modalidad|Soluciones completas|Planes: tours/asignación y orden|Particiones de clientes, ignorando orden|Variantes de camino adicionales|Tours físicos individuales distintos por perfil|
|---|---:|---:|---:|---:|---:|
|driving|34|18|1|16|34|
|cycling|47|16|2|31|41|
|walking|72|24|1|48|27|

Total153 soluciones =58 planes representados inicialmente +95 variantes de camino. No son153 planes distintos ni153 tours: hay416 ejecuciones de tour al sumar todas las soluciones, con reutilización de tours. Las pruebas independientes no encuentran duplicados efectivos entre las153 soluciones, conservando dirección, asignación y posición de entrega; igualdad de coste/proxy no constituye duplicación física.

Solo6 planes por modalidad recibieron variantes de camino;12 driving,10 cycling y18 walking todavía solo tienen su trazado de referencia dentro de esta colección. Esto permite una futura ampliación sin inventar planes, pero no demuestra necesidad de ampliar antes de cerrar el indicador.

### Recuperación comprobada de los archivos anteriores

1. **114 intentos logísticos:**58 aceptados y56 duplicados de orden de entregas, con alias a representantes. No hay56 planes nuevos perdidos ni evidencia de56 descartes de factibilidad.
2. **34 variantes del primer ensayo de diversidad:** todas representadas entre las95 actuales. Cuatro no coincidían por hash almacenado, pero sí por geometría, entregas, distancia anotada de servicio y coste; era diferencia de representación de piernas/anotaciones, no cuatro alternativas nuevas. Canonización independiente y tests verifican34/34, sin alterar sus hashes originales.
3. **61 rechazos antiguos `unmergeable_annotations`:** todos recuperados en el ensayo de piernas nativas actual, según coincidencia de padre y respuesta de evidencia. No eran descartes por circulación inválida; no se recuperan otra vez.
4. **Seis planes Ecopol/indexados anteriores:** incluidos. El censo automático marca los detalles ausentes en la raíz de `sant-antoni-ecopol-origin`; la inspección complementaria de `baseline/` sí encuentra los seis cuerpos completos y confirma sus alias actuales: driving CWS→driving-001, ILS→driving-002; cycling CWS/ILS→cycling-001; walking CWS/ILS→walking-001. Esta inspección anidada se reproduce en `test_all34_earlier_paths_and_nested_Ecopol_baseline_are_represented`; no debe interpretarse el marcador de raíz como inexistencia de detalles en subcarpetas.
5. **Baselines de depósito virtual y fases de otro escenario:** se conservan, no se importan como alternativas Ecopol. Los30 caminos OD históricos son pruebas de red, no soluciones de las ocho entregas/61paquetes.
6. **16 trayectos parciales archivados no ensayados:**2 driving,6 cycling,8 walking, alternativas de índice2 o3 de respuestas de par origen-destino. `max_shapes_per_leg=1` solo utilizó el primer alternativo para generar puntos de paso. No hay coincidencia exacta de sus secuencias dirigidas de coordenadas como subsecuencia continua en los tours actuales; esto no certifica novedad bajo otras discretizaciones. Sus cuerpos están guardados y son candidatos útiles para una futura validación, no tours completos recuperables automáticamente.

**No se ha encontrado una solución completa, compatible y físicamente nueva para incorporar directamente entre los archivos completos revisados.** Hay16 caminos parciales pendientes: unirlos a piernas independientes puede infringir giros, cambiar snapping, tiempos o factibilidad. Deben volver a validarse como tour completo únicamente si se autoriza una ejecución posterior. Los95 padres/variantes no se modifican y las153 soluciones se conservan aunque existan empates objetivos.

### Recomendación y siguiente aprobación

Mantener el frente observado y no calcular un frente «completo estimado». Priorizar revisión de correspondencias de los2/25/48 corredores candidatos y de las causas J/contornos antes de extrapolar; validar por qué el error condicional difiere y si los atributos del modelo son representativos. No introducir una imputación para solventar falta de identidad espacial.

**No ampliar ahora.** Si el investigador decide autorizar un piloto, comenzar por las16 alternativas parciales ya archivadas (máximo2/6/8 comprobaciones iniciales, un padre compatible por candidato), con tour completo validado por perfil y deduplicación efectiva. Si aún aporta valor, estudiar un camino alternativo para cada plan actual no diversificado (hasta12/10/18 oportunidades, no garantía de éxito). El límite de30 rutas por modalidad es techo práctico pendiente, no cuota ni aprobación de30 soluciones completas. Acordar qué cuenta como ruta/tour/solución antes de ejecutar. Seleccionar ensayos por topología/escenario, no por recuentos favorables de accidentes.

Referencias: [resumen automático](outputs/transfer-and-route-archive-review/summary.json), [calidad condicional](outputs/transfer-and-route-archive-review/conditional_candidate_quality.json), [observados/estimados/desconocidos](outputs/transfer-and-route-archive-review/solutions_observed_estimated_unknown.json), [caminos parciales](outputs/transfer-and-route-archive-review/unused_pair_paths.json), [script](src/transfer_and_archive_diagnostic.py) y [pruebas](tests/test_transfer_and_archive_diagnostic.py). Desde experiment/, ejecutar `python -B src/transfer_and_archive_diagnostic.py`; una salida sellada verifica hashes. Para las comprobaciones complementarias y regresión, `PYTHONPATH=src` y `python -B -m unittest discover -s tests -p test_transfer_and_archive_diagnostic.py -v` (en PowerShell establecer PYTHONPATH mediante `$env:PYTHONPATH=(Resolve-Path src).Path`). No rutas nuevas, optimizaciones, cambios de costes, asociaciones, U2, datos originales o repositorios externos; sin commit/push/merge. Queda pendiente aprobación antes de ampliar.

## Evaluación histórica/espacial y validación de estimadores — 2026-11-17

**Evidencia diagnóstica de DEC-012 / TEC-014, sin adopción.** Scripts y tablas en `outputs/historical-spatial-evaluation`; resultados oficiales y Pareto intactos, con hashes verificados. Seis pruebas específicas correctas. El script principal reproduce exactamente las1.391 identidades, grupos y estados oficiales2024–2025 antes de efectuar la validación; no escribe esas asignaciones oficiales.

### Comparabilidad histórica: conclusión condicionada

Los diez originales existen. Se usa `(año, expediente)` y agregación por identidad, nunca unión muchos-a-muchos. No hay filas exactamente repetidas en los diez archivos seleccionados; la descarga adicional `2024_accidents_persones_gu_bcn (1).csv` es idéntica a la canónica y no se procesa dos veces. Filas de personas:8.854/9.065/8.776 en2021/22/23 frente a16.771/17.200 en2024/25; el cambio de estructura/registro impide interpretar ese salto como cambio equivalente de accidentes o víctimas. Participación modal se armoniza sin derivarla de la infraestructura; etiquetas no reconocidas/faltantes quedan explícitas en category_inventory.csv. No se certifica estabilidad de captación, precisión o subregistro.

- **2022 no utilizable como año espacial homogéneo:** desacuerdo mediano entre coordenadas publicadas de tablas ≈224,69m. Comprobación complementaria sobre primeras100 filas por tabla: vehículos coherentes con ED50/UTM31N→WGS84 (residuo≈0,30m), personas coherentes con interpretar su UTM como ETRS89/WGS84 (residuo≈0,00012m). No se elige una tabla verdadera ni se promedian posiciones. Las discrepancias UTM de origen documentadas previamente siguen sin resolverse por cambiar solo un datum.
- **2023:**27 filas se reparan solo en vista derivada, mediante el patrón exacto documentado (columna omitida, campos desplazados y latitud repetida); archivo/línea/expediente en derived_2023_repairs.json. No se toca el CSV. Las coordenadas publicadas coherentes entre tablas permiten descriptivos y evaluación provisional, sin convertir la corrección en aprobación de una nueva base oficial.
- **2021 requiere contraste geográfico adicional:** aunque ambas tablas son coherentes entre sí y la muestra de primeras100 filas es consistente con ED50, solo16/797 eventos territoriales caen en una huella J actual (2,01%), frente a400/795 en2023 (50,31%),308/705 en2024 (43,69%) y290/686 en2025 (42,27%). No hay intersecciones confirmadas2021 con la regla actual;16 puntos dentro de J permanecen inciertos. Esto no demuestra la causa: posible geocodificación/registro distinto, cambios reales o incompatibilidad de una red actual con posiciones históricas. **No integrar2021 como espacialmente comparable solo por ser coherente el CRS.**
- **2024–2025:** permanecen referencia. Las muestras geográficas son coherentes con transformación ED50 y los estados/grupos coinciden exactamente con los archivados. No se amplía el Pareto.

**Nota sobre nombres de periodos del diagnóstico:** `usable_four_years` es el identificador técnico del cálculo exploratorio2021/2023/2024/2025, no certificación de comparabilidad de esos cuatro años. Se conserva como sensibilidad provisional; la anomalía geográfica de2021 obliga a interpretar su agregado con cautela. Para recomendaciones inmediatas se usa también la validación de referencia2024–2025, que se informa separada. Ninguna serie de cinco años homogénea queda validada.

### Recuentos únicos dentro del núcleo Sant Antoni

|Año|Total|Motorizado|Ciclista|Peatonal|Interpretación|
|---|---:|---:|---:|---:|---|
|2021|179|167|33|31|Localización publicada única, no precisión/registro homogéneos validados.|
|2022|103–237|101–231|13–32|13–32|Envolvente bajo ubicaciones publicadas contradictorias; no intervalo estadístico ni total geográfico verdadero.|
|2023|203|194|22|34|Vista derivada con corrección reproducible de27 filas.|
|2024|174|157|41|40|Referencia conservada.|
|2025|180|164|30|36|Referencia conservada.|

Grupos superpuestos, no sumables. Un accidente puede contar en varios grupos pero solo una vez por grupo. Existe además un no clasificable en el núcleo2023; no se fuerza a una modalidad. Núcleo definido por `kind=neighborhood` en el dominio existente, distinto del territorio Ecopol más margen. Todos los recuentos territoriales y por grupo, con límites de pertenencia, constan en [historical_counts.csv](outputs/historical-spatial-evaluation/historical_counts.csv). No se trasladan los recuentos del territorio al barrio.

### Geometrías A/B/C y multigrafo: qué se ha probado

- **A:** se reproducen150 pares J/J y2.894 C/C de igual firma con área común. Hay5 J vacías tras recorte del dominio; se conservan, sin inventar centro desde su centroide vacío.
- **B, prueba de forma no definitiva:** el primer prototipo rectangular en memoria (orientación del eje incidente más largo, centroide de polígono) da191 pares J/J. El control complementario conserva **centro OSM original y recorte al dominio**: cuadrado orientado de20m de lado da190 pares; cuadrado orientado con igual área no recortada que el buffer circular (semilado8,855152m) da147. La pequeña reducción150→147 no demuestra mejora de exactitud ni resuelve identidad/instalaciones; aumentar área produce más competencia. La propuesta B completa de polígonos/franjas ajustados físicamente no está validada: solo678/2.624 segmentos elegibles tienen ancho numérico. No se asignan anchuras inventadas al resto ni se usa exclusividad artificial como prueba de verdad.
- **C:** hexágonos de lado150m solo como agrupación auxiliar de centroides de corredores train para estimación; no sustituyen calles ni estratos. Un hexágono puede reunir calles diferentes; no se atribuyen sus accidentes a una calle por proximidad. Se usan cuentas/longitudes del corredor completo por centroide, no recuentos geográficos exactos de sucesos dentro del hexágono.
- **Multigrafo:** en las referencias físicas completas hay44 pares de nodos con múltiples segmentos, todos con algún contorno de área. Un multigrafo preservaría ese linaje, pero no acredita44 alternativas de circulación. Dentro de ejes elegibles agrupados por nombre/firma hay3.979 incidencias y3.979 aristas simples: **cero aristas paralelas adicionales demostradas** en esa proyección. El índice físico existente ya conserva listas de instalaciones por par de nodos y marca ambigüedad; no hay evidencia de que sustituir definitivamente U2 por un multigrafo mejore asignación. No se elimina ningún contorno ni se crean conexiones entre niveles.
- **Intersección independiente:** ya existe en U2.40 inciertos con candidatos únicamente J permiten especificar la categoría «intersección», pero no elegir cuál; **cero identidades de intersección nuevas confirmadas** y cero eventos atribuibles adicionalmente a rutas por esa sola separación. Los demás conflictos de calle, nivel, borde o posición permanecen.

Estas pruebas son reproducibles con [historical_geometry_diagnostic.py](src/historical_geometry_diagnostic.py) y [check_historical_spatial_evidence.py](src/check_historical_spatial_evidence.py). La prueba complementaria mejora el control de centro/recorte y conserva el primer resultado191 como evidencia del prototipo inicial, sin modificar los archivos sellados. Ninguna geometría evaluada se guarda como nuevo U2 ni se utiliza para reasignar accidentes.

### Validación espacial y estabilidad de estimadores

Se ocultan743 corredores completos con denominadores válidos, en5 folds por bloques de300m; purga espacial de100m, sin fuga de corredor/años ni de etiquetas test a normalización. Número train/test/purgados por fold:468/102/173;351/180/212;282/189/272;483/100/160;357/172/214. Zona y comparables tienen cobertura de predicción100%; hex local97,98% (728/743). Comparación justa sobre esos mismos728 corredores. Son coberturas de predicción sobre casos de validación conocidos, no cobertura de rutas desconocidas.

MAE de recuento confirmado2024–2025, mismo soporte común:

|Método|Motorizado|Ciclista|Peatonal|
|---|---:|---:|---:|
|Promedio zonal anualizado por longitud|0,423667|0,106030|0,112261|
|Cinco corredores comparables OSM|0,373967|0,093594|0,108327|
|Promedio auxiliar hex local|0,384905|0,104878|0,125056|

Comparables obtiene el menor MAE global en los tres grupos tanto en referencia de dos años como en el agregado provisional de cuatro años (0,836169/0,174278/0,212433). **No es superioridad estadística ni resultado uniforme por año:** en2021/2023 gana zonal para ciclismo; hex gana para peatones2021/2023 y para los tres grupos en2025. Las métricas anuales y errores en eventos/(km·año) están en validation_scores.csv; evaluar estabilidad no equivale a haber realizado validación temporal fuera de muestra.

El objetivo es un recuento confirmado, no toda la siniestralidad real. En el soporte común de referencia solo116/728 corredores tienen eventos motorizados confirmados,36/728 ciclistas y43/728 peatonales. Condicionando a corredores positivos, el MAE ciclista es1,083950 zonal,1,089219 comparables y1,048283 hex: la clasificación cambia. Por tanto, el menor error global de comparables no basta para adoptar un estimador de tramos desconocidos, especialmente con clases escasas y localización selectiva. No se imputan esos tramos a cero ni se rellenan con ninguna predicción de validación.

**Recomendación condicionada:** mantener2024–2025 como base oficial; evaluar2023 corregido como ampliación provisional; contrastar la geocodificación2021 antes de integrar y excluir2022 del análisis espacial hasta resolver origen/CRS. Conservar el método de comparables OSM como candidato principal de validación adicional junto al baseline zonal y hex auxiliar, sin adopción por ahora. No cambiar U2 por cuadrados/hexágonos/multigrafo sin demostrar mejora semántica y estabilidad. DEC-005/006/007 siguen solo en evaluación; DEC-010 continúa pendiente y no se introduce una ventana de100m.

### Reproducción y conservación

Desde `experiment/`, intérprete Python existente con numpy/shapely/pyproj:

```powershell
python -B src/historical_geometry_diagnostic.py --raw-data $env:BCN_RAW_DATA
python -B src/check_historical_spatial_evidence.py --raw-data $env:BCN_RAW_DATA
$env:PYTHONPATH=(Resolve-Path src).Path
python -B -m unittest discover -s tests -p test_historical_geometry_diagnostic.py
```

La primera salida está sellada con hashes de los originales, soporte y todos los archivos del Pareto anterior; su reejecución verifica, sin recalcular. La segunda comprobación emite JSON por consola sin modificar el resultado sellado. Las predicciones y folds son diagnósticos separados; no alimentan las153 soluciones. No se modifica ningún repositorio externo, dato original, coste, ruta o asignación oficial. La ausencia de cambio se verifica con hashes; no hay commit/push/merge. No continuar automáticamente con nueva geometría ni Pareto.

## Revisión individual de las 42 parejas candidatas — 2026-11-17

**Encargo:** revisión concreta solicitada por el investigador, exclusivamente diagnóstica. **DEC-010 continúa PENDIENTE DE APROBACIÓN.** No se aprueba ni implementa fusión, nueva huella, cambio de asignación o ventana de 100 m.

### Recuperación y evidencia adicional

Se reconstruyeron exactamente las 42 parejas mediante el criterio documentado en el diagnóstico anterior: solapamiento de polígonos J de misma firma literal, conexión por aristas OSM originales dentro de su envolvente existente (tolerancia geométrica 0,25 m) y al menos dos nombres incidentes comunes. Se ordenaron por IDs para hacer identificable cada revisión. La tabla siguiente completa la trazabilidad que antes solo registraba totales y ejemplos.

Por pareja se inspeccionaron los nodos extremos e intermedios, segmentos/ways del camino, tipos highway, nombres y firmas de todas las instalaciones incidentes no área. Se priorizaron 18 parejas con accidentes confirmados, accidentes candidatos con ambos miembros o visitas confirmadas a ambos (P1); las restantes son P2. Es una prioridad de revisión por incidencia archivada, no un criterio científico de fusión.

Además se hizo una lectura puntual, sin extracción persistente ni escritura, de los **78 nodos** en el PBF original local de GLIMS y las relaciones que los usan como miembro nodo. Se encontraron 9 nodos con etiquetas: semáforos, un paso marcado y atributos asociados; 69 sin etiquetas. Ninguno informa layer, level, bridge o tunnel. Las 11 relaciones encontradas son restricciones de giro, no identificadores de un complejo de cruce. Las coordenadas coinciden con las de los derivados (máxima diferencia por componente 1.42e-14 grados, precisión de representación). Los caminos/instalaciones incidentes examinados tampoco aportan firma física explícita. Esto no homologa los niveles vacíos a cero: una conexión OSM demuestra conectividad, pero no establece por sí sola los límites de un único cruce físico.

**Fuentes:** [units.geojson](outputs/sant-antoni-installation-correspondence/support/units.geojson), [segments.geojson](outputs/sant-antoni-installation-correspondence/support/segments.geojson), [extracto local previo de ways](outputs/sant-antoni-territorial-network/osm_extract.json), y lectura del archivo original `E:\UPV\Proyectos\GLIMS\data\osrm\barcelona.osm.pbf` mediante el entorno aislado existente. El lector previo [extract_osm.py](src/extract_osm.py) conserva ways/nodos/coordenadas/etiquetas de ways, pero no etiquetas de nodos o relaciones: por eso se comprobó puntualmente el PBF. No se modificó ni reconstruyó el PBF ni se consultaron servicios OSRM.

### Clasificación y alcance del juicio

|Clasificación solicitada|Parejas|
|---|---:|
|Unificación justificada con evidencia suficiente de un único cruce físico|0|
|Separación justificada como cruces físicos/instalaciones independientes a efectos de unidad U2|0|
|Indeterminada|42|

**No equivale a certificar 42 duplicaciones ni 42 separaciones.** Sí están documentadas conexiones y, en muchos casos, instalaciones distintas; eso obliga a preservar su identidad y restricciones, pero no decide si varias conexiones pertenecen a un complejo físico común. Tampoco basta la ausencia de metadatos de nivel para declarar separación. No se dispone en estas fuentes de delimitación independiente o criterio científico ya aprobado de identidad de «un único cruce físico» que resuelva esos casos. La inspección de detalles no convierte el criterio candidato anterior (conexión + nombres) en prueba de fusión.

Leyenda de razones por caso, todas conservan la evidencia positiva de conexión local y la incertidumbre de identidad/nivel:

- **H:** transición entre eje vehicular/living_street y calle peatonal; las interfaces son reales, pero unificarlas como complejo o tratarlas como unidades distintas requiere definir sus límites.
- **V:** boulevard con varias conexiones/calzadas; calles comunes y continuidad transversal no distinguen un complejo de cruces independientes. Se conservan todas las instalaciones.
- **P:** accesos a una plaza peatonal desde Tamarit; el nombre de plaza compartido no acredita identidad de cruce.
- **S:** aparece instalación de servicio o enlace en las conexiones incidentes; no se equipara al eje principal sin validación.
- **F:** el camino testigo recorre footway/pedestrian además del eje; demuestra conexión a través de instalaciones distintas, no una sola intersección física.
- **L:** conexión vial continua entre nodos con nombres compartidos, sin evidencia adicional que determine identidad de cruce.

Los caminos de la tabla son testigos físicos no dirigidos del diagnóstico, **no rutas legales por modalidad**. Mantener oneway, accesos y restricciones originales sería obligatorio en cualquier corrección futura. C = accidentes actualmente confirmados en cualquiera de las dos unidades; I = accidentes sin unidad confirmada que incluyen ambos IDs entre candidatos; V = soluciones con visitas confirmadas a ambos. Son incidencias por pareja, no sumables sin deduplicar identidades.

|Nº / prioridad|Pareja U2|Nodos OSM del camino local, en orden|Calles incidentes comunes (claves)|Ways del camino / tipos de instalación|Longitud de camino m|C / I / V|Revisión|
|---|---|---|---|---|---:|---:|---|
|1 / P2|J-00bd75b735dddbef / J-015a4d38c2f64bd0|10181609594 → 11053196514 → 13228605050 → 13228605049|conselldecent, muntaner|1441734226 / living_street|13.459|0 / 0 / 0|Indeterminada (H)|
|2 / P1|J-031cac696cf21212 / J-6309d774486e57e3|10177367821 → 12188532122 → 12188532123 → 13196817485 → 10606076900 → 10177367826|calabria, conselldecent|1226048998, 1226147683 / living_street|10.931|0 / 1 / 0|Indeterminada (H)|
|3 / P2|J-0df95ffc287582e8 / J-2c78f18b512db746|10177321812 → 13196831858 → 11363307237|conselldecent, entenca|1112399029 / living_street|6.174|0 / 0 / 0|Indeterminada (H)|
|4 / P2|J-129b1a397b94d8f5 / J-6cf343757217b45c|10177414027 → 10177414030|conselldecent, villarroel|1112404103 / living_street|5.112|0 / 0 / 0|Indeterminada (H)|
|5 / P1|J-147b9637d5ab5bd1 / J-a5f3e104e6d1ade3|10140262450 → 10140262448 → 4834501645|concordia, parallel|457712202 / residential|13.758|0 / 3 / 0|Indeterminada (V)|
|6 / P2|J-182872f751a2f2cb / J-7446ea6b3b1b4203|431488440 → 8529589442 → 5909496373 → 899314390|mistral, sepulveda|237923125 / tertiary|18.511|0 / 0 / 0|Indeterminada (L)|
|7 / P2|J-1a2386c69a8b4670 / J-55de40067293b80e|10177321811 → 11046744772 → 10177321808|conselldecent, entenca|1225338798 / living_street|7.811|0 / 0 / 0|Indeterminada (H)|
|8 / P1|J-1d577b87cd4d6e04 / J-81755876d64af1f2|30685337 → 1479334626|comtedurgell, roma|1369695507 / secondary|14.552|0 / 4 / 28|Indeterminada (L)|
|9 / P2|J-2192b3a4196643ae / J-d96ad2c98425ceaf|10177414045 → 8172133825 → 12228551546 → 10177414047|conselldecent, viladomat|1112404132 / living_street|13.217|0 / 0 / 0|Indeterminada (H)|
|10 / P2|J-22daa86ce2ca5515 / J-2860b1c0d5658eb3|10177414041 → 11369877492 → 10177414039|comteborrell, conselldecent|1112404124 / living_street|19.066|0 / 0 / 0|Indeterminada (H)|
|11 / P1|J-231f56cb85f2126c / J-9ed44b21e3e14235|4538123409 → 7917340022 → 905811221|parallel, ricart|552124691 / residential|15.230|0 / 5 / 0|Indeterminada (V)|
|12 / P1|J-24a499b7709cd8e7 / J-7d81e5f5ba93cbf3|5766518989 → 13172220505 → 5644344621|conxaperezcollado, tamarit|591249160 / living_street|18.130|0 / 0 / 30|Indeterminada (P)|
|13 / P2|J-25672b76d1e5f1c3 / J-ef7d69e66bd40c28|10182331324 → 12632949519 → 5693606718 → 10182331323|arago, rocafort|1112886315 / living_street|11.323|0 / 0 / 0|Indeterminada (H)|
|14 / P2|J-2b2c2c2177d08d6a / J-b6e8e8659beb9367|5306386378 → 5306386377 → 4397169306 → 4397169305 → 4397169303|lhospital, rambladelraval|246630088, 553234918 / tertiary|19.954|0 / 0 / 0|Indeterminada (L)|
|15 / P2|J-2b371ea72def17b9 / J-6683c5a1be362673|6833338778 → 6833338777 → 4834501662|parallel, santpau|729398000 / service|15.061|0 / 0 / 0|Indeterminada (S)|
|16 / P1|J-2f5e6a639a4591ee / J-4f6b1c84316e524f|10177414029 → 12228628355 → 8172129492|conselldecent, villarroel|1112404108 / living_street|7.765|0 / 1 / 0|Indeterminada (H)|
|17 / P2|J-343590b8e76278a9 / J-59cfa63a5eabde29|10177367827 → 10177367831|conselldecent, rocafort|1112401002 / living_street|19.007|0 / 0 / 0|Indeterminada (H)|
|18 / P2|J-38151810b2d6a26e / J-a46f95fc087553e4|4538123419 → 5927245601 → 4834501656|comteborrell, parallel|1187017264 / residential|13.304|0 / 0 / 0|Indeterminada (V)|
|19 / P2|J-3a1dcb3215b99086 / J-43ddb69ab0b3b363|10182338467 → 11376037253 → 10606074142 → 10182338471|comteborrell, diputacio|1112888172 / living_street|11.977|0 / 0 / 0|Indeterminada (H)|
|20 / P1|J-3a1dcb3215b99086 / J-68bd75dfd0b321ac|10182338467 → 11376037253 → 11376037252 → 11052560454 → 4816458285 → 30243046|comteborrell, diputacio|1112888172, 489429969, 1226792296, 1112888176 / living_street, footway, pedestrian|24.724|1 / 0 / 0|Indeterminada (F)|
|21 / P2|J-41a95fc0caa7d10c / J-4546d094f906ebce|10181609602 → 12228632133 → 7382754394|casanova, conselldecent|1112801422 / living_street|9.029|0 / 0 / 0|Indeterminada (H)|
|22 / P1|J-43ddb69ab0b3b363 / J-68bd75dfd0b321ac|10182338471 → 30243046|comteborrell, diputacio|1112888173 / residential|18.043|1 / 0 / 2|Indeterminada (H)|
|23 / P1|J-45a60e47f3161bd2 / J-665a7fa1069dd31a|4538123437 → 4538123474 → 30238385|noudelarambla, parallel|553309959 / tertiary|14.204|0 / 6 / 0|Indeterminada (V)|
|24 / P1|J-4d6710526d0e967a / J-7d81e5f5ba93cbf3|13172220511 → 13172220510 → 5644344621|conxaperezcollado, tamarit|237655873 / living_street|7.653|0 / 0 / 30|Indeterminada (P)|
|25 / P2|J-5078a52694278f04 / J-f71e99282871ac34|11363307221 → 12228551535 → 11363307220 → 10182331332 → 10606060746 → 10182331329|diputacio, rocafort|1112886324, 1225338790 / pedestrian, living_street|20.313|0 / 0 / 0|Indeterminada (H)|
|26 / P1|J-53f07b4fa5ada706 / J-cd3f141213c32026|2510477873 → 12919487179 → 2189785046|conselldecent, tarragona|243669511 / residential|18.839|4 / 0 / 0|Indeterminada (S)|
|27 / P2|J-55b29836d32cde41 / J-f3872b7e2b407b65|10177367823 → 8172133833|calabria, conselldecent|1112400994 / living_street|18.063|0 / 0 / 0|Indeterminada (H)|
|28 / P2|J-5d393a9303eca349 / J-b60921dd5e376f5f|10181609603 → 10181609600|casanova, conselldecent|1112801421 / living_street|6.429|0 / 0 / 0|Indeterminada (H)|
|29 / P1|J-652d2ec257dea149 / J-dc5434826fc14269|12351352586 → 2485606319 → 13992869609|rieraalta, santantoni|1433159892 / residential|10.261|0 / 1 / 0|Indeterminada (L)|
|30 / P1|J-68bd75dfd0b321ac / J-724ff1dc39947b24|30243046 → 11376037255 → 11052560453 → 11376037257 → 11376037256 → 10182338468|comteborrell, diputacio|1112888176, 1226792297, 1190352826, 489429970, 1112888178 / pedestrian, footway, living_street|33.720|1 / 0 / 0|Indeterminada (F)|
|31 / P2|J-6ab0628271735dd8 / J-89dae364b6c22eff|8172133818 → 12228551544 → 10177414048|conselldecent, viladomat|1112404131 / living_street|9.906|0 / 0 / 0|Indeterminada (H)|
|32 / P2|J-7221999c2a40966a / J-b8f32ef958bbdf61|10182331320 → 10606074138 → 13196816545 → 11871944190 → 7160678984|rocafort, valencia|1112886308 / living_street|8.784|0 / 0 / 0|Indeterminada (H)|
|33 / P2|J-7416dc4bbb638189 / J-c9f9f9b534bf4242|10181609591 → 13284262407 → 10181609587|balmes, conselldecent|1112801405 / living_street|7.349|0 / 0 / 0|Indeterminada (H)|
|34 / P2|J-74220f4df9057a8e / J-880c71054bfc72d7|2264456452 → 5927245600 → 4538123399|parallel, vilamari|237529482 / tertiary_link|16.005|0 / 0 / 0|Indeterminada (S)|
|35 / P2|J-799a975e692cfe9c / J-dd5a8fb17b34a357|10182331322 → 5693602702 → 10606074137 → 10182331327|arago, rocafort|1112886318, 1226819173 / living_street|13.377|0 / 0 / 0|Indeterminada (H)|
|36 / P2|J-868194c81da6c13f / J-f80d7facae0c856d|10182310913 → 10606074140 → 11376722914 → 10182310911|arago, comteborrell|1112886301 / living_street|11.367|0 / 0 / 0|Indeterminada (H)|
|37 / P1|J-a744df4b98294935 / J-b7fa90e598b0a408|4538123416 → 6428574637 → 4834501649|parallel, viladomat|601816557 / tertiary|13.579|0 / 4 / 0|Indeterminada (V)|
|38 / P1|J-c07b160b6afaac94 / J-df70d595e9bd4030|2264456451 → 13734642239 → 13734642241 → 13734642240|parallel, tapioles|753508653 / residential|13.823|0 / 1 / 0|Indeterminada (V)|
|39 / P2|J-dcdf832d34fd9407 / J-f863e3b5e5e9de21|10182331317 → 7160679789 → 13196816541 → 10182331319|rocafort, valencia|1112886309 / living_street|14.823|0 / 0 / 0|Indeterminada (H)|
|40 / P1|J-e50e6cbf53c65cfa / J-f1c34385c9ec5968|1479334915 → 750591202|calabria, roma|1409641110 / residential|12.444|0 / 1 / 0|Indeterminada (L)|
|41 / P1|J-e604474678f7d0ad / J-f3872b7e2b407b65|10177367824 → 11369838942 → 8172133833|calabria, conselldecent|1112400996 / living_street|8.240|0 / 1 / 0|Indeterminada (H)|
|42 / P1|J-faa95fda1a163f4a / J-fb64844b1484e2d0|1374636541 → 7260324279 → 12880645535|floridablanca, santantoni|591636792 / tertiary|17.843|0 / 0 / 4|Indeterminada (L)|

### Etiquetas originales de nodos y restricciones que deben conservarse

- Nodo `750591202`: `{"highway":"traffic_signals","traffic_signals":"signal"}`.
- Nodo `4397169303`: `{"crossing":"uncontrolled","crossing:markings":"zebra","highway":"crossing"}`.
- Nodo `10177367821`: `{"highway":"traffic_signals"}`.
- Nodo `10177414027`: `{"highway":"traffic_signals","kerb":"lowered","traffic_signals:direction":"forward"}`.
- Nodo `10181609587`: `{"highway":"traffic_signals","traffic_signals:direction":"forward"}`.
- Nodo `10181609600`: `{"crossing":"no","highway":"traffic_signals"}`.
- Nodo `10182331323`: `{"highway":"traffic_signals","traffic_signals":"signal"}`.
- Nodo `10182331329`: `{"crossing":"no","highway":"traffic_signals","traffic_signals:direction":"forward"}`.
- Nodo `10182338467`: `{"crossing":"no","highway":"traffic_signals","traffic_signals:direction":"forward"}`.

Relaciones de giro que usan alguno de los nodos como vía:
- Relación `11311515`, `no_left_turn`, nodo(s) `30238385`.
- Relación `12185638`, `no_left_turn`, excepción `bus`, nodo(s) `4834501662`.
- Relación `12185651`, `only_straight_on`, nodo(s) `4538123416`.
- Relación `12230877`, `only_straight_on`, nodo(s) `4538123399`.
- Relación `12295453`, `only_straight_on`, nodo(s) `2189785046`.
- Relación `12295454`, `only_straight_on`, nodo(s) `2189785046`.
- Relación `12904222`, `only_straight_on`, nodo(s) `4538123419`.
- Relación `13266966`, `no_left_turn`, nodo(s) `6833338778`.
- Relación `16053662`, `no_left_turn`, nodo(s) `4538123419`.
- Relación `16446483`, `only_straight_on`, nodo(s) `4834501645`.
- Relación `16446484`, `only_straight_on`, nodo(s) `4538123409`.

Una agrupación semántica no puede borrar ni sustituir estos nodos vía por un nodo artificial; el grupo, si se aprobara, tendría que referenciar sus miembros y conservar restricciones y conectividad originales.

### Impacto observado, no efecto garantizado de una corrección

- Las 42 parejas comprenden 78 unidades y 37 componentes candidatos. **5 accidentes únicos ya confirmados** están asignados a unidades de estas parejas: 2024|2024S007450, 2024|2024S001268, 2024|2024S002741, 2024|2024S004263, 2024|2024S005513.
- **27 accidentes únicos sin asignación confirmada** contienen ambos miembros de alguna pareja entre candidatos. No son 27 resoluciones posibles demostradas: pueden tener más candidatos, bordes o conflictos. Los cinco casos sin otros bloqueos detectados del diagnóstico anterior siguen siendo una oportunidad condicionada, no una asignación nueva.
- Las **153 soluciones** visitan con confirmación al menos una de las 78 unidades. **62 soluciones** (32 driving, 30 cycling) visitan ambos miembros de alguna de **5 parejas**: no son 62 visitas duplicadas demostradas ni 62 rutas que necesariamente cambiarían.
- Prioridad principal: Roma/Urgell, pareja `J-1d577b87cd4d6e04 / J-81755876d64af1f2`, reúne 4 accidentes candidatos y 28 soluciones con ambos miembros visitados. Roma/Calàbria, `J-e50e6cbf53c65cfa / J-f1c34385c9ec5968`, reúne el quinto caso condicional. Los pares Tamarit/plaza Conxa Pérez Collado requieren especial cuidado: son accesos peatonales distintos, no un duplicado certificado por compartir nombre de plaza.
- **Efecto real demostrable de corregir las unificaciones justificadas: ninguno cuantificable, porque no hay una unificación certificada en esta revisión.** No se estima ganancia de cobertura, accidentes resueltos o variación de indicador como si se hubiese aprobado una agrupación. Los recuentos anteriores miden incidencia sobre unidades candidatas, no beneficio de corrección.

Incidencias individualizadas de las parejas prioritarias:
- J-031cac696cf21212 / J-6309d774486e57e3: accidentes confirmados ninguno; candidatos con ambos miembros 2025|2025S003283; 0 soluciones con visitas confirmadas a ambos.
- J-147b9637d5ab5bd1 / J-a5f3e104e6d1ade3: accidentes confirmados ninguno; candidatos con ambos miembros 2024|2024S001097, 2024|2024S001639, 2024|2024S006097; 0 soluciones con visitas confirmadas a ambos.
- J-1d577b87cd4d6e04 / J-81755876d64af1f2: accidentes confirmados ninguno; candidatos con ambos miembros 2024|2024S001489, 2024|2024S001585, 2024|2024S002076, 2025|2025S000891; 28 soluciones con visitas confirmadas a ambos.
- J-231f56cb85f2126c / J-9ed44b21e3e14235: accidentes confirmados ninguno; candidatos con ambos miembros 2024|2024S006827, 2024|2024S007175, 2025|2025S000081, 2025|2025S004647, 2025|2025S004974; 0 soluciones con visitas confirmadas a ambos.
- J-24a499b7709cd8e7 / J-7d81e5f5ba93cbf3: accidentes confirmados ninguno; candidatos con ambos miembros ninguno; 30 soluciones con visitas confirmadas a ambos.
- J-2f5e6a639a4591ee / J-4f6b1c84316e524f: accidentes confirmados ninguno; candidatos con ambos miembros 2024|2024S004688; 0 soluciones con visitas confirmadas a ambos.
- J-3a1dcb3215b99086 / J-68bd75dfd0b321ac: accidentes confirmados 2024|2024S007450; candidatos con ambos miembros ninguno; 0 soluciones con visitas confirmadas a ambos.
- J-43ddb69ab0b3b363 / J-68bd75dfd0b321ac: accidentes confirmados 2024|2024S007450; candidatos con ambos miembros ninguno; 2 soluciones con visitas confirmadas a ambos.
- J-45a60e47f3161bd2 / J-665a7fa1069dd31a: accidentes confirmados ninguno; candidatos con ambos miembros 2024|2024S002133, 2024|2024S003620, 2024|2024S006478, 2025|2025S001451, 2025|2025S003058, 2025|2025S004772; 0 soluciones con visitas confirmadas a ambos.
- J-4d6710526d0e967a / J-7d81e5f5ba93cbf3: accidentes confirmados ninguno; candidatos con ambos miembros ninguno; 30 soluciones con visitas confirmadas a ambos.
- J-53f07b4fa5ada706 / J-cd3f141213c32026: accidentes confirmados 2024|2024S001268, 2024|2024S002741, 2024|2024S004263, 2024|2024S005513; candidatos con ambos miembros ninguno; 0 soluciones con visitas confirmadas a ambos.
- J-652d2ec257dea149 / J-dc5434826fc14269: accidentes confirmados ninguno; candidatos con ambos miembros 2024|2024S000819; 0 soluciones con visitas confirmadas a ambos.
- J-68bd75dfd0b321ac / J-724ff1dc39947b24: accidentes confirmados 2024|2024S007450; candidatos con ambos miembros ninguno; 0 soluciones con visitas confirmadas a ambos.
- J-a744df4b98294935 / J-b7fa90e598b0a408: accidentes confirmados ninguno; candidatos con ambos miembros 2024|2024S001103, 2024|2024S003359, 2025|2025S001682, 2025|2025S003304; 0 soluciones con visitas confirmadas a ambos.
- J-c07b160b6afaac94 / J-df70d595e9bd4030: accidentes confirmados ninguno; candidatos con ambos miembros 2025|2025S001933; 0 soluciones con visitas confirmadas a ambos.
- J-e50e6cbf53c65cfa / J-f1c34385c9ec5968: accidentes confirmados ninguno; candidatos con ambos miembros 2024|2024S002701; 0 soluciones con visitas confirmadas a ambos.
- J-e604474678f7d0ad / J-f3872b7e2b407b65: accidentes confirmados ninguno; candidatos con ambos miembros 2025|2025S003283; 0 soluciones con visitas confirmadas a ambos.
- J-faa95fda1a163f4a / J-fb64844b1484e2d0: accidentes confirmados ninguno; candidatos con ambos miembros ninguno; 4 soluciones con visitas confirmadas a ambos.

Estas incidencias se obtienen por uniones de IDs de accidente y solución. Las fuentes son [events_enriched.json](outputs/sant-antoni-accident-participation/events_enriched.json), [soluciones y visitas archivadas](outputs/sant-antoni-multigraph-paths/solutions.json), `historical.nodal_component`. No se reejecutaron visitas, asignación, coste o indicadores.

### Recomendación y propuesta mínima condicionada

**Conservar la implementación actual por ahora.** Antes de tocar geometrías, decidir y validar qué constituye un complejo físico único frente a varias conexiones/instalaciones. Priorizar las dos parejas Roma y los cinco pares con ambos miembros visitados; confirmar límites y estratos con evidencia de disposición física independiente o revisión explícita del investigador. No basta añadir un umbral de distancia.

No hay propuesta de fusión inmediatamente ejecutable respaldada por esta clasificación. Si posteriormente se confirmara una pareja, la corrección mínima a preparar sería una **relación explícita de complejo → IDs U2/nodos/ways originales**, con evidencia, límites/puertas y estratos conservados; no colapsar nodos OSM ni borrar restricciones. Su incorporación a asignación, recuentos y visitas requeriría autorización y validación separadas. Ni el grupo semántico ni la fusión de sus polígonos se implementan aquí.

Archivos a revisar solo tras esa aprobación concreta: `territory.py::build_units`; `support.py::assign_events/allocation/count_envelopes`; `spatial.py::interval_ledger/visits/ordered_gate_pairs/evaluate_solution`; `visits.py::episodes/classify_visit`; `correspondence.py::ParallelProofs`; `context_history.py::CorridorContext`; y el vínculo de soporte/namespaces de `osrm_index.py`. No sería necesario cambiar rutas, costes GLIMS ni perfiles OSRM. La lista de intervención hipotética no autoriza modificar esos archivos.

**DEC-010 queda pendiente hasta que el investigador apruebe una modificación concreta.** No se introducen ventanas de 100 metros; tampoco se obtiene una aprobación científica por el mero hecho de haber revisado las 42 parejas. Se añade esta evidencia al registro único y no se cambia la skill, que ya exige esa trazabilidad.



## TEC-016 - Integracion controlada de caminos parciales archivados (2026-11-17)

**Estado tecnico: IMPLEMENTADA; validacion cientifica del indicador: PENDIENTE. Autorizacion de ejecucion: DEC-015 APROBADA. Incorporacion definitiva: PENDIENTE de revision humana.**

- Implementacion unica: `src/archived_path_pilot.py`, despacho en `src/workflow.py`, `config/archived-path-pilot.json`, `tests/test_archived_path_pilot.py`. Resultado vigente: `outputs/sant-antoni-archived-path-results`;13 soluciones separadas, no cambio del conjunto oficial153.
- Eleccion reproducible del padre: primer plan original por ID, primer tour y tramo con igual par dirigido de snapping. Punto interior determinado por maxima desviacion respecto al padre, fuera de nodos OSM conocidos; no se escoge por accidentes. Un tour completo solicitado al mismo perfil, con hints de servicio, una restriccion interior orientada y alternatives=false. Ni nueva entrega ni concatenacion de caminos independientes.
- Condiciones de aceptacion: geometria ordenada del camino archivado y anotaciones dirigidas conservadas; demas piernas intactas; snapping, clientes,61paquetes, orden, tours y servicio intactos; capacidad y480min GLIMS. Precisions tecnicas:1e-7grados,1mm en intervalos anotados,0,2m/0,2s en totales redondeados; un vertice adicional solo se acepta colineal y monotono dentro de0,15m, conservando vertices originales y sentido. Vertices consecutivos iguales son una misma pasada, no reentradas. No acredita normativa externa ni factibilidad de masa/volumen desconocidos.
- Coste recalculado mediante funcion/catalogo originales GLIMS, sin nuevos conceptos. Preparacion se mantiene en tiempo y se excluye del coste conforme a GLIMS. Referencias matrix_* y plan conservadas como referencia del padre, no metricas del nuevo recorrido. Deduplicacion por geometria dirigida, servicio/entregas y distancia acumulada de servicio, tours sin depender de su orden en la lista. Comprobacion adicional ignora vertices colineales de conformacion:13 nuevas no equivalentes a153 ni entre si.
- Evidencia medida:16 evaluadas =13 integradas (2 driving,4 cycling,7 walking),0 duplicadas,3 incompatibles,0 no evaluables. Rechazadas cycling-P04, cycling-P05 y walking-P02: el perfil no conserva el camino parcial dirigido exacto en el tour completo propuesto; no demuestra que sean caminos ilegales. No se intenta otro camino/punto para rescatarlas.
- Historicos actuales observados: mismo indice OSRM-U2 y capa contextual, sin reasignar1391 eventos, sin modificar U2 ni imputar desconocidos; lineal/nodal separados. Sensibilidad de niveles no especificados conservada. Cobertura contextual de las nuevas:95,65-96,20% driving;80,28-85,17% cycling;76,02-77,72% walking. Cobertura no implica validez completa y no equivale a cobertura estricta.
- Comparacion experimental153 frente a166: driving frente3->2, entra pilot-driving-P01 y salen driving-001/028; cycling3->3 sin cambios; walking24->25 entra pilot-walking-P03, sin salidas originales. Ponderada recupera2->2/3->3/24->25; epsilon3->2/3->3/24->25. Se mantienen grupos por modalidad y tolerancias anteriores; ponderada normaliza por conjunto. No se suman componentes nodales. Driving-P01 tiene menor cobertura que su padre (-0,566pp): no interpretar su ventaja parcial como seguridad del recorrido completo.
- Trazabilidad de fallos tecnicos, conservados sin reescribir salidas: `sant-antoni-archived-path-pilot` recoge HTTP400 de bearings decimales (sin rutas); `sant-antoni-archived-path-validation` archiva16 respuestas completas tras corregir formato, pero su lector inicial fallo por acceso a annotation de nivel incorrecto y vertices repetidos. `sant-antoni-archived-path-assessment` documenta un fallo de clave de manifiesto Windows durante replay. La salida vigente reevalua exactamente las mismas16 respuestas sin HTTP, verificando hashes y peticiones; no son nuevas candidatas ni busqueda adicional. Solo hay una implementacion activa.
- Verificacion:12 pruebas correctas; reproduccion de153 costes originales; hashes originales153/contexto/Pareto/participacion/U2 intactos; comprobaciones adicionales de integridad, costes, duplicados fisicos incluso con vertices colineales y conservacion de distancias sobre13 resultados. Guardia y snapshots externos: ninguna diferencia en GLIMS/hybrid. No commit/push/merge ni cambio de rama.
- Recomendacion tecnica: someter13 a revision, no incorporarlas automaticamente ni ampliar aun. Hay diversidad recuperable y cambios descriptivos del frente, pero persiste limitacion de comparabilidad por soporte parcial. DEC-010 y la formula cientifica final permanecen pendientes; esta evidencia no aprueba imputacion, agregacion nodal o probabilidad individual.

### Historial complementario - 2026-11-17

|Registros|Fuente y cambio|Efecto|
|---|---|---|
|DEC-015|Autorizacion expresa del investigador de maximo16 candidatas completas sobre caminos archivados y planes intactos.|Ejecucion piloto aprobada; incorporacion oficial y ampliacion posterior pendientes.|
|TEC-016 / DEC-015|13 nuevas validas,3 rechazadas; pruebas y comparacion exploratoria por modalidad registradas.|Derivados separados;153, costes anteriores, U2, accidentes y Pareto anterior intactos.|



## DEC-016 - Diagnostico dirigido de correspondencia espacial de153+13 (2026-11-17)

- **Estado: APROBADA PARA EVALUACION.** Fuente: solicitud actual expresa del investigador tras el piloto. No es aprobacion de correcciones o reglas nuevas.
- Mantener originales153 y piloto13 separados, mismas rutas/planes/costes/datos. Cuantificar causas, denominadores y cobertura; evaluar testigos geometricos, topologicos y de linaje para propuestas, sin adoptarlas, sin nuevas rutas ni Pareto/imputacion.
- Justificacion documentada: determinar que correspondencias pueden mejorarse con evidencia suficiente y presentar primero los resultados para revision. No inventar una justificacion retrospectiva para asignaciones anteriores.
- Alternativas no autorizadas: proximidad como prueba suficiente, homologar niveles desconocidos, elegir un contorno como calzada, fusionar intersecciones o relajar globalmente reglas para mejorar cobertura.
- Consecuencia: solo diagnostico nuevo y propuestas pendientes. DEC-010, formula final, adopcion de13 y ampliacion posterior mantienen sus estados anteriores.

## TEC-017 - Evidencia diagnostica de fragmentos desconocidos OSRM-U2 (2026-11-17)

**Estado: DECISION TECNICA IMPLEMENTADA (diagnostico); correcciones espaciales y validacion cientifica: PENDIENTES.** Referencias: `src/spatial_gap_diagnostic.py`; `outputs/spatial-gap-diagnostic/README.md`, `coverage.csv`, `causes.csv`, `context_rules.csv`, `installations.csv`, `fragments.json`, `examples.json`, `topology_proofs.json`, `checks.json`. No se cambia ningun evaluador/asignacion.

- Metodo: lectura de ledgers y asociaciones archivadas, emparejados por posicion e intervalo/nodos/metros; causas primarias exclusivas reutilizando correspondence.classify_piece y dimensiones secundarias de motivo contextual e infraestructura, no sumables entre si. Acumulados por pasadas, no longitud de red unica.153 y13 separados; no modificar representacion U2 ni1391 eventos historicos.
- Evidencia:2807 registros distintos de fragmentos,134 ejemplos seleccionados reproduciblemente (hasta3 por causa/conjunto/modo, impacto acumulado descendente y desempate ID). Cada ejemplo permite localizar archivo, tour y posicion, nodos dirigidos, segmento/way, firma literal, evidencia y fallos. No es muestra aleatoria.
- Cobertura espacial estricta/contextual originales: driving93,20/93,48%; cycling65,61/82,26%; walking55,69/77,88%. Piloto: driving95,43/95,92%; cycling66,03/83,40%; walking53,65/77,15%. Son agregados ponderados por metros anotados. La estricta heredada incluye relaciones contextuales previamente aceptadas, no equivalencia de exposicion.
- Cobertura LINEAL estricta/contextual evaluable originales:76,63/76,91%;57,41/74,06%;44,98/67,09%. Piloto:79,10/79,59%;56,47/73,84%;43,49/66,93%. Las intersecciones quedan fuera de lineal y no se imputan como desconocidos. Denominador invalido es problema separado: originales0/159,79/726,22m; piloto0/15,23/49,84m.
- Sin asociar originales:18,486km driving;65,054km cycling;190,869km walking. Piloto:0,481/4,964/19,028km. Driving original:8,376km puertas/intersecciones y7,348km solapamiento/segmentacion,85,1% combinado. Cycling:36,098km puertas/intersecciones (55,5%). Walking:83,624km aceras,42,310km pasos peatonales,28,485km puertas/intersecciones,26,698km contornos;94,9% combinado. La etiqueta primaria puede ocultar problemas secundarios; no es causalidad demostrada.
- Geometria/anotacion inconsistente y linaje ausente:0m entre desconocidos examinados; no certifica snapping externo. Linaje multiple originales cycling/walking1,025/1,586km y piloto87,23/154,16m:10 pares dirigidos (5 no dirigidos) pertenecen a bordes compartidos area=yes de ways893832409/410/411 (Parlament/Borrell). No elegir uno por nombre o por perfil ni convertirlos en ejes.
- Se prueban308 pares con ParallelProofs.prove y pertenencia del intervalo: nombre explicito, firma, alineacion, limites y caminos a ambas puertas sin usar eje como atajo.8 pares con testigos de contexto afectan615,18m driving originales (10 registros agregados), pero todos tienen candidatos competidores. Fallos restantes: semantica176, alineacion50, caminos a ambas puertas24, componente14, nombre13, puertas10, limites8, firma5. Prueba no dirigida contextual no demuestra conectividad modal ni permite cambiar instalacion/exposicion.
- Ganancia adicional UNIVOCA demostrada:0m/0pp en cada conjunto/modo con estas comprobaciones. Queda todo el desconocido anterior.615,18m corresponden a evidencia parcial bloqueada, no a recuperacion; techo condicional driving original+0,217pp SOLO si se resuelven competidores mediante evidencia y aprobacion. No extrapolar a otros casos ni presentar como ganancia garantizada. No se ha demostrado que toda correccion futura sea imposible.
- Casos concretos: driving-001,tour1,pieza175 (Viladomat,way591637631, dos J); pieza250 (Paral.lel,way601816556, C-e18017da2ec8fb8d vs C-9b89d608a835207b); piezas386-387 (way992680003,parking subterraneo layer=-1/tunnel=yes); cycling-001,tour1,pieza18 (carril bici Urgell,way493086071); walking-001,tour1,pieza7 (acera Mallorca,way885649136, relacion rechazada); tour2,pieza170 (dos contornos Parlament/Borrell). Posiciones desde0, tours desde1. Ver JSON para todos los testigos.
- Recomendacion PENDIENTE: revisar primero8 pares testificados driving y decisiones explicitas sobre sus competidores, sin eliminar pendientes automaticamente. Para mayor impacto, validar puertas/pasos y diferencia instalacion completa/corredor corto en cycling/walking; no bajar umbrales globalmente. Mantener contornos y denominadores separados. Revisar correspondence.ParallelProofs/context_history.CorridorContext; intervalos y visitas en spatial/visits; cambios de limites o denominador en territory.build_units requeririan aprobacion, con invalidacion posterior de namespaces osrm_index. No se modifican esos archivos.
- Conservacion comprobada por hashes antes/despues de fuentes congeladas, alineacion de fragmentos y suma exclusiva de distancias/causas.0HTTP,0escrituras de indice,0asignaciones modificadas, sin importaciones GLIMS, extraccion PBF, nuevas rutas ni optimizacion/Pareto. Guardia restringe todas las escrituras al experimento. Registro y README se actualizan; la skill local ya exige trazabilidad y no se modifica. No commit/push/merge.

### Historial complementario - diagnostico espacial 2026-11-17

|Registros|Fuente y cambio|Efecto|
|---|---|---|
|DEC-016 / TEC-017|Solicitud expresa de diagnostico de153+13 y evaluacion de correspondencias con evidencia.|Solo diagnostico y propuestas; no cambios de reglas, U2, asignaciones, rutas, costes, datos o Pareto.|
|DEC-010 / DEC-015|Se conservan sus estados y evidencias originales.|Correcciones de intersecciones y adopcion oficial de13 siguen pendientes; ninguna aprobacion implicita.|


## DEC-017 - Evaluacion de agregacion por corredores de calle (2026-11-17)

**Estado: APROBADA PARA EVALUACION.** Fuente: solicitud adjunta actual del investigador: hipotesis de agrupar infraestructuras vinculadas a la misma calle. NO aprueba sustituir U2, indicador, Pareto ni datos/asignaciones.

Se autoriza una capa experimental separada, conservando identidades/geometrias, nombres, linaje, topologia, direccion, niveles, limites e intersecciones; comparacion sobre153 y13 separados, ejemplos y validacion con identidades ocultas. No pertenencia confirmada solo por nombre/proximidad; sin evidencia independiente, relacion provisional. No equivalencia de exposicion entre acera/calzada/carril bici. Se conservan todas las decisiones anteriores y su justificacion; DEC-010 y adopcion oficial del piloto siguen pendientes.

## TEC-018 - Capa experimental agregada y validacion (2026-11-17)

**Estado: DECISION TECNICA IMPLEMENTADA para evaluacion; ADOPCION Y VALIDACION CIENTIFICA PENDIENTES.** Codigo unico `src/street_aggregation_evaluation.py`; controles `tests/test_street_aggregation.py`. Salida vigente `outputs/street-aggregation-boundary-validation`; resumen actual README. La primera ejecucion `street-aggregation-evaluation` se conserva como sensibilidad no recomendada del contacto con limites J, no otra implementacion activa.

- Representacion:242 grupos de referencia (144 con varias unidades) de982 corredores U2, por nombre normalizado/firma literal iguales y nodos OSM compartidos reales. No fusion por nombre aislado; no modifica geometria, red de circulacion ni intersecciones. infrastructure_membership.json conserva relaciones y referencia a geometria original, way/segmento/nodos/direccion/acceso/firma. No se reasignan accidentes.
- Predictor de pertenencia por intervalo, no instalacion completa: mismo nombre/firma, ejes completos no duplicados, proyeccion longitudinal, alineacion>=0,95, distancia<=18,25m (valores previos, sin ajustar por aciertos). Grupo candidato unico; se conserva ambiguedad local U2 y se exige denominador local unico/valido para cobertura lineal. Testigo de conectividad mediante nodos del componente OSM de la misma calle/firma; no prueba permiso de transferencia modal ni instalacion donde ocurrio un accidente. Sin testigo independiente toda relacion nueva sigue PROVISIONAL.
- Cruces: pasos peatonales/ciclistas como conectores no lineales, sin visitas confirmadas nuevas. Contornos y linaje multiple no resueltos. La sensibilidad0,25m de contacto J producia aparentes mejoras submetricas de borde en driving/walking. Se detectaron, no se adoptaron y se endurecio la exclusion experimental a longitud de interseccion>1e-6m (solo tolerancia numerica), manteniendo los limites oficiales intactos. Salida vigente no absorbe esos bordes.
- Resultado153: driving cobertura contextual93,477233% sin cambio; cycling82,261872%->82,294578% (+0,032706pp); walking77,880524% sin cambio. La estricta permanece93,198916%/65,612296%/55,686627%. Piloto13: contextual95,922147%/83,401113%/77,152783%, sin nuevas asociaciones. Estricta95,427313%/66,027583%/53,650387%, sin cambio.
- Solo119,947419m acumulados adicionales, cycling original,4 fragmentos/10 ocurrencias/3segmentos/2ways de Gran Via:1319970876 y1324882851, grupo S-754a31ef0f9afc8b, referencia C-298af4ddc1cbf25a. Union geometrica OSM62,707693m; no km de eje unico de calle. Todas con testigo OSM contextual, nivel no especificado;0 confirmadas externamente. Proporcion de asociaciones nuevas realmente correctas NO ESTIMABLE sin evidencia independiente. No equiparar100% de testigos a100% de precision.
- Lineal contextual evaluable cycling original74,062035%->74,094741%; otras modalidades/conjuntos sin cambio. Denominadores invalidos permanecen separados y sin modificar. Restante sin ni siquiera propuesta provisional: originales18,486303/64,933991/190,868672km; piloto0,481308/4,963729/19,027660km. No cero/imputacion sobre ese resto. Intersecciones y nodal no se suman a lineal.
- Validacion oculta:1012 fragmentos unicos de linaje directo conocido; unidad/estado/evidencia ausentes del predictor.1012 acuerdos internos,0 falsos positivos/ambiguos/no resueltos respecto a etiquetas conocidas. Bloques completos por calle/firma en folds; sin entrenamiento ni ajuste de parametros, sin etiquetas relacionadas en entrenamiento. Mapa fijo (ejes/grupos OSM) visible: es reconstruccion interna, NO evaluacion externa ni generalizacion a calles sin referencia. No extrapolar esos aciertos a nuevas infraestructuras. No existen etiquetas independientes nuevas suficientes para estimar precision externa.
- Ocho controles contrafactuales correctos: calle ajena, firma de nivel incompatible, area, paso peatonal, nombre faltante, borde J submetrico, etiqueta oculta contaminada y control positivo. Checks de particion sin doble contar, hashes congelados de153/13/U2/accidentes/Pareto/costes anteriores conservados,0HTTP,0cambios oficiales. Ningun repositorio externo importado/modificado, sin commit/push/merge.
- Ejemplos: cycling-path-018/tour1/pieza157 (way1319970876,separacion maxima18,241m,66,794m acumulados); cycling-path-047/tour2/piezas403-405 (way1324882851,53,153m acumulados). Son sensibles al margen18,25m y a niveles desconocidos. walking-001/tour1/pieza7 (acera Mallorca885649136) sigue sin resolverse. examples/fragments JSON conservan las causas y candidatos, incluyendo esquinas, contornos, pasos y niveles.
- Recomendacion: mantener U2; como complemento, adjudicar independientemente los2ways ciclistas antes de incorporar esas relaciones. Esta agregacion conservadora no demuestra mejora relevante walking/cycling ni solucion del soporte incompleto; no sustituir representacion ni ampliar bandas automaticamente. La conclusion se refiere al algoritmo probado, no a imposibilidad de otras alternativas. No se adopta ninguna correccion, indicador o frente nuevo.

### Historial complementario - agregacion experimental 2026-11-17

|Registro|Fuente/cambio|Consecuencia|
|---|---|---|
|DEC-017|Solicitud adjunta del investigador autoriza evaluar, no adoptar, agregacion por calle.|Capa experimental separada sobre mismos153+13.|
|TEC-018|Evaluacion, sensibilidad de bordes, validacion interna y controles.|119,947m provisionales cycling original; ninguna mejora estricta/adopcion oficial; revision pendiente.|


## DEC-018 - Comparabilidad con soporte espacial parcial (2026-11-17)

**Estado: APROBADA PARA EVALUACION.** Fuente: solicitud adjunta actual del investigador. Autoriza analisis experimental de153,13 y166, separados por procedencia/modalidad, sin adoptar correcciones ni nueva formulacion o sustituir Pareto.

- Objeto: intervalos comunes evaluables, distintos evaluables y desconocidos; dominancia parcial frente a cualquier conclusion sobre indice completo. No comparar por porcentaje de cobertura solo. Sensibilidades justificadas, sin cotas inventadas ni imputaciones. Nodal independiente.
- Limites: no adoptar capa agregada ni4 provisionales Gran Via; rutas/planes/clientes/costes/U2/accidentes/indicadores y frentes originales inmutables. No frente conjunto entre modalidades. Esperar aprobacion antes de cambios metodologicos.
- Justificacion documentada: evaluar hasta que punto es defendible la comparacion coste-indice observado con informacion parcial. No se cambia la variable cientifica DEC-001 ni exposicion DEC-003, ni se adopta formula final DEC-002/007.

## TEC-019 - Comparabilidad de intervalos y dominancias (2026-11-17)

**Estado tecnico: IMPLEMENTADA para evaluacion; hipotesis de extension y decisiones cientificas definitivas PENDIENTES.** Modulo `src/partial_support_comparability.py`; `tests/test_partial_support_comparability.py`; resultados `outputs/partial-support-comparability`. README sintetiza la conclusion, tablas por solucion/cobertura/pareja, frentes y ejemplos con procedencia. No se toca ningun evaluador oficial.

-166 registros metricos reutilizados, separados153/13;4986 parejas unicas intramodales en166 (630driving,1275cycling,3081walking). Subconjuntos153=4198parejas;13=28parejas. Sin nuevas rutas ni servicios externos. Los proxies son los oficiales por motorised/cycling/pedestrian; nodal y visitas candidatos/confirmados separados. No se incorporan4 provisionales Gran Via.
- Medida de intervalos dirigida por segmento,u->v y referencia lineal. Barrido de intervalos con densidad metros OSRM/longitud geometrica, multiplicidad conservada; comun evaluable exige mismo intervalo y unidad U2 valida. Distintos evaluables se informan por alternativa, no se fuerza emparejamiento; resto mantiene sin asociar y denominador invalido separados. Linaje opaco no acredita identidad fisica: identidad de tour archivado solo sirve para un supuesto condicional de cancelacion. No sustituir ruta por su parte comun.
- Las166 tienen resto lineal no evaluable. Las4986 parejas siguen incompletas para una conclusion incondicional del recorrido. En153 hay2442dominancias parciales (463/725/1254 por modo); en13 hay17 (1/4/12); en166 hay2865 (525/862/1478). Todas reproducibles sobre descriptor parcial, no riesgo individual.
- Criterio de sensibilidad sin porcentaje arbitrario: cambio de dominancia/orden del proxy al excluir contexto nuevo con nivel no especificado o usar soporte estricto heredado.31parejas sensibles en153 y36en166 (3driving,33cycling),0en13; walking0 a esas exclusiones, sin demostrar robustez ante desconocido. No reasignar como cero lo excluido: son descriptores parciales de escenarios separados.
- Frentes de153 y166 reproducidos exactamente; todos sus ID permanecen en las sensibilidades probadas. Original3/3/24, aumentado2/3/25; piloto1/2/1. Ponderada/epsilon originales2/3,3/3,24/24; aumentados2/2,3/3,25/25. Son metodos de seleccion de alternativas finitas condicionados al soporte observado, no optimizacion definitiva ni adopcion de otro indice.
- Hipotesis algebraica evaluada, NO adoptada: H_i=P_i+integral q(x)dU_i(x), q>=0/invariante en misma instalacion dirigida; asignaciones y valores observados fijos. Si hay dominancia observada y U_ganador<=U_otro punto a punto, sin conflicto de definicion, persiste la dominancia para toda extension de esa familia.28certificados driving (los mismos en153 y166),0cycling/walking/piloto. No se asigna q ni se exige que el resto valga0. MTOL1e-6m es precision numerica, no cobertura minima cientifica.
- Alcance de esos certificados: solo extension LINEAL que mantiene la base confirmada fija; no resuelve accidentes inciertos dentro de unidades conocidas, errores de asignacion, identidad fisica pendiente ni suma nodal/lineal. No garantiza dominancia de seguridad completa. Las demas dominancias no superan este criterio suficiente; no se afirma demostrar su inversion.
- No hay cotas superiores empiricamente justificadas para la contribucion desconocida con la formulacion/datos actuales; no se utiliza maxima densidad observada ni coeficiente comun como cota. observed_margin_for_unknown_difference es margen algebraico para perder ventaja, no imputacion o limite empirico. Desconocido exclusivo del ganador permite una inversion bajo alguna extension no acotada, sin afirmar que suceda en realidad.
- Todos los puntos de frentes tienen soporte incompleto. driving-002 y cycling-001 son minimos de coste estrictamente unicos originales/aumentados: no dominancia por COSTE para cualquier segundo descriptor finito, no ventaja historica. En13:pilot-driving-P01,pilot-cycling-P01,pilot-walking-P03. No se certifica frontera cientifica completa para ningun punto.
- Evidencia contra porcentajes como comparabilidad:232parejas walking en166 con porcentaje igual y medida desconocida exclusiva distinta. walking-001/027 tienen coste36,625EUR,proxy5,793063 y2585,247m no evaluables cada una, pero552,627m desconocidos exclusivos por alternativa. cycling-path-019/029 difieren solo0,002886pp de cobertura; cambia la dominancia al excluir contexto nuevo. driving-030/036:614,603m desconocidos comunes, mismo proxy27,996213 ycostes16,190450/16,192092EUR; cancelacion condicional sin imputation.
- Recomendacion: mantener analisis actual como resultado EXPLORATORIO cientificamente defendible de coste-indice lineal PARCIAL observado sobre conjunto finito, con cobertura y sensibilidades. No afirmar ruta mas segura, riesgo completo, probabilidad o accidentes evitados. No reformular silenciosamente objetivo cientifico; para presentar una optimizacion de siniestralidad completa como resultado principal falta aprobar formulacion operativa y tratamiento de informacion parcial. Mantener nodal aparte y decisiones anteriores pendientes.
- Ocho pruebas correctas de multiplicidad/partiales/direccion/porcentajes/unknown/unidades/opacidad, particiones conservadas, hashes153/13/U2/historicos/costes/Pareto verificados antes/despues,0HTTP/0imputaciones/0cambios oficiales. Skill consultada y aplicada; no necesita modificacion. No commit/push/merge ni cambios externos.

### Historial complementario - comparabilidad 2026-11-17

|Registro|Fuente/cambio|Efecto|
|---|---|---|
|DEC-018|Solicitud adjunta del investigador autoriza evaluar comparabilidad parcial.|Analisis separado153/13 y166experimental; no adopcion cientifica.|
|TEC-019|Descomposicion dirigida de soporte, dominancias y sensibilidad.|4986parejas,28certificados lineales condicionales driving y36parejas sensibles en166; ningun resultado oficial cambiado.|

## DEC-019 — Cierre de la experimentación metodológica y preparación del artículo

**Estado: APROBADA para el alcance editorial.** Fuente: solicitud expresa actual del investigador. Consolidar exclusivamente resultados existentes y validados:153 principales separados por modalidad,13 como piloto independiente y166 únicamente como escenario aumentado. No iniciar auditorías, diagnósticos, agregaciones, recuperaciones de cobertura ni nuevas propuestas experimentales salvo un error concreto que invalide resultados. No reejecutar evaluaciones ni sustituir resultados oficiales.

Esta decisión cierra la fase de experimentación solicitada, sin adoptar una nueva fórmula, aprobar la agregación nodal o incorporar oficialmente el piloto. Mantiene el lenguaje «Frente exploratorio condicionado al soporte espacial observado», el carácter parcial del índice y las limitaciones científicas aprobadas.

## TEC-020 — Materiales editoriales reproducibles de Resultados

**Estado: IMPLEMENTADA para preparación editorial; revisión humana del manuscrito pendiente.** Carpeta `docs/article-results/`: RESULTADOS.md, DISCUSION.md, TABLAS.md, README.md, tres figuras en SVG y PNG300dpi, CSV de métricas/frentes/piloto, generador build_materials.py y PROCEDENCIA.json. El generador solo lee fuentes selladas y calcula rangos descriptivos/coordenadas gráficas; no importa ni ejecuta evaluadores, algoritmos, OSRM o GLIMS. Reutiliza el renderizador Figure existente. --render permite únicamente revisiones editoriales dentro de esa carpeta, comprobando previamente fuentes y archivos; no modifica resultados científicos.

Se presentan diez tablas con unidades y fuentes: caso, composición/rangos principales, selección ponderada/ε, vectores no dominados, cobertura, piloto, nodal y sensibilidad ya evaluada. Figuras: coste–índice principal, composición de cobertura y originales frente al piloto. Se revisaron visualmente y se corrigieron numeración, legibilidad y símbolos coincidentes; sin jitter ni interpolación como soluciones factibles. Se conservaron hashes y procedencia de las fuentes consumidas.

**Aclaración editorial respaldada por las métricas archivadas:** walking tiene24 soluciones principales no dominadas pero solo3 vectores coste–índice (multiplicidades16/3/5). pilot-walking-P03 aumenta a25 las soluciones no dominadas, pero coincide con el vector de3 originales; no introduce un compromiso coste–índice adicional. El piloto sí introduce una combinación no dominada nueva en driving. Esta aclaración mejora la interpretación de los textos anteriores sin cambiar ninguna solución, métrica o clasificación archivada.

Los tiempos son suma de tours, no duración paralela; el servicio es por parada de cliente, no por paquete. La demanda es una instancia simulada de GLIMS y la ubicación Ecopol está documentada, sin acreditar operación real, flota, masa o volumen. Los datos ausentes se declaran como limitaciones, no se estiman. No se repite la historia de diagnósticos en la narrativa del artículo ni se propone nueva experimentación.

### Historial complementario — preparación editorial

|Registro|Fuente/cambio|Efecto|
|---|---|---|
|DEC-019 / TEC-020|Cierre solicitado por el investigador y entrega de materiales del artículo.|Solo redacción, tablas y figuras derivadas de fuentes validadas;0rutas nuevas y0resultados oficiales recalculados.|


## DEC-020 - Evaluacion acotada de posibles zonas adicionales (2026-11-17)

**Estado: APROBADA PARA EVALUACION; adopcion de escenarios PENDIENTE.** Fuente: solicitud actual del investigador. Excepcion especifica a DEC-019: inventariar recursos Barcelona de GLIMS en lectura y evaluar una seleccion independiente, sin reabrir auditorias espaciales ni experimentos logisticos. No modificar Sant Antoni,153/13, Pareto o materiales del articulo. El articulo precedera al de GLIMS: no presentar clustering, asignaciones o resultados ineditos de ese proyecto como propios o independientes. Conservar IDs y procedencia; no forzar dos recomendaciones ni inventar demanda/microhubs.0OSRM,0rutas,0indices y0optimizaciones.

## TEC-021 - Inventario y seleccion independiente del clustering (2026-11-17)

**Estado: IMPLEMENTADA para evaluacion; cero casos adoptados o recomendados como listos.** Carpeta hermana experimental interna `../scenario-selection/`, separada de Sant Antoni y del articulo. CANDIDATOS.md, CRITERIOS_SELECCION.md, TRAZABILIDAD.md, RECOMENDACION.md, REPRODUCCION.md; configuracion selection_config.json; codigo reconstruct_selection.py; fuentes, hashes, versiones locales y comprobaciones en JSON/CSV. Las fechas de modificacion no se interpretan como publicacion.

- Universo:73barrios con codigo municipal y WKT EPSG:25831 originales. No se equiparan barrios, distritos, cajas, agrupaciones de establecimientos o perfiles GLIMS. Los catalogos de clustering y diseno D023 se conservan solo para auditoria; no entran en ranking. Se inventarian configuraciones disponibles y14registros zona-run de2ejecuciones archivadas, con clientes/archivos/metadatos, sin adoptar sus asignaciones. La ruta de mapping esperada por territory_ids.py falta en la ubicacion inspeccionada; no se inventan esos IDs.
- Origen:2Microhub entre2353instalaciones:2352Vanapedal-Estacio de Franca y2353Ecopol-Mercat del Ninot. Coordenadas exactamente iguales en catalogo previo y clasificado. Procedencia Manual validation/Validated microhub, sin referencia primaria fechada de los operadores ni capacidad/disponibilidad documentadas. No se convierte PUDO/warehouse en microhub.
- Regla propia:73poligonos por covers; pool GLIMS high_1000_seed_42 con1000IDs unicos, sin ambiguedades territoriales observadas. Conteo Haversine<=3000m (R6371008,8m) a ambos hubs; minimo8clientes solo como cribado de tamano. Preferencia de origen: dentro, mas clientes elegibles, menor distancia punto-poligono eID. No se usa asignacion GLIMS. Lista documental:un barrio contenedor por hub, fuera de Sant Antoni, sujeto al cribado; no equivale a seleccion definitiva. Regla explicitada tras inventariar recursos, no prerregistro.
- Requisitos completos:identidad espacial, origen documentado/condicionado, demanda independiente reconstruible, evidencia especifica de factibilidad para3modalidades, comparabilidad operativa, fuentes historicas y posibilidad de documentar cobertura. Contraste de red/morfologia entre viables sin features/arquetipos ineditos. Area/compacidad del poligono no prueban estructura vial ni pendientes; contraste de red queda no verificado.
- Resultado:46barrios con menos de8clientes referenciales en3km;24pendientes;2pre-candidatos condicionados;1baseline. Todos73registrados con motivos.0recomendaciones listas: falta demanda independiente y evidencia especifica de los nuevos casos, no se promete cobertura ni factibilidad con la sola existencia de perfiles.
- Pre-candidatos NO adoptados:04Sant Pere,Santa Caterina i la Ribera con Vanapedal2352,1,110km2,22clientes/167paquetes del pool;08l'Antiga Esquerra de l'Eixample con Ecopol2353,1,228km2,34/262. Todos dentro de3km del origen respectivo. Son pools sinteticos, no operaciones ni nuevas instancias8/61. Otros ejemplos:Barceloneta03=15/108,Raval01=27/209,NovaEsquerra09=27/201,Poblenou68=16/118; no excluidos por accidentes/coste/Pareto.
- Sant Antoni10:0,804km2,15/117en el pool pero instancia propia posterior8/61 intacta. No aparece como escenario nativo en catalogos/configuraciones/ejecuciones inspeccionados; no afirmar ausencia en todo GLIMS. No es un cluster renombrado, pero depende de demanda sintetica y componentes tecnicos GLIMS.
- Independencia:la regla geografica y el filtrado de CSVcongelados son reconstruibles sin ejecutar clustering. Eso NO prueba regeneracion independiente de ubicaciones/paquetes:pool producido por GLIMS; configuracion/codigo actual y semilla nominal no certifican su estado productor historico. Destinos/direcciones y poblacion originales existen, pero no aportan pedidos observados ni una definicion independiente de paquetes. Se requiere resolver procedencia independiente o declarar una base derivada GLIMS publicable/atribuida antes de afirmar independencia. No se copian algoritmos ni se fuerzan61paquetes.
- Historia2024/2025:solo existencia/hashes de4CSVpersonas/vehiculos, sin leer expedientes ni generar indices. PBF y productos OSRM inventariados sin extraccion/consultas. Radio3km es parametro analitico, no compromiso operativo o cobertura de red. Morfologia y cobertura nuevas no verificadas, sin estimaciones.
- Comprobaciones:1000IDs,73codigos,2hubs, coordenadas coincidentes, ranking sin resultados/etiquetas, hashes de fuentes usadas antes/despues y153/13/Pareto previo conservados. Guardia de escritura solo en carpeta nueva;0algoritmosGLIMS/0HTTP/0rutas/0indices. Solo se modifica este registro por mandato; Sant Antoni y materiales del articulo intactos. No commit/push/merge.

### Historial complementario - seleccion de escenarios

|Registro|Fuente/cambio|Efecto|
|---|---|---|
|DEC-020 / TEC-021|Evaluacion especifica solicitada, separando regla y procedencia de datos GLIMS.|Inventario73barrios,2pre-candidatos documentales,0recomendaciones listas; no adopcion ni experimentos.|


## DEC-021 - Tres instancias sinteticas armonizadas8/60 (2026-11-18)

**Estado: APROBADA para construccion; revision de instancias y ejecucion posterior PENDIENTES.** Fuente: solicitud adjunta actual del investigador. Barrios fijados: Sant Antoni/Ecopol, Sant Pere-Santa Caterina-la Ribera/Vanapedal y Antiga Esquerra/Ecopol.8clientes por muestreo uniforme sin reemplazo desde direcciones reales,60paquetes sinteticos positivos mediante regla comun. Los hubs son puntos reales de referencia, no operaciones observadas. No modificar Sant Antoni original8/61y153soluciones ni13piloto. No clustering/generador GLIMS, OSRM, optimizacion o accidentes. Sensibilidad40/60/80solo posibilidad futura con mismas direcciones, sin generar ni ejecutar. Esta autorizacion supera la fase de seleccion DEC-020 para PREPARAR esos tres casos; no adopta sus pools GLIMS ni autoriza experimentos logisticos.

## TEC-022 - Construccion independiente y reproduccion de instancias (2026-11-18)

**Estado: IMPLEMENTADA para revision de preparacion; factibilidad multimodal NO EVALUADA.** Carpeta hermana `../harmonized-instances/`: sources,inventory,instances,config.json,build_instances.py,acquire_sources.py,README.md,SUMMARY.json,PROCEDENCIA_FUENTES.json,REPRODUCIBILIDAD.json,MANIFIESTO.json. No se modifica el experimento previo ni materiales del articulo.

- BBDD_DUM sostenible:no localizado en ubicaciones revisadas Paper_Vehicles,Vehicles yGLIMS. No se afirma inspeccion de celdas ni ausencia fuera de ellas. Pagina de Castillo et al.(2024),DOI10.1186/s12544-024-00669-7,declara datos disponibles previa solicitud al autor. Comprobacion breve, sin contactar terceros ni prolongar investigacion; no se utiliza ese Excel.
- Descarga DIRECTA del Ayuntamiento el18-11-2026:direcciones taula-direle/recurso50c9b17f-d297-4668-bad4-e1c217580747; barrios20170706-districtes-barris/recurso b21fa550-56ea-4f4c-9adc-b8009381896e; nomenclator-bcn/recurso1a07ea44-f88d-4d86-ae0d-ff6e6a3d0bf2. Los3metadatos oficiales declaran CC-BY-4.0. Fuentes,URLfinales,obtencionUTC,ETag,Last-Modified,tamano ySHA256congelados. Version operativa=snapshot/hash; fechas historicas de catalogo no se homologan a edicion del CSV. Direcciones:Last-Modified03-11-2026. No se usa demanda deGLIMS.
- Poligonos oficiales por codigos10/04/08,ETRS89/EPSG:25831, transformacion always_xy aWGS84/EPSG:4326. Direcciones numeradas positivas con codigo/nombre oficial unico,coordenadas finitas,pertenencia administrativa univoca y concordancia con codigo. Clave postal=calle|numero|letra. Duplicados exactos conservan primera fila; identidad con coordenadas contradictorias se excluye. Diferentes identidades en coordenada exactamente igual se excluyen como CO-LOCALIZACION AMBIGUA, no error o duplicado fisico demostrado; esto limita la poblacion elegible y queda explicito para revision. Sin radio de deduplicacion,snapping o filtros por resultados/distancia al hub.
- Conteos del snapshot tras filtros:Sant Antoni1734filas consideradas/1073elegibles/661descartes(660co-localizaciones y1nombre no univoco); Ribera3183/2137/1046(todos co-localizados); Antiga2552/1537/1015(1014co-localizados y1desacuerdo codigo-geometria). Inventario por fila con motivos y3pools elegibles preservados. Son direcciones, no clientes o paquetes observados.
- Muestreo propio estandar:Fisher-Yates parcial sobre lista canonica por address_id,8sin reemplazo. SHA256(seed_hex|contador) y randbelow por rechazo de cola de256bits, sin sesgo modulo. Semilla maestra20261118,no calibrada a resultados; especifica por barrio=SHA256(BCN-HARMONIZED|20261118|codigo|addresses). Semillas completas en cadaJSON. No random,numpy ni codigo GLIMS de muestreo.
- Demanda:semilla COMUN SHA256(BCN-HARMONIZED|20261118|GLOBAL|packages),flujo separado;1por cliente mas52elecciones uniformes independientes entre8:1+Multinomial(52;1/8,...,1/8). Mismo perfil en los3casos para controlar composicion de carga,asignado a direcciones elegidas ordenadas porIDcanonico. C01-C08=[6,11,8,8,6,10,7,4],total60,minimo4,maximo11. Sintetico no calibrado,no demanda observada,no ajuste a rutas/capacidad/accidentes.
- IDs nuevos:BCN-H60-B10-N8-20261118,BCN-H60-B04-N8-20261118,BCN-H60-B08-N8-20261118. Cada unoCSV/JSONcon clientes,coordenadas,cantidades,origen ysemillas propios. No aliasan elcaso8/61. Reconstruccion completaDOSveces de pools,descartes,geometrias e instancias:payloadJSON yCSVidenticos byte a byte.24clientes,3totales60,enteros positivos,seleccion sin reemplazo ycoordenadas distintas estrictamente dentro del poligono. Original153/13/Pareto ymateriales del articulo verificados por hashes sin reevaluar.
- Entorno:Python3.12.2,Shapely2.1.2,pyproj3.7.2,PROJ9.5.1;interprete base existente,sin instalaciones ni cambios a entornosGLIMS. Adquisicion publica con acceso de red autorizado;generacion offline.0OSRM,0optimizacion,0calculos de accidentes.
- Microhubs:referencia preservada scenario-selection/microhubs.json,con procedencia interna del catalogoGLIMS. Ecopol2353=41.387859843303936,2.1543210445066454;Vanapedal2352=41.38475394059577,2.1857837813114736. Dependencia limitada a emplazamientos,no demanda/clustering. No afirma capacidad,flota o disponibilidad comercial. Ecopol fuera del nucleo Sant Antoni se documenta sin cambiar limites.
- Pendientes:no se prueba acceso modal,giros,entradas,altura,carga,horarios,snapping o rutas/tours/tiempos. Masa/volumen yoperacion real desconocidos. Haversine es descriptor posterior,no filtro de clientes ni distancia de red. Igual escala/perfil no demuestra causalidad exclusiva de morfologia;influyen ubicaciones yrelacion conhub. No escenarios40/80. No commit,push,merge o cambios externos. Revision humana antes de avanzar.

### Historial complementario - 2026-11-18

|Registro|Fuente/cambio|Efecto|
|---|---|---|
|DEC-021 / TEC-022|Diseno8/60en3barrios autorizado y construido con fuentes municipales directas.|3instancias para revision;original8/61 intacto;sin autorizacion de evaluacion modal uoptimizacion.|

## DEC-022 - Validacion tecnica de las tres instancias armonizadas (2026-11-23)

**Estado: APROBADA PARA VALIDACION Y PREPARACION; generacion posterior PENDIENTE.** Fuente: solicitud actual del investigador. Excepcion especifica a las restricciones de ejecucion de DEC-021: comprobar los24destinos existentes y3hubs por modalidad con consultas limitadas a servicios existentes; disponibilidad/distribucion de accidentes2024-2025 y transferencia de parametros GLIMS. Sin regenerar demanda, cambiar clientes, indices, U2, optimizacion completa o Pareto. Conservar original8/61y153soluciones y13piloto. No se adopta otro criterio cientifico ni se acredita legalidad con OSRM. La autorizacion no modifica DEC-010 ni la formulacion del indicador.

## TEC-023 - Conectividad y condiciones operativas de las instancias8/60 (2026-11-23)

**Estado: IMPLEMENTADA para validacion tecnica; acceso operativo y adaptacion del consumidor PENDIENTES.** Evidencia unica en `../harmonized-validation/README.md`, `RESULTS.json`, `connectivity.csv`, `points.csv`, `selected_addresses_review.csv`, `accident_availability.csv`, respuestas `raw/` y `http_manifest.json`. Reproduccion `validate.py --offline`; cuatro pruebas en `test_validation.py`. Configuracion externa por config.json/GLIMS_ROOT/BCN_RAW_DATA. Ningun resultado oficial sustituido.

- Consulta acotada:9matrices9x9y9cadenas tecnicas de continuidad, mas1prueba inicial de dos puntos a5010.18respuestas de validacion archivadas; la prueba inicial consta en el historial de herramientas, no como respuesta completa archivada. Perfiles driving5010/cycling5011/walking5012 obtenidos de GLIMS; sin fallback, alternativas o cambios de servicio.24filas seleccionadas verificadas contra fuente oficial y poligonos;81registros punto-modalidad.9/9casos conectan8/8clientes ida/vuelta y72/72pares dirigidos,648conexiones en total. Sin colapso de puntos ajustados; snapping de cadenas y matrices coincide.
- Ajustes maximos cliente/hub en m, driving/cycling/walking respectivamente: Sant Antoni38.19/17.00,4.53/9.79,4.53/9.79; Ribera111.59/43.65,4.59/30.54,4.59/30.54; Antiga41.17/17.00,35.93/9.79,35.93/9.79. Son distancias de ajuste, no caminos de acceso demostrados. Ribera driving:los8destinos ajustan a nombres de calles diferentes; C04Sant Pere Mitja37->Arc de Sant Cristofol111.59m, C05Portadores6->Joan Massana69.02m, C01Freixures14->Francesc Cambo60.56m. No reemplazar destinos ni inferir incompatibilidad legal solo de nombres/distancia.
- Cycling contiene pushing bike:707.0mSantAntoni,1876.3mRibera,824.0mAntiga en las cadenas tecnicas concretas. No son soluciones capacitadas, caminos alternativos ni medidas de toda la red. El perfil generico no prueba paso/maniobra de cargobicicleta cargada.9casos CONDICIONADOS por acceso final/legalidad, dimensiones/carga, operador y disponibilidad;0bloqueos de conectividad observados. No se adopta un umbral arbitrario de snapping.
- Transferencia del modelo existente:capacidades300/60/20paquetes, preparacion15/5/5min, servicio5min/cliente,480min/tour; coste activo0.25/0.42/0EUR/km y12EUR/h. No usar costes legacy de model_parameters.csv en lugar de cost_parameters.csv. Duraciones OSRM, no conversion con velocidades nominales22/14/4.5km/h. Funcion GLIMS calculate_direct_route_operating_cost excluye preparacion remunerada pero incluye servicio; preparacion cuenta en tiempo de factibilidad. No comisiones o CAPEX nuevos. Sin flota fija, masa/volumen o operacion real acreditada. Cada pedido individual<=11cabe; testigo preliminar ida/vuelta individual+servicio+preparacion<480min en9casos, maximo52.08min, sin optimizar ni afirmar jornada completa de un recurso.
- Accidentes:lectura4CSVen modo solo lectura, union por ano/expediente antes de relacionar fuentes; sin asignacion a rutas/unidades ni indices. Nucleos oficiales estrictos2024/2025: SantAntoni174/180, Ribera88/92, Antiga357/352.0conflictos de coordenadas en las uniones inspeccionadas; los4cuadrantes de cada nucleo/ano contienen registros. Estos conteos no acreditan cobertura de rutas futuras, exhaustividad policial o siniestralidad comparable por exposicion.
- Configuraciones de PREPARACION en configs/:rutas y hashes de instancias, origen, modalidades, parametros y variaciones CWS/ILS existentes; execution_authorized=false. No son entradas run.py. La funcion solution_collection.candidates reutiliza CapacityAwareOsrmRouter; el consumidor logistics.main carga evaluador historico de SantAntoni antes de generar. Antes de ejecutar nuevosbarrios hay que enlazar instancias sin seleccion/origin replacement y separar generacion de evaluacion historica; no reutilizar U2/indice fuera de su soporte. Esta validacion no modifica implementacion canonica, U2 o GLIMS.
- Correccion minima PROPUESTA, no adoptada:tratamiento comun del acceso puntoajustado-portal. GLIMS dispone de last_meter.py, pero generador anterior lo desactiva; su distancia de snapping ida/vuelta es aproximacion, no recorrido legal demostrado. Activarlo cambia tiempos/costes y necesita aprobacion de uso homogeneo; alternativa es declarar simulacion a puntos ajustados. Tampoco se presupone que pushing bike sea operativamente admisible. Preparar generacion condicionada no equivale a validar reparto puerta a puerta.
- Conservacion:691rutas congeladas verificadas por hash antes/despues, incluyendo originales153/13/Pareto y entradas/instancias; hashes de CSVaccidentes, parametros/codigo y propertiesOSRMlocales registrados. No se certifica Lua exacto ni imagen del servicio en ejecucion. Guardia de escritura solo carpeta nueva, Python-B, sin cambios externos, instalaciones, commit/push/merge. Pruebas4/4correctas sobre pares, cadena/snapping, demanda/config y conservacion de conteos. No se repiten optimizaciones o evaluaciones historicas previas.

### Historial complementario - validacion armonizada

|Registro|Fuente/cambio|Efecto|
|---|---|---|
|DEC-022 / TEC-023|Validacion limitada solicitada tras revisar las3instancias congeladas.|Conectividad9/9correcta; factibilidad operativa condicionada. Preparacion sin autorizacion de ejecutar generacion uoptimizacion; acceso/empuje y enlace del consumidor pendientes.|


## DEC-023 - Generacion armonizada condicionada en puntos ajustados (2026-11-23)

**Estado: APROBADA para integracion y generacion tecnica tras pruebas; sin evaluacion historica o Pareto.** Fuente: autorizacion explicita actual del investigador, posterior a DEC-022/TEC-023. Mantener tres instancias8/60 y original8/61,153soluciones y13piloto intactos. Servicio en puntos ajustados OSRM, conservando distancia a direccion postal; no afirmar acceso puerta a puerta ni legalidad. No activar last_meter ni costes/tiempos finales no validados. Conservar pushing bike del perfil cycling, medir longitud por alternativa y declarar factibilidad cargada no acreditada; sin eliminar/penalizar esos segmentos. Mismos parametros GLIMS, tours multiples sin nueva flota/repartidor unico. Consumidor minimo externo, reutilizando solution_collection.candidates/CWS/ILS y funciones de coste, separado del evaluador historico. Integracion pequena primero; si pasa, mismo procedimiento para las3instancias. Conservar completas validas y motivos de rechazo/duplicacion, no solo no dominadas. No nuevas reglas de optimizacion ni cambios externos. Esta aprobacion resuelve para esta fase las condiciones de servicio/empuje de TEC-023, sin validar operacion real ni cambiar objetivos cientificos.


## TEC-024 - Consumidor de generacion independiente del evaluador historico (2026-11-23)

**Estado: IMPLEMENTADA Y EJECUTADA bajo DEC-023; operacion fisica/legal no acreditada.** Codigo canonico `src/generation.py`, lanzador `generate.py`, configuracion `config/harmonized-generation.json`; reutilizacion directa de `src/solution_collection.py:candidates`, CWS/ILS GLIMS y calculate_direct_route_operating_cost. No se modifican generador existente, algoritmos GLIMS, costes ni reglas anteriores. Evidencia unica `outputs/harmonized-generation/README.md`, integration/,full/,raw/,TEST_RESULTS.json. No se modifica la skill local ni las instrucciones historicas: prevalece el alcance explicito de DEC-023 sobre prohibiciones de fases anteriores.

- Separacion efectiva: consumidor sin imports de logistics/spatial/territory/osrm_index/accident_attributes; comprobacion de modulos cargados. No se leen geometria U2, expedientes, indices o evaluadores historicos para generar. Las153 originales,13piloto y frentes previos no son fuentes para seleccionar nuevas soluciones. Las3instancias congeladas son las unicas demandas/origenes; no sustitucion de microhub ni seleccion GLIMS.
- Servicio aprobado en puntos ajustados archivados por modalidad en TEC-023; coords postales+hints de esas referencias para mantener los mismos puntos en matrices y rutas. Ajustes postales conservados en81registros punto-modalidad y en cada visita. Tolerancia0.2m exclusivamente numerica por cuantizacion6decimales, no criterio de accesibilidad. Last_meter desactivado, sin tiempo/coste final imputado. Cycling conserva pushing bike medido por alternativa/tour, loaded_cargo_feasibility_accredited=false, sin penalizacion ni filtro. No equivalencia entre conexion, itinerario y permiso legal.
- Parametros y campana identicos a config/collection.json:capacidades300/60/20,preparacion15/5/5,servicio5por cliente,480min/tour; coste0.25/0.42/0EUR/km y12EUR/h mediante funcion original. Preparacion incluida en tiempo factible, excluida de remuneracion por funcion GLIMS. Duraciones OSRM, sin conversion con velocidades nominales; no comisiones/hub/fijo/flota nuevos. CWSbase,ILSbase20/5seed42;4ordenesCWSx2inversiones;ILS100/20con seeds42,101,202,303,404y2vecindarios originales; rotaciones/inversiones CWS en orden hash hasta32. En estos casos son16combinaciones controladas para driving/cycling y24walking; no cuota32. No llamadas OSRM alternatives ni busqueda de caminos nueva.
- Etapa previa:9soluciones pequenas validas,1por barrio/modalidad,7/7pruebas correctas ANTES de ejecutar conjunto completo. Separadas en integration/,no sumadas al totalfinal.
- Ejecucion completa:348candidatas completas validas,182distintas,166duplicados validos,0rechazadas por factibilidad. driving/cycling36intentos por barrio;walking44. Distintas B10SantAntoni17/18/24;B04Ribera20/17/27;B08Antiga17/18/24, en orden driving/cycling/walking. Tours por alternativa1/1/4. Todas60paquetes,8clientes exactos y capacidad/duracion real por tour validas.182identidades de plan y182fisicas dentro de sus instancias; no afirmar diversidad nueva de caminos manteniendo un mismo plan.
- Cada candidata completa se evalua antes de deduplicar por physical_identity existente (entregas, secuencias dirigidas, geometria, puntos ajustados, namespace modal); sin prefiltrar por nombre, semilla o coste. Todas las alternativas fisicas validas se conservan, no solo no dominadas. Duplicados mantienen generacion, metricas validadas y representante completo en attempts.json; formato con motivos de rechazo aunque no hubo.
- Geometria completa OSRM con steps y anotaciones para distancia/tiempo/pushing; se valida de nuevo tiempo de tours reales, conservacion de longitud anotada y servicio. Maximos480min ycapacidad existentes, sin modelo nuevo. Raw contiene URL,parametros/hints,payload/fecha;manifiestos distinguen HTTP/caches.27consultas reales en integracion,153adicionales en conjunto completo;limite120por instancia respetado. Perfiles,propertieslocales,codigoGLIMS/modelos/costes y fuentes usados con hashes; imagen/Lua exactos no certificados.
- Conservacion:691rutas congeladas comprobadas por hash antes/despues, snapshots GLIMS/hybrid sin diferencias, guardia de escritura solo outputs/harmonized-generation,Python-B,logs/caches locales.7/7pruebas completas y9/9contratos previos correctos. SUCCESS.json sella cada fase y verify comprueba fuentes/resultados sin HTTP; no sobrescribir fases. TEST_RESULTS.json conserva versiones y hashes de pruebas. No cambios externos,commit,push,merge,accidentes,U2,indice o Pareto.
- Pendiente:solo fases posteriores expresamente autorizadas podran evaluar historia ocomparaciones multiobjetivo. Estas soluciones son simulacion condicionada a puntos de red, no prueba de acceso puerta a puerta, disponibilidad de operador/flota, masa/volumen o maniobra legal de cargo bike cargada. No se cambia pregunta cientifica o formula del indicador.

### Historial complementario - generacion armonizada

|Registro|Fuente/cambio|Efecto|
|---|---|---|
|DEC-023 / TEC-024|Autorizacion explicita de servicio en ajustes OSRM y conservacion de pushing bike, con pruebas previas.|348candidatas validas/182distintas separadas del8/61original;sin indices niPareto. Operacion real no acreditada.|


## DEC-024 - Evaluacion historica y Pareto armonizados (2026-11-23)

**Estado: APROBADA PARA EVALUACION EXPLORATORIA.** Fuente: solicitud actual del investigador, aprobando el conjunto DEC-023/TEC-024 de182alternativas condicionadas. Reutilizar metodo OSRM-U2/contexto,asignacion y participacion modal e indice lineal parcial observados existentes,con fuentes2024-2025. Ampliar soporte derivado a las tres zonas y conexiones a hubs,sin limitarlo a barrios ni modificar U2previo. Mantener nodal,lineal,cobertura ydesconocidos separados;sin riesgo cero desconocido,imputacion,gravedad oprobabilidadindividual. Frentes por barrio-modalidad sobrecosteoriginal e indiceparcial,con nombre Frente exploratorio condicionado al soporte espacial observado. Tablas/figuras comparativas explicitan coberturas, no certifican comparabilidaddeexposicion. No rutas,instancias,costes nuevos, cambios externos oGit. Si metodo no transferible sin redefinir, detener parte afectada;sin aproximacion sustitutiva. No aprueba objetivo completo de seguridad vial ni resuelve DEC-010.


## TEC-025 - Evaluacion historica armonizada y frentes por barrio-modalidad (2026-11-23)

**Estado: IMPLEMENTADA para evaluacion exploratoria autorizada por DEC-024; no indice completo o seguridad individual validada.** Codigo src/harmonized_history.py y src/harmonized_article.py, config/harmonized-history.json; resultados outputs/harmonized-history/, materiales del articulo en article/. No cambios en implementaciones metodologicas existentes, U2previo,182alternativas/costes,instancias orepositorios externos.

- Transferencia:reuso directo territory.physical_segments/build_units/regional_events, support.assign_events, correspondence.ParallelProofs, osrm_index.IntervalIndex/evaluator_for_mode, accident_attributes.read_groups/event_record, context_history.EventGroups/CorridorContext/evaluate_solution, observed_pareto.analyze y figures.Figure. No formula/criterio espacial/participacion/objetivo nuevos. Nuevo indice vacio ligado al soporte ampliado y3namespaces modales; no usar cache antiguo fuera de su soporte. Conservacion literal de layer/level/bridge/tunnel, areas y ambiguedades. Las visitas usan visit_rules.json existentes, no vertices independientes.
- Soporte DERIVADO nuevo,sin reemplazar ni corregir U2anterior:envolvente convexa de los3poligonos oficiales y TODAS las geometrias archivadas,mas margen300mprevio. Incluye conexiones a Ecopol/Vanapedal ydesvios archivados,sin seleccion por accidentes,costes oPareto ni recorte administrativo.10.1337496108km2,28871segmentos fisicos,5197unidades;0ways con referencias incompletas. PBF local hash coincide con el usado en la red territorial original.2042pruebas de instalaciones paralelas aceptadas por reglas existentes;resto conserva motivos/estados pendientes. Contornos de areas no son ejes/denominadores. Esto extiende el ambito, no resuelve DEC-010 osolapamientos ni adopta representacion alternativa.
- Base2024-2025:4013expedientes unicos, unionpor(ano,expediente)antes de atributos;1565asignados a una sola unidad(641corredor,924interseccion),1906inciertos,436noasignables,106fuera de unidades. Estos ultimos estados pertenecen al dominio regional pero carecen de unidad confirmada;no se fuerzan. Grupos superpuestos3820motorised,604cycling,655pedestrian,6unclassifiable;no sumarlos como eventos distintos. Participacion no demuestra instalacion ni atribuye lesiones a todos los vehiculos. Se conservan candidatos y firmas desconocidas.
-182/182alternativas evaluadas, costes/distancias/duraciones/identidades/hashes exactamente iguales a generacion;0rutas oHTTP nuevos. Recorridos completos yrepetidos con anotaciones; diferencia maxima distanciaOSRM-totalanotado1.10545m,conservada yregistrada, sin alterar coste/distanciaoriginal. Indice vigente por grupo modal=P=sum_u(longitudrecorrida_km*Nconfirmados_u,grupo/(longitudreferencia_km*2anos)); driving->motorised,cycling->cycling,walking->pedestrian. Mantener intersecciones,nodal,incertidumbre ydenominadores invalidos separados. full_route_proxy=null;sin imputacion ni riesgo0 en desconocidos. CSV incluye sensibilidad excluyendo contexto nuevo sin nivel especificado.
- Cobertura acumulada por conjunto(mode driving/cycling/walking):B10SantAntoni contexto93.86/77.92/71.47%,linealvalido77.16/72.10/63.10%;B04Ribera contexto78.32/73.13/73.73%,linealvalido49.84/46.64/46.71%;B08Antiga contexto96.84/83.86/81.88%,linealvalido81.07/74.07/76.38%. Contextual incluye intersecciones; linealvalido no. Metros acumulados de alternativas con repeticiones,no longitud unica de red. Coberturnull no implica0eventos. No ranking cientifico de seguridad entrebarrios omodalidades.
- Frentes9casos,separados sin mezcla de barrios/modalidades: B10no dominadas2/1/4;B04=2/1/3;B08=2/2/16,en orden driving/cycling/walking. Suma ponderada(malla100+testigosanaliticos) y epsilonrestriccion(cotasobservadas) recuperan todas las ND,en9casos,con tolerancias previas1e-9/1e-9/1e-12. Son Frente exploratorio condicionado al soporte espacial observado;no frontera global de recorridosni seguridadcompleta. No se modifica dominance.py odecisioncientifica.
- Empates:los4NDwalkingSantAntoni y3NDRibera son1vector porcaso;16NDwalkingAntiga son2vectores a tolerancias registradas,no16compromisos. Driving2vectores en cada barrio;cycling1/1/2vectores B10/B04/B08. En cyclingRibera todas17alternativas tienenproxylinealobservado0 en el soporte puntuado,con coberturalinealacumulada46.64%:no demuestra ausenciadeaccidentes candidatos,riesgo0 total oseguridadsuperior. No se fuerza discriminacion con un indice nuevo.
- Entrega reproducible:solutions.csv/JSON182,summary.csv,front_membership.csv,pareto.json,scalarization_selections.csv,associations/,event_conservation.json,rawextract ysqlite nuevos. article/RESULTADOS.md,DISCUSION.md,TABLAS.md,case_results.csv/JSON,front_examples.csv,FIGURAS SVG/PNG con unidades ymultiplicidades. Renderer editorial no recalcula asignaciones,indices oPareto; corrige solo presentacion de ejes constantes yexplicita vectores empatados,sin modificar el resultadosellado principal. MANIFEST editorial ySUCCESS principal independientes.
- Verificacion:7/7pruebas nuevas,13/13contextoy13/13Paretoexistentes; figurasdecoste revisadasvisualmente, hasheseditoriales verificados.906rutas protegidas comprobadas antes/despues,incluidas153originales,13piloto,182yU2previo; snapshotsGLIMS/hybrid sin diferencias. Config,codigo,CSV4originales,PBF,properties yfuentes conSHA256;se registranPython/dependencias.0consultasOSRM,0optimizacionrutas,0cambiosGit. Core verificable con --verify sin reevaluar; fuentes/parametros/raworiginales sololectura.
- Limitespersistentes:objetivoparcial,no probabilidad,gravedad,exposicionmodal ocausalidad. Gruposmotorised/cycling no equivalen exactamente a furgonetas/cargobicicletasdereparto. Cobertura no demuestra representatividad;dominancia puede depender delsoporte observado. Nodal separado;coordenadas/niveles/candidatos inciertos no fuerzan asignacion. Servicioenpuntosajustados y pushingbike conservado,operacionfisica/legal noacreditada. No fue necesario sustituir metodo por una aproximacion ni cambiar parametros; evaluacion exploratoria no adopta un indicadordelrecorridocompleto.

### Historial complementario - evaluacion armonizada

|Registro|Fuente/cambio|Efecto|
|---|---|---|
|DEC-024 / TEC-025|Evaluacion historica de182alternativas yPareto porbarrio-modalidad autorizados.|9frentesexploratorios ymateriales delarticulo,con cobertura/incertidumbre;originales ycostes intactos.|


## DEC-025 - Cierre experimental y borrador integrado (2026-11-23)

**Estado: APROBADA para preparacion editorial; publicacion PENDIENTE de revision humana.** Fuente: solicitud actual del investigador tras DEC-024/TEC-025. Fase experimental cerrada por ahora. Integrar en espanol dos bloques diferenciados:153originalesSantAntoni8/61 y182armonizadas8/60en3barrios. Mantener metodologia,resultados,costes e instancias intactos,sin compararlos como instancias equivalentes ni mezclar frentes. Redactar introduccion,metodologia,diseno,resultados,discusion,limitaciones yconclusiones utilizando solo evidencia validada. Reutilizar figuras/tablas,no generar rutas,indices,frentes oauditorias. Declarar empates16NDwalkingAntiga=2vectores y ceroobservadocyclingRibera distinto deriesgocero. Sin efectoscausales/rankingdeseguridad. Procedencia reconstruible ydependenciasGLIMS explicitas; no presentar clusteringinedito como contribucion. Marcar faltantes bibliograficos/metodologicos,no inventarlos.

## TEC-026 - Integracion editorial de los bloques original y armonizado (2026-11-23)

**Estado: IMPLEMENTADA para revision de borrador; no nueva metodologia ni evidencia experimental.** Carpeta propia `docs/integrated-article/`: ARTICULO_INTEGRADO.md,REFERENCIAS_Y_PENDIENTES.md,README.md,FIGURAS/,TRAZABILIDAD.json,prepare_materials.py. Conservar sin cambios docs/article-results/ y outputs/harmonized-history/article/,fuentes ydatos.

- Narrativa comun distingue variablecientifica de participacion en accidentes, costemodelizado e indicehistoricolinealparcial; nodal independiente. No se afirma probabilidad,gravedad,exposicionindividual oseguridadcompleta. Dosbloques distintos:original8/61con planes yvariantesdecaminos;armonizado8/60con procedimientoCWS/ILS homogeneo.13piloto previas se mencionan como auxiliar archivado,no se incorporan a153/182 ni generan tercerfrente comparativo.
- Cuatro tablas principales:parametroscomunes,identidadexperimental,frentes/coberturaoriginales yresultadosarmonizados. Rangos yrecuperacion de scalarizaciones se reproducen de materialesvalidados;no calculos nuevos. Tresfiguras SVG/PNG copiadas byteabyte:F01originalcoste-indice,armonizadocoste-indice yarmonizadocobertura. Evitar tablas redundantes de catalogos completos;enlazar fuenteintegra.
- Construccion de instancias documentada por bloque:originalpoolGLIMShigh_1000_seed_42,15elegibles,seleccionhash common-sant-antoni-001 y ocho registros congelados;dependencia de produccion delpool declarada,no independenciaficticia. Armonizado:instantaneasmunicipales18-11-2026,reglaselegibilidad,co-localizaciones excluidas,Fisher-Yates/flujoSHA256,semilla20261118,demanda1+Multinomial52yvectorcomun6/11/8/8/6/10/7/4. Sin clustering GLIMS;dependencialimitada de emplazamientos ysoftware explicita.
- ReferenciasR1-R5 reutilizanN01/N02/N05/N06/N14delregistrobibliograficolocal,conestadolecturaparcial,resumen ometadatos;no nueva busqueda/verificacion ni afirmaciones no sustentadas. Pendientesmarcados:autoria/declaraciones,fechas/licencias/disponibilidad/citassoftware,referenciasprimariasCWS/ILS,lecturascalares yatribucion/publicabilidaddecomponentesGLIMS. No se atribuye AUGMECON ocitasinventadas.
- Preparador editorial conguardia de escritura solo sucarpeta;hashesantes/despues de fuentes,identidaddefiguras yvalidacion deenlaces/secciones/tablas. No importa evaluadores,OSRMnioptimizadores;sin solicitudesHTTP,recalculos,servicios oGit. Las elecciones de redaccion no alteran DEC-001/002/010 odefinicioncientifica;envio aun pendiente. Skill local no modificada.

### Historial complementario - articulo integrado

|Registro|Fuente/cambio|Efecto|
|---|---|---|
|DEC-025 / TEC-026|Cierre experimental y redaccion integrada solicitados.|Borrador con dosbloques separados,4tablas y3figurasreutilizadas;fuentesintactas,faltantesexplicitos,revisionhumana pendiente.|

## DEC-026 - Ampliación bibliográfica del artículo integrado (2026-11-23)

**Estado: APROBADA para revisión bibliográfica y editorial por solicitud expresa del investigador; publicación y lecturas pendientes no aprobadas por este registro.** Recuperar el corpus existente y ampliar fuentes científicas verificables para los ocho ámbitos solicitados. Integrar antecedentes críticos, metodología y discusión sin cambiar resultados, índices, objetivos o conclusiones experimentales. No declarar revisión sistemática, lectura íntegra sin evidencia, novedad absoluta ni validación local por transferencia de estudios externos. No ejecutar experimentos ni modificar código, datos o repositorios externos.

## TEC-027 - Registro bibliográfico y revisión narrativa dirigida (2026-11-23)

**Estado: IMPLEMENTADA documentalmente; evaluación integral del rigor y lectura completa PENDIENTES cuando así se identifica.** Materiales en `docs/integrated-article/`, registro persistente en `bibliografia/REGISTRO_BIBLIOGRAFICO.json` y versión legible Markdown. Recuperación trazada de 119 registros Asta y 25 fichas previas mediante CSV, sin modificar sus originales. Selección final de 31 trabajos científicos y seis fuentes oficiales, con identificadores R1–R37, autores, título, año, sede, DOI cuando existe, fuente, contenido consultado, limitaciones y secciones de cita.

- Se distinguen metadatos, resumen y consulta parcial del texto completo: cero artículos se acreditan como leídos íntegramente durante esta ampliación. La pertinencia no equivale a validación metodológica completa. Restricciones editoriales y pendientes de R21/R27 se conservan expresamente.
- Se corrigen años anticipados frente al volumen final y se recupera el DOI de A1/R31; no se alteran las fichas históricas. El método sigue siendo narrativo dirigido, no sistemático. Los costes de otros estudios, modelos predictivos de accidentes, técnicas GIS y métodos de optimización no implementados no se atribuyen a nuestro experimento.
- `ANTECEDENTES_Y_APORTACION.md` sintetiza ocho ámbitos y una contribución empírica acotada, sin afirmar primacía. `REFERENCIAS_Y_PENDIENTES.md` centraliza lectura, metadatos y declaraciones pendientes. No se cambia la skill: ya exige consultar y conservar este registro.
- Conservación documental y de artefactos registrada en `bibliografia/CONSERVACION_PREVIA.json` y `VERIFICACION_DOCUMENTAL.json`. No se ejecutan evaluadores, optimizadores ni preparadores anteriores; no se modifican las fuentes experimentales, figuras o código. La revisión editorial no sustituye DEC-001/002/010 ni autoriza una metodología nueva.

## DEC-027 - English publication restructuring and synchronized delivery (2026-11-23)

**Status: APPROVED for the editorial scope expressly requested by the researcher; scientific adoption, release, and submission remain subject to human review.** Source: attached task requesting an English journal-oriented manuscript, separate supporting history, improved publication figures, and synchronized consolidated Markdown/modular LaTeX. The authorization preserves the validated cost function, historical descriptor, demands, routes, memberships, and the distinct 153 detailed / 13 pilot / 182 cross-neighborhood collections. It permits editorial presentation from existing saved results, not new experiments, imputation, spatial correction, or a shared modal safety frontier. No scientific objective or methodological pending status changes, including DEC-002/007/010.

## TEC-028 - English article package and editorial-only build (2026-11-23)

**Status: IMPLEMENTED for editorial review; TeX PDF compilation NOT VERIFIED because no compiler or Biber was found.** Single package `paper/` contains `ARTICLE_COMPLETE.md` as editorial source, `main.tex`, `preamble.tex`, eight generated scientific section files plus abstract, three separate tables, `references.bib`, publication figures, supplementary methods, English bibliography documentation, six English history rewrites, change log, remaining publication issues, source preservation and synchronization manifests. Spanish sources remain intact.

- The scientific narrative presents one question/framework and two complementary designs; it does not treat customer instances, parcel totals, or diversity strategies as identical. Internal DEC/TEC/development commentary stays outside the scientific manuscript. Necessary attribution and the internal detailed-pool/public-release limitations remain explicit, without disclosing unpublished clustering.
- `paper/build.py` is an editorial consumer, not a change to experimental code. It imports no GLIMS, OSRM, accident-assignment, index-evaluation, or Pareto implementation. It reads six exact copied result tables and saved membership flags, renders English SVG/300 dpi PNG assets, and uses available Pandoc to synchronize LaTeX. No route, cost, crash index, or dominance is recomputed.
- Figures preserve numerical coordinates and profile/case separation. Thin segments connect distinct recorded non-dominated vectors in cost order, without interpolation, extrapolation, jitter, or a fabricated continuous feasible frontier. Blue labels show non-dominated multiplicity; gray-circle area and a size legend show dominated multiplicity. Constant objectives remain constant. Coverage separates valid linear, intersection, invalid-denominator, and unmatched traversal.
- All 37 references remain cited with stable R1-R37 keys. The English register retains prior reading/access limitations and records editorial Unicode restoration of damaged author strings; no new reading-status upgrade or reference is claimed. Unverified ACM pagination remains absent.
- `EDITORIAL_INPUTS.json` protects 31 actual source files and six copied result tables are checked byte-for-byte. `BUILD_VERIFICATION.json` and `SYNC_MANIFEST.json` record generated-source consistency, section/table/figure/citation inclusion, tool availability, and preservation. PNG figures were visually reviewed. This is editorial verification, not another scientific audit. No PDF compilation success is claimed.
- `paper/history/` preserves dates versus registration dates, internal resource provenance, experimental/pilot distinctions, and the unresolved prior narrative Results-hash issue. `PUBLICATION_ISSUES.md` keeps authorship, target-journal requirements, data/software release, attribution/permissions, bibliographic proofing, and that documentary mismatch outside the manuscript. No changes to external repositories, original data, experiments, or Git operations.

## DEC-028 - Focused scientific refinement and Vehicles preparation (2026-11-23)

**Status: APPROVED for the editorial scope explicitly requested and resumed by the researcher; submission, declarations, release, and scientific pending decisions remain unapproved.** The task permits strengthening interpretation of partial support, routing versus objective-vector diversity, and finite-set scalarization, while preserving every experimental result and the 153/13/182 distinctions. It authorizes a separate official MDPI Vehicles project, synchronized Markdown/generic text, and a portable source ZIP. It does not authorize new experiments, route generation, objective recalculation, a cross-modal front, or changes to the cost/index definitions. The current branch and completed historical documents remain in place; no Git writes or renewed general audit.

## TEC-029 - Resumed MDPI adaptation and source-package verification (2026-11-23)

**Status: IMPLEMENTED as a review source package; MDPI PDF compilation unavailable because `pdflatex` is not on PATH.** The resumed task first identified completed English/generic sources, publication figures, six English history documents, official-template acquisition/extraction, and the saved generic pre-revision archive. Only unfinished refinement, journal adaptation, declarations, and packaging proceeded.

- Official ACS archive: `paper/templates/mdpi/MDPI_template_ACS_official_2026-11-23.zip`, obtained during the preceding attempt from the publisher's redirected official URL. Actual class header v6.5e, 2026-11-09; archive hash and acquisition are in DOWNLOAD.json. The resumed task reused it rather than downloading or reconstructing a class. All working Definitions members match the official archive byte-for-byte.
- The Abstract is 190 words with seven keywords. Introduction/Discussion/Conclusions articulate the three existing findings without universal novelty, full-route risk, or causal claims. Main Results text, equations, and experimental-design text apart from citation-number presentation remain unchanged under normalized-line-ending comparison. Generic figures/tables, English histories, and the supplementary Markdown retain their previous hashes: 17 completed files protected. This current check does not resolve the earlier Spanish narrative Results-hash discrepancy.
- `paper/build.py` retains the generic BibLaTeX workflow and supports text-only synchronization using --reuse-figures. CITATION_ORDER.json maps citation-order display numbers to unchanged R1-R37 identifiers. All 37 sources remain cited; reading states and missing metadata are not upgraded. No existing generic graphics are redrawn for this synchronization.
- `paper/build_vehicles.py` is an editorial adapter only. `paper/vehicles_mdpi/` uses the actual vehicles/article/submit class options and documented internal ACS bibliography with natbib citations, not BibLaTeX/Biber. Modular and flattened masters, complete bibliography, 600 dpi raster copies and SVG, class/styles, exact Markdown snapshot, and Supplementary Methods S1 form the 43-file portable ZIP. Saved objective coordinates, memberships, multiplicities, and coverage match the completed generic figure data. No internal histories or experimental archives enter the ZIP; no machine-specific absolute paths were found in its text sources.
- Author names, affiliations, correspondence, actual author-count setting, contributions, funding, ethics/consent applicability, conflicts, access/permissions, and complete AI-tool/version/human-review confirmations remain visible placeholders or requirements. Known Codex assistance is disclosed without asserting author approval, consent, exemption, no funding, or no conflicts. No cover letter or exclusive-submission statement is generated.
- BUILD_REPORT.json records static asset/citation/reference/template checks and the missing compiler. No PDF or successful LaTeX/bibliography rendering is claimed; the active internal bibliography needs no Biber. Figures were reviewed visually, but PDF page proof remains pending. The source ZIP is for review, not final submission approval. The scope note identifies plausible transportation-operation relevance and the journal's vehicle-engineering emphasis as a concern, without predicting acceptance.
- Existing 31-source preservation and six exact result-table copy checks remain valid. No scientific evaluator, optimizer, OSRM request, cost/index calculation, history rewrite, external-repository modification, commit, push, or merge occurred.

## DEC-029 — Genuine biobjective BR-ILS development: initial formulation and Stage 1 (2026-11-24)

**Status: APPROVED for the new experimental development and Stage 1 only.** Source: researcher attachment `3257881a-27d9-4271-948c-c38ddccb466d/Pasted text.txt`, “Begin implementation of the genuine biobjective BR-ILS methodology — Stage 1”. Foundation: `paper/history/BIOBJECTIVE_BRILS_COVERAGE_AND_DESIGN.md`; the final bounded recovery assessment is accepted and coverage/associations are frozen.

- First objective: actual modeled GLIMS operating cost in euros. Second objective: the **existing observed modal linear historical crash-involvement index**, explicitly partial and non-predictive. This operational approval applies to the new development and does not retroactively replace the exploratory manuscript or old DEC-002/007 pending full-route/aggregation decisions.
- Preserve event identities/groups, associations, denominators, original operational constraints/economic parameters and all coverage definitions. Nodal observations remain independent. Unknown/ambiguous segments remain explicit; no zero-filling, imputation, arbitrary penalty or minimum coverage threshold is introduced. Absence of a threshold is provisional and requires later support-sensitivity assessment; it is not approval of complete-route safety claims.
- Bounded verified modal paths, customer sequencing and tour partitioning define the intended development domain. Catalogue incompleteness must be recorded. Actual complete-tour compatibility is necessary; matching endpoints do not prove feasibility.
- Future epsilon-constraint must influence solution generation. Validation starts with existing eight-customer instances. **Only Stage 1 authoritative evaluation and archived regression are currently authorized.** Stage 2 exact baseline, Stage 3 integrated search, new routing/path generation and larger instances require separate approval.
- All old 153 original, 13 independent pilot and 182 harmonized results, costs, instances, indices, U2, manuscripts, LaTeX, tables and figures remain unchanged. External GLIMS/hybrid remain read-only. No commit, push, merge or `.git` writes. Development is separate in `biobjective/` on the existing branch, consistent with the current read-only Git restriction.
- Rejected for this stage: distance-only optimization presented as euro-cost optimization; post-hoc finite-set filtering presented as integrated epsilon search; pairwise unvalidated risk matrices; automatic nodal aggregation; new coverage recovery or tolerances.

## TEC-030 — Stage 1 complete-tour evaluation adapter and bounded catalogue (2026-11-24)

**Status: IMPLEMENTED; regression outcome is recorded in `biobjective/STAGE1_COMPLETION.md` and `biobjective/validation/report.json`, not inferred from implementation.** This entry records technical choices under DEC-029, not approval to advance to Stage 2.

- `biobjective/evaluator.py`: candidate/tour representation, archive-checked complete-tour catalogue, unchanged GLIMS euro-cost function, existing indexed spatial/contextual/modal evaluators, separate nodal observations, explicit feasibility/quantities and four-way length conservation. Mode/data namespaces, raw source hashes, service snapping, directed intervals, shape waypoints, repetitions and partial endpoints remain in the immutable path context. SQLite is opened read-only; no persisted association corrections.
- `biobjective/regression.py`: offline replay against original153 and harmonized182; immutable archival references, documented tolerances, discrepancies retained, protective write/network guards and before/after protected hashes. Regression artifacts are separate from official results. No search, solver, route generation, dataset creation, spatial reconstruction or accident reassignment.
- `biobjective/test_stage1.py`: regression gates and malformed/incompatible candidate, identity, capacity/time, cache/unknown-handling checks. `biobjective/config.json` keeps configurable external roots and relative experiment sources. `biobjective/README.md` documents the API, available complete-tour domain, missing order/path combinations and approval boundary.
- Limitations: archive replay verifies model consistency, not real-world legal/physical loaded-cargo feasibility. Existing complete-tour contexts do not establish unrestricted pairwise composability or a complete eight-customer search domain. Exactness/domain choice and future integrated search remain pending Stage 2/3 approval. Existing historical decisions are preserved, not rewritten.

- **Measured Stage 1 outcome:** all335 archived candidates (153 original,182 harmonized) replay numerical historical/cost/coverage/nodal and operational/delivery results. Physical identities reproduce for332/335; original `cycling-001`, `cycling-005`, `cycling-033` retain unexplained archived-hash mismatches. No reference is replaced. The singleton raw response checked for `cycling-001` still matches its original SUCCESS seal; numerical agreement does not resolve identity provenance. All182 harmonized physical identities reproduce after the adapter preserves routing and spatial namespaces separately.
- **Validation status:**14/14 software tests pass, explicitly asserting rather than hiding these discrepancies. The separate strict scientific regression gate remains **NOT PASSED**, `complete:false`, and the full replay command intentionally exits1.2,760 prior protected files are unchanged; zero network/search/solver runs.246 archived complete-tour contexts are inventoried, with incomplete OD/order coverage and no certified independent leg composition. Stage2 remains unapproved; review the three identity records and approve a bounded exact domain before proceeding. The independent13 pilot remains protected and outside this335 replay.

## DEC-030 — Autonomous integrated biobjective development on harmonized instances (2026-11-24)

**Status: APPROVED within the explicit methodological and computational bounds.** Source: researcher attachment `63747d11-40d1-41b3-ad4f-cd7792e10a8d/Pasted text.txt`. This supersedes DEC-029's requirement to interrupt after every successful technical stage, not its scientific constraints or historical status. Stage1 numerical/operational regression is accepted; its three original identity discrepancies remain documented and the original strict gate is not declared passed. Development proceeds on the three harmonized8/60 instances only initially.

- Approved objectives remain actual GLIMS euro cost and the existing partial, non-predictive modal linear involvement descriptor. Frozen spatial associations, denominators, participation groups, independent nodal observations, unknown handling, economics, capacities and duration rules are unchanged. No imputation, arbitrary coverage threshold or complete-route safety claim. Optimize separately by scenario/mode; retain support information for sensitivity.
- Authorizes exact finite complete-tour catalogue reference, then genuine objective-aware biased CWS/ILS and integrated epsilon search, reproducible multi-seed comparisons and bounded catalogue expansion if justified. Exactness is restricted to validated complete tours; independent OD composition is not presumed. Archived results, manuscript and external repositories remain immutable.
- Technical gates are dependencies, not automatic researcher checkpoints. Later moderate20–30-customer scalability is authorized only if small-case correctness and support interpretation remain adequate;50–100 requires preceding evidence and reasonable budget. A change of objectives, support policy, economics/operational semantics, spatial rules, external GLIMS code, unresolved optimization correctness or excessive computation still requires intervention.
- Initial archived-catalogue exact enumeration found no additional plan combinations in8/9 groups and only5 in Ribera walking. This is the documented justification for a separate bounded complete-tour catalogue expansion, selected by fixed customer-index contiguous orders and deterministic hash-ranked short permutations, capacity filtering only, before historical outcomes. No selection by crashes or favorable Pareto results.

## TEC-031 — Integrated finite-domain exact reference and catalogue-constrained BR-ILS (2026-11-24)

**Status: DEVELOPMENT AND EXECUTION under DEC-030; actual outcomes and gates are recorded in the living `biobjective/DEVELOPMENT.md` and sealed run artifacts.** No success is inferred merely from this entry.

- One implementation under `biobjective/`: `framework.py` (verified tour domain, exact-cover enumeration/subset-label DP), `expansion.py` (bounded complete-tour requests, frozen service snaps), `search.py` (objective-aware directed Clarke–Wright order merges only where the complete resulting tour is already registered; GLIMS geometric-ranked sampling and route destruction; exact-cover replacement neighborhoods; ILS acceptance/restarts; epsilon-violation repair and nondominated physical archive), `analysis_results.py`, and `run_development.py`.
- Stage1 `CandidateEvaluator.evaluate` gains an explicit required-customer subset for authoritative individual-tour evaluation against the full frozen instance hash. Its default remains complete delivery; service time now counts precisely the required visited customers. Complete-plan evaluation validates additivity of euro cost and observed linear descriptor. Nodal episodes/event sets are recomputed at solution level, never added as scalar objective costs.
- Initial expansion budget: at most48 complete-tour requests per scenario/mode, total maximum600 requests, existing local5010/5011/5012 profiles only. Singleton initialization and known complete-order merges support actual CWS construction; no geometric path stitching. Unavailable or undefined historical observations are rejected rather than imputed. New raw responses/order records and data hashes remain under the separate versioned run directory.
- Controlled search schedule: seeds42/101/202;400 proposal iterations per task; cost/history oriented, weighted0.25/0.5/0.75 and source-anchored epsilon grid with4intervals. These are reproducible numerical schedules, not scientific preferences. The same nominal proposal budget is used, with actual distinct candidates/cache-dependent timing reported. No exact-front solution is injected as a heuristic seed.
- Private GLIMS sampling/destruction utilities are reused unchanged; its distance-only optimizer is not misrepresented as euro/history-aware search. New construction and acceptance logic is external. Quantitative claims must distinguish objective-vector and physical multiplicities, warm-cache computational context, finite catalogue bounds and independent nodal evidence. Existing results are never replaced.

### TEC-031 execution outcome and technical refinements

- Archived-catalogue enumeration:187 complete plans versus182 archived candidates, only5 new Ribera-walking combinations. Outcome-independent expansion accepted432 complete tours (48/group), producing576 contexts and4,531 exact feasible plans across9 separate groups. Subset DP agrees with independent exhaustive enumeration on vector/multiplicity counts for all4,531;47 distinct first-campaign archive identities, objective values, lengths and nodal observations passed fresh authoritative replay. Exact fronts:15 vectors /40 physical solutions, versus14/33 in the existing finite-candidate results. Antiga walking adds vector approximately(EUR24.261,3.249491); no official result changes.
- Initial cold construction:258 runs at400 proposals; epsilon found52/60 targets/seeds independently certified feasible by the finite exact reference, with nonzero gaps in two groups. Failures remain sealed. A technically justified, optional existing-CWS/ILS-incumbent warm start uses shared source information, not exact solutions. Its258 runs at100 proposals found60/60 feasible epsilon cases with zero measured euro gap;63 other target/seed combinations are finite-domain exact-infeasible. Warm/cold budgets and information differ; no causal speedup claim. Cost-oriented pooled archives recover14/15 vectors; epsilon/history/weighted pools15/15. Per-seed physical diversity and cache-dependent efficiency remain explicit.
- A separate Antiga same-order path probe reused `path_diversity.preserve_shape`, preserving service/non-service distinction. Five local requests yielded valid driving and walking alternatives (geometry separations179.13m/134.96m), but no alternative for the preselected cycling pair. Different annotation fragmentation alone is not accepted as path diversity. Full-tour comparisons show both accepted paths dominated; exact fronts do not change. All parallel references remain in construction/neighborhood lookups. The separate63-run/50-proposal path validation is not pooled into the nine-group benchmark.
- Moderate scaling: one separately generated Sant Antoni20-customer/150-parcel instance reuses original pure uniform-address/multinomial helpers and eligible-address inventory, with reproducible new streams and mean7.5 parcels/customer. The original module's import-time guard is not disabled: only its four inspected pure helper definitions are reused via AST extraction; no frozen path is written.157 local table/tour requests,154 catalogue tours and27 short3-seed cost/history/epsilon runs all satisfy unchanged modeled feasibility. Prefix-closed domain, nonbinding singleton epsilon ceiling, no exact N20 reference; no broad scalability/quality claim.50–100 was not justified by the current catalogue/quality evidence and was not attempted.
- Sensitivity retains four-way lengths and independent nodal observations for every evaluated candidate. Descriptor minimization does not show a uniform unknown-support direction across these nine groups; this is not evidence of absence of bias in larger domains. No support-admissibility change, threshold, imputation, objective change or accident reassignment was needed/adopted. Same-vector physical solutions can have different support; representative coverage is not assigned to all ties.
- Final automated tests:27/27 pass. Source/profile dependencies are recorded, and processed-profile properties match the earlier harmonized validation. Old2760 protected scientific/editorial files remain unchanged. Total new local queries594; no paid services, external code/data modifications, manuscript rewrite or Git writes. Original3 identity discrepancies and global Stage1 strict failure remain untouched under the researcher's explicit harmonized-only exception.
- Consolidated evidence: `biobjective/DEVELOPMENT.md`, `SUMMARY.csv`, `DEVELOPMENT_TESTS.*`, `DEPENDENCIES.json`, versioned sealed `biobjective/runs/`. The contribution is an executed catalogue-constrained objective-aware BR-CWS/ILS and exact validation, not unrestricted routing optimality, established algorithmic novelty or predictive safety improvement. Remaining publication-level interpretation and richer benchmark justification require human scientific review; no article was changed.

## DEC-031 — Controlled scientific contribution assessment (2026-11-24)

**Status: APPROVED within unchanged DEC-030 scientific semantics.** Source: researcher attachment `02978296-2c9b-4da7-bda1-77a69ce89301/Pasted text.txt`. The accepted implementation/reference is the foundation, not evidence of superiority. This cycle must isolate initialization, bias, neighborhoods/reconstruction, integrated epsilon and archived incumbents under matched seeds/initial information/domain/budget caps; include initialization-only and deterministic/unbiased controls. Negative and inconclusive findings must remain visible.

- Authorizes bounded outcome-independent same-order path diversification, fixed-path versus multiple-path controls and a richer catalogue on the **same frozen N20/150 instance**, with meaningful binding epsilon targets. Preserve all prior cold/warm/scale/path-probe campaigns, manuscript and unresolved original hashes. No spatial-rule, denominator, exposure, severity, support-threshold, penalty or economic changes.
- The prespecified protocol is `biobjective/controlled.json`, frozen in `runs/contribution-004/CONFIG_FROZEN.json`: seeds42/101/202,20 proposal cap and5,000 exact score-screening cap, cold/warm crossed panels, eight variants, common instance/domain-specific epsilon endpoints/midpoint and common normalized reference for quality metrics. Initialization-only legitimately uses zero iterations, not artificial no-ops; actual work and elapsed time are reported separately.
- Path proposal rules are fixed before historical outcomes: two source parent orders per group by customer count then stable hash; two longest legs; alternative indices1/2; shaping fractions1/3 and2/3; at most180 requests. Physical duplicates, missing alternatives and dominated valid routes remain evidence. No selection by favorable crash values.
- N20 keeps original addresses/demands/snaps. Predefined capacity-packed cyclic index rotations0/5/10/15 in both orientations, then fixed-hash prefix orders, at most36 new complete tours/mode /108requests. Exact finite-catalogue epsilon references may use installed SciPy/HiGHS set partitioning, with complete-oracle checks and finite solve limits. Solver timeouts are not exact certificates; sampled epsilon optima are not a full N20 Pareto front.

## TEC-032 — Matched ablations, richer paths and N20 references (2026-11-24)

**Status: IMPLEMENTED / EXECUTION IN PROGRESS; final status belongs to the living development record and sealed evidence.** One canonical implementation is maintained. `search.py` exposes explicit construction sampling/iteration/neighborhood/reconstruction/epsilon-guidance controls and a common supplied initial plan. `controlled.py` orchestrates panels and reference checks; no parallel optimizer implementation. Exact cached tour-score screenings and full authoritative calls are separately counted. Depth-bounded catalogue cover enumeration preserves the former two-tour replacement neighborhood while avoiding irrelevant deep recursion.

- Initial-only, deterministic multistart, uniform multistart, biased multistart, neighborhood-only, uniform ILS, full BR-ILS and cost-guided/post-filter controls share identical physical initial plans inside each panel. Epsilon-only report feasibility is never used to masquerade as search guidance. A retained certified feasible incumbent cannot be lost merely through archive tolerance handling. Variant order is fixed-hash rotated by seed; full-solution caches are reset to the same source/initial information before each run.
- Canonical complete-tour visit episodes are memoized as immutable preprocessed inputs for all variants. An incomplete performance calibration exposed repeated deep-copy/hash overhead of frozen raw route bodies; its source/config/path/reference evidence is preserved in `contribution-004-calibration/`. A numerically equivalent verified-input memo plus defensive public-result copies and compact internal diagnostic payloads fixes that overhead. Seeds, selected domains, variants and budget caps are unchanged. No efficacy outcome was used to tune these parameters; the interrupted comparison was not declared complete.
- Complete-solution numerical objectives, quantities, identities, nodal counts and coverage are checked against frozen harmonized records. Path diversification reuses the existing shaping-via helper and canonical evaluator; geometry/ordered-node checks exclude mere annotation fragmentation. Existing spatial matching tolerances remain unchanged. Source snapshots, raw requests, unsuccessful attempts and protocol hashes provide reconstruction without altering old scientific results.
- Scientific assessment, paired statistics, support mechanisms and remaining publication limitations will be appended to `biobjective/DEVELOPMENT.md`, with new comparison tables under `runs/contribution-004/`. Prior accepted reports/tables stay intact.

### TEC-032 completion — controlled evidence and limits

**Status: IMPLEMENTED / EXPERIMENTALLY CHECKED IN THE DECLARED FINITE DOMAINS; scientific interpretation pending researcher review.** DEC-031 remains authorization for evaluation, not approval of algorithmic superiority or a new scientific index.

- Main matched panel:2,016 runs, eight variants, original harmonized9 groups, fixed/multiple paths, cold/warm, seeds42/101/202, caps20 proposals/5,000 screenings.120 local queries yielded58 distinct complete-tour paths, including19 parent trade-offs,3 two-objective improvements and36 parent-dominated paths. All unsuccessful/duplicate attempts are retained. Exact DP/exhaustive agreement:4,531→5,248 physical complete plans,15→16 nondominated vectors across separate groups; only Ribera walking/Antiga driving fronts change. No official front is replaced.
- On228 exact-feasible matched N8 strata, BR-ILS improves initial-only47 times, loses0, ties181; against uniform ILS29/6/193, neighborhood-only7/19/202 and cost-guided epsilon filtering19/28/181. Warm initialization is already exact-optimal in all96 initially feasible strata; eight additional warm repairs are useful, but no cost gain over already-optimal initialization exists. Bias/epsilon benefits are mixed; general superiority is not supported.
- Same frozen N20/150 pilot:83 added complete-tour queries; driving/cycling/walking domains94/90/53 tours. Prospectively reduced warm-only four-control panel has168 runs with unchanged seeds/caps, binding driving/cycling targets, single coincident walking target. Installed HiGHS certifies14 sampled domain/epsilon optima with zero recorded MIP gap, not a complete N20 front. BR-ILS34/42 feasible and24 exact-cost matches, initial-only30/42 and18, uniform ILS32/42 and22, cost-guided filtering35/42 and25. No50/100 instance expansion was justified/attempted.
- Structural check found missing intermediate CWS orders in all representative optimal driving/cycling tours. To avoid attributing a catalogue artifact to algorithmic quality, a prespecified bounded prefix-closure sensitivity (`closure.json`) added all missing proper prefixes of every registered order, independent of historical outcomes:662 requests (cap720), all accepted,1,296 tour contexts and no missing prefixes. Original cold starts and original midpoint targets retained;22,658 exact finite complete plans, independent MILP checks at all9 targets.135 additional runs show BR-ILS20/27 feasible/15 exact matches, deterministic21/27/18 and neighborhood-only22/27/18. The full method again does not dominate simpler controls. Closure is an additional experimental domain, not a replacement of prior evidence or an adopted instance change.
- Unique initial→winner history-improving pairs show overlapping support mechanisms: N8 valid-support fraction falls6/10, genuinely unknown rises2/10, intersection fraction rises7/10; N20 counts2/3,1/3,2/3. No causal interpretation, coverage threshold, imputation, penalty, spatial-rule change or line–node combination is introduced. Per-seed results are in `SEED_STABILITY.csv`; repeated targets/domains are not independent benchmark instances.
- Runtime/work: exact cached screenings and full authoritative calls are separate; common acquisition/preprocessing is excluded from search clocks. N8 exact subset fronts are fast after preprocessing, so no heuristic speed advantage is established. N20 individual MILP elapsed times were not captured; solve limits/status/gaps are documented. A guidance-only1e-9 alignment to the existing certificate and immutable interval memo were loaded after the N8 snapshot; per-campaign `EXECUTION_SOURCE.zip` pins actual executed sources. Cross-size runtime ratios are not controlled comparisons. No objective/certificate threshold was relaxed.
- Final43/43 tests pass, including prefix bounds/matched starts, actual campaign feasibility/nonregression and preserved historical gates.2,319 completed runs;865 local requests in this cycle, with no new paid/external service. `verify_contribution.py` verifies sealed outputs and preserved original inputs by hashes; `FINAL_TESTS.json` preserves the final test record without overwriting the earlier41-test record. The interrupted calibration remains separately archived/excluded. All old campaigns, manuscripts, official153/pilot13/harmonized182, instantiations, costs and spatial data remain unchanged. Known3 original cycling identity discrepancies and failed global Stage1 gate remain visible/unwaived.
- Consolidated scientific recommendation: retain the exploratory article; the bounded methodological framework, useful iterative repairs and real physical-path trade-offs are defensible technical findings. A superior BR-ILS or full-route safety optimization claim is not justified. No manuscript revision or automatic incorporation is authorized by these results. Evidence: `biobjective/DEVELOPMENT.md`, canonical code/tests, `runs/contribution-004/` and its `n20/`/`closure/` subdirectories. Pending: researcher interpretation/publication positioning, definitive full-route index/line–node aggregation, and original identity discrepancies; none is silently resolved.

## DEC-032 — Research contribution: biobjective routing and Pareto fronts

**Status: APPROVED.** Researcher attachment `2798968d-1529-456a-a3af-fca5ed80cc5b/Pasted text.txt`. The scientific objective is formulation/application of biobjective routing with modeled operating cost and the observed modal historical crash-involvement descriptor, jointly considering customer order, tour partition and compatible physical paths. BR-CWS/ILS and integrated epsilon are selected computational tools, not claimed individually novel algorithms. Superiority over simpler heuristics is not required. DEC-031 mixed/negative evidence remains unchanged as methodological validation; it does not invalidate using the method.

- Reinterpret, do not overwrite, the TEC-032 recommendation: lack of algorithm-superiority evidence is not a reason by itself to reject a bounded methodological article. Readiness depends on front quality, meaningful trade-offs, declared domain, operational assumptions and partial-support interpretation.
- Authorizes a saved-evidence assessment of minimum-cost/minimum-index/intermediate vectors, euro increments, reductions under cost budgets, physical multiplicities and four-way support/nodal observations, separately by neighborhood/mode. Exact and heuristic sets must remain distinguished; no exact plan is injected and labeled heuristic discovery. Any exact-informed epsilon range/target is disclosed.
- Necessary search refinement is restricted to demonstrated missing reference vectors, existing validated tour catalogues and evaluator; no extra superiority campaign, new streets, profiles, customers, spatial rules or objective definitions. A targeted100-proposal/50,000-screening ceiling with original seeds42/101/202 is permitted as technical budget selection to exercise iterations/restarts absent from the20-proposal ablations. Prespecify targets and input hashes before execution; original source incumbents only. This is not a blind independent validation or an unrestricted-network guarantee.
- All manuscripts, official experiments and contribution-004 seals remain frozen. No article rewrite now. Readiness/limitations are recorded in the living development document rather than parallel methodological reports.

## TEC-033 — Pareto-focused reuse and targeted endpoint refinement

**Status: IMPLEMENTATION / ASSESSMENT IN PROGRESS.** Pure saved-record front analysis and a bounded reuse of canonical `search.run`; no new optimizer, evaluator or spatial-association implementation. Initial assessment: the main multiple-path BR-ILS portfolio covers16/16 reference vectors; prefix closure changes the Antiga-walking minimum-index cost from EUR24.261 to EUR23.983333, while the remaining15 vectors are unchanged within numerical tolerance. The combined saved BR-ILS portfolios miss that improved endpoint. Only that case/epsilon receives new search; no exact plan is a warm start. The existing minimum/midpoint/maximum schedule is assessed against actual reference thresholds, not presumed adequate for every domain.

### TEC-033 completion — Pareto-centered research readiness

**Status: IMPLEMENTED / VALIDATED FOR THE DECLARED FINITE HARMONIZED DOMAINS.** The in-progress entry above is retained as the prospective record. DEC-032 clarifies the research contribution; no existing objective, profile, spatial rule or operational constraint changes.

- `pareto-focus.json` froze the sole missing endpoint, seeds42/101/202,100 proposals/50,000 score-screening cap and original source-incumbent information. Canonical `controlled.py front` replays only the existing Antiga-walking tour domain offline, with identical path IDs/order indices and objective checks. Three completed100-proposal runs:42/202 recover EUR23.983333/H_obs3.249491 with zero finite-domain euro gap;101 fails the epsilon. Failure is preserved, not reclassified as infeasibility. Actual screenings1,103/1,037/1,104 and authoritative evaluations46/45/43. No HTTP or new path/customer generation; longer iterations exercise the existing search rather than a new algorithm. The initial import-order failure occurred before any experimental output/search; the import was moved after existing GLIMS read-only setup.
- Pure saved-record `front_analysis.py` combines only full BR-CWS/ILS archives from the main multiple-path panel, closure panel and this targeted refinement, verifies old→superset tour mappings and same-physical objective/support/nodal consistency, then deduplicates and nondominated-filters within each case/mode. It does not inject reference representatives into the heuristic portfolio. Final pooled recovery16/16 exact vectors,44/48 physical optima; each case has hypervolume ratio1/normalized IGD approximately0 versus the latest finite reference. Per-seed pooled vectors16/15/16, not universal convergence. Four missing physical ties retain unknown individual coverage.
- The old3-target schedule (minimum/midpoint/maximum H_obs) would select every current exact vector in exact finite solves; no grid refinement is necessary for the current sparse fronts. Ranges and the targeted endpoint are exact-reference-informed and must be disclosed as calibration, not blind validation. Three singleton groups do not have an identified trade-off; six have two/three-vector fronts. All comparisons remain within neighborhood/mode. N20 remains sampled epsilon evidence, not a full front or a requirement to enlarge this N8 study.
- Tables quantify extra euros, observed descriptor reductions, exact finite cost-budget breakpoints, physical multiplicities and actual sequencing/partition/path diversity. Walking front solutions vary customer partitions in Ribera/Antiga; other front partitions stay fixed. Registered orders66–187/group; parallel paths retained in1–2 orders/group. Domain restriction materially limits global claims despite adequate recovery of current references. No unrestricted physical-path/order optimality or model-independent novelty is inferred.
- Front support sensitivity: among seven adjacent exact-representative transitions, valid-linear fraction decreases4, genuinely unassociated fraction increases2, intersection fraction increases3. Mechanisms overlap and tied physical solutions can differ. All44 recovered physical optima have separate saved four-way/nodal evidence, and vector ranges summarize only recovered ties. No safety ranking, accident-probability interpretation, exposure, severity weighting, imputation, coverage threshold or line–node sum is introduced.
-46/46 tests pass (three new Pareto gates plus all43 earlier contracts). Figure generation reuses `paper/build.py:Canvas` read-only, exporting9-panel SVG/PNG without invoking its editorial writer. Matplotlib's installed DLL import failed; no install/environment repair or manuscript modification occurred. Sources/configs/hashes, sealed refinement, test log, figures and tables are separate in `biobjective/runs/pareto-focus-005/`. Living scientific assessment: `biobjective/DEVELOPMENT.md`; root README points there. Prior campaigns and negative findings remain intact as supporting validation, not the main research objective.
- **Recommendation:** scientifically ready for a bounded methodological case-study article about biobjective routing and cost–observed-historical-index trade-offs, with selected BR-CWS/ILS tools and exact finite validation. Lack of heuristic superiority is not a blocker. Necessary now: transparent written scope/claim boundaries, pooled-versus-seed distinction, synthetic-demand/operational/partial-support conditions and separate historical original block. Optional: larger/dynamic domains, broader independent seeds/instances or full N20 front for generalization. No further experiment is required for the stated finite N8 result. No manuscript rewritten; researcher retains publication framing/revision authority. Original3 cycling identity discrepancies/global strict Stage1 failure remain unresolved and unwaived; all new optimization claims remain harmonized-only under prior approval.

## DEC-033 — Approved article reformulation around biobjective routing

**Status: APPROVED.** Researcher attachment `46ee4ceb-137a-42b0-bb96-93d29358e113/Pasted text.txt` accepts DEC-032/TEC-033 and authorizes an English scientific reformulation, synchronized generic/official Vehicles sources, figures/tables, supplement, bibliography positioning and editorial checks. No further optimization, routing, crash evaluation or methodological extension is authorized/required. BR-CWS/ILS/epsilon are computational tools, not individually novel or necessarily superior contributions.

- Principal evidence is the final harmonized prefix-closed domain:9 separate cases,1296 contexts,22658 physical plans,16 vectors/48 physical optima, pooled recovery16/44 and per-seed16/15/16. Earlier catalogue counts are not added or mixed; original61-parcel evidence remains distinct supporting context.
- Authorizes replacing active editorial files under `paper/` after preserving the full previous exploratory package. This intentionally changes old editorial paths referenced in historical campaign preservation inventories; those inventories remain unchanged, and the preservation ZIP retains the original bytes. It does not authorize changes to sealed campaign contents or scientific data/code.
- Requires finite-domain/exact-informed/pooled-support qualifications, independent nodal observations, no safety ranking or zero-risk imputation, retained failures and original identity discrepancies. Author/funding/ethics/consent/conflicts/access/AI-use statements remain explicit human-confirmation placeholders.

## TEC-034 — Synchronized biobjective manuscript and final-domain graphics

**Status: EDITORIAL IMPLEMENTATION COMPLETED; COMPILATION AND HUMAN SUBMISSION APPROVAL PENDING.** `paper/ARTICLE_COMPLETE.md` now contains eight scientific sections, a complete binary finite-tour biobjective/epsilon formulation, cost/duration/capacity parameters, observed-index units and repeated-traversal treatment, consistent search pseudocode, case construction, principal Pareto results and proportionate limitations. The original exploratory121-file package is intact in `editorial-preservation/exploratory-before-biobjective.zip` with a byte manifest.

- Existing `paper/build.py` and `build_vehicles.py` remain the synchronization/official-template builders. Pure presentation helper `paper/reformulate.py` reads saved final-domain reference/closure/refinement records only, copies full-precision tables and prepares exact plotting inputs. No optimizer, historical evaluator or routing service is imported or executed. Final-domain available evaluated vectors, not all22658 reconstructed values, supply gray points; final16 reference vectors supply red points/straight visual guides. Neighborhoods are rows, modes columns, no jitter/smoothing/interpolation; exact ×n labels occur only above one. A detail figure and representative four-way support chart supplement the main figure. Generic SVG/300dpi PNG and journal SVG/600dpi PNG preserve identical coordinates/membership.
- Three main tables, nine supporting CSV tables, supplement and a concise claim-to-evidence map distinguish reference vectors/physical multiplicities from heuristic attainment and per-seed failure. Full prior controlled comparisons remain supporting validation. Four missing physical ties receive no fabricated coverage. Original61-parcel and harmonized60-parcel cases are not combined.
- Existing37 bibliography records retain metadata/reading limits; focused addition R38 (Jozefowiez/Semet/Talbi2008, DOI10.1016/j.ejor.2007.05.055) uses publisher-indexed/institutional metadata, not a claimed full reading. Publisher full access returned403 and the Crossref web endpoint was unavailable. The narrative positions multiobjective routing as established without source-specific inaccessible findings or priority claims. Citation numbers/sections and both bibliography styles synchronize from stable keys.
- The official MDPI archive/Definitions are verified and unchanged; modular and flat Vehicles sources and a portable submission ZIP are produced. Existing tool discovery finds Pandoc/Pillow but no TeX engine/Biber/tectonic. No manuscript PDF compilation or PDF page-layout success is claimed; no dependency installed. Source/asset/citation/cross-reference checks are editorial validation, not scientific reruns. Figures were visually inspected; a TeX-enabled page-layout review remains required.
- Remaining researcher requirements: human authors/affiliations/correspondence and author count, CRediT/accountability, funding/APC, ethics/consent applicability, conflicts, approved AI acknowledgment, licensing/GLIMS attribution and public repository/access wording, final journal submission metadata. No commit/push/merge or external repository modification. The three original cycling identity discrepancies remain unresolved/unwaived. Verification details and actual package/compilation status reside in `paper/BUILD_VERIFICATION.json`, `vehicles_mdpi/BUILD_REPORT.json`, `PUBLICATION_ISSUES.md`, and the final editorial-preservation check.

### TEC-034 final editorial verification

`paper/EDITORIAL_VALIDATION.json`: successful hash-only/editorial checks,121 previous paper files preserved,3031 sealed-output hash checks unchanged,45 named documentary/scientific inputs unchanged,9 final-domain panels with16 exact vectors/48 physical multiplicity and62 available validated dominated vectors. Generic and journal Markdown are identical; three figure SVG/PNG pairs have300/600dpi raster exports, and visible figures were inspected without claiming manuscript PDF layout approval. The official package contains52 source/assets files with no machine-specific paths. Source/citation/cross-reference checks pass for8 sections,3 tables,38 references and184-word abstract. Actual compilation status is `unavailable_pdflatex_not_found`; zero new experiments/HTTP/historical-index calculations. The active root README and Vehicles scope note now point to this editorial phase; older manuscript-unchanged statements remain historical records of earlier phases.

## DEC-034 — Historical-objective robustness assessment

**Status: APPROVED FOR SENSITIVITY ANALYSIS, NOT PRIMARY-OBJECTIVE REPLACEMENT.** Researcher attachment `aa58b8d2-fbfe-492e-90bb-96ee9e1ef337/Pasted text.txt` authorizes event/corridor decomposition, temporal and statistical robustness, shared-event resampling, coverage-comparability scenarios and bounded exact sensitivity on fixed routes/costs. BR-CWS/ILS/epsilon remain selected methods; no new superiority campaign, routing or manuscript rewrite. Any smoothed/estimated objective remains separate pending explicit scientific adoption.

- Prospective protocol `biobjective/statistical.json`: final1296-tour domain only;2024/2025 annual sensitivity with annualization, leave-one-event-out over touched confirmed modal events, all adjacent-vector physical tie combinations,200 year-stratified joint event-bootstrap draws, seed20261124. Shared event weights apply to all routes/groups; resampling multiplicities do not become new crash identities. Conditional event-exchangeability assumptions and two-year limitations must be stated.
- Coverage scenarios use fixed quarter-fraction grids and round unknown-length limits declared before outcomes. They are diagnostic restricted-domain sensitivities, not an approved permanent threshold, third objective, penalty or unknown imputation. Four-way lengths, independent nodal observations and absolute/fractional effects remain explicit.
- Permits a separately labeled exploratory gamma–Poisson sensitivity if estimable, fit across all valid support corridors rather than selecting favorable routes. Reference length/time is spatial observation support, not traffic exposure. No claim of reliable predictive intensity follows from model fit; model dependence, overdispersion, exchangeability and temporal/spatial uncertainty must be separated.
- Additional local years may be inspected using existing audit evidence; no incompatible years are automatically pooled. Changes to corridor/intersection geometry, tolerances, association semantics or historical event assignments require requirements/evidence before rebuilding. This phase does not authorize overwriting validated representations or silently substituting new years.

## TEC-035 — Event-weight extraction and fixed-domain statistical sensitivity

**Status: IN PROGRESS.** Canonical read-only OSRM–U2 ledgers and unchanged contextual classification will recover tour/corridor coefficients. Baseline dot products must reproduce saved historical values and final16-vector/48-physical references before any sensitivity claim. Static exact-cover enumeration reuses registered orders, costs and constraints; it generates no new street route or heuristic competition. All outputs stay separate in `biobjective/runs/statistical-006/`; manuscript and all previous campaign contents remain unchanged.

### TEC-035 completion — conditional statistical robustness, no objective adoption

**Status: IMPLEMENTED / SENSITIVITY RESULTS VALIDATED; SCIENTIFIC ADOPTION PENDING.** All1296 tour coefficients reproduce saved H_obs within1e-8. Enumeration retains22658 fixed physical plans and baseline16 vectors/48 physical optima. The completed coefficients survived a unit-metadata `kind`/`type` error; metadata export was corrected without ledger replay, with original/completion source hashes retained.

- Seven adjacent exact-representative differences contain22 signed case–event contributions. Six depend on1–2 actual event identities; Sant Antoni driving depends on14 events across6 corridors, with+2.999407/−3.999167 contributions yielding−0.999760. No event count is inferred from half-unit differences. All48 physical optima and156 adjacent tie cross-pairs were checked; every vector has one observed-event coefficient profile across its physical ties at diagnostic serialization precision, without claiming identical coverage/exposure.
-313 touched case–event deletions change the physical efficient set in15 cases. Shared identities across alternatives/modal groups are not independent observations.200 fixed-seed, year-stratified joint inventory resamples produce1800 case/draw front evaluations; all seven pair bands include zero and two include reversals. These are conditional stress tests, not post-selection confidence intervals, p-values, or future-accident probabilities. Event exchangeability, clustering, underreporting and fixed-assignment limitations remain explicit.
- Annualized2024/2025 windows reproduce the two-year average algebraically. Only Ribera cycling and Sant Antoni cycling retain their physical front in both years; Ribera's stability is a zero-confirmed-event degeneracy. Ribera walking/driving trade-offs disappear in2025; Antiga walking has2 versus4 annual vectors, and Sant Antoni walking5 versus1. No predictive validation or favorable period selection is claimed.
-189 case/coverage-restriction records follow the prospective quarter-fraction/round-meter grids:77 infeasible,23 changed fronts among112 feasible records. Some unrestricted controls repeat. At the predeclared50%-valid/25%-unknown condition, all9 cases remain feasible but Ribera driving/walking and Sant Antoni walking change completely. Unknown lengths still have no direct contribution to the partial objective despite no explicit imputation. No permanent threshold, penalty or third objective is adopted.
- A separate exploratory gamma–Poisson marginal fit uses all2562 valid corridor units, not selected favorable routes. Valid-support confirmed counts motorised/cycling/pedestrian=583/110/110, with2243/2472/2460 observed-zero corridors; groups overlap. Positive interior hyperparameter fits are numerically estimable, but length/time support is not traffic exposure and stationarity/exchangeability/reporting assumptions are unvalidated. Posterior-mean sensitivity changes physical fronts in5 of9 cases. It is not a reliable-intensity certificate or an adopted primary objective. Hyperparameter/spatial/association uncertainty is not captured by that mean sensitivity.
- All11 local CSV headers/checksums match the prior audit. Older2021/2023 data and the27-row derived repair exist, but the old four-year diagnostic is on smaller Sant Antoni support and cannot be transplanted to current3-area units.2022 coordinate/source conflicts remain excluded. Official federated municipal metadata exposes older annual resources; direct CKAN/person-catalogue fetches were limited. No new CSV downloaded; all12 months are present in local2024/25 vehicle tables without certifying reporting completeness. A longer fixed window requires explicit reporting/modal/network compatibility and derived assignment validation, not outcome-based year selection.
- Varying18m/10m requires new versioned geometries, proofs, candidate/boundary/denominator checks and both event/route correspondence namespaces; no faithful scalar rescaling exists. Existing PBF/route responses could be reused, but new spatial semantics/processing require researcher review before undertaking them. No geometry parameter was changed.
- Eight targeted automated tests pass. Separate outputs/code/protocol, conditional front memberships, event/corridor details, physical ties, count bounds, bootstrap/coverage records and provenance are in `biobjective/runs/statistical-006/`. Eight focused statistical/routing/route-choice references retain explicit partial/abstract/metadata reading limits; no source was claimed newly read in full. The manuscript and its38-reference register remain unchanged. No GLIMS/external code, costs, primary assignments, original identities or sealed result was modified; no commit/push/merge.
- **Scientific conclusion:** H_obs remains defensible as an explicitly retrospective descriptor, but stable/practically strong historical-intensity or safety improvements are not established. Mathematical nondominance is not statistical robustness. No automatic smoothed replacement is recommended from these results. Pending researcher choices: retain descriptive primary objective with the new negative robustness evidence versus investigate a distinct estimated-intensity target; approve older-year compatibility/assignment extension; and approve any physically justified spatial/coverage-admissibility change. BR-CWS/ILS/epsilon remain selected computational tools, without further superiority campaigns. Existing article-readiness statements are qualified by this assessment; no manuscript rewrite occurred.

### TEC-035 final preservation and reproducibility check

`FINAL_VERIFICATION.json` confirms6116 protected files unchanged,3031 old sealed-output hash checks unchanged, all original CSV checksums unchanged and manuscripts unchanged. Every extracted tour retains its original cost/order/path ID/history value; baseline enumeration remains1296/22658/16/48. Eight targeted tests pass. NumPy1.26.2 and SciPy1.13.0 are recorded; source snapshots and prospective config are retained. Zero routing requests, heuristic competitions, geometry changes or primary-objective changes occurred. Existing nodal data remain separate and unchanged; no nodal values were fabricated for newly selected analytical scenario combinations. Root README now points to the statistical assessment; the paper remains frozen for researcher review.

## DEC-035 — Authorized historical enrichment and N20/N50 research extension

**Status: APPROVED WITH EXPLICIT SCIENTIFIC BOUNDS.** Researcher attachment `5360545e-3cbc-4d41-968f-7a7ac6d3ce54/Pasted text.txt`, retained verbatim in `biobjective/progress/TASK_SCOPE.md`, authorizes compatible2023–2025 and conditional noncontiguous2021 sensitivity; overlap2024/25 regression; complete3-neighborhood/3-mode N20/150 and N50/375 study; outcome-independent domain/path generation; active BR-CWS/ILS/epsilon; exact bounded references, event/temporal/bootstrap/coverage robustness and publication figures. N50 is required, N100 conditional after N50. Local routing is authorized as necessary. No intermediate human approval pause is required inside these bounds.

- Preserve the observed partial historical estimand, original costs/capacities/preparation/service/duration, adjusted service points, directed profiles, no fixed fleet or unapproved final-access costs. Changes in historical-window duration must use the same observed formula with the actual number of observed years and separate nodal counts.
- No primary smoothing, severity/exposure weighting, third objective, permanent support threshold, invented connectivity, speculative2022 correction, spatial-semantic change, external-code modification, manuscript rewrite or Git write. If2023 cannot pass compatibility, continue other streams on2024–2025. No algorithm-superiority campaign.
- Mandatory atomic persistent checkpoints and per-case/seed acquisition caches; completed artifacts must be checked before reuse. `extension-007` is separate from all earlier sealed campaigns. Frozen Sant Antoni N20/150 retains its exact instance and source information; other instances use the original independently reproducible municipal-sampling/demand mechanism with prospectively fixed streams and common same-size demand vectors.

## TEC-036 — Resumable extension implementation

**Status: IN PROGRESS.** `biobjective/progress/` stores complete scope, current status,21-batch initial matrix and recovery instructions before any research execution. `extension_state.py` provides atomic checkpoint/manifest updates and per-batch seals. Existing authoritative evaluator, search, complete-tour contracts and statistical coefficient analysis remain the implementation foundation. Historical extension first reconstructs source events on the current support and checks2024/25 overlap; no old smaller-territory assignments are copied.

### TEC-036 implementation checkpoint — fixed design and exact additive projection

- `extension.json` fixes seeds42/101/202,250 N20 and400 N50 proposals per search,150000/300000 score-screening caps, and10-second finite-domain MILP subproblems. Independent cost/history heuristic endpoints set four epsilon intervals; one midpoint refinement follows intervals whose attained costs differ. Exact references are not supplied as heuristic seeds or target-range inputs. Singleton fronts are retained as findings.
- The prospectively fixed domain uses8 global orders (index/reverse, bearing/reverse, distance-nearest-neighbor/reverse, two seeded permutations), capacity blocks and their complete prefixes, singleton tours and3 directed nearest neighbors/customer. Two outcome-independent parent tours receive at most12 existing OSRM path-diversification queries per case. Complete-tour contracts preserve service snapping, direction, capacity, duration, cost and physical identity; no OD geometry splicing. These are bounded domains, not unrestricted sequencing/path enumeration.
- N20/150 shares the frozen Sant Antoni demand vector. N50/375 shares a new original-helper vector and keeps each neighborhood's20 selected addresses before sampling30 remaining eligible official addresses. This nested-size choice was fixed before larger-instance outcomes; changed demand and catalogue structure still prevent causal attribution to instance size. No GLIMS clustering is run or appropriated.
- Overlap4013 events reproduces assignment and participation exactly. Derived2023–2025 and2021+2023–2025 inventories have6209/8303 regional identities. The latter contains four observed years and is only a qualified geocoding/network sensitivity;2022 remains excluded. Published WGS84 is internally consistent with ED50 source coordinates, but this does not prove historical placement/reporting/network equivalence. Current U2 geometry and assignment rules are unchanged.
- For efficiency, `extension_projection.py` composes individually validated complete tours with exact-cover checks, additive costs/lengths/history and canonical physical identity. Nodal episodes remain canonical per-tour episodes and event identities are unioned, never multiplied by visits. Window duration is the actual number of observed years. Three baseline and three older-window source plans passed canonical projection checks; every reported larger-instance front and returned MILP reference is canonically checked. The first SA20 driving case used direct canonical full evaluations; later cases use the equivalent projection, so timings are not a controlled algorithm comparison.
- Two local case workers use byte locks and atomic checkpoints. One Windows reader-sharing interruption affected checkpoint replacement after a seed result was saved; bounded retries preserve atomic semantics and cached seeds permit recovery. Eight focused tests passed (six initial invariants plus two new retry/vector-tolerance regressions). N20 all9 baseline cases completed before N50 execution; completion statistics and scientific interpretation remain pending the full campaign. No manuscript, original experiment, external code, cost or primary estimand was changed.


### TEC-036 completion — bounded larger-instance and historical-window extension

**Status: IMPLEMENTED / COMPUTATION VALIDATED; SCIENTIFIC INTERPRETATION CONDITIONAL.** DEC035 scope completed in `biobjective/runs/extension-007/`:18 N20/N50 baseline cases and18 separately reoptimized conditional2023–2025 cases, preserving fixed instances, original GLIMS costs, independent nodal diagnostics and all previous campaigns. Six larger instances retain the original sampling/demand helper; same-size demand vectors are shared; N50 retains N20 addresses and adds30 independently selected addresses. Frozen Sant Antoni N20 bytes are unchanged.

- Source reconstruction on current support reproduces4013 baseline events exactly in assignment and participation;2023–2025 has6209 regional events and the four-observed-year stress window8303. The27 proven2023 person-row export shifts are repaired only in the derived view. Twelve months appear in each year/table and ED50-to-published-WGS84 residual checks are consistent; neither establishes reporting completeness or historical network stationarity.2021 geocoding comparability remains unresolved (two confirmed intersection assignments versus562 in2023), so its noncontiguous window is a qualified stress test.2022 remains excluded; no speculative correction or spatial-rule change.

- Outcome-independent complete-tour domains retain ordering, partition and physical-path alternatives, including dominated/unavailable/rejected path attempts. Original ranked geometric bias, ILS reconstruction/restarts and integrated epsilon repair are reused. Independently obtained heuristic endpoints set epsilon ranges; interval midpoints are refined where selected costs differ. MILP certificates/bounds are subproblem references only. The first SA20 driving case uses direct full canonical evaluation; later additive compositions preserve the formula and receive canonical final-front/returned-reference checks. No unrestricted exact-front or algorithm-superiority claim.

- Exact N8-domain and larger fixed-discovered-portfolio event/annual/bootstrap/coverage sensitivities are separate from reoptimized older-window fronts. Shared event identities, opposing contributions and physical ties are preserved. Six initial invariants and six source-plan projection checks passed; final cross-case checks, source archives, solver gaps, provenance and preservation counts are in validation/CHECKS.json. Windows process-memory counters were not uniformly available; missing measurements remain explicit, not inferred.

- See SCIENTIFIC_ASSESSMENT.md, CROSS_SIZE_RESULTS.csv, ROBUSTNESS_COMPARISON.csv, EXACT_SUBPROBLEM_GAPS.csv, EVIDENCE_MAP.json and FIGURES/. Mathematical nondominance is not statistical robustness or complete-route safety. No smoothing, exposure/severity weighting, penalty, permanent support threshold, external-code change or manuscript rewrite is adopted. N100 is not scientifically justified merely to add size; review N20/N50 evidence first. Scientific adoption and article claims require researcher review. No commit/push/merge.


## DEC-036 — Repository consolidation and independent execution

Status: APPROVED FOR INFRASTRUCTURE —2026-11-25. Source: researcher consolidation task and explicit authorization to use current branch without commits/pushes. Preserve scientific objectives, costs, datasets, original/harmonized collections, bounded-domain distinctions and negative findings. No new model, campaign or manuscript revision is authorized.

## TEC-037 — Unified terminal controller and dependency-aware consolidation

Status: TECHNICAL IMPLEMENTATION; scientific methodology unchanged. Canonical entry: experiments/run.py; pinned workflow/smoke configurations in experiments/configs; controller logs/atomic checkpoint/summary in execution. Existing scientific runners, per-seed caches, hashes and seals remain authoritative. Full verified external backup, exact cleanup hashes and restoration instructions: docs/consolidation.md and CLEANUP.json. English methodology/decision index/reproduction guide consolidate navigation; this cumulative register remains the approval authority. Validation receipt: docs/CONSOLIDATION_VALIDATION.json. Remaining constraints: incomplete support, unresolved identity/provenance issues, sparse-event fragility and heuristic gaps unchanged. Future estimator/search-domain changes require separate approval. No commit, push or merge.


## DEC-037 ? Statistical biobjective campaign preparation

Status: APPROVED FOR IMPLEMENTATION AND LIGHTWEIGHT EVALUATION ? 2026-11-25. Source: researcher attachment 40a3fb3c-b4cc-4f37-bbe2-fe593c6fd053, plus explicit current-branch authorization. Prepare Poisson, negative-binomial, existing gamma?Poisson and planar Gaussian KDE candidates with predefined validation, common physical domains and objective-aware BR-CWS/ILS. Retain observed reference, conditional historical windows, GLIMS economics and independent nodal diagnostics. No model is scientifically adopted by a smoke-test pass. Full expensive execution is reserved for the researcher; manuscript changes, external writes and commits remain prohibited. NKDE requires demonstrated topology, branching and mass conservation and is excluded without that evidence. Missing route support stays unknown; length-time is not traffic exposure.

## TEC-038 ? Statistical campaign controller and bounded preparation tests

Status: IMPLEMENTED / LIGHTWEIGHT TESTED; FULL COMPUTATION PENDING. Canonical entry remains experiments.run --campaign statistical; configuration experiments/configs/statistical-008.json. Modules: biobjective/statistical_{data,objective,validation,campaign}.py and historical_models.py; planning experiments/statistical_plan.py. Backward-compatible optional normalization and solver-thread arguments extend existing search/framework functions. Source/runtime/config fingerprints, shared fitting/search/uncertainty caches, checksums, a global campaign lock, atomic checkpoints, offline workers and resource limits protect reuse. Current-source resumption refuses an unrelated fingerprint instead of launching a new campaign silently.

Predefined validation uses complete-unit spatial blocking/purging, training-only forward tests and numerical admissibility gates, before optimization outcomes. N8 full finite-domain uncertainty and larger discovered-portfolio sensitivity are distinguished. Exact references do not seed heuristics. Registered initial 21 weights, adaptive weights/epsilon, fresh seeds and progressive budgets preserve physical ties. NKDE fitting records a reasoned exclusion. Catalogue expansion is a zero-request conditional plan, not an implemented routing campaign.

Evidence: 15 bounded statistical tests passed before final figure addition; final receipts in docs/STATISTICAL_VALIDATION.json supersede this intermediate count. Cached N8 preparation receipts under biobjective/runs/statistical-008/preparation-tests/ preserve cost, physical identity and nodal values. Full model suitability, front quality, robustness, resource estimates and benefits of smoothing remain unestablished until researcher execution. Candidate population: 2,562 positive-reference-length corridors; zeros are zero confirmed assigned records, not verified absence of crashes. No change to previous scientific results or manuscript. Detailed protocol and commands: docs/METHODOLOGY.md and docs/REPRODUCIBILITY.md.


## TEC-039 ? Read-only portability preparation for active statistical-008

Status: TECHNICAL TOOLING / BOUNDED TESTS ? 2026-11-26. Researcher authorization: prepare portable remote continuation without interrupting or changing the active local campaign. No new scientific decision, model, parameter, seed or budget. Separate tools/portable scripts inventory a conservative dependency closure, preserve an initial checkpoint, copy stable bytes to a new destination, reject nonempty SQLite WALs, verify copied seal members and validate the frozen Windows layout/runtime/source fingerprint. Six bounded transfer/planning tests passed; a real inventory, modal-pool plan and read-only layout check were performed. Full-size packaging and remote execution remain pending. Active source/configuration/caches/checkpoints were not edited. Windows real-E-volume continuation is supported in design; Linux/arbitrary-root/SUBST migration and unrestricted shared-cache parallel execution are not certified. An optional global-lock-protected N20/N50 optimization executor uses serial modal lanes with verified disjoint path-ID sets; it excludes N8/robustness, preserves frozen workers and budgets, and has been plan/fixture tested only, not scientifically executed in parallel. No OSRM deployment or native GLIMS cache is required by the current offline worker. Measurements, estimates, ownership/handoff restrictions and exact commands are consolidated in docs/REPRODUCIBILITY.md. No commit, push or merge.


## TEC-040 — Verified cross-platform computational staging and resource-aware execution

Status: IMPLEMENTED / BOUNDED VALIDATION; FINAL CUTOVER DEFERRED —2026-11-26. Authorization: researcher relocation/consolidation task f1c496b5-57d7-4db8-a322-d1b36a69fb49. Stage under Vehicles/pareto_project/research while the original campaign remains active and untouched. Preserve raw_data, original manuscripts/results and all source evidence. No new scientific decision or algorithm. Explicit path mappings preserve old absolute provenance; source/configuration and checkpoint originals remain immutable. Actual portable code has separate hashes and execution identity. All nine N8 cache aliases retain exact tour order/IDs/cost/reference; spatial/index namespace adoption has full AST-equivalence evidence under narrowly defined IO normalization, without tolerance/assignment changes. Original mathematical files remain byte-identical. Existing controller gains resource-aware disjoint batches, per-field/cache locks, cold-domain/population reuse and complete Windows process-tree monitoring. Independent pinned Windows and Ubuntu WSL environments and bounded checks passed; Pop!_OS5700X execution remains unverified. Configurable resources are separate from scientific settings; no full campaign launched. Handoff refuses an active source and conflicting sealed results. Original computational files must not be removed before quiescence, verified recovery and cutover. Full evidence: migration/STAGING.json, SOURCE_RECOVERY.zip, DOCUMENTATION_RECOVERY.zip, PORTABLE.json, benchmarks and docs/REPRODUCIBILITY.md.


TEC-040 closure update (2026-11-26): preparation complete; full staged inventory previously verified; final code/recovery checks in migration/FINAL_INTEGRITY.json. Existing configured metre precision is now used for canonical length comparisons, with exact corridor-ID and per-unit checks; original cost/objective thresholds and spatial rules unchanged. All6 focused dimensional guards pass on Windows/Linux. Corrected full Linux N50 replay and actual Pop!_OS execution remain pending; resource-limited attempts are not passes. Source running campaign and results preserved. Final cutover/cleanup deferred. Exact transfer/setup/handoff/resume sequence is in docs/REPRODUCIBILITY.md. No scientific decision adopted.


## DEC-038 — Independent algorithm extension

Status: APPROVED FOR IMPLEMENTATION / BOUNDED PILOTS (2026-11-26). Source: researcher attachment873a3789-adbc-4af1-b2f0-311dc6628d79. This explicit instruction supersedes the earlier restriction on preparing an independent algorithm comparison. Preserve statistical-008 scientific identity, standard effort, seeds, seals and budgets. NSGA-II is an independent comparator over the same registered complete-tour model, not a BR/ILS hybrid or proof of algorithm superiority. New pilot settings are separate from the original campaign. Full new campaigns and manuscript changes remain unauthorized. SPF, NKDE and road-level search require validated infrastructure/modal topology and statistical evidence; missing support is not observed zero. Additional independent instances and larger exact front certificates remain pending staged design and canonical checks.

## TEC-041 — Separate comparison and bounded evidence implementation

Status: IMPLEMENTED / LIGHTWEIGHT TESTED; REAL-DOMAIN PILOT AND REMOTE VALIDATION PENDING. Active code: comparison/{evolution,instrument,runner,notification,evidence}.py; config comparison/config.json. Root run.py dispatches --campaign comparison-009; frozen statistical modules unchanged. NSGA-II uses registered-tour priority permutations, order crossover, swap mutation, exact-service decoding, Pareto ranks, crowding and binary tournaments. Registered singleton service is required; no invented repair/path. BR instrumentation compiles a new in-memory AST of unchanged search.py, explicitly meters five additive-vector sites plus full-domain requests; counts cached and duplicate requests and partial construction screens. A common cap covers all weighted and epsilon calls, with completed schedule coverage reported. Logical-vector and wall budgets are separate; preprocessing/final canonical validation are timed separately. This accounting is not a claim of CPU-equivalent candidate work. Exhausted pilots may not traverse the full scalarization schedule; no full comparison may be inferred from them.

Atomic checkpoints retain NSGA population/offspring/RNG, archive, evaluation counts and convergence observations; exact evaluation-budget continuation tested. A partial BR scalarization can be replayed on resume under the saved call index and remaining shared budget, and is not promised to reproduce an uninterrupted wall-limited trajectory. Overall campaign limit stops further admission and checkpoints current algorithm work; it is not a hard kill or an alteration to statistical-008. Resource waiting, failure, budget-limited stop and completed configured budget have distinct records. Existing GLIMS final-SMTP sender is imported read-only, enabled explicitly; password only in memory/getpass/environment, removed from computation environment; no periodic messages. No real SMTP send tested without configured credentials.

Validation evidence: migration/EXTENSION_VALIDATION.json; 11 tests initially passed, then3 additional targeted tests passed (14 unique tests), including service, seeded/evaluation-budget replay, chromosome closure, exact final-send count with mock SMTP, redaction, finite limits, task seals and resumable overall stop. No claim of actual Pop!_OS execution. Evidence exports network-enrichment-010 classify current support without changing it. design-011 counts registered subdomain partitions for first10/12/15 customers of one N20 case; these are not independent demand instances, objective-front certificates or unrestricted-routing results. All unsupported extensions remain explicit in their assessment. Original source/cache/results preservation and handoff state are in migration/EXTENSION_PROGRESS.json.


TEC-041 measured closure (2026-11-26): handoff complete, ownerHP,4115 delta files,131 complete/448 pending; original retained. Independent NSGA-II and BR core pilot both recovered the2 exact finite-catalogue objective vectors at4096 vector accesses and nominal2s wall budgets (one N8 driving case/seed only). Additive coefficient screening and final canonical checks replace repeated spatial composition during search; source statistical models/costs/associations unchanged. Resource sampling250ms; NSGA checkpoint64 evaluations/1s/final.15 unique lightweight tests, affected checks rerun. Exact reduced pilot schedule differs from the registered21-weight/adaptive baseline: no full-study comparison or across-seed conclusion is approved by these results. Actual Pop!_OS/N50 replay, SMTP delivery, independent demand instances and larger exact objective fronts remain pending. SPF/NKDE/road-level path generation blocked by missing validated temporal covariates/modal topology/access/normalization evidence. No scientific adoption or manuscript change. Evidence: migration/EXTENSION_VALIDATION.json and comparison-009/e1bbe957e6b55d2f.


## Follow-up closure ? 2026-11-26

### DEC-039 ? Scoped extension authorization
Status: APPROVED FOR DEVELOPMENT AND BOUNDED VALIDATION by attachment611f0b99. Prepare the genuine registered multi-seed comparison, independently sampled instances and evidence-based network/path/statistical components. This does not adopt new historical formulas, establish exposure, authorize manuscript claims or permit full new campaigns. Unsupported observations remain unknown; linear/nodal objectives stay separate.

### TEC-042 ? Implemented preparation and execution boundary
Status: IMPLEMENTED / LIGHTWEIGHT TESTED; REAL-DOMAIN VALIDATION PENDING. Code advanced/{cli,core,registered,network,paths,design,exact,covariates,ownership}.py; plans advanced/plans; shared comparison_figures renderer. Fifteen new unique tests passed. Eighteen independent input instances sealed at design-014/c55cc054f93a2b02, with source hashes and necessary individual-capacity checks only. Official road graph CSV+SHP and2024/2025 bike inventory acquired; source/temporal/access/level limitations explicitly retained. Full registered BR driver is selected, but an exhausted shared budget may not finish it. No real new comparison, graph/path validation, larger exact certificate or SPF/NKDE fit completed because RAM admission failed. Original sources/checkpoint verified unchanged. Detailed evidence and outstanding validation: migration/FOLLOWUP_VALIDATION.json; docs/REPRODUCIBILITY.md. Prior DEC-038/TEC-041 and comparison-009 results remain historical, not replaced.


## DEC-040 - Fresh independent size campaigns
Status: APPROVED by current researcher instruction. Retire statistical-008 execution for this phase while preserving all its existing artifacts. Separate N8/N20/N50, unchanged neighborhoods/modes/historical windows/models, algorithms, objectives and standard scientific budgets. Reuse compatible input/physical/fitting caches only, never old optimization or checkpoint state. Start with N8; N20/N50 full execution not authorized in this task.

## TEC-043 - Size campaign launcher and actual consecutive validation
Status: IMPLEMENTED / TWO REAL N8 TASKS VALIDATED. experiments/fresh.py reuses the existing planner/executor/batch worker and final-only email sender. Configs statistical-N8/N20/N50.json; roots biobjective/runs/statistical-N{size}-v1. Worker main/lock write paths generalized only; scientific compute function ASTs unchanged.88 fresh registered search jobs across two consecutive full-budget N8 observed/B10/driving historical windows; both sealed, zero prior search jobs reused. Batch64.11s/706256896-byte monitored peak. Existing statistical-008 config/checkpoint SHA unchanged. Only36 compatible fitting tasks adopted per size, no old optimization/checkpoint import. Remaining scientific matrix still pending; N20/N50 prepared only. Evidence: migration/FRESH_CAMPAIGNS_PROGRESS.json; reproducibility guide.


## DEC-041 - Root project consolidation and configurable execution
Status: APPROVED by current investigator instruction. Root src/experiments/configs/outputs/cache/docs/tests are canonical for new work. Retain immutable historical campaigns/sources/identities. Preserve methods, objective definitions and budgets. Default BR-CWS/ILS, exact only through N10 (configurable), NSGA opt-in independent comparison. Positive customer counts use reproducible validated/generated inputs, subject to actual data/operational feasibility. No full campaign or manuscript change in consolidation.

## TEC-044 - Canonical root workflow and bounded validation
Status: IMPLEMENTED / FOCUSED VALIDATION PASSED. Reused source modules with explicit lineage; canonical bootstrap excludes historical code paths. Root run.py supports run/resume/status, size/config/run-id, no-exact and optional NSGA. Output/cache/worker paths adapted; old source/calibration/results retained read only. Two consecutive full-budget N8 tasks matched saved historical objective vectors. A later active search was interrupted and resumed to completion; earlier completed files unchanged. Six focused checks passed, including N9 generation, exact/NSGA gating, UTF8 round-trip and journal retention. Arbitrary-size physical preparation, full NSGA and full campaigns remain unexecuted; generation/selection tests do not certify them. Runtime amendments recorded with original source archives preserved. Provenance: research/migration/CONSOLIDATION_PROGRESS.json and root validation receipts.


## DEC-042 - Distribution and N20 request
Status: REQUEST RECORDED; EXECUTION/PUBLICATION BLOCKED PENDING DIRECT CONFIRMATION. Attachment1cd3a352 requests compact logging, frozen full N20 execution and private publication. Automatic approval review rejected the frozen-code location correction/relaunch and Git main initialization because attachment-only authorization conflicts with earlier scope/branch restrictions. No full new N20 result or publication is claimed.

## TEC-045 - Observational logging and portable execution
Status: IMPLEMENTED / BOUNDED WINDOWS VALIDATION PASSED. src/reporting/evaluation_logging.py records distinct evaluations, repetitions, provenance and sampled convergence without feeding search decisions. Seeded regression preserves winners, archive and counts. Canonical figures distinguish recorded/retained sets, red nondominated vectors and exact markers. Separate prepared N8/N20 input archive contains no optimization outputs/fits/checkpoints. Three hash/AST-pinned GLIMS helpers are fetched, not vendored. Four fresh preparation tasks, two consecutive bounded N20 searches, resume and seven focused tests passed with original roots denied. Linux, SMTP and full production execution remain unvalidated. Evidence: resources/validation.json and research/migration/DISTRIBUTION_PROGRESS.json.

## DEC-043 - Separate arc-based routing pilot (2026-11-28)
Status: APPROVED FOR IMPLEMENTATION AND FOCUSED PILOT by current researcher instruction. Restore original GLIMS-style BR-CWS/ILS over directed OD physical alternatives, preserve all validated original results and model definitions, use common acquired paths across field comparisons, and gate a bounded N20 benchmark behind real N8 validation. No new metaheuristic, definitive safety probability, N50 campaign or manuscript revision is authorized. Scalar path-preference/unsupported guards are acquisition controls, not adopted historical estimators. Existing complete-tour experiments remain independent references.

## TEC-046 - Arc architecture under validation
Status: IMPLEMENTED; REAL PILOT IN PROGRESS. Separate src/arc_routing and experiments/arc_pilot.py; configs/arc-pilot.json; outputs/arc and cache/arc only. Native GLIMS function code objects are reused with isolated scoring globals, directed path dictionaries and temporary native duration arrays. OSRM5.26 CSV speed updates were rejected because they alter duration; new independent Lua weighted datasets preserve stock access/turn/duration logic. Same geometry implies matching travel distance/duration checks. Historical mapping/model fits are reused without new tolerances, event reassignment or index formula. Four focused tests passed. Quantitative status, caveats and remaining validation: docs/ARC_ROUTING.md and ARC_ROUTING_PROGRESS.json. No adoption beyond the authorized pilot; no commit/push/merge.


### TEC-046 completion ? separate arc pilot (2026-11-28)
Status: TECHNICAL PILOT VALIDATED / SCIENTIFIC INTERPRETATION CONDITIONAL. Four focused tests passed. Actual N8:28 field cases across three modes; bounded N20:10 driving cases; no N50. Distinct paths:89/166/129 over72 directed pairs for N8 driving/cycling/walking;500 over420 pairs for N20 driving. All226 reported front solutions passed original GLIMS cost and saved-coefficient historical aggregation checks. Full results, tolerance-based vector counts, timings, memory, convergence and source snapshots are linked by docs/ARC_ROUTING_PROGRESS.json. Completed source/results/checkpoints unchanged. No old campaign resumed, source GLIMS modification, manuscript rewrite, commit/push/merge or definitive index adoption.
Limitations remain explicit: partial historical support, fixed acquisition guard/selector, zero relation-based restrictions in supplied PBF, loaded cargo-bike/access not accredited, approximate epsilon targeting, guide-based path choices, temporary native square duration arrays and no global Pareto certificate. These do not authorize unrecorded imputations or safety-probability claims.


## DEC-044 - Pre-definitive arc checks and conditional campaign authorization (2026-11-28)
Status: APPROVED SCOPE / DEFINITIVE EXECUTION GATED BY EVIDENCE. Researcher authorizes focused acquisition/guard/model, restriction and convergence checks, then N8/N20/N50 across neighborhoods/modes/admissible fields and robustness only if satisfactory; private publication authorized. Retain arc architecture and old campaigns. No definitive budget or expanded acquisition pool has yet been adopted.

## TEC-047 - Focused saved-pilot readiness evidence and restriction erratum
Status: EVIDENCE RECORDED / DEFINITIVE GATE NOT SATISFIED. Reused 38 completed cases, no search rerun. Analytical weighted-guide envelopes identify 36 field/OD occurrences of unsupported nondominated paths across 10 cases (not 36 distinct physical paths). Of 284 epsilon jobs, 103 returned above their requested bound; none of those jobs discovered an epsilon-feasible plan. These are search misses, not proofs that bounds are infeasible. Pooled convergence reaches 99% of its own observed gain between 4.84% and 93.66% of calls (median30.29%); pooled targets/seeds cannot calibrate per-job stopping. Existing-pool guard/weight screening is not OSRM acquisition sensitivity. Additional model acquisition and its front impact remain untested.
ERRATUM to TEC-046: zero restriction counts did NOT describe the input. Independent pyosmium finds33,761 relations/3,931 restriction relations in the unchanged city PBF. Saved driving logs show3,909 parsed and3,689 constructed restriction-graph entries. Cycling/foot stock profiles disable restriction parsing. Original receipts are preserved, no input repair or turn-rule alteration. Evidence and next gate: docs/ARC_READINESS.md; outputs/arc/readiness/20261128T121433Z/. No definitive run launched.

TEC-047 addendum: Across86 distinct case/epsilon targets,18 were missed by all tested guide/seed jobs. Five focused regression tests passed. No definitive launch, new acquisition sensitivity, or convergence-derived budget is claimed. Remaining work is explicitly persisted in ARC_EXTENSION_PROGRESS.json; publication covers the validated pilot architecture, not definitive-study completion.


## DEC-045 - Fixed-order OD substitutions and conditional definitive arc experiments (2026-11-28)
Status: APPROVED BY RESEARCHER / IMPLEMENTED. Add existing-path substitutions preserving native GLIMS sequence neighborhoods, operational constraints and original C/H. Epsilon violation reduction takes priority over cost. Preserve all old runs and feasible nondominated discoveries. Focused paired/profiling/acquisition checks precede definitive execution. No exact global optimality or superiority claim.

## TEC-048 - Focused checks and empirical execution settings
Status: FOCUSED CHECKS PASSED / DEFINITIVE EXECUTION PREPARED, ONE CASE BLOCKED. Six regression tests, three matched-native-budget paired cases, one predeclared N20 continuation, three acquisition perturbations and two shared-pool field comparisons completed. Common cycling pool166 to191; HV gains modest. Adopt initial cap40/patience20 with five existing seeds; retain convergence/cap histories and transfer caveat. Conservative dominated-trial payload pruning preserves the exact seeded winner/proposals/moves in one regression. Unchanged fixed-portfolio robustness procedure smoke passed; definitive200-draw settings retained. Exact old finite-tour robustness cannot transfer to this new domain. N50/B04/driving has coincident archived service points and is explicitly blocked pending zero-length OD/continuation semantics; no input merging or relocation. Evidence, configs, commands and limitations: docs/ARC_REFINEMENT.md and outputs/arc/refinement/20261128T123210Z/. Older ARC_READINESS.md records the preceding gate, not current status.


## DEC-046 / TEC-049 - Isolated stationary-OD supplement (2026-11-28)
Status: APPROVED SCOPE / FOCUSED VALIDATION PASSED / QUEUED, NOT COMPLETED. Researcher authorizes minimal zero-length handling while preserving the live campaign. Ten directed coincident pairs return exactly zero distance/duration using archived hints on the existing driving service. Zero legs are retained as explicit service transfers, never new physical road connections; each customer/demand/service remains distinct. The nonzero incoming/outgoing direction witness spans any zero chain. Same weighted snapping hint and actual zero OSRM response are required; no geometric-only level connection. Two new focused tests and six existing regressions pass in the isolated snapshot. Parent exact source-set and hashes remain unchanged; patch is applied only by scripts/prepare_zero_od_runtime.py inside research/runtime-snapshots/zero-od-v1. Supplement uses identical budgets, costs and robustness in configs/arc-zero-od.json after parent exits; original blocked record is preserved. Read-only final reporting is queued after the supplement. Evidence: outputs/arc/zero-od/; handover: docs/ARC_HANDOVER.md. Full N50 results remain pending execution.

## DEC-047 / TEC-050 - Qualified recovery and progressive article evidence (2026-11-29)
Status: RESEARCHER-AUTHORIZED RECOVERY / TECHNICAL CHECKS PASSED; SCIENTIFIC INTERPRETATION CONDITIONAL. The current autonomous instruction authorizes focused recovery, progressive analysis and manuscript development, not safety probabilities, a new objective, or algorithm-superiority claims. Parent and stationary-OD supplement had stopped on scalar-route/annotation discrepancies. Three of 3,898 saved responses exhibit a positive discrepancy; every annotation interval independently matches full saved geometry at OSRM spherical radius within 1e-5 m. An isolated frozen runtime records the positive residual as unlocated/unknown distance only. Corrupted intervals and nonpositive discrepancies still fail. No event assignment, rate, matching tolerance, monetary value or historical coefficient is changed; the discrepancy's exact OSRM origin is not established. Original source ZIPs/manifests remain in source_amendments/20261129-distance; amended source lists explicitly identify recovery code. The unchanged transfer-function identity is retained only for compatible transfer caches. No completed stage is rerun.

Evidence: outputs/arc/distance-failure-evidence.json; outputs/arc/recovery-20261129/VALIDATION.json; both campaign amendment records. Recovery resumes parent then supplement then read-only final reporting. Canonical frozen scientific sources are not patched during execution.

A frozen article snapshot contains 59 completed search and 58 robustness cases, distinct from live campaign progress. Forty-seven show a positive minimum-index endpoint premium; 39 have a lower support fraction and 39 greater absolute unknown length (distinct aggregate conditions). A common retained union of 9,370 N8/Ribera cycling solutions reproduces all five original vector sets within 1e-9; maximum cost replay error is below 1e-8. This is finite-portfolio evidence only. A predeclared late-improving sentinel reproduces the first 40 iterations, stops at 60 under unchanged stagnation, and adds no vector. It does not certify universal convergence. No official fronts or search budgets were changed by either diagnostic. Outputs: outputs/arc/article-progress-20261129 and outputs/arc/continuation-sentinel-20261129.

Editorial copies reference the frozen evidence, not unfinished larger-instance results. Four added references distinguish inspected full-text sections from abstract/metadata reading. Crossref requests timed out; Semantic Scholar metadata cross-check succeeded. Prior Claude reviews were not located, so no assessment is attributed to them. Publication awaits completed-matrix synthesis, exposure/support caveats, confirmed declarations, and resource-release arrangements. No new scientific claim is marked approved merely because drafted.

## DEC-048 / TEC-051 - Complete N8 scientific consolidation (2026-11-29)
Status: RESEARCHER-APPROVED ANALYSIS SCOPE / TECHNICAL EVIDENCE FROZEN; NO OBJECTIVE CHANGE. Authorized separately frozen analysis of all84 N8 cases, critical coverage/robustness interpretation and manuscript strengthening while the definitive campaign continues untouched. outputs/arc/article-n8-complete-20261129 seals84 searches/84 robustness stages and preserves the previous59-case snapshot byte-for-byte. Seventy cases have positive endpoint premiums;59 lower valid coverage,54 greater unknown length,53 both and64 greater total linear omission. The latter includes identified intersections and is not synonymous with unlocated travel.26 cases have physical endpoint ties; interval comparisons over all ties preserve the59/54 directional counts. Representative selection by objectives then stable physical ID is a reporting rule, not a new scientific dominance/search criterion.

Existing16,800 saved draws are all estimable; minimum-index endpoint families survive all200 in48 cases, including34 of70 positive-premium cases, with minimum3/200. Fixed costs structurally preserve cheapest endpoints, so their100% survival is not independent evidence of historical stability. No new bootstrap, field fit, route, optimization or imputation was executed. Full N8 findings do not constitute completed N20/N50 or predictive-safety evidence. Shared-support limitations remain scientifically material. Code: scripts/analyze_n8_snapshot.py and render_n8_snapshot.py; hashes and per-case provenance in the new freeze. Earlier DEC-047/TEC-050 records remain intact. Remaining matrix/robustness synthesis, declarations and release arrangements remain pending.

## DEC-049 - Submission-readiness validation scope (2026-11-29)
Status: APPROVED FOR ANALYSIS BY RESEARCHER, NOT ADOPTION OF A NEW OBJECTIVE. Consolidate the unchanged definitive campaign; extend controlled retained-portfolio comparisons, coverage-conditioned diagnostics, saved model/robustness evidence, search histories, bounded independent references, physical checks, literature and publication materials. Preserve every original solution, configuration, coefficient and earlier analytical release. No new imputation, operational coverage threshold, safety probability or unrestricted global-optimality claim is approved.

## TEC-052 - Controlled retained pools and support diagnostics
Status: TECHNICAL ANALYSIS COMPLETED / INTERPRETATION CONDITIONAL. All36 N8/N20 area-mode-window groups were examined. Ten N20/B08/driving fields have empty feasible pools. Among158 usable fields, pooling existing feasible discoveries across representations changes objective-vector sets in15/84 N8 and70/74 N20 cases. The original Ribera cycling control reuses its saved scores. Original fronts are not replaced. Coverage A is non-worsening valid fraction and unknown metres relative to each original cheapest-objective-vector support signature; B additionally caps total linear omission. Within these finite diagnostic subsets the unconditioned minimum H is lost in60/84 and69/74 cases under A, and64/84 and70/74 under B, invariant over the observed anchor signatures. These are not approved routing constraints or exposure-matched safety comparisons. All374,229 group-window solution appearances and6,163,212 service continuations were checked; monetary replay error<=2.85e-14 EUR. Overlapping periods/pools mean this is not a global count of independent unique routes. Sources: outputs/arc/submission-evidence-20261129/comparisons and scripts/submission_comparisons.py. Earlier successful groups were preserved when empty-pool reporting was added; prior source and amendment are retained.

## TEC-053 - Uncertified N20 Antiga Esquerra driving cell
Status: SUBSTANTIVE SCIENTIFIC DISPOSITION PENDING RESEARCHER APPROVAL. Ten completed executions have no feasible retained solution. Customer8 (Diagonal431B) has0 accepted continuations among913 eligible saved incoming/outgoing path pairs. All913 have node-sequence disagreements; none fails merely because the saved witness exceeds10m. The15,346 distinct failed records conserve deliveries and satisfy load/duration, but fail at customer8. This is failure of the saved acquired-path/certificate domain, not proof of physical network disconnection or address inaccessibility. No certificate, geometry, tolerance, matching rule, customer, parameter, original result or active campaign was changed. Researcher must decide whether to report the failed cell with restricted claims or authorize a separately validated certificate-resolution supplement. Empty outcomes have no numerical cost/H/coverage or solution-selection robustness, never zero risk. Evidence: empty-N20-B08-driving/, including RESOURCE_CHECK.json. Do not equate legacy report row-completeness flags with scientific usability.

## TEC-054 - Independent references and consolidated statistical evidence
Status: FOCUSED CHECKS COMPLETED. Three primary observed N8 walking acquired-path domains were solved by independent subset labels over all feasible1/2/3-customer tours (actual demands permit3, not the initial unvalidated2 assumption; the initial stopped attempt is recorded). References have1/3/1 vectors, all recovered by archived heuristic portfolios; decimal-sum/GLIMS replay error<4e-15. This certifies neither other modes/models/sizes nor unrestricted road-network optimality. Twenty-five of30 epsilon jobs return within bound in the three-vector case despite feasible exact targets. Recorded per-seed archive attainment and accepted-at-cap histories show wider N20 sensitivity; histories are not full per-seed evaluation logs. Model consolidation reads36 planned fields,28 admitted; no fit is rerun. Count and KDE validation targets stay separate; admission is not universal fold superiority. Saved bootstrap, event-deletion, annual, bandwidth and qualified2021 sensitivities are summarized without reoptimization. Kernel bandwidth is held conditional where the original procedure did so. Data sources, exact scope, validation parameters, failed attempts and all row-level evidence are retained under submission-evidence-20261129. Scientific configuration remains unchanged.


## TEC-055 - Submission evidence and unattended reporting gate (2026-11-29)
Status: REPORTING-ONLY IMPLEMENTATION VALIDATED; NOT FINAL SCIENTIFIC APPROVAL. The finalizer now distinguishes all expected execution records from all cases having feasible portfolios; legacy complete_matrix remains a documented row-completeness alias for compatibility. The change is outside both frozen scientific source lists, so it does not alter active experiments. Current collectorPID17872 waits for recovery wrapperPID5168; saved-sensitivity collectorPID2488 waits for17872. Neither launches a search or refit, and completed N8/N20 summaries are reused. Source guards prevent unnoticed reporting-code changes while waiting. N50 remains incomplete, so no automatic manuscript numerical replacement is made.

The separately frozen submission-evidence-20261129 review analysis preserves original fronts and input identities. The editorial review export verifies171 packaged hashes and the15/84 and70/74 common-portfolio changes using only standard-library checks. It is not a full public computational archive; large acquired-path/field resources, GLIMS permissions, path mapping and release rights remain necessary. Official MDPI compilation and PDF inspection are recorded in the writing repository, not asserted by computational record completion. N20empty-cell scientific disposition and publication declarations remain pending.


## DEC-050 / TEC-056 - Permanent scientific charter (2026-11-30)
Status: RESEARCHER-APPROVED SCOPE. RESEARCH_CHARTER.md at the computational root is authoritative; both root AGENTS.md files reference it. The verbatim original proposal and supplied authors are preserved in docs/ORIGINAL_PROPOSAL.md. The study centers biobjective last-mile planning, economic premiums and nondominated distribution choices; statistical/support/search analyses remain supporting validation. Fundamental changes require researcher approval; routine scoped work continues autonomously. Literature-gap claims are qualified against closest prior work, not inferred from the Barcelona location.

## TEC-057 - Exact full-path continuation supplement (2026-11-30)
Status: FOCUSED CERTIFICATE CORRECTION VALIDATED; AFFECTED RESULTS PENDING. Original N20/B08/driving short witnesses reject customer8; the same fixed service point is present at customer8 in N50. Three short diagnostic probes, including unchanged-service hints, reproduce the failure. A complete depot--customer8--depot OSRM query preserves BOTH saved legs exactly: nodes, step geometry, annotation distances/durations and scalar distance/duration, with unchanged service points. Thus at least one original rejection is an overly restrictive short-witness certificate, not a physical-disconnection proof.

The minimal fallback admits only explicit physical incoming/outgoing path-ID pairs backed by an exact complete two-leg witness at all fixed service coordinates. It never marks a whole terminal-state class valid from one pair. The acquired paths, accessibility profile, costs, historical coefficients, customers and service operations remain unchanged. Three negative/legacy regression tests pass. The correction is outside the running frozen runtime. A separate frozen continuity-20261130 runtime executes only affected B08 driving N20/N50 fields at the original budgets, seeds and robustness settings; no original result is overwritten. N50 preparation waits for the original acquired catalogue, and exact witness caches are separate. An isolated OSRM container reuses the existing processed economic dataset read-only to avoid interfering with campaign-managed containers. Unmatched pairs remain invalid. Original and corrected scientific identities must be reported separately, not silently merged.


## TEC-058 - Application-focused validation and literature alignment (2026-11-30)
Status: COMPLETED SUPPORTING ANALYSES; NO NEW OBJECTIVE OR HEURISTIC. The focused literature gap is narrowed against close rural cost/crash/multigraph and urban delivery/collision precedents (docs/LITERATURE_GAP.md). Four targeted references use stable editorial keysR46--R49, with Crossref/OpenAlex/publisher metadata and explicit selected-section or abstract-only reading limits; no first-in-literature claim. The main article centers economic premiums, allocation, visiting order and physical path choices; statistical and spatial controls support interpretation.

Three predeclared N8 cycling common-portfolio observed2024-2025 analyses reuse200 existing cached fields without refitting or search. Minimum-H family efficiency is200/200 Ribera,3/200 Antiga Esquerra and29/200 Sant Antoni; original-draw linkage error<2e-15. Additional exact references exhaust4 driving and2592 cycling available-path combinations at fixed cost-anchor customer orders, yielding2 and5 vectors, all covered/dominated by saved common fronts. They do not certify joint order/allocation or unrestricted-network optimality. An initial new-validator formula wrongly billed preparation; independent GLIMS replay rejected it, the invalid attempt is preserved, and the corrected check has zero cost replay error. No official cost was changed. Reporting source and case-level receipts are in outputs/arc/alignment-20261130. Nine focused regressions pass. No reference solutions are injected into optimization.

## TEC-059 - External-drive recovery and manuscript realignment (2026-11-30)
Status: FOCUSED INTEGRITY CHECKS PASSED / INCOMPLETE EXECUTION RESUMED. Both repositories and required data are accessible after reconnection; prior Python workers had terminated.14 key JSONs and frozen scientific-source hashes match; all70 captured continuity-runtime Python hashes match. Original catalogue identity and every original path/pair/snap/transition record in the corrected catalogue are unchanged;343 full-witness body hashes verify. A complete but unpromoted deletion temp is preserved, not silently adopted. Relevant arc output directories use JSON artifacts; no active SQLite database was identified there. Three read-only original-profile nearest checks returnOk. No damaged sealed evidence was identified, no completed search repeated, and no cache/checkpoint was manually reconstructed.

Recovered process chain is recorded in outputs/arc/alignment-20261130/DRIVE_RECOVERY_PROCESSES.json. The original parent/zero-OD supplement and source-amended B08 driving correction remain separate, with original budgets and sources preserved. The manuscript's current numerical matrix stays on the sealed original158 usable N8/N20 portfolios; the corrected observed N20 result is explicitly provisional until the affected matrix and robustness close. Author names/correspondence identity come only from the supplied original proposal; affiliations, email, final authorship approval and declarations remain pending. No final N50 conclusion or publication permission is invented.


## TEC-060 - Corrected N20 closure and source-qualified consolidation (2026-11-30)
Status: TEN AFFECTED CASES COMPLETE, N50 PENDING. All ten corrected B08 driving N20 fields complete search and unchanged robustness, with nonempty portfolios and2,000 estimable draws. The separately frozen corrected-N20 report records case/front/bootstrap/source hashes. Combining the original74 usable N20 cases with these ten explicit replacements yields84 usable unique cases from94 executions; old failures remain preserved. All ten amended cases have positive premiums;9 lower coverage and7 more unknown length, invariant over endpoint physical ties. Combined counts are79 positive,74 lower coverage and72 more unknown length. Four amended minimum-H families survive all200 draws, giving34/84 overall. The original158-case pooled controls, seed diagnostics and deletion/annual summaries retain their frozen scope; they are not represented as newly evaluated on corrected cases. A read-only source-aware index is queued after original/supplement execution, selecting only sealed source-amended blocks and retaining lineage. No final N50, public release or submission readiness is declared.


## TEC-061 - Complete source-qualified N8/N20 common controls (2026-11-30)
Status: COMPLETED REPORTING EXTENSION, METHOD UNCHANGED. The two corrected B08 driving period groups add50,446 checked solution appearances and1,008,920 service-continuation checks; maximum independent cost discrepancy1.42e-14EUR. Ten source-amended comparisons replace the original empty comparison positions, yielding168 nonempty case comparisons across36 group-windows, without overwriting the original158-case freeze. Every corrected front changes on its common union, so current N20 front changes are80/84 (N8 remains15/84). Under unchanged reference-anchor conditions A/B, current N20 pooled minima are lost in79/84 and80/84 cases (N8 remains60/84 and64/84). Support anchors remain the independently discovered case cost endpoints, not necessarily the pooled cheapest choice. Original per-case bootstrap and original search-log scopes remain explicit; no pooled N20 bootstrap claim is added. Source: outputs/arc/alignment-20261130/corrected-common and scripts/corrected_common_portfolio.py. No routes, fits, indices, scientific budgets or original results were regenerated.

## TEC-062 - Versioned collaborative scientific review (2026-11-30)
Status: REVIEW EXPORT PUBLISHED; ALL PROPOSED METHODOLOGICAL CHANGES PENDING. Review snapshot8d25b1f preserves the current authoritative editorial manuscript/bibliography as a dated export, official MDPI source/proof, figures/tables, validated supplementary evidence, original collaborator PDF/DOCX and an independent implementation-based assessment. CLAUDE_REVIEW_HANDOVER.md supplies immutable links and explicit scientific/human gates. No source algorithm, live configuration, instance, result, checkpoint or running process was modified. NB dispersion, unsupported imputation, uncertain-event redistribution, node aggregation, path-DP/global-epsilon specification and demand changes require discussion before adoption. The N20empty-field claim is superseded by the ten separately certified completed replacements; correctedN50 is also complete, originalN50 remains active. GitHub app private-access check returned404; publication is not a claim that Claude can access the repository. Original editorial files remain authoritative; no parallel editable manuscript is established.

TEC-062 transport addendum: Git converted line endings in212 review files. Commitc211d34 restores exact original snapshot bytes under local -text attributes. Scientific content is unchanged. Previous commits are retained; current immutable review links usec211d34.

## TEC-063 - Isolated fixed-plan path DP development (1 December 2026)
Status: IMPLEMENTED AND VALIDATED IN DEVELOPMENT; DEFINITIVE ADOPTION PENDING REVIEW. Researcher explicitly authorized the bounded five-hour isolated session and publication of its development branch. Branch development/path-dp-20261201 preserves main and stopped N50 checkpoints. Independent C/H/duration labels retain incoming physical path identity for continuation, then combine independent feasible tours at the full-solution level. Weighted selection and epsilon minimum-violation ordering operate on complete solutions. Every feasible nondominated fixed-plan combination contributes to the existing archive. Native GLIMS sequence neighborhoods are unchanged; their guide/partial-tour screens remain heuristic. Exact label guards fail rather than truncate. A feasible fixed-order exact evaluator is not a globally exact search over customer orders or the road network.

Six focused DP tests, two independent brute-vs-Held-Karp tests and existing six arc-routing regressions passed. All nine N8 observed2024-2025 matched pilots and all nine exact acquired-domain references completed. N20 five-seed comparisons and targeted adaptive-guide, iteration and single-path diagnostics have separate receipts under outputs/development/path-dp-20261201. Source hashes, owned-worker deadline, commands and full results are summarized in docs/development-20261201. Do not equate exact objective-vector fronts with enumeration of every tied physical realization.

## TEC-064 - Future coefficients and diagnostic boundaries (1 December 2026)
Status: INTERFACE TESTED; SCIENTIFIC ACTIVATION PENDING. RateBundle keeps corridor, intersection and predicted contributions separate; validates modal participation, period, units, provenance and finite nonnegative means; refuses unknown-unit zero/mean fallback and synthetic scientific activation. No SPF/EB estimates, new imputation or corridor/nodal aggregation have been invented. Original historical objective and all original demand vectors remain unchanged. Single-path and 1-3 parcel diagnostics are isolated counterfactuals, not replacement instances. Complete front comparison, rates delivery and origin-visit policy need researcher/Mario review before definitive methodology adoption.

## TEC-065 - Completed path-DP pilot evidence (1 December 2026)
Status: DEVELOPMENT COMPLETE; DEFINITIVE ADOPTION PENDING JOINT REVIEW.206sealed tasks/193search portfolios/1521scalarization jobs;18focused tests. Both evaluators cover all9finite-acquired-domain N8exact fronts. N20DP40improvesHV20/45and ties25;100iteration sensitivity improves8/15per evaluator. A larger path domain improves12/15bounded-search pairs but loses3;7uncovered single-path witnesses correspond to unvisited plans, not proof of an inferior domain optimum. Epsilon misses remain search limitations, not infeasibility certificates. Full-tour node visits must remain: proposed legwise shortcut disagrees in5/27tours. Synthetic1-3demands are isolated; N50bike capacity requires at least2tours. No SPF/EB or nodal combination activated, no manuscript or oldcampaign modified/resumed. Final report, pointstatuses, exactcommands, sourceobjects and evidence are in docs/development-20261201; separate interactive view in research-explorer/development. Rawexact labels remain unchanged; display uses existing1e-9scientific dominance to avoid a floating-only false trade-off. Focused source/input integrity passed; no sessionworker remains.

## TEC-066 - Parsimonious intersection-visit boundary composition (1 December 2026)
Status: IMPLEMENTED; FOCUSED27/27REGRESSION PASSED; NO NODAL OBJECTIVE ACTIVATION. Researcher explicitly requested simple boundary rules and parsimony. Eight unit/tour undercounts arise from splitting verified OSM entry/exit evidence across OD boundaries; one overcount treats endpoint membership as a confirmed passage. PathVisitIndex precalculates closed interior episodes and retains only open boundary facts. Its output matches unchanged full-tour certification for all27existing tours, including pending/type/reentry/origin/destination classifications.128cached paths/8878pieces require78boundary records. Sevenfocused tests pass, including128synthetic partitions, unknown/zero-length chains, repeated paths, hub return, levels and contours. No new geometry mapping, dataset, model, route, campaign or objective. Literal levels and existing tolerances preserved; unknowns do not establish exits. Existing H, rates and allpreviousresults unchanged. Nodal aggregation and any DP label-state integration remain separate scientific work. See docs/development-20261201/INTERSECTION_VISITS.md and intersection-visits/. Parsimony is the guiding implementation principle: serve economic/historical-involvement Pareto analysis, not an exhaustive safety model.


## TEC-067 - Researcher-authorized shared main and archived route explorer (1 December2026)
Status: APPROVED TECHNICAL CONSOLIDATION; SCIENTIFIC ADOPTION DISTINCT. Researcher explicitly authorizes merging tested DP/global-epsilon/archive/counter/exact-reference and validated visit-composition work into main. Preserve legacy implementation, manuscript, outputs and N50checkpoints; keep Mario/Claude pending statistics separate. Fetch before integration and again before publication; no force push or collaborator-branch change. Pre-existing main shutdown/progress edits preserved exactly under docs/recovery-20261130 and local premerge backup/stash.

The read-only website export exposes370archived fronts and2169distinct profile/physical path records with complete physical payloads, local OSM context and independent representative visibility/playback. Up to3representatives: minC, minH, and an interior vector minimizing squared normalized distance to the ideal; ties byID. Less than3vectors never forces an intermediate. This is a presentation selection, not a new scalar objective or a restriction on optimization output. Comparison series are independently switchable; coincident vectors use centered rings, never coordinate jitter. Evaluations, retained solutions and objective vectors are distinguished; unavailable unique physical-evaluation counts stay missing. Catalogue compressed with standard gzip/native browser decompression; no new dependencies, routing, models or campaigns. Native fullscreen has viewport-expanded fallback. Twelve focused regression tests and offline UI checks passed, including laptop/desktop/mobile, light/dark, playback, progress, visibility and plot-to-route navigation. Existing frozen data/manuscript preserved. Repository restored public→private only after explicit researcher permission; sharing/access receipt preserved. No updated collaborator source document uploaded.

## TEC-068 — Parallel cascade delivery and synthetic integration (1 December 2026)
Status: RESEARCHER-AUTHORIZED TECHNICAL IMPLEMENTATION; D1–D3 STILL PENDING.
Point8 uses existing2024–2025 reference candidates only:4013unique events,
1565unchanged confirmed+1534weighted allocations=3099;914excluded. Exact
rational event/group conservation; seven tests. Dedicated inventory PR#2 enables
Mario's statistical work; fractional likelihood remains his responsibility.
RateBundle adapters retain corridor/nodal separation, missing/zero/provenance,
duration/cost identity, and reject synthetic OSRM activation by default. Fourteen
contract/integration tests pass; no statistical model, nodal sum or new OSRM build.
Existing27/27visits validation reused. A saved N50/B10/cycling fixed plan yields
161feasible vectors in0.102sDP after159.84sloading,~495MiBpeak; not search adequacy.
Future100/20DP campaign config is gated, four preferences prepared without deleting
old paths. Reusable same-portfolio reporting and Explorer H dimensions distinguish
count-model from planar KDE units. No manuscript, rates/, old results or N50
checkpoints modified. Details and recoverable state:docs/parallel-work/.

## New-indicator pilot authorization and blocked delivery — 1 December2026
Status: CONDITIONAL PILOT AUTHORIZED; SCIENTIFIC/ARTIFACT GATES UNRESOLVED.
Update 2 December 2026: the corridor/intersection rate and imputation gate is resolved by PR #12 and PR #15;
This is the historical PR13 snapshot; D2 and combined implementation are resolved in the following integration record.
Earlier prospective snapshot fixed optimization seeds 42/101/202/307/509 (superseded below), pilot 101,100ILS iterations
and patience20, preserving frozen instance-generation seeds and all prior campaigns.
At main b1bb63e, production imputation is not delivered, D1–D3 remain recorded
pending, and no combined corridor/nodal objective is implemented. No scientific
choice was inferred, missing rate replaced, statistical source edited or experiment
started. See docs/new-indicator-pilot/ and configs/new-indicator-pilot-request.json.

## Additive objective routing integration — 2 December2026
Status: SYNTHETIC DEVELOPMENT; SCIENTIFIC ACTIVATION AND OSRM MAPPING PENDING.
Researcher proposes additive corridor-distance and intersection-visit H. Opt-in
evaluation/DP/exact hooks retain complete boundary state for valid pruning and
require an explicit origin policy, strict rates and interval partition evidence.
No global D2policy, imputation or production objective activation was inferred.
PR12cartographic inspection reproduces1724/109and38area cases, but the explicit
nearby query yields479units/329pairs versus266reported: reconcile source list.
Boundary-sensitive full-tour visits cannot silently become OSRM segment tolls;
combined OSRM dataset requests fail until an agreed mapping exists. No rates/,
old campaign, configuration or scientific result changed. See
docs/combined-history-integration/README.md and its review evidence.

## D2 resolved — 2 December 2026
Status: APPROVED METHODOLOGY; PRODUCTION DELIVERY AND EMPIRICAL VALIDATION PENDING.
Explicit researcher instruction supersedes PR14's earlier undecided D2/acquisition
status. Adopt H_corridor+H_intersections, annual assigned-event-equivalent units,
no extra component weights/objectives, and separate component outputs. Count one
continuous circulation episode, including actual initial/destination circulation;
stationary membership adds none; genuine exit/reentry repeats; independent tours
reset state; uncertain gaps do not prove exits. Keep boundary-safe dominance.
Approximate combined OSRM acquisition is approved:0/0.5/0.75/0.9preferences,
economic option preserved; acquisition is not full-tour certification. Technical
choice distributes each annual node rate over unique physical support with shared
reverse-direction normalization; retains guard/provenance and physical durations.
Physical-approach counting is approved; no proximity merges or automatic area-arm
interpretation. Statistical exceptions remain Mario's responsibility. Missing/null
rates never become zero, and unresolved material objectives are not certified.
Authorize conditional smoke,9N8exact/paired comparisons then bounded9N20pilot,
seed101,100iterations/patience20; future seeds101/202/303/404/505. Preserve frozen
instances and their generation seeds. D1new-field comparison remains empirical;
D3final rates/imputation/assignment compatibility are still not delivered locally.
No N50/full-five-seed campaign. Current preflight finds six missing artifacts;
no scientific experiment or statistical fit was launched. Implementation and
checkpoint:docs/combined-history-integration/;config:configs/combined-rates-pilot.json.

### Same-session delivery update and count reconciliation
PAIRS.json proves329pairs,266distinct first-column JIDs and479IDs in either
column: the reported discrepancy is resolved, not a scientific ambiguity. New
unmerged statistical refs fae5d37and5693f48introduce physical-group rate copies
and corrected length/imputation; they were NOT merged or executed. Consumer
support requires delivered J-to-Pmapping, charges one continuous physical-group
visit once, rejects inconsistent copied rates/levels, and retains Jprovenance.
Opt-in final-rate eligibility does not reuse an obsolete denominator veto or
create missing coefficients. Six rate artifacts plus the group map remain absent.
The focused DP-adoption comparison is predeclared N8/B10/drivingonly; other N8
and N20cases use DP. All stages remain gated by actual final delivery; no old
scientific result or numerical objective was changed.


### Integration closure — 2 December 2026
Latest main b4fba0b merges PR11/12/13/15. Statistical sources are retained verbatim
from main: area exclusions, physical grouping, corrected corridor lengths, free
SPF length elasticity, EB and explicit predicted/unknown policy. No statistical
fit was executed. Earlier missing/unmerged wording above records its original
snapshot, not current PR status.
D2 is resolved by the researcher. Unique-support OSRM node-rate distribution,
reverse normalization, literal levels, guard, alpha0/0.5/0.75/0.9 and definitive
episode composition remain unchanged. The existing stationary regression is reused.
Prospective seeds are101/202/303/404/505; pilot101,100iterations/patience20. The
prepared PR13 request and parallel configuration now agree; frozen historical
seeds and benchmark-generation seeds are untouched. Full five-seed/N50 execution
is not authorized. Final artifact availability and denominator/event-assignment/
routing-support compatibility still gate the pilot; statistical code delivery
is not equivalent to that compatibility confirmation.
PR11's four Pareto views, exact references and working route player coexist with
PR14's separate combined loader through the focused PR16 restoration. No prior
partial-index archive is converted to combined H. No campaign was launched.

### Production delivery admitted for the authorized staged pilot — 2 December 2026
Researcher supplied rates.zip; all59files and original ZIP preserved under
outputs/rates/. Root six bundles selected; sensitivity variants preserved only.
Delivered units/segments/relations/axes/events hashes match routing sources.
Existing cascade event weights reproduce both delivered count tables exactly
(to numerical CSV precision). Corrected geometric overlap and denominator
arithmetic verified without fits.147fitted legacy-denominator-invalid corridors
are admitted by delivered rates, not blanket-rejected;23overlap exclusions retain
unknown rates, zero assigned event mass and strict lookup rejection. Physical
1833J→1496P identities match existing units and literal levels; copied rates are
canonicalized by existing loader. This is input/support compatibility, not a
claim every new path is supported: strict acquired-path partition and full-tour
visit certification still apply and may block cases. Delivery confirmation is
now true with hashed receipt.53of58statistical/combined integration tests pass;
5prepared-resource-path skips, no errors. statsmodels0.15.0and only missing
dependencies installed; no existing dependency upgraded, no production refit.
Authorized frozen-runtime sequence uses run-id combined-pilot-20261202, seed101,
100ILS/patience20; smoke gates N8, matching successful N8 gates each N20.
No N50, full-five-seed campaign, historical rerun or website edit.

Technical execution amendment: the first smoke failed before any acquisition or
optimization because Windows case-folds INSTANCE.json and instance.json into
one file. Renamed only the provenance file to INSTANCE_PROVENANCE.json; the
original benchmark SHA is unchanged. The one focused regression passes. Failed
RUN identity, logs and immutable runtime are retained in integration-attempt-01
and CONTROLLED_AMENDMENT.json. The same run-id now uses a separate -r2 frozen
runtime, with unchanged scientific parameters and strict source identity.


## TEC-069 — Approved numerical/lineage repair and blocked r4 smoke (2 December 2026)

Researcher explicitly authorized corrections to combined_history.py, combined_pipeline.py and spatial.py and validation on the same89paths. Implemented annotated-arclength accounting, unique directed/level-consistent OSM lineage precedence, final-partition corridor lengths, and separately preserved genuine physical-intersection owners. Missing rates and unsupported geometry remain strict failures; no statistical or economic change. See combined-history-integration/REPAIR_V4.md for auditable evidence and caveats.

Measured original89 admission12→68; bounded authorized acquisition produced121paths/76admitted, leaving8outgoing OD pairs fromclient1 unsupported. Same89max partition residual8.863e-9m; geometry/cost/duration unchanged.54focused tests plus1additional prepared-archive test passed in separate runs;17closed one-customer walks validated, not full eight-customer plans. All26via candidates passed local turn witnesses.

Frozen r4 preflight passed; smoke stopped correctly. No N8/N20 optimization executed. Optimistic support reachability exists but ignores access/turns; neither global infeasibility nor legal routes established. Anonymous connector ownership remains unresolved and is NOT approved by this technical correction. Additional spatial policy/rate imputation is not adopted. Root rates, original89archive, previous runtimes/results, seeds101/202/303/404/505, pilot101/100ILS/patience20 and frozen benchmarks remain unchanged. No website edits, fits, N50 or five-seed campaign. Next scientific adoption requires review; never bypass the smoke gate.


## DEC-070 — Controlled synthetic-customer eligibility amendment (approved 2 December 2026)

Researcher explicitly authorizes deterministic reserve replacement or documented regeneration to obtain actual N8 pilot results, superseding frozen-customer preservation only for NEW versioned instances. Original benchmarks, r4 and earlier results remain immutable. Every N8 instance retains8customers/60parcels, same demand slots, hub, neighborhood and one common instance across driving/cycling/walking and exact/heuristic methods. No selection by rate magnitude, cost or optimization outcomes. Eligibility concerns support availability and physical/operational feasibility; unknown rates are never zero. Preserve exclusions, reserve order, source hashes and snaps. Independent blocked configurations must not halt the whole N8 pilot. Seed101,100iterations/patience20; N20 only after N8 gates; no N50.

Implementation: experiments/combined_eligible_pilot.py; configs/combined-rates-pilot-eligible.json. Original candidates first, then at most64reserves ordered SHA256(N8-eligibility-20261202|area|address_id). Reserve source is the existing official-address eligible pool. Acceptance requires at least one fully supported acquired path for every directed pair with depot/previous accepted customers in each mode; additional unsupported paths individually retained as rejection evidence and excluded from optimization. Full-tour continuation and historical certification remain mandatory. Demand values retained by acceptance slot, total60. Source and result identity are separate from combined-pilot-20261202; runtime-r5 and run-id combined-pilot-20261202-eligible-v1. Three focused service-contract tests pass, no OSRM requests in tests. Production preflight passes. Actual pilot is running; no completion claim until COMPLETE.json.


### TEC-070 — Independent configuration gate and sparse supported arcs

The initial common-mode selector (immutable r5/eligible-v1) admitted0of47+tested B10customers, primarily because cycling lacked certified depot connections, blocking even supported driving configurations. Stopped that new selector before ANY optimization; all12prepared datasets and all completed candidate audits preserved. No older campaign/process stopped. In r6/eligible-v2 the common instance is selected original-first/deterministic reserves by certified independent service under driving, without rate magnitudes/costs/outcomes. All modes consume that SAME8customer/60parcel instance and independently undergo the same full support/continuation/capacity/duration tests; unsupported modes remain blocked rather than preventing driving. This preserves identical instances but introduces explicit driving-conditioned eligibility; it does not demonstrate multimodal accessibility.

Missing OD alternatives are absent arcs, not invented edges or Hzero. Optional sparse-domain preparation requires a certified independent tour for every customer. Native-search evaluation rejects a plan containing an absent arc as infeasible; infinite internal sentinel is never an emitted objective/front. Combined certification does not recast that sentinel as zero. Exact Held–Karp and fixed-order DP already support absent arcs through existing option lookup. No search budget, seed, statistical rate or economic function change. Five focused service/missing-arc tests pass. R5 remains immutable; r6 source hashes recorded separately. Early B10driving jobs and acquired-domain exact reference now exist; final case/method conclusions await COMPLETE.json.

Eligibility selection remains a synthetic supported-domain construction, not representative accident/cost sampling. Joint-mode failed attempts are evidence, not permission to change spatial rules or move the hub. Method-specific exact and heuristic comparisons remain within identical instances and acquired domains.


### N8 execution outcome — DEC-070/TEC-070 (2 December 2026)

Actual3driving cases completed, all seed101/100maximum iterations/patience20: exact vectors B10=5,B04=3,B08=1; DP weighted/epsilon recover4/5,3/3,1/1respectively. B10baseline also4/5for both methods.40sealed jobs;149validation receipts across jobs/exact, not unique solutions. All original benchmark hashes conserved; final same-mode/common instances have8customers/60parcels. Replacements B10=1,B04=2,B08=2. See combined-history-integration/N8_ELIGIBLE_RESULTS.md/JSON and main outputs eligible-v2.

Returned to six blocked modes with at most64existing-profile alternative queries each. Still no supported depot/customer pairs; B04has supported internal paths, insufficient hub access. All six explicitly blocked, no invented result; N20/N50 not launched. No global infeasibility claim. Both drivers exited. Warn that native GLIMS sparse-arc reversal guidance emitted inf-minus-inf warnings; certificates remain valid, heuristic exhaustiveness/advantage not claimed. A future numerical guide amendment must be isolated. No rates, GLIMS, old results, charter, website or scientific objective changed. N8matrix remains incomplete; fixed-hub support is the remaining integration dependency.


## DEC-071 — Approved practical access/street snapping (2 December2026)

Researcher explicitly authorizes short microhub access connectors, bounded spatial snapping/adjacent supported streets and auxiliary driving geometry, mode-specific existing SPF–EB rates for approximated accesses, unchanged OSRM physical speeds/durations and no double counting. No further customer replacement or OSRM alternatives; no N20/N50. Preserve066a7adand all three completed driving cases.

Implemented as an opt-in AccessContext, separate from strict classification: maximum contextual projection50m; short cross-street/access fragment50m. Long parallel installations need bounded/aligned street context. Existing OSM modal traversals supply physical movement; no straight projection line is inserted into the routing network. Levels remain in proof; short mapped underground access/passage can reference the adjacent street's modal rate as an explicit proxy, not a level equivalence or changed statistical coefficient. Explicit no/private access and cargo-bike stairs without bicycle ramp remain excluded. Unknown source rates remain null; an adjacent supported reference rate is marked approximated, never written back to Mario's bundles. Physical intersection groups remain distinct. Approximate membership supplies entry/exit facts to the SAME episode/boundary composer, so fragments do not become visits and exit/reentry remains separate. Three focused visit regressions pass.

This implementation reuses the already approved snapped service points and preserves each original hub coordinate/geocoding displacement. Access fragments are existing archived OSRM movement, not an additional postal-to-snap straight path; hence extra physical distance/time/cost=0 and no speed extrapolation is needed. It does NOT certify door-to-door access across an unrecorded building or barrier. The postal displacement remains explicit. Any genuinely new physical access link would require accessibility evidence and modal local speed; none is silently invented here.

Runtime-r9/run-id combined-pilot-20261202-access-v1 independently executes the six remaining N8cases using r6identical8customer/60parcel instances and existing r8path pools. Seed101,100iterations/patience20; exact and heuristic methods use identical per-case domain. Records separate approximated corridor/intersection metres, exact linear H contribution and a conservatively labelled nodal approximation upper bound for mixed episodes. Three driving cases remain unchanged; compatibility checked by replay, not optimization rerun. No claim of individual accident probability or exact road-network identity. Results pending COMPLETE.json.


## TEC-072 ? Validated partial-return correction and completed N8 (3 December 2026)

Researcher overnight instruction authorizes evidence-based correction, affected-domain reruns and conditional N20. A positive same-OSM-edge reversed interior subinterval with identical literal levels and no uncertain gap now closes one physical-intersection return episode. Stationary service, mismatched lineage, unresolved gaps and destination-only membership do not qualify. No overlap-count prerequisite. Incremental boundary state and full-tour replay agree. Original r9 matched all119 frozen hashes; no restoration was necessary. r10 preserves the proposed correction separately. Fifteen focused tests pass, including300 deterministic overlap-sweep equivalence fixtures. One actual retained certificate replays with zero cost error and H error2.7e-15.

Full acquired-domain inspection found compatible partial returns only in B04cycling(362 joins) and B04walking(145); both were recomputed. Other domains have no compatible joins or newly resolved interiors, and all9service points are distinct. B04cycling exact vectors7?11; previous archive preserved. N8 now completes all9cases, with207exact vectors in total (not a cross-instance frontier). Weighted DP recovers206/207 and epsilon189/207 by summed instance-specific vector counts; pilotseed101 only. B10driving4/5for both methods; B10walking epsilon53/64; B04walking epsilon10/16. No claim of global-network optimality, full heuristic recovery or safety probability.

Source-qualified receipts: outputs/overnight-20261202/{N8_GATE,CERTIFIER_REPLAY,DOMAIN_IMPACT,B04_CYCLING_DOMAIN_CHANGE,MATRIX}.json. The same8clients/60parcels instances remain common across modes. Approved approximation metres and H remain separate; nodal approximation H is a conservative mixed-episode upper bound.

## TEC-073 ? Conditional bounded N20 and independent deadline

All nine N8 gates pass. N20 retains the original20client/150parcel common instances, seed101/100iterations/patience20; no replacement, N50 or five-seed campaign. Immutable r11 uses equivalent O(n log n) partition overlap validation, checks only actually traversed paths in each independent certificate, and reuses old full continuation witnesses only when entire archived path signatures and witness hashes match. No objective or feasibility relaxation. Conditional queue is predeclared in configs/overnight-plan.json, at most2workers, sequential when available memory is lower; preprocessing is locked. Per-job240s and per-case900s optimization bounds preserve partial discovery evidence. A partially certified portfolio remains incomplete, with actual method provenance; it is not a completed scalarization or final front.

Independent Windows guard checks PID creation times. No new experimental jobs after06:00Europe/Madrid; cooperative stop06:25 and hard stop06:30; final reporting by07:00. Completed atomic receipts and periodic attempt histories survive. Deadline self-test passed. Configurations that cannot pass spatial/operational gates remain explicitly blocked rather than receiving zero rates. Research Explorer exports only replay-certified results in explicit same-instance cohorts; historical partial-index archives remain separate.


## TEC-074 — Canonical controlled integration and exact-vector archive (4 December 2026)

Researcher authorizes integrating verified approved runtime changes, preserving all
historical source/result identities, and retaining experimental variants explicitly.
Canonical root modules now include bounded physical-distance reconciliation, strict
unresolved intersection ownership, invalid stationary-transfer rejection, completed
DP prefix/front reuse, compact complete F(S) journals and profiling. Native GLIMS,
statistical bundles, benchmarks and existing outputs are unchanged.

The new archive groups only exactly equal C/H floats and preserves every physical
witness, canonical incremental 1e-9 dominance, rejection/removal order and repeated-ID
replacement. It does not substitute exhaustive or sorted dominance for a potentially
nontransitive relation. Official compute consolidates via compact source locators
and sequential full-payload export; ijson3.6.0 is declared. Legacy schemas are not
silently reinterpreted. Epsilon exploration, own-bound admissibility, best admissible
solution and per-method/global portfolios are distinct. BR-v2 acceptance remains
strict and independent of discoveries; variants require explicit certified_search.
The visit replay cache is optional, default disabled; prior A/B/C timings do not
justify a general speedup claim. See docs/VALIDATED_INTEGRATION.md and tests.

59 focused tests pass (2 original isolated-runtime skips), also in a git-only code
copy with official dependencies and documented input resources. Existing C jobs
are consolidated without optimization:8130 physical/372 exact numeric global
vectors,12045/538 weighted and8130/372 epsilon. This is not a new optimum or a
new experiment. Full independent C replay and full original-archive comparison
are separate pending checks at this record's creation; no historical COMPLETE
receipt is fabricated from stored-certificate recovery alone.

A snapshot-only widening of intersection endpoint tolerance from0.2m to1–5m is
not integrated. Scientific disposition or domain-equivalence evidence remains
required before comparisons cross this difference. No new five-seed optimization,
OSRM acquisition or N50 execution has been launched. Production adoption of BR
variants is distinct from their technical implementation and controlled validation.


### TEC-074 completion update

The recovered C technical gate now passes after45425independent physical replays,
all8job/134runtime hashes and full original incremental archive equivalence.
The exact grouped archive retains8130physical witnesses/372exact C/H vectors;
no historical native COMPLETE receipt was fabricated. New regression total60,
2original skips. Quantitative source:integration-evidence-20261204.json.

Focused endpoint-domain comparison reproduces historical input hashes and finds
A105/499path summaries different, B0/81andC0/613under0.2m versus1?5m.
This does not establish a numerical frontier change. No explicit approval of the
snapshot-only wider rule was found; it remains excluded. Five-seed comparison
was not launched pending disposition of A; no new scientific rule was adopted.


## TEC-075 — Approved controlled BR-v2 comparison (4 December 2026)

Researcher closes statistical development and authorizes BR-G0/BR-T0 only,
seeds101/202/303/404/505,100iterations/patience20,candidate12,common case-specific
weights/epsilon targets and identical constraints. No cross-method incumbents or
archives. Deterministic complete DP reuse is permitted. No N50/acquisition/refit.
Canonical0.2m preparation of A fails independent customer14service. The explicitly
authorized physical-segment adaptive rule T(L)=min(5,max(1,.01L))m certifies A;
this choice precedes new optimization and is not based on favorable objectives.
B/C retain canonical0.2. Default remains canonical; rates/geometry/access/unknown
semantics and physical times/costs are unchanged.19focused visit/DP tests pass.

Official experiments.br_comparison consumes existing hash-pinned prepared inputs;
uses the efficient archive and streaming compute,cache entries0,strict BR acceptance
and explicit epsilon admissibility. Existing B exact reference is reused with
identical index/data identity. New seed101runs are separate because active-source
and cache conventions differ from older runs; all old experiments preserved.
Per-job timing,case/method/seed metrics,common normalization,paired differences
and exact epsilon-optimal cost/gaps are generated from certified outputs only.
Source/parameters/gates are frozen under outputs/arc/br-comparison-20261204.

First A/BR-G0/101completed8certified jobs. The first controller's other workers
failed before optimization due inherited PYTHONPATH shadowing canonical src.spatial
with research/experiment/src/spatial.py. Namespace isolation is fixed in official
src/__init__.py and explicit child PYTHONPATH;22focused regressions pass,including
an actual child import with legacy path contamination. Runtime r2 preserves the
previous snapshot; all scientific arc modules and compute driver are byte-identical.
The completed A101is retained; only failed/unstarted cases are resumed. No economic,
statistical or search-budget amendment. Independent guard enforces07:00deadline
and stops only genuine sustained critical memory (<512MiB for3samples),not estimates.
See docs/BR_COMPARISON.md and frozen FREEZE-r2.json for reproducibility.

## DEC-076 / TEC-076 — Controlled algorithm closure (4 December2026)
Researcher approves provisional BR-G0, unchanged statistical/spatial model, OSRM
catalogues and complete biobjective DP; no Split/giant tours. Weighted sum and epsilon
remain active independent optimizers. H1 is corrected equally in both: actual8local
slots preserve6guided+2random rather than truncating9+3to8. No new operators or
acceptance criterion. Optional common certified initial solutions are selected by each
subproblem's own preference; no dynamic incumbent/discovery sharing.
Controlled three-arm contrast isolates H1 then initialization, with fresh DP engines
per job and equal2400distinct-plan method ceilings (480per five weights,800per three
epsilon jobs),100maximum iterations/patience20/candidate12. Prospective BR-CWS
pool uses three existing guides and12construction proposals each,no ILS,not old best
plans. Charge pool generation/certification to both methods. Start A/B101; expand to
remaining four authorized seeds A/B and C101 only after certified closure. No N50,
adaptive guidance or definitive campaign. Technical choices and stage gates:
docs/others/br-method-closure-20261204/PROTOCOL.md. Previous results/runtimes and
statistical/GLIMS/Explorer work preserved. Scientific outcomes remain experimental.

TEC-076 pool-generation amendment:the construction-only initial attempt retained
only singleton plans in A101 and was excluded from controlled inference. Its outputs
and frozen runtime remain intact. The r2 pool uses the same existing BR-CWS/ILS
(up to100iterations/patience20) under the three guides as a bounded repair; no new
operator,acceptance,statistical or spatial rule. Generation and certification are
charged to both methods. At least two retained plans gates the new controlled run.
A/B101closed certified; subsequent seeds proceed under the documented technical gate.
See POOL_AMENDMENT.md and CURRENT_RUN.json in the scoped auxiliary directory.


## DEC-077 / TEC-077 ? Official closure and exact certificate reuse (4 December2026)

Researcher explicitly closes the comparison and adopts H1, geometric BR-G0,
prospective certified cost/H/compromise initialization (validated three BR-CWS/ILS
guides), full DP and independent active weighted/epsilon searches thereafter.
No Split, NSGA-II, adaptive epsilon, new operators or cross-search discoveries.
This supersedes provisional adoption wording in DEC-076; the historical contrast,
all old rates/domains/results/runtime snapshots and its original budgets remain intact.

Canonical entry: run.py official / experiments.official_routing; src owns initialization
and independent certification. A case-local SQLite store reuses only identical physical
solutions under complete input/rule/certifier/code identities; objective/resource mismatch
fails. Up to64 novel rows are independently replayed and committed per batch.
Search archives/DP engines are fresh per scalarization, apart from the approved common
initial pool. Shared certificates cannot propose or seed novel plans. No certification
is deferred to the joint final front, so dominated-job errors cannot disappear silently.

The researcher authorizes normal commits/push/PR/main integration after checks,
respecting review/protections (no force or bypass). No definitive/N50/applied A/B/C
campaign is authorized. Evidence, real bounded benchmarks, caveats and integration
status: docs/others/final-integration-20261204; official clean-clone instructions:
docs/OFFICIAL_ROUTING.md. Statistical/spatial/GLIMS/website content is not modified.


## DEC-078 / TEC-078 — Authorized definitive scientific campaign (5 December2026)
Researcher closes algorithm development and expressly authorizes27scenarios/135ABCcells,including N50,exactN8and preliminary42;five evaluation seeds101/202/303/404/505. This supersedes previous no-N50/no-definitive-launch instructions for this new campaign only,not old controllers. See docs/others/scientific-campaign-final/AUTORIZACION_INVESTIGADOR.txt and PROTOCOLO_EXPERIMENTAL.md.

A2400and each Cmethod2400include every distinct initialization plan. Remaining quotas are fixed across5weights/3epsilon;repeats between subproblems consume their independent quota;global unique counts also reported. Preliminary endpoints42freeze epsilon(q=.25/.5/.75)before evaluation. No new operators,adaptive guides,statistical fits,imputation or spatial relaxation.

Exact deterministic certificate reuse across strategies/seeds uses a complete scientific domain/version key,with transactional first-origin tracking. No incumbent/archive/RNG/trajectory transfer. DP stays cold between searches;no cross-size DP/certificate reuse without full identity. Level1overlaps are checked from real customers/paths,not assumed nesting. Full F(S)journals are losslessly compressed. Legitimately single-plan pools are permitted without manufactured diversity;the three-guide algorithm is unchanged.

Runtime scientific-final-20261205is frozen before launch;all historical campaigns/source/results remain preserved. Block only affected domains/cells on genuine support/certification/resource failures;continue independent tasks. Scientific charter remains authoritative. No website or GLIMS modifications;no automatic Git integration required.


## DEC-079 / TEC-079 — Researcher-approved common spatial/numerical policy and recovery (5 December2026)
Explicit attached authorization:docs/others/scientific-campaign-final/AUTORIZACION_UNIFICACION.txt. All sizes/areas/modes use adaptive physical-edge recognition and OSRM reconciliation min(5,max(1,.01*metres));these are distinct tests. Existing AccessContext50m extends uniformly to driving. Approved partial returns/physical continuity remain;zero-motion service keeps all customers and actual moving-turn evidence. Individually reject bad paths;require a certified full service witness,not all direct ODor singleton tours. Deterministic joint-modal reserve is authorized without outcome-based selection.
Physical/numeric certificate equivalence must retain exact identities/discrete constraints and pass independent replay;presentation precision does not relax constraints. Preserve60completed cells and old runtime;reuse only with complete path-coefficient/boundary equivalence. Materially changed domains alone are re-referenced/re-executed. New revision scientific-final-20261205-unified-r2;no old controller resumed. No new search/model/acceptance mechanism. Details and honest pending status:POLITICA_UNIFICADA.md and RECUPERACION_UNIFICADA.json in scoped campaign documentation.


## TEC-079-B04 — Recuperación OD acotada, 5 diciembre2026
Autorización explícita del investigador en el chat:resolver HTTP400 y servicio31, preservar el controlador/runtimer3 activo y recuperar solo escenarios afectados. HTTP400NoRoute se recupera sin hints con idénticos puntos y radio0,2m; fallosOD agotados se excluyen individualmente,5xx/transporte siguen fallos generales. Walking31 conserva dirección/demanda:seis caminos alternativos OSRM vía punto existente1, sin servicio intermedio, superan la prueba de tour físico y tasas estrictas. No se usó reserva ni se estimaron tramos del parque. Evidencias y límites:docs/others/scientific-campaign-final/b04-recovery/RECUPERACION.md. Snapshot separado para N50/B04/driving+walking exclusivamente; preparación completa y ejecución se encolan tras la salida del r3 y sus workers. Diez tests focalizados aprobados. No constituye una metodología nueva ni resultados definitivos de N50; no repetir N8/N20/cycling.


## TEC-079-DP — Recuperación general de recursos DP y arranque factible — 5 diciembre2026
Autorización explícita del investigador:separar estadísticas acumuladas de protección por evaluación; conservar exactitud, límites, presupuestos y métodos, y usar el testigo de preparación solo si singleton falla. Implementado contador por ámbito, expulsión de entradas completas con presupuesto existente200mil y skyline matemáticamente equivalente. Constructor de testigo compartido, certificación y cargo normal a presupuesto, tres guías e independencia preservadas.33 tests y replayrealN8/N20/N50;3359vectores N50 idénticos. CiclismoB04:testigo(31,1) más48singleton certificado. Snapshotr4 separado espera r3+B04 y recupera solo N50 pendientes, reutilizando etapas compatibles sin repetir celdas terminadas. Evidencias, recursos, exactitud y límites:docs/others/scientific-campaign-final/dp-start-recovery/INFORME.md y RESUME.md. No se cambian objetivos, tasas, geometrías, operadores, aceptación ni semillas; no se considera finalizada la matriz hasta sus manifiestos certificados.


## TEC-079-IO — Escritura atómica Windows y recuperación final — 5 diciembre2026
Corrección operativa autorizada:temporales únicos, fsync, verificación íntegra de destino y reintentos acotados, sin ocultar fallos persistentes ni eliminar evidencia. Aplicada fuera de r4 a common.save, arrays transmitidos y CSV.8 tests aprobados incluyendo sharing violation realWindows,16escritores concurrentes, contenido histórico y conservación ante fallo. R5 espera a r4 y solo ejecuta N50 realmente pendientes; si todos están completos, consolida sin lanzar búsquedas. Preserva solicitudesOSRM válidas, DP/inicialización corregidas y todos los parámetros científicos. Evidencias y comandos:docs/others/scientific-campaign-final/atomic-write-recovery/INFORME.md y RESUME.md. No se identifica como demostrado un proceso concreto causante del bloqueo histórico.


## TEC-079-REBOOT — Coordinación tras reinicio e identidad de startup — 6 diciembre2026
Se confirma admisión prematura por dependencia de PID históricos/huecos de worker, y error de índice reproducido por arranque del coordinador sin hashseed efectivo101. Con mismas3870entradas físicas los hashes semánticos coinciden; no se cambian manifiestos ni comprobación oficial. Preparados descubrimiento CIM actual, terminalidad obligatoria, locks nativos y reejecución del intérprete antes de importar evaluación.12 tests de coordinación/migración aprobados; dos copias r5 verificadas contra r4 y preservadas. Snapshot r6 preparado, NO iniciado:esperar a que termine r4. Lanzadores/status/snapshots r4/r5 intactos. Continuación segura y evidencias:docs/others/scientific-campaign-final/reboot-coordination-20261206/INFORME.md y RESUME.md. No se cambian algoritmos, tasas, reglas, objetivos, semillas de optimización ni presupuestos.


## TEC-079-OD — Identidad física y logística en servicios coincidentes — 6 diciembre2026
Reproducidos3fallos móviles del testigoB04/driving:0→34 etiquetado0→18,0→38 como0→13,0→50 como0→42. Deduplicación física eliminaba identidad OD aunque congelados coinciden exactamente. Alias deterministas preservan cuerpos/coefs físicos y servicios estacionarios; giros solo por comprobantes existentes en misma posición y terminales.463 referencias corregidas,6comprobantes reutilizados; mismo testigo C/H inalterado e independientemente certificado, testigo normal también válido.41 tests relevantes; auditoría26 dominios sin otro OD incoherente. Conservar130 celdas; recuperar solo B04/driving y cinco semillas en r7, con0nuevas consultasOSRM. Evidencias y continuación:docs/others/scientific-campaign-final/logical-od-recovery-20261206/INFORME.md y RESUME.md. Sin cambios metodológicos, tasas, clientes, presupuestos o reglas; exactitud limitada al dominio adquirido.


### Cierre TEC-079-OD
Las5 semillas B04/driving completadas y selladas. Consolidación27/135,9exactos/18preliminares;474088 referencias certificadas verificadas en32 bases. Preservadas130 celdas ytodos los snapshots. Error final de presentaciónKeyError por contadoresCounter0ausentes resuelto únicamente enreporting-patch; mismos hashes deCOMPLETE tras regenerar informes. Datos históricos desconocidos siguen estrictos; no se confundieron con contadores0de llamadas no realizadas. Evidencias:FINAL_STATUS.json yREPORT_REGENERATION.json de la carpeta de recuperación.


## TEC-080 — Consolidación y explotación final autorizada (6 diciembre2026)
El investigador autoriza congelación,consolidación técnica,notebooks,análisis,web,propuesta editorial yGitcon revisión. Se preservan27 dominios/135 comparaciones ytodoslos snapshots; ninguna optimización nueva. Consumidor final delega al mismo campaign_execution para conservar2400 planes incluyendo inicialización. Paquete compacto,1.080consultas presupuestarias,modelos transcritos sin ajuste y64 figuras; diez notebooks pasan en kernels nuevos. Fuentes y límites en docs/scientific-final. No se cambian tasas,reglas,objetivos,semillas ni independencia. No se declara respaldo externo,validación Linux,reproducción porotroinvestigador ni publicación web sin evidencia. La propuesta editorial queda separada para revisión humana.
