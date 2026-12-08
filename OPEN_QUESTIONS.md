# Cuestiones científicas pendientes para revisión

No cambian el diseño ni autorizan ejecuciones.

## 29 objetivos epsilon no recuperados

E1 alcanza376/405:135/135 N8,119/135 N20,122/135 N50. Los29fallos (16N20,13N50) están enumerados en docs/handoff-20261208/MISSED_EPSILON.csv con límites originales, seeds y fuentes. Existen testigos certificados admisibles del mismo dominio; por tanto, un frente epsilon vacío es un fallo de recuperación de búsqueda, no prueba de inviabilidad matemática. No incorporar esos testigos a los resultados originales.

E2 es un experimento separado: el piloto reprodujo E1 y mantuvo testigos sin demostrar mejoras nuevas; la auditoría distinguió archivo e incumbente/vecindad. E3 evalúa una construcción cooperativa desde un archivo heredado. Sus resultados y presupuestos no constituyen una reparación retrospectiva de E1. Revisar informes originales antes de adoptar inferencias comparativas.

## Esfuerzo A frente a C

A dispone de2.400planes completos y un objetivo económico; C incluye WS y epsilon con2.400unidades cada uno, repartidas en5y3subproblemas. Inicialización se contabiliza conforme al protocolo, aunque computacionalmente se construye una vez. No afirmar igualdad de esfuerzo ni superioridad algorítmica a partir de A/B/C. El análisis central es la flexibilidad de planificación, no una competición de metaheurísticas.

Un diagnóstico futuro con presupuesto conjunto comparable puede ser útil si se quiere aislar cuánto de la ventaja C depende del esfuerzo. Requiere aprobación y protocolo prospectivo que trate inicialización, cuotas, caches y tiempo físico por separado; no reducir ex post archivos para simular una ejecución nueva. No es requisito para conservar las comparaciones de planificación con su esfuerzo declarado.

## Semillas y robustez

Las cinco semillas son variación algorítmica en instancias fijas, no cinco muestras independientes de Barcelona. Más semillas reducirían incertidumbre Monte Carlo solo si la variación observada lo exige; no reparan tasas, cobertura o selección de instancias. Valorar intervalos y dispersión existentes antes de autorizar ampliación. No se proponen semillas adicionales automáticamente.

## Otros límites materiales

- H es una suma de distancias×tasas de corredor y visitas×tasas de intersección, con unidades y aproximaciones autorizadas; no probabilidad individual, efecto causal ni siniestros evitados. Mostrar desglose nodal/lineal y soporte.
- La referencia exacta N8 vale en el multigrafo adquirido y sus restricciones; no demuestra optimalidad sobre toda la red vial. N20/N50 siguen siendo aproximaciones heurísticas con referencias preliminares.
- Persisten independencia de validación estadística frente a variación de búsqueda, limitaciones de exposición y comparabilidad modal. No reajustar modelos para facilitar reproducción.
- La conectividad OSRM y aproximación de accesos no certifican acceso puerta a puerta ni circulación legal de cargobicicleta cargada; conservar interpretación condicionada.
- Preservar todos los resultados originales, incluida la pequeña diferencia numérica de C frente a B registrada en SUMMARY, sin redondearla para ocultarla.
- Transferencia de datos pesados, permisos de GLIMS y licencias; compilación editorial en otra máquina; revisión de autores/declaraciones y aprobación científica del manuscrito.

No se requiere abrir una nueva fase algorítmica para cerrar documentación. Cualquier ensayo nuevo debe separarse de E1 y aprobarse expresamente.

## Convención numérica y archivo B

La auditoría de transferencia detectó21portfolios B con263vectores dominados bajo la tolerancia1e-9 (242también con comparación estricta de objetivos finales). El mecanismo combina DP exacta en floats y archivo/materialización; la atribución individual no se ha probado repitiendo DP. No se cambiaron cifras ni archivos. Acordar cómo presentar el subconjunto no dominado sin confundirlo con todos los recorridos certificados. Los frentes C/WS/epsilon pasan la comprobación; los17CSV publicados se reproducen íntegramente. Detalles en VALIDATION_REPORT.md y B_NUMERICAL_ARCHIVE_FINDINGS.json.
