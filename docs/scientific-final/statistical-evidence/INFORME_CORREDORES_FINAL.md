# Corredores: longitud, elasticidad libre e imputación

Datos: reference-inputs-v1, 2024–2025, asignación cascada. Estado de los bundles: validated. Longitud: coeficiente libre (modelo principal).

## 1. Longitud y cruces

La partición de rutas asigna cada trozo a una sola clase (corredor, cruce o sin clasificar), pero el `reference_km` de un corredor solo pierde los círculos de 10 m de los cruces de su mismo nivel literal. Los metros del eje que caen en el círculo de un cruce de otro nivel siguen dentro de `reference_km`.

|  |  |
|---|---|
| corredores con metros dentro de un círculo de cruce | 59 |
| metros solapados | 383.1 m de 164,731 m (0.23 %) |
| de ellos, corredores que estaban en el ajuste | 59 |
| corredores que se quedan sin longitud y salen del ajuste | 23 |
| km de referencia de esos corredores | 0.1248 |

Al clasificar un trozo de ruta (`context.classify`) la regla es exclusiva: o corredor, o cruce, o sin clasificar. Un trozo de corredor solo cuenta como metros del corredor si su denominador es válido (`evaluate_path`); si no, se anota como `invalid_denominator_m`, sin tasa. 147 corredores del ajuste (8.66 km) tienen `denominator_valid = false`: tienen tasa aquí, pero los metros de ruta que recorren no se les asignan en la partición actual. Conviene que Santiago lo revise.

Se usa `longitud_km = reference_km − metros solapados` en todo el modelo. Los corredores que quedan con longitud ≤ 0 pasan a excluidos (`longitud_solapada_con_cruce`) y no se pueden imputar.

Accidentes (2024 / 2025) que estaban en esos corredores y dejan de contar en el ajuste:

| grupo | 2024 | 2025 |
|---|---|---|
| motorised | 0.0 | 0.0 |
| cycling | 0.0 | 0.0 |
| pedestrian | 0.0 | 0.0 |

## 2. Elasticidad de la longitud

μ ∝ longitud^βL. βL = 1 equivale al offset fijo. Intervalos HC0.

| grupo | βL | error | IC 95 % | contiene 1 |
|---|---|---|---|---|
| motorised | 0.714 | 0.063 | [0.591, 0.836] | no |
| cycling | 0.677 | 0.076 | [0.529, 0.826] | no |
| pedestrian | 0.848 | 0.099 | [0.654, 1.042] | sí |

## 3. Estimados, imputados y desconocidos por grupo de vía

Estimado: corredor del ajuste con tasa EB. Imputado: fuera del ajuste, con longitud > 0 y etiquetas OSM de sus tramos de referencia; recibe la predicción del SPF (peso EB w = 1). Desconocido: no se puede predecir; sin tasa (nunca cero). La tabla es la misma para los tres grupos de accidentes. Los km son longitud_km; en los desconocidos se añade el km de referencia.

| grupo de vía | estimados | km | imputados | km | desconocidos | km | km de referencia |
|---|---|---|---|---|---|---|---|
| principal | 457 | 35.71 | 0 | 0.000000 | 74 | 0.0000 | 0.0000 |
| conexion | 363 | 29.27 | 0 | 0.000000 | 106 | 0.0000 | 0.0000 |
| local | 819 | 56.11 | 0 | 0.000000 | 125 | 0.0000 | 0.0000 |
| calmada | 1050 | 43.26 | 0 | 0.000000 | 370 | 0.0000 | 0.1248 |
| otro | 0 | 0.00 | 0 | 0.000000 | 0 | 0.0000 | 0.0000 |
| total | 2689 | 164.35 | 0 | 0.000000 | 675 | 0.0000 | 0.1248 |

Motivos de los desconocidos y listas completas: `corredores_desconocidos.csv`, `corredores_imputados.csv`.

## 4. Dispersión de la tasa por km

Con βL < 1 la tasa por km es μ/(longitud × años) y crece al acortar la longitud. Comprobar que los metros de ruta asignados a un corredor no superan su `longitud_km`; en caso contrario la contribución a H de ese corredor puede inflarse.

| grupo | mediana | p99 | máximo | corredores > 100 × mediana | máximo de las imputadas |
|---|---|---|---|---|---|
| motorised | 2.70 | 30.08 | 111.6 | 0 | ninguna |
| cycling | 0.46 | 4.93 | 27.5 | 0 | ninguna |
| pedestrian | 0.76 | 2.31 | 5.5 | 0 | ninguna |

## 5. Validación: longitud libre frente a offset fijo

Diferencia de log-verosimilitud media por corredor, longitud libre menos offset fijo (positivo favorece a la longitud libre; intervalo 95 % pareado, optimista porque ignora la correlación espacial).

| grupo | prueba | diferencia | ± 95 % | veredicto | MAE libre / fijo |
|---|---|---|---|---|---|
| motorised | temporal | +0.0047 | 0.0034 | gana | 0.3202 / 0.3204 |
| motorised | espacial | +0.0039 | 0.0068 | no distinguible | 0.5552 / 0.5594 |
| cycling | temporal | +0.0015 | 0.0016 | no distinguible | 0.0787 / 0.0787 |
| cycling | espacial | +0.0015 | 0.0021 | no distinguible | 0.1445 / 0.1453 |
| pedestrian | temporal | +0.0004 | 0.0004 | no distinguible | 0.0889 / 0.0887 |
| pedestrian | espacial | -0.0004 | 0.0023 | no distinguible | 0.1632 / 0.1620 |

Frente a un modelo solo con la longitud (criterio de las conclusiones, punto 1):

| grupo | prueba | diferencia | ± 95 % | veredicto |
|---|---|---|---|---|
| motorised | temporal | +0.0510 | 0.0114 | gana |
| motorised | espacial | +0.0764 | 0.0167 | gana |
| cycling | temporal | +0.0138 | 0.0069 | gana |
| cycling | espacial | +0.0250 | 0.0086 | gana |
| pedestrian | temporal | +0.0058 | 0.0030 | gana |
| pedestrian | espacial | +0.0071 | 0.0058 | gana |

Calibración, observado/predicho (1 es perfecto), en los deciles bajos y altos de μ:

| grupo | deciles 1–3 libre | deciles 1–3 fijo | decil 10 libre | decil 10 fijo |
|---|---|---|---|---|
| motorised | 1.10 | 1.98 | 0.96 | 0.85 |
| cycling | 1.66 | 2.43 | 1.02 | 0.94 |
| pedestrian | 1.26 | 1.65 | 1.06 | 0.97 |

Calibración por quintiles de longitud (observado/predicho; el quintil 1 son los corredores más cortos):

| grupo | modelo | Q1 | Q2 | Q3 | Q4 | Q5 | longitud media Q1 |
|---|---|---|---|---|---|---|---|
| motorised | libre | 1.73 | 0.79 | 0.83 | 0.97 | 1.05 | 6.1 m |
| motorised | offset fijo | 3.37 | 1.11 | 0.95 | 0.92 | 0.87 | 6.1 m |
| cycling | libre | 1.57 | 1.01 | 0.61 | 0.98 | 1.10 | 6.1 m |
| cycling | offset fijo | 3.40 | 1.50 | 0.73 | 0.97 | 0.94 | 6.1 m |
| pedestrian | libre | 1.61 | 0.80 | 0.99 | 1.09 | 0.94 | 6.1 m |
| pedestrian | offset fijo | 2.31 | 0.97 | 1.08 | 1.10 | 0.88 | 6.1 m |
