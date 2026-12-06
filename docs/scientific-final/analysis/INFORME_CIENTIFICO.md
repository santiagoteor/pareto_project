# Informe científico: campaña definitiva

Se analizan 27 dominios y 135 comparaciones emparejadas, con cinco semillas por escenario. Se conservan todos los resultados originales.

## Formulación e interpretación

H = sum(d_e * lambda_e) + sum(n_j * rho_j). Los coeficientes modales anuales SPF–EB se aplican a distancias de corredores y episodios de visita a intersecciones físicas. C se expresa en EUR. H es un índice aditivo de involucración histórica anual asociada al recorrido; no una probabilidad individual ni una predicción de accidentes evitados.

A fija una planificación económica; B conserva exactamente sus agrupaciones y órdenes y selecciona caminos; C permite modificar planes y caminos. La inclusión matemática de dominios no garantiza que la búsqueda heurística C recupere todas las alternativas B. No se incorporan retrospectivamente alternativas B a C.

## Resultados presupuestarios

Se han producido 1080 filas: 135 casos × cuatro presupuestos × dos estrategias. Hay 1074 selecciones admisibles. Los valores ausentes permanecen vacíos; no se interpolan soluciones.
- Presupuesto +0%, B: 135/135 admisibles; mediana descriptiva de reducción relativa H 0.00%. Mediana agregada de diferencias emparejadas normalizadas, no clasificación de modos o barrios.
- Presupuesto +0%, C: 129/135 admisibles; mediana descriptiva de reducción relativa H 0.00%. Mediana agregada de diferencias emparejadas normalizadas, no clasificación de modos o barrios.
- Presupuesto +1%, B: 135/135 admisibles; mediana descriptiva de reducción relativa H 5.33%. Mediana agregada de diferencias emparejadas normalizadas, no clasificación de modos o barrios.
- Presupuesto +1%, C: 135/135 admisibles; mediana descriptiva de reducción relativa H 7.51%. Mediana agregada de diferencias emparejadas normalizadas, no clasificación de modos o barrios.
- Presupuesto +5%, B: 135/135 admisibles; mediana descriptiva de reducción relativa H 5.95%. Mediana agregada de diferencias emparejadas normalizadas, no clasificación de modos o barrios.
- Presupuesto +5%, C: 135/135 admisibles; mediana descriptiva de reducción relativa H 9.75%. Mediana agregada de diferencias emparejadas normalizadas, no clasificación de modos o barrios.
- Presupuesto +10%, B: 135/135 admisibles; mediana descriptiva de reducción relativa H 5.95%. Mediana agregada de diferencias emparejadas normalizadas, no clasificación de modos o barrios.
- Presupuesto +10%, C: 135/135 admisibles; mediana descriptiva de reducción relativa H 9.75%. Mediana agregada de diferencias emparejadas normalizadas, no clasificación de modos o barrios.

## Referencias exactas y variabilidad

Recuperación completa N8 por método (45 vistas caso–semilla cada uno): ponderada 45/45; epsilon 5/45; unión C 45/45. La unión no es un tercer optimizador independiente; los tres subproblemas epsilon no garantizan cubrir todo el frente global. Exactitud restringida al multigrafo adquirido. N20/N50 usan referencias preliminares, no óptimos.

El déficit bruto máximo de C frente a B es 1.58020441177e-09 unidades H (un caso supera 1e-9): diferencia numérica diminuta, no evidencia de una pérdida sustantiva. Se conserva sin modificar valores. Las cinco semillas miden variabilidad algorítmica, no cinco muestras urbanas independientes.

## Esfuerzo computacional

Suma de wall_seconds sellados por caso/semilla: 10.50 horas. No es tiempo calendario ni incluye necesariamente carga, adquisición y preparación. DP_seconds_nested está incluido en búsqueda: no debe sumarse dos veces. Picos RSS pueden ser acumulados por proceso.

## Procedencia y límites

Las fuentes completas y SHA256 figuran en SOURCE_MANIFEST.json. El análisis carga exportaciones de reporte y verifica su concordancia con frentes sellados. La auditoría de 474.088 referencias de certificados no cuenta soluciones únicas ni equivale a repetir toda la certificación geométrica.

Pendiente para publicación: documentar parámetros SPF–EB completos desde la entrega estadística; revisión de unidades por coautores; derechos de redistribución; disponibilidad externa de datos pesados; figuras cartográficas completas y revisión del manuscrito. No se ha realizado validación Linux ni reproducción por un investigador independiente.
