# Revisión unificada autorizada — 5 diciembre2026

La autorización literal se conserva en AUTORIZACION_UNIFICACION.txt. Esta revisión no cambia BR-G0/H1, los operadores/aceptación BR-CWS/ILS, DP, los cinco pesos, los tres epsilon, semillas101/202/303/404/505,100iteraciones,paciencia20 ni los presupuestos2400incluyendo inicialización. No se modifican tasas/estadística ni experimentos anteriores.

## Precisión
Presentación: EUR2decimales,metros2,segundos2,coordenadas7,H8,paquetes enteros. Cálculo interno sin redondeo individual. Equivalencia de certificados: identidad física/orden/caminos exacta, cantidades y estados discretos exactos; diferencias absolutas<=1e-8 en coste/H,<=1e-6metros/segundos de viaje y<=1e-7minutos de duración. Una variante numéricamente equivalente se vuelve a certificar y conserva sus propios valores, sin sustituir el objetivo por el de otra ejecución. Las restricciones de capacidad,duración y epsilon mantienen sus comprobaciones originales;el redondeo no concede factibilidad.

## Geometría
Reconocimiento de extremos por arista física:L en metros,T(L)=min(5,max(1,.01L)). Reconciliación de distancia total OSRM:d en metros,T(d)=min(5,max(1,.01d)). Conceptos separados. Se preservan distancia/duración/coste OSRM;el soporte H usa la partición de anotaciones, con recibo de discrepancia original. No se distribuye el residual ni se imputa H0.

AccessContext existente50m para las tres modalidades,con sus propias tasas/accesibilidad. Las particiones ya certificadas se preservan;solo se cambia el reconocimiento común de extremos y se compara cada resumen de frontera. En preparación nueva,subdivisión de intervalos físicos desconocidos en<=25m,sin crear nodos/conexiones ni cambiar arclength total. Solo se admiten las asociaciones compatibles que superan las reglas existentes. Sin reconstrucciones físicas especulativas.

OD estacionario solo entre puntos de servicio exactamente coincidentes. Conserva todas las entregas y servicios. DP y replay conservan el último camino con movimiento para exigir el giro real tras los OD0;un OD0no concede permiso de giro ni visita por sí mismo.

Se descartan caminos individualmente. Se permiten pares ODausentes;la puerta es un plan completo certificado,con prueba determinista de inserción agrupada si no existe algún tour individual. Este testigo no inicializa los optimizadores. Nunca se presenta su fracaso como inviabilidad universal.

## Preservación y equivalencia
Original:outputs/arc/scientific-final-20261205, runtimehomónimo,60comparaciones intactas. Revisión:outputs/arc/scientific-final-20261205-unified-r2. Reutilización solo tras igualdad de clientes/demanda,caminos,coeficientes,particiones y todos los resúmenes de visita bajo la política común. De lo contrario se recalculan solo referencias/ejecuciones afectadas. Resultados reutilizados conservan sus identidades y cachés originales,con prueba externa de equivalencia;no se atribuyen como descubrimientos nuevos.

B08/N50cliente30estaba aislado bajo50m;reserva oficial determinista con la ordenación previa,demanda del slot conservada y admisión conjunta de los tres modos antes de congelar. Clientes N20compartidos se mantienen. Adquisición limitada a ODincidentes al sustituto;el resto conserva sus caminos. Si se agota la reserva,solo se bloquea el ámbito afectado.

Cachés:datos físicos por identidad;certificados por dominio completo y evaluador;ningún RNG,incumbente,archivo o descubrimiento se transfiere entre búsquedas independientes. Hits consumen presupuesto idéntico. SQLitetransaccional+locks;sin controladores duplicados.


## Relevo r3 antes de referencias N50
El controlador r2se detuvo conservando su worker de preparación;no se habían iniciado nuevas optimizaciones. El cliente44de B10seguía aislado. La revisión r3aplica el mismo procedimiento determinista conjunto a44/B10y30/B08antes de referencias. Las fuentes científicas de los18dominios preparados N8/N20son idénticas entre r2/r3y sus entradas se reutilizan porSHA,sin repetir preparación ni búsquedas. Los50resultados r1equivalentes importados por r2se preservan de nuevo;los dos dominios B04cycling/walking tienen15/18resúmenes de frontera distintos frente a r1y no se presupone equivalencia global aunque el replay enfocado de30soluciones por dominio no haya cambiado visitas.

La revisión r3no introduce cortes uniformes de25m para activar excepciones de acceso corto. Usa las divisiones físicas y límites U2ya presentes en geometry_ledger;una subdivisión adicional necesitaría evidencia física concreta. Las aproximaciones siguen limitadas a50mcon trazabilidad. Se vincula además la caché del servicio base a imagen,perfil yPBFactuales,igual que los datasets ponderados,para evitar reutilización por mero puerto.
