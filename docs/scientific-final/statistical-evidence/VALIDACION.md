# Validación rápida de las tasas de corredores y cruces

Datos: reference-inputs-v1, 2024–2025, asignación cascada. Solo unidades que entran en el ajuste: 2689 corredores, 1442 cruces.

Log-verosimilitud binomial negativa media por unidad (más alta es mejor; con masas fraccionarias es una cuasi-verosimilitud) y error absoluto medio (MAE, más bajo es mejor). El MAE favorece predicciones cercanas a cero cuando casi todas las unidades tienen cero.

Veredicto de cada comparación: "gana" o "pierde" si el intervalo del 95 % de la diferencia pareada no contiene 0. El intervalo no tiene en cuenta la correlación espacial, así que es optimista.

El conteo bruto igual a 0 no tiene verosimilitud: se sube a 0.01 (y a 0.5 como comprobación). Su MAE usa el conteo sin suelo.

## Conclusión para D3

**Lectura.** El SPF supera al modelo nulo en 12 de 12 pruebas y el EB supera en verosimilitud al conteo bruto en 12 de 12 comparaciones (6 pruebas temporales, cada una con dos suelos). El conteo bruto tiene menor error absoluto en 6 de 6: casi todas las unidades tienen 0 y el conteo predice 0, así que el EB no gana en toda métrica.

En corredores la calibración por deciles falla aunque el total cuadre (cycling: observado/predicho entre 0.53 y 1.81; pedestrian: observado/predicho entre 0.68 y 1.55). Los deciles bajos tienen pocos accidentes. La calibración es la del SPF; no se ha medido la del EB.

Longitud de los corredores: la longitud libre frente al offset fijo gana en 1 de 6 pruebas; detalle en `INFORME_CORREDORES_FINAL.md`.

Para D3: hay apoyo para usar SPF + EB como índice candidato en lugar de la historia bruta, pero estas pruebas solas no bastan para decidir la sustitución del H parcial: no comparan rutas, usan un solo par de años.

- Corredores, longitud libre frente a offset fijo: gana en 1, no distinguible en 5 y pierde en 0 de 6 pruebas.
- Corredores, SPF frente a un modelo solo con longitud: gana en 6 de 6 pruebas.
- SPF frente al modelo nulo (temporal y espacial): gana en 12 de 12 pruebas (log-verosimilitud); menor error absoluto en 12 de 12.
- EB frente al conteo bruto de 2024, con suelo 0.01: gana en 6 de 6 pruebas (log-verosimilitud); menor error absoluto en 0 de 6.
- EB frente al conteo bruto de 2024, con suelo 0.5: gana en 6 de 6 pruebas (log-verosimilitud); menor error absoluto en 0 de 6.
- EB frente al SPF solo (temporal): gana en 5, no distinguible en 1 de 6 pruebas (log-verosimilitud); menor error absoluto en 5 de 6.
- Calibración del total (observado/predicho): corredores motorised 0.99; corredores cycling 1.00; corredores pedestrian 1.00; cruces motorised 1.02; cruces cycling 1.00; cruces pedestrian 1.00.

## a) Temporal: ajuste 2024, predicción 2025

