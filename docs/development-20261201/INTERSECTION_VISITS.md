# Visitas a intersecciones: composición parsimoniosa

Seguimiento del 1 de diciembre de 2026, en `development/path-dp-20261201`. No sustituye los resultados congelados de la sesión anterior ni activa un objetivo nodal. La contribución del estudio sigue siendo el análisis de compromisos entre coste y participación histórica en accidentes en planes de reparto.

## Resultado y recomendación

La composición precalculada reproduce **27/27 tours**, incluidos los cinco desacuerdos anteriores: coinciden recuentos confirmados y pendientes, tipo de visita, origen/destino, reentrada y resolución. **No es necesario redefinir la visita.** Recomiendo conservar la definición actual, añadir el pequeño estado de extremo y mantener la certificación independiente sobre el tour completo.

La resta de todas las visitas `origin_inside` por camino, sin más información, sigue siendo insuficiente. Una parada corta el archivo del trayecto, pero no necesariamente termina la visita física.

## Qué ocurría en los cinco tours

|Tours afectados|Diferencia anterior|Causa y resolución|
|---|---|---|
|Dos driving de Ribera|Tres visitas omitidas en cada tour|La entrada y salida verificables quedaban en caminos distintos. La certificación completa encuentra el mismo nodo OSM y las dos ramas; el precálculo aislado no podía hacerlo.|
|Dos cycling de Antiga Esquerra|Una visita omitida en cada tour|Mismo problema: falta una mitad de la prueba de paso al terminar cada camino.|
|Un cycling de Ribera|Una visita contabilizada de más|Llegada y salida clasificadas como extremos interiores no acreditan por sí solas un paso completo. La unión carece de entrada/salida verificadas y permanece pendiente.|

Son nueve registros unidad–tour: ocho omisiones y un exceso, no nueve accidentes ni nueve tours. Ejemplo auditable: `J-5e82b8a31f091d49`, nodo OSM `30238420`, rama de entrada `[30238420,7056814946]` y salida `[30238420,9291542853]`. La evidencia procede de los archivos existentes; no se infiere continuidad por proximidad. `intersection-visits/ROOT_CAUSES.json` y `CAUSES.csv` conservan identificadores completos y pruebas.

## Regla implementada

1. Precalcular una vez por camino y perfil las visitas interiores ya cerradas. No pueden verse afectadas por el camino siguiente.
2. Conservar en los extremos únicamente el episodio abierto: pertenencia, incertidumbre, primera entrada, última salida y las puertas OSM necesarias para comprobar su continuidad. No almacenar ni recorrer geometría en los movimientos.
3. Al concatenar caminos, continuar ese episodio hasta encontrar un fragmento exterior según las reglas existentes. Solo entonces clasificarlo una vez, con las dos mitades de la evidencia.
4. Una zona desconocida no demuestra salida ni reentrada. Las visitas pendientes permanecen separadas. Un paso topológico se acepta únicamente con el mismo nodo OSM y la firma literal de nivel ya exigida por el certificador. No se conectan nodos distintos aunque compartan coordenadas.
5. Una parada dentro de la intersección no crea otra visita. Una salida y posterior reentrada sí crea otro episodio. Los retornos por la misma rama mantienen su clasificación.
6. Excluir el episodio que empieza en el origen del **tour**, no todos los episodios que empiezan en cada camino. Si se sale de la intersección del hub y se vuelve después, la vuelta cuenta. Un tour que permanece enteramente dentro no genera una segunda visita de regreso por el mero cambio de archivo.

Los tramos de longitud cero no inventan conexiones ni multiplican episodios. El estado conserva las puertas pendientes a través de esas piezas; una travesía positiva rompe la adyacencia de puertas, y la incertidumbre impide confirmar el paso. Se mantienen `layer`, `level`, `bridge`, `tunnel`, contornos y las tolerancias existentes, sin homologarlos.

## Código y uso

`src/arc_routing/intersection_visits.py` contiene un único acumulador de episodio y un índice de resúmenes por camino. Las entradas/salidas se derivan de nodos, intervalos y coordenadas archivados mediante aritmética elemental; no se incorporan buffers, ajustes espaciales, datos ni modelos nuevos.

```python
index = PathVisitIndex(context.ev)
index.add((profile, path_id), archived_ledger)  # precálculo, una vez
visits = index.evaluate(ordered_tour_path_keys)  # sin GIS, archivos ni consultas
counts = visit_counts(visits)  # accepted y pending separados
```

Las claves deben incorporar perfil/procedencia si se comparten catálogos. La referencia independiente sigue siendo `context.ev.visits(full_tour_ledger)`, sin modificaciones. No se ha conectado este módulo al valor de H ni se han cambiado costes, rutas o soluciones.

La composición es ligera, pero **no equivale a sumar escalares independientes por OD**. Una futura selección de caminos con tasas nodales deberá conservar el episodio abierto en la evaluación correspondiente. No se debe incorporar una suma nodal al DP actual sin respetar ese estado y aprobar tasas y unidades. Esta tarea valida la detección de visitas, no su ponderación estadística.

## Validación focalizada

- Misma muestra congelada:27tours,128caminos perfilados y8.878fragmentos archivados; se conservaron78registros de extremo, además de los episodios interiores precalculados.
- Coincidencia27/27 en recuentos y clasificación completa; cinco discrepancias resueltas, sin convertir la visita insuficientemente acreditada en confirmada.
- Siete pruebas automáticas superadas. Incluyen128particiones de una secuencia sintética, entradas/salidas divididas, cadenas de longitud cero, información desconocida, retorno al hub, reentradas, caminos repetidos, niveles literales distintos, contornos y nodos distintos coincidentes. También verifican que la evaluación no usa archivos ni el evaluador espacial después del precálculo.
- Medición descriptiva de una pasada:0,288s de precálculo,0,014s de composición de los27tours y2,579s del certificador completo. No es un benchmark de algoritmos ni una garantía universal de rendimiento.

La evidencia empírica se limita a la muestra existente. Las soluciones futuras deben seguir verificándose de forma independiente; esta comprobación no valida todos los casos posibles de la red ni la agregación de corredores e intersecciones.

## Reproducción y preservación

En el worktree de desarrollo, usando el entorno existente y `PARETO_PROJECT_ROOT` apuntando a `pareto_project`:

```powershell
python -B -m unittest tests.test_intersection_visits
python -B -m experiments.validate_intersection_visits --validate --out E:/UPV/Proyectos/Vehicles/pareto_project/outputs/development/intersection-visits-v1
```

El segundo comando reproduce únicamente esta regresión de27tours, no una campaña. Para conservar otra ejecución, indicar otra carpeta de salida. Los resultados actuales están en esa carpeta y en la copia `intersection-visits/` junto a este documento. `SOURCES.json` y `TEST_RECORD.json` registran procedencia.

No se han modificado los206resultados anteriores, las instancias, U2, accidentes, GLIMS, el manuscrito ni los parámetros científicos. No se ha iniciado búsqueda ni campaña. La parsimonia queda registrada como criterio de implementación: resolver el problema necesario para interpretar Pareto, sin construir un modelo exhaustivo de seguridad vial.
