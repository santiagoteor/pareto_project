# Cruces: SPF y Bayes empírico por cruce físico

Datos: reference-inputs-v1. Periodo 2024–2025 (2023 aplazado). Asignación: cascada.

## Cómo se define el cruce

- **Ramas:** extremos de tramo de calzada que llegan al nodo; una calle que atraviesa el cruce aporta 2. Los tramos de vías con `area=yes` (plazas dibujadas como polígono) no cuentan.
- **Cruce físico (P-):** los nodos de cruce a menos de 15 m que comparten una vía de calzada y tienen el mismo nivel (layer, level, bridge, tunnel) se agrupan de forma transitiva. Las unidades J- no cambian de identificador.
- En cada cruce físico se suman los accidentes; las ramas son las del grupo sin los tramos internos entre sus nodos; la clase es la máxima y hay semáforo si lo hay en algún nodo.

1833 unidades J- forman 1496 cruces físicos: 1263 con 1 nodo(s), 173 con 2 nodo(s), 36 con 3 nodo(s), 13 con 4 nodo(s), 6 con 5 nodo(s), 2 con 6 nodo(s), 2 con 7 nodo(s), 1 con 8 nodo(s). Agrupan 570 unidades en 233 grupos. Quedan fuera del ajuste 54 cruces físicos (3.6 %).

## Efecto de excluir `area=yes`

|  | unidades J- |
|---|---|
| cambian de número de ramas | 38 |
| entran en el ajuste | 0 |
| salen del ajuste | 19 |
| con 2 ramas o menos antes / después | 109 / 128 |

Antes y después se miden por unidad J-, sin agrupar.

- motorised: los excluidos reúnen 3.2 de 1545.0 accidentes de cruce (0.2 %); su tasa no usa esos conteos.
- cycling: los excluidos reúnen 0.0 de 252.0 accidentes de cruce (0.0 %); su tasa no usa esos conteos.
- pedestrian: los excluidos reúnen 2.0 de 224.0 accidentes de cruce (0.9 %); su tasa no usa esos conteos.

## Cruces físicos por ramas y clase máxima

| clase | 2 o menos | 3 | 4 o más | total |
|---|---|---|---|---|
| principal | 2 | 139 | 251 | 392 |
| conexion | 6 | 99 | 136 | 241 |
| local | 15 | 203 | 209 | 427 |
| calmada | 31 | 287 | 118 | 436 |
| total | 54 | 728 | 714 | 1496 |

Los 54 excluidos (`cruces_excluidos.csv`) reciben la predicción del SPF como si tuvieran 3 ramas (kind "predicted").

## Semáforo y rotondas

| clase | % con semáforo (todos) | % con semáforo (ajuste) |
|---|---|---|
| principal | 60.5 | 60.8 |
| conexion | 36.9 | 37.4 |
| local | 15.0 | 15.5 |
| calmada | 3.0 | 3.0 |

Cruces con alguna rama junction=roundabout: 0 (en el ajuste: 0). No es variable del modelo.

## Accidentes de cruce por grupo y año

| grupo | año | en cruces | en el ajuste | en excluidos |
|---|---|---|---|---|
| motorised | 2024 | 786.0 | 785.0 | 1.0 |
| motorised | 2025 | 759.0 | 756.8 | 2.2 |
| cycling | 2024 | 133.0 | 133.0 | 0.0 |
| cycling | 2025 | 119.0 | 119.0 | 0.0 |
| pedestrian | 2024 | 107.0 | 107.0 | 0.0 |
| pedestrian | 2025 | 117.0 | 115.0 | 2.0 |

Los grupos se solapan y no se suman.

## Modelos (binomial negativa NB2, por cruce físico)

log μ = log(2) + β0 + ramas_4mas + clase máxima (referencia local) + semáforo. 3 ramas es la referencia. Errores robustos HC0. Tasas en accidentes por cruce físico y año.

### motorised

n = 1442 cruces; accidentes = 1541.8; converge: sí; k = 2.1093; log-verosimilitud = -1522.4