| unidad | grupo | modelo | accidentes | predicho | log-ver. media | MAE |
|---|---|---|---|---|---|---|
| corredores | motorised | SPF 2024 | 697.9 | 691.0 | -0.5203 | 0.3202 |
| corredores | motorised | nulo | 697.9 | 681.0 | -0.5717 | 0.3554 |
| corredores | motorised | EB 2024 | 697.9 | 686.3 | -0.4940 | 0.2918 |
| corredores | motorised | conteo 2024 | 697.9 | 686.3 | -0.6882 | 0.2710 |
| corredores | motorised | conteo 2024 (suelo 0.5) | 697.9 | 686.3 | -0.6799 | 0.2710 |
| corredores | motorised | SPF offset fijo 2024 | 697.9 | 709.6 | -0.5250 | 0.3204 |
| corredores | motorised | solo longitud 2024 | 697.9 | 676.7 | -0.5713 | 0.3560 |
| corredores | cycling | SPF 2024 | 130.9 | 112.6 | -0.1666 | 0.0787 |
| corredores | cycling | nulo | 130.9 | 112.9 | -0.1804 | 0.0828 |
| corredores | cycling | EB 2024 | 130.9 | 112.6 | -0.1659 | 0.0785 |
| corredores | cycling | conteo 2024 | 130.9 | 112.6 | -0.2097 | 0.0653 |
| corredores | cycling | conteo 2024 (suelo 0.5) | 130.9 | 112.6 | -0.5367 | 0.0653 |
| corredores | cycling | SPF offset fijo 2024 | 130.9 | 113.0 | -0.1680 | 0.0787 |
| corredores | cycling | solo longitud 2024 | 130.9 | 112.7 | -0.1803 | 0.0828 |
| corredores | pedestrian | SPF 2024 | 137.8 | 137.0 | -0.1778 | 0.0889 |
| corredores | pedestrian | nulo | 137.8 | 137.0 | -0.1835 | 0.0901 |
| corredores | pedestrian | EB 2024 | 137.8 | 137.0 | -0.1778 | 0.0889 |
| corredores | pedestrian | conteo 2024 | 137.8 | 137.0 | -0.2474 | 0.0844 |
| corredores | pedestrian | conteo 2024 (suelo 0.5) | 137.8 | 137.0 | -0.5492 | 0.0844 |
| corredores | pedestrian | SPF offset fijo 2024 | 137.8 | 137.0 | -0.1782 | 0.0887 |
| corredores | pedestrian | solo longitud 2024 | 137.8 | 137.0 | -0.1835 | 0.0901 |
| cruces | motorised | SPF 2024 | 756.8 | 773.9 | -0.7495 | 0.6371 |
| cruces | motorised | nulo | 756.8 | 785.0 | -0.8790 | 0.8287 |
| cruces | motorised | EB 2024 | 756.8 | 785.0 | -0.6818 | 0.4717 |
| cruces | motorised | conteo 2024 | 756.8 | 785.0 | -0.8547 | 0.4339 |
| cruces | motorised | conteo 2024 (suelo 0.5) | 756.8 | 785.0 | -0.8017 | 0.4339 |
| cruces | cycling | SPF 2024 | 119.0 | 132.8 | -0.2406 | 0.1443 |
| cruces | cycling | nulo | 119.0 | 133.0 | -0.2857 | 0.1622 |
| cruces | cycling | EB 2024 | 119.0 | 133.0 | -0.2275 | 0.1342 |
| cruces | cycling | conteo 2024 | 119.0 | 133.0 | -0.2891 | 0.1151 |
| cruces | cycling | conteo 2024 (suelo 0.5) | 119.0 | 133.0 | -0.4977 | 0.1151 |
| cruces | pedestrian | SPF 2024 | 115.0 | 107.0 | -0.2554 | 0.1338 |
| cruces | pedestrian | nulo | 115.0 | 107.0 | -0.2847 | 0.1428 |
| cruces | pedestrian | EB 2024 | 115.0 | 107.0 | -0.2518 | 0.1323 |
| cruces | pedestrian | conteo 2024 | 115.0 | 107.0 | -0.3435 | 0.1096 |
| cruces | pedestrian | conteo 2024 (suelo 0.5) | 115.0 | 107.0 | -0.5551 | 0.1096 |

