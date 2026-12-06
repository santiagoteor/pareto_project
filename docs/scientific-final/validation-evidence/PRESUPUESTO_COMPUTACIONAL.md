# Presupuesto y cachés

Charge union of complete plans queried by three initialization guides once to each method. Divide remaining ceiling evenly over5weights or3epsilon, remainder in original query order. Each search starts with initialization identities precharged; repeated queries within a search are free of distinct-plan charge. Repeats between independent subproblems consume that subproblem allowance again. Report global unique union separately; true method distinct count never exceeds2400. Hits and misses use identical accounting. If initialization exhausts2400, no unseen plan can be evaluated.

Preliminares: Common approved initialization seed42; separate alpha0 andalpha1 BR-G0 jobs, each total ceiling2400 including all initialization plans; same100/patience20/candidate12

La inicialización mantiene las tres guías validadas; se impide superar2400planes globalmente distintos durante ella. Sus tres guías comparten solo etiquetas DP exactas y contabilización, como antes. Los optimizadores posteriores reciben únicamente las soluciones iniciales certificadas y las identidades de planes ya cargadas al presupuesto, no resultados DP ni descubrimientos posteriores. Cada subproblema recibe su cuota predeclarada independiente; no recupera cuota por tener cache hits.

Orden:dominios,N8exactos,N20/N50preliminares42,umbrales congelados,N8/N20/N50;por celda semillas101/202/303/404/505;por semilla pool,A,B,Cponderada,Cepsilon. W antes de epsilon implica certificados más calientes para epsilon; reportar ese orden y separar tiempo DP/certificado/recuperación. No comparar sus tiempos como si tuvieran igual caché fría.

No persistir DP entre semillas/estrategias/tamaños en esta entrega: mantener el mecanismo oficial es preferible a añadir un serializador de etiquetas/estados no validado. Los certificados sí pueden reutilizarse bajo una identidad científica que excluye únicamente seed, alfa, epsilon y presupuesto de búsqueda. El ámbito de cada caché no permite importar incumbentes ni enumerar soluciones ajenas para inicializar.

## Coincidencias verificadas durante la preparación

Comprobación de las 27 instancias registradas, por identidad de dirección y coordenadas: en B10, B04 y B08, N8/N20 y N8/N50 comparten 0 clientes; los 20 clientes de N20 están incluidos en N50. Esto no autoriza a compartir DP ni certificados entre tamaños: cambian la instancia completa y los índices de paradas.

En los 18 catálogos ya preparados N8/N20, la comparación de geometría completa, nodos OSM, distancia, duración y modalidad encuentra 0 caminos OD completos idénticos para cada barrio–modalidad. No significa que no compartan segmentos físicos; estos permanecen reutilizables bajo sus claves propias. La comparación completa con los cuerpos físicos N50 la realizará CACHE_AUDIT.json al acabar los intentos de preparación.

Estado provisional: preparación N50 en curso, con fallos aislados por reconciliación de distancia, soporte de servicio o puntos coincidentes. No se han relajado las reglas para aumentar la cobertura. Los errores concretos y sus logs constan en BLOQUEOS_PREPARACION.json y PROGRESS.json. Los resultados estadísticos de la campaña todavía no están disponibles en esta comprobación.