| término | coeficiente | error | p-valor | exp(coef) |
|---|---|---|---|---|
| const | -2.7085 | 0.1409 | 2.51e-82 | 0.067 |
| ramas_4mas | 1.4966 | 0.1260 | 1.5e-32 | 4.466 |
| principal | 1.4103 | 0.1431 | 6.35e-23 | 4.097 |
| conexion | 1.0558 | 0.1454 | 3.81e-13 | 2.874 |
| calmada | -0.9017 | 0.2291 | 8.32e-05 | 0.406 |
| semaforo | 0.4497 | 0.1234 | 0.000268 | 1.568 |
| alpha | 2.1093 | 0.1855 | 6.02e-30 | - |

### cycling

n = 1442 cruces; accidentes = 252.0; converge: sí; k = 1.6787; log-verosimilitud = -572.0

| término | coeficiente | error | p-valor | exp(coef) |
|---|---|---|---|---|
| const | -4.4293 | 0.2768 | 1.25e-57 | 0.012 |
| ramas_4mas | 1.4884 | 0.2222 | 2.11e-11 | 4.430 |
| principal | 0.6811 | 0.2513 | 0.00673 | 1.976 |
| conexion | 0.7886 | 0.2562 | 0.00208 | 2.200 |
| calmada | -0.6836 | 0.3614 | 0.0586 | 0.505 |
| semaforo | 1.0647 | 0.1886 | 1.64e-08 | 2.900 |
| alpha | 1.6787 | 0.3286 | 3.25e-07 | - |

### pedestrian

n = 1442 cruces; accidentes = 222.0; converge: sí; k = 1.1041; log-verosimilitud = -576.2

| término | coeficiente | error | p-valor | exp(coef) |
|---|---|---|---|---|
| const | -4.0311 | 0.2244 | 3.95e-72 | 0.018 |
| ramas_4mas | 1.3982 | 0.1968 | 1.2e-12 | 4.048 |
| principal | 0.6115 | 0.2130 | 0.0041 | 1.843 |
| conexion | 0.5992 | 0.2373 | 0.0115 | 1.821 |
| calmada | -0.3665 | 0.2973 | 0.218 | 0.693 |
| semaforo | 0.4773 | 0.1748 | 0.00632 | 1.612 |
| alpha | 1.1041 | 0.3059 | 0.000306 | - |

## Tasas EB (accidentes por cruce físico y año, cruces del ajuste)

| grupo | clase | cruces | mediana | p90 | p99 | w medio |
|---|---|---|---|---|---|---|
| motorised | principal | 390 | 0.211 | 3.792 | 8.712 | 0.231 |
| motorised | conexion | 235 | 0.201 | 1.901 | 4.451 | 0.329 |
| motorised | local | 412 | 0.132 | 0.410 | 1.519 | 0.594 |
| motorised | calmada | 405 | 0.024 | 0.080 | 0.418 | 0.827 |
| cycling | principal | 390 | 0.150 | 0.402 | 1.158 | 0.677 |
| cycling | conexion | 235 | 0.084 | 0.308 | 0.954 | 0.722 |
| cycling | local | 412 | 0.045 | 0.101 | 0.422 | 0.880 |
| cycling | calmada | 405 | 0.006 | 0.024 | 0.061 | 0.961 |
| pedestrian | principal | 390 | 0.102 | 0.305 | 0.483 | 0.781 |
| pedestrian | conexion | 235 | 0.102 | 0.214 | 0.462 | 0.813 |
| pedestrian | local | 412 | 0.062 | 0.092 | 0.198 | 0.903 |
| pedestrian | calmada | 405 | 0.012 | 0.045 | 0.094 | 0.952 |

## Conciliación con las parejas de Santiago y con mi lista anterior