| unidad | grupo | comparación | diferencia log-ver. | ± 95 % | veredicto | MAE a / b |
|---|---|---|---|---|---|---|
| corredores | motorised | SPF 2024 vs nulo | +0.0514 | 0.0115 | gana | 0.320 / 0.355 |
| corredores | motorised | EB 2024 vs conteo 2024 | +0.1941 | 0.0423 | gana | 0.292 / 0.271 |
| corredores | motorised | EB 2024 vs conteo 2024 (suelo 0.5) | +0.1858 | 0.0145 | gana | 0.292 / 0.271 |
| corredores | motorised | EB 2024 vs SPF 2024 | +0.0263 | 0.0067 | gana | 0.292 / 0.320 |
| corredores | motorised | SPF 2024 vs SPF offset fijo 2024 | +0.0047 | 0.0034 | gana | 0.320 / 0.320 |
| corredores | motorised | SPF 2024 vs solo longitud 2024 | +0.0510 | 0.0114 | gana | 0.320 / 0.356 |
| corredores | cycling | SPF 2024 vs nulo | +0.0139 | 0.0069 | gana | 0.079 / 0.083 |
| corredores | cycling | EB 2024 vs conteo 2024 | +0.0438 | 0.0198 | gana | 0.079 / 0.065 |
| corredores | cycling | EB 2024 vs conteo 2024 (suelo 0.5) | +0.3708 | 0.0168 | gana | 0.079 / 0.065 |
| corredores | cycling | EB 2024 vs SPF 2024 | +0.0006 | 0.0004 | gana | 0.079 / 0.079 |
| corredores | cycling | SPF 2024 vs SPF offset fijo 2024 | +0.0015 | 0.0016 | no distinguible | 0.079 / 0.079 |
| corredores | cycling | SPF 2024 vs solo longitud 2024 | +0.0138 | 0.0069 | gana | 0.079 / 0.083 |
| corredores | pedestrian | SPF 2024 vs nulo | +0.0058 | 0.0030 | gana | 0.089 / 0.090 |
| corredores | pedestrian | EB 2024 vs conteo 2024 | +0.0696 | 0.0189 | gana | 0.089 / 0.084 |
| corredores | pedestrian | EB 2024 vs conteo 2024 (suelo 0.5) | +0.3714 | 0.0158 | gana | 0.089 / 0.084 |
| corredores | pedestrian | EB 2024 vs SPF 2024 | +0.0000 | 0.0000 | no distinguible | 0.089 / 0.089 |
| corredores | pedestrian | SPF 2024 vs SPF offset fijo 2024 | +0.0004 | 0.0004 | no distinguible | 0.089 / 0.089 |
| corredores | pedestrian | SPF 2024 vs solo longitud 2024 | +0.0058 | 0.0030 | gana | 0.089 / 0.090 |
| cruces | motorised | SPF 2024 vs nulo | +0.1295 | 0.0246 | gana | 0.637 / 0.829 |
| cruces | motorised | EB 2024 vs conteo 2024 | +0.1729 | 0.0586 | gana | 0.472 / 0.434 |
| cruces | motorised | EB 2024 vs conteo 2024 (suelo 0.5) | +0.1199 | 0.0187 | gana | 0.472 / 0.434 |
| cruces | motorised | EB 2024 vs SPF 2024 | +0.0677 | 0.0143 | gana | 0.472 / 0.637 |
| cruces | cycling | SPF 2024 vs nulo | +0.0452 | 0.0145 | gana | 0.144 / 0.162 |
| cruces | cycling | EB 2024 vs conteo 2024 | +0.0616 | 0.0289 | gana | 0.134 / 0.115 |
| cruces | cycling | EB 2024 vs conteo 2024 (suelo 0.5) | +0.2703 | 0.0187 | gana | 0.134 / 0.115 |
| cruces | cycling | EB 2024 vs SPF 2024 | +0.0131 | 0.0064 | gana | 0.134 / 0.144 |
| cruces | pedestrian | SPF 2024 vs nulo | +0.0293 | 0.0125 | gana | 0.134 / 0.143 |
| cruces | pedestrian | EB 2024 vs conteo 2024 | +0.0916 | 0.0360 | gana | 0.132 / 0.110 |
| cruces | pedestrian | EB 2024 vs conteo 2024 (suelo 0.5) | +0.3033 | 0.0257 | gana | 0.132 / 0.110 |
| cruces | pedestrian | EB 2024 vs SPF 2024 | +0.0035 | 0.0024 | gana | 0.132 / 0.134 |

## b) Espacial: 5 pliegues de bloques de 500 m

| unidad | grupo | modelo | accidentes | predicho | log-ver. media | MAE |
|---|---|---|---|---|---|---|
| corredores | motorised | SPF | 1384.2 | 1399.9 | -0.7788 | 0.5552 |
| corredores | motorised | nulo | 1384.2 | 1383.3 | -0.8519 | 0.6175 |
| corredores | motorised | SPF offset fijo | 1384.2 | 1482.4 | -0.7827 | 0.5594 |
| corredores | motorised | solo longitud | 1384.2 | 1347.5 | -0.8552 | 0.6184 |
| corredores | cycling | SPF | 243.5 | 243.0 | -0.2592 | 0.1445 |
| corredores | cycling | nulo | 243.5 | 245.3 | -0.2836 | 0.1561 |
| corredores | cycling | SPF offset fijo | 243.5 | 248.4 | -0.2607 | 0.1453 |
| corredores | cycling | solo longitud | 243.5 | 244.0 | -0.2843 | 0.1559 |
| corredores | pedestrian | SPF | 274.8 | 273.5 | -0.2966 | 0.1632 |
| corredores | pedestrian | nulo | 274.8 | 274.5 | -0.3030 | 0.1663 |
| corredores | pedestrian | SPF offset fijo | 274.8 | 273.4 | -0.2961 | 0.1620 |
| corredores | pedestrian | solo longitud | 274.8 | 274.5 | -0.3037 | 0.1668 |
| cruces | motorised | SPF | 1541.8 | 1507.3 | -1.0597 | 1.1764 |
| cruces | motorised | nulo | 1541.8 | 1541.8 | -1.2202 | 1.5362 |
| cruces | cycling | SPF | 252.0 | 251.8 | -0.4037 | 0.2604 |
| cruces | cycling | nulo | 252.0 | 252.0 | -0.4743 | 0.3080 |
| cruces | pedestrian | SPF | 222.0 | 224.2 | -0.4046 | 0.2439 |
| cruces | pedestrian | nulo | 222.0 | 222.0 | -0.4498 | 0.2695 |

