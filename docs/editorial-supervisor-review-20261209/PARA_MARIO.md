# Entrega para revisión de Mario — 9 diciembre 2026

## Leer primero
`paper/vehicles/main-supervisor-review.pdf` (12 páginas), en la rama `review/vehicles-supervisor-20261209`.
Ruta local: `E:/UPV/Proyectos/Vehicles/pareto_project/paper/vehicles/main-supervisor-review.pdf`.
Fuentes: `paper/vehicles/`. Detalle editorial: `docs/editorial-supervisor-review-20261209/REVISION.md`.

## Contribución y resultados
El artículo integra información histórica de siniestralidad en la planificación biobjetivo de última milla mediante datos abiertos de Barcelona. Compara A, planificación económica; B, optimización de caminos conservando exactamente agrupación y orden de A; y C, planificación integrada de agrupaciones, órdenes y caminos. La contribución es aplicada, no una nueva metaheurística.

27 dominios y 135 comparaciones A/B/C. Al 5 % de sobrecoste permitido, las reducciones medianas de H son 5,95 % para B y 9,75 % para C. La mejora adicional emparejada C–B es 4,27 puntos porcentuales; no se obtiene restando las medianas marginales. Las nueve referencias N8 son exactas dentro del multigrafo adquirido y las 18 N20/N50 son preliminares. Las búsquedas originales alcanzaron 376/405 objetivos ε; los testigos externos no convierten los otros 29 en éxitos originales.

## Qué conviene revisar
- Claridad de la contribución y de la pregunta científica.
- Solidez de la discusión y lectura de los contrastes A/B/C y por tamaño.
- Suficiencia y pertinencia de los antecedentes.
- Definición, unidades e interpretación de H; distinción entre OSRM, optimización y evaluación histórica.
- Presentación de resultados, tablas y figuras; distinción entre archivos físicos completos y frentes estrictamente no dominados.

## Pendiente
Integrar el suplemento ampliado definitivo; confirmar las referencias S2–S9/Figura S1 y los archivos correspondientes; retirar `(provisional)`. La numeración se comprobó en el PDF ampliado local, pero no se adoptó como paquete definitivo. Revisar las advertencias de `REVISION.md` y realizar la aprobación científica final antes del envío.

## Interpretación
H es un indicador de participación histórica asociado a los itinerarios, no una probabilidad individual de accidente ni una reducción causal de accidentes. Las diferencias entre barrios, tamaños y modos describen las instancias estudiadas; no demuestran causalidad ni una clasificación de modalidades por seguridad. Las cinco semillas representan variación de búsqueda sobre instancias fijas.

Resultados sellados, objetivos, tasas, presupuestos y semillas permanecen intactos. Publicar esta rama no implica aprobación científica ni fusión con main.