Las parejas de `PAIRS.json` (PR #14) son 329, con 479 unidades distintas en las dos posiciones y 266 en la primera. **Las 266 de mi lista anterior son las unidades que tienen un vecino posterior en mi orden, es decir, contaba una unidad por pareja**; no era una población distinta.

| resultado en mi agrupación | parejas |
|---|---|
| agrupados | 318 |
| sin vía de calzada compartida | 11 |

Mis grupos con más de un nodo son 233 y reúnen 570 unidades; 103 de ellas no aparecen en ninguna pareja de Santiago porque él solo compara unidades ajustadas: 60 estaban excluidas en su población (2 ramas o menos con `area=yes` contado) y 43 solo se unen a su grupo a través de unidades excluidas. Las parejas sin vía compartida o a distinto nivel no se agrupan: la cercanía no basta.

## Decisiones automáticas

- No se ha quitado ninguna variable.
- Ramas: extremos de tramo con highway de calzada (grupos de corredores), sin area=yes.
- Clase máxima: principal > conexion > local > calmada entre esas ramas.
- Semáforo: algún tramo con crossing=traffic_signals a 30 m o menos de algún nodo.
- Cruces con 0 accidentes: entran en el ajuste.
- Cruces físicos con 2 ramas o menos: predicción como cruce de 3 ramas, sin Bayes empírico.
- Cada J- recibe la tasa de su cruce físico (`cruces_fisicos.json`): pasar por varias J- del mismo cruce físico es UNA visita y debe cobrar esa tasa una sola vez.
- RateBundle con status "validated" (etiqueta del formato; la adopción científica sigue pendiente de D1–D3). combined_objective no se implementa.

## Sensibilidad: cada J- por separado (sin agrupar)

Unidades en el ajuste: 1705 (frente a 1442 cruces físicos). Solo informativo: no genera tasas.

### motorised

n = 1705 cruces; accidentes = 1528.5; converge: sí; k = 2.0589; log-verosimilitud = -1669.5

| término | coeficiente | error | p-valor | exp(coef) |
|---|---|---|---|---|
| const | -2.5155 | 0.1196 | 2.95e-98 | 0.081 |
| ramas_4mas | 1.3219 | 0.1100 | 2.97e-33 | 3.751 |
| principal | 1.3100 | 0.1371 | 1.23e-21 | 3.706 |
| conexion | 0.8566 | 0.1369 | 3.9e-10 | 2.355 |
| calmada | -1.0394 | 0.2111 | 8.47e-07 | 0.354 |
| semaforo | 0.4458 | 0.1129 | 7.9e-05 | 1.562 |
| alpha | 2.0589 | 0.1641 | 4.23e-36 | - |


### cycling

n = 1705 cruces; accidentes = 251.5; converge: sí; k = 1.0572; log-verosimilitud = -621.2

| término | coeficiente | error | p-valor | exp(coef) |
|---|---|---|---|---|
| const | -4.0378 | 0.2045 | 8.38e-87 | 0.018 |
| ramas_4mas | 1.1583 | 0.1722 | 1.73e-11 | 3.184 |
| principal | 0.4881 | 0.2380 | 0.0402 | 1.629 |
| conexion | 0.4766 | 0.2387 | 0.0459 | 1.611 |
| calmada | -0.9965 | 0.3371 | 0.00311 | 0.369 |
| semaforo | 1.0538 | 0.1838 | 9.8e-09 | 2.869 |
| alpha | 1.0572 | 0.2649 | 6.58e-05 | - |


### pedestrian

n = 1705 cruces; accidentes = 220.0; converge: sí; k = 0.7923; log-verosimilitud = -607.9

| término | coeficiente | error | p-valor | exp(coef) |
|---|---|---|---|---|
| const | -3.8775 | 0.1870 | 1.6e-95 | 0.021 |
| ramas_4mas | 1.3010 | 0.1670 | 6.62e-15 | 3.673 |
| principal | 0.5373 | 0.2062 | 0.00918 | 1.711 |
| conexion | 0.3690 | 0.2327 | 0.113 | 1.446 |
| calmada | -0.4716 | 0.2720 | 0.0829 | 0.624 |
| semaforo | 0.3755 | 0.1681 | 0.0255 | 1.456 |
| alpha | 0.7923 | 0.2752 | 0.00399 | - |