| unidad | grupo | comparación | diferencia log-ver. | ± 95 % | veredicto | MAE a / b |
|---|---|---|---|---|---|---|
| corredores | motorised | SPF vs nulo | +0.0731 | 0.0167 | gana | 0.555 / 0.617 |
| corredores | motorised | SPF vs SPF offset fijo | +0.0039 | 0.0068 | no distinguible | 0.555 / 0.559 |
| corredores | motorised | SPF vs solo longitud | +0.0764 | 0.0167 | gana | 0.555 / 0.618 |
| corredores | cycling | SPF vs nulo | +0.0244 | 0.0084 | gana | 0.145 / 0.156 |
| corredores | cycling | SPF vs SPF offset fijo | +0.0015 | 0.0021 | no distinguible | 0.145 / 0.145 |
| corredores | cycling | SPF vs solo longitud | +0.0250 | 0.0086 | gana | 0.145 / 0.156 |
| corredores | pedestrian | SPF vs nulo | +0.0065 | 0.0060 | gana | 0.163 / 0.166 |
| corredores | pedestrian | SPF vs SPF offset fijo | -0.0004 | 0.0023 | no distinguible | 0.163 / 0.162 |
| corredores | pedestrian | SPF vs solo longitud | +0.0071 | 0.0058 | gana | 0.163 / 0.167 |
| cruces | motorised | SPF vs nulo | +0.1606 | 0.0256 | gana | 1.176 / 1.536 |
| cruces | cycling | SPF vs nulo | +0.0706 | 0.0192 | gana | 0.260 / 0.308 |
| cruces | pedestrian | SPF vs nulo | +0.0452 | 0.0157 | gana | 0.244 / 0.269 |

## c) Calibración del SPF completo

Observado/predicho: total, rango entre deciles de μ y decil más alto.

| unidad | grupo | predicho | observado | total | mín. decil | máx. decil | decil 10 |
|---|---|---|---|---|---|---|---|
| corredores | motorised | 1396.1 | 1384.2 | 0.99 | 0.72 | 1.48 | 0.96 |
| corredores | cycling | 243.8 | 243.5 | 1.00 | 0.53 | 1.81 | 1.02 |
| corredores | pedestrian | 274.8 | 274.8 | 1.00 | 0.68 | 1.55 | 1.06 |
| cruces | motorised | 1509.8 | 1541.8 | 1.02 | 0.68 | 1.55 | 0.93 |
| cruces | cycling | 251.5 | 252.0 | 1.00 | 0.68 | 2.01 | 0.88 |
| cruces | pedestrian | 221.6 | 222.0 | 1.00 | 0.65 | 1.86 | 1.06 |

Detalle por decil en `validacion/calibracion.csv`; por pliegue en `validacion/pliegues.csv`.

## Pruebas no realizadas

Ninguna: todos los grupos superan 30 accidentes y los ajustes convergen.

## Notas de los ajustes

- corredores temporal (ajuste 2024): pedestrian: sin sobredispersión, k = 0 (modelo de Poisson; error y p-valor de k no definidos).
- corredores temporal (SPF offset fijo, ajuste 2024): pedestrian: sin sobredispersión, k = 0 (modelo de Poisson; error y p-valor de k no definidos).
- corredores temporal (solo longitud, ajuste 2024): pedestrian: sin sobredispersión, k = 0 (modelo de Poisson; error y p-valor de k no definidos).
- corredores espacial (sin pliegue 2): pedestrian: sin sobredispersión, k = 0 (modelo de Poisson; error y p-valor de k no definidos).
- corredores espacial (sin pliegue 4): pedestrian: sin sobredispersión, k = 0 (modelo de Poisson; error y p-valor de k no definidos).

## Qué no comprueba

- No compara rutas ni frentes de Pareto: no dice cuánto cambiarían las soluciones al sustituir el H parcial.
- Un solo par de años (2024 → 2025); 2023 aplazado.
- No incluye los corredores de longitud cero ni los cruces físicos con 2 ramas o menos.
- No valida la asignación en cascada: ambos años usan la misma regla.
