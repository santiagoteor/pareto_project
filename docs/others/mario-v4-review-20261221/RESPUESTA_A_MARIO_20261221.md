# Respuesta a Mario — auditoría v4 / E1, 21 diciembre 2026

## Resultado ejecutivo

La base numérica del suplemento es compatible con los originales cotejados: **22 CSV**, incluidas selecciones por presupuesto, tablas por tamaño, comparación emparejada, coeficientes y validación. El cotejo usa valores completos y columnas comunes, normalizando solo nombres de variables traducidos. No es una validación independiente de cada transformación editorial ni de las nuevas tablas sin respaldo publicado.

Hay dos puntos que requieren ajustar la descripción antes del envío: **sí hay descartes de caminos de adquisición económica** y **el catálogo reutilizado contiene preferencias adicionales a las cuatro nominales**. No modifican automáticamente los resultados E1, pero impiden describir su dominio como si fuera toda la red o un catálogo íntegramente generado de nuevo con solo cuatro preferencias.

La DP tiene una justificación condicional de estados y dominancia; las pruebas sintéticas sobre cuatro kernels congelados concuerdan con enumeración. No se ha demostrado optimalidad global de la búsqueda ni exhaustividad vial. Véase `AUDITORIA_PROGRAMACION_DINAMICA.md`.

## Estado y preservación

- Referencia local inicial: `review/vehicles-supervisor-v2-20261209`, HEAD `6005e85aeafa257fe74c93fdb8e482003053c158`; su ref remota coincide al consultar GitHub. Rama de esta auditoría: `review/mario-v4-audit-20261221`, creada desde ese HEAD. La publicación posterior autorizada se registra en la entrega consolidada.
- Se preservaron 19 archivos E2/E3 ya staged, el cambio previo de `research-explorer/index.html` y los no versionados existentes. No se ha integrado otra rama ni modificado E1. La publicación posterior se limita a esta auditoría propia.
- Mario: `Mariosoto709/vehicles_suplemmentary`, árbol fijado `87fc03d8f4ec51b77f417345a40ab5a010844b4e`, main. El repositorio es **público** en esta consulta, frente a la descripción «privado» del documento. No se cambió su visibilidad. No hay licencia detectada en los metadatos ni LICENSE en el inventario; no se presume autorización general de reutilización.
- Fuentes recibidas: `D:\Descargas\Vehicles_Mario_Santiago.pdf` (20 páginas) y `D:\Descargas\Artículo Vehicles lo que falta revisar antes de enviar.pdf` (7 páginas). Se trataron como manuscrito/revisión aportados, no como autorización para cambiar título, autores, licencia o declaraciones.
- `PRESERVATION.json` registra los hashes de protección. El suplemento v2 y el manuscrito local no se han editado.

## Respuestas por petición

| Punto de Mario | Evidencia y resultado comprobable | Fuente exacta / limitación | Acción propuesta |
|---|---|---|---|
| 1. Archivos finales | Existen los tres ZIP solicitados y r3. Sus SHA-256 coinciden con la entrega original. r3 por sí solo no contiene los 135 resultados definitivos. | `exports/MARIO_TRANSFER.json`, `EXPORTS.json`; fuentes finales en `docs/scientific-final/source/FINAL_RESULTS_135.csv` e `analysis/INVENTARIO_DEFINITIVO.csv`. | Enviar los ZIP originales y el inventario final, no presentar r3 como respaldo completo. Transferencia física no realizada aquí. |
| 2. Descartes por H | Hay informes de la fase final para ocho N50: 1.242 descartes registrados en siete dominios y cero en B08/driving. N8/N20 conservan particiones previas: cero descartes nuevos no prueba cero históricos. B04/driving r7 carece de SUPPORT final. | `PATH_REJECTIONS_27.csv`, recibos SUPPORT y MANIFEST de cada fila. No se han inventado contadores faltantes. | Publicar la tabla con alcance y celdas no verificables. No dar un total exhaustivo de toda la historia de adquisición. |
| 2b. Caminos π=0 | Se identifican **al menos 274** descartes con etiqueta `economic_priority`, vinculada a alpha=0 en la configuración de adquisición. Hay 12 IDs rechazados sin correspondencia en las copias raw consultadas; no se les asignó preferencia. | `PATH_REJECTION_DETAILS.json`, `ECONOMIC_REJECTED_EXAMPLES.json`, `configs/arc-definitive.json`. Es etiqueta de adquisición, no método WS. | Explicar que la elegibilidad histórica puede excluir también caminos económicos. No afirmar que los conservados sean los más baratos de toda la red. |
| 3. Porcentaje sobre carril bici | No existe ese porcentaje en las selecciones al 5%. El respaldo disponible conserva caminos/longitudes y una covariable de presencia de infraestructura en corredores, que no equivale a distancia realmente circulada por carril bici. | `RESULTADOS_PRESUPUESTOS.csv`, catálogos y `MODEL_PARAMETERS.csv`. No se calculó un nuevo indicador. | Definir primero «sobre infraestructura» frente a «calle con infraestructura». Un cruce offline de geometrías/linaje y etiquetas podría estimar una métrica, sujeto a cobertura; requiere cálculo adicional. Mantener la explicación como hipótesis. |
| 4. Selección de clientes | Direcciones municipales numeradas, código/nombre de calle verificables, pertenencia administrativa unívoca, identidad postal y coordenada no ambigua. Muestreo SHA256/Fisher–Yates sin reemplazo, demanda sintética positiva. Hub procede del catálogo documentado, no de clustering. | `research/harmonized-instances/build_instances.py:build_data`, `src/instances/sampling.py`, `research/experiment/biobjective/extension_instances.py`. Las reservas y cambios finales se deben documentar también. | Usar el texto propuesto abajo; no decir que se muestrearon habitantes, clientes reales o todos los portales sin filtro. |
| 5. Máquina | Entorno validado: Python 3.12.2/Windows. Máquina observada hoy: HP 15-gw0xxx, Ryzen 5 3450U, 4 núcleos/8 hilos, 19.267.399.680 bytes RAM, Windows 11 Home Single Language 10.0.26300. | `docs/scientific-final/ENVIRONMENT_VALIDATION.json`, `CURRENT_MACHINE.json`. La observación actual no prueba por sí sola el hardware exacto usado en todas las corridas históricas. | Santiago debe confirmar continuidad de hardware/sistema antes de rellenar S8 como hecho histórico. No equiparar suma de tiempos a tiempo de calendario. |
| 6. Costes | Loader y helpers GLIMS fijados identificados. Catálogo local desglosa furgoneta .12+.07+.06=.25 €/km y bicicleta .02+.20+.20=.42; trabajo 12 €/h. No se localizó fuente externa en esos archivos/README inspeccionados. | `research/experiment/biobjective/regression.py:setup`, `resources/glims-dependency.json`; `E:/UPV/Proyectos/GLIMS/data/cost_parameters.csv`, solo lectura. Su etiqueta «validated» no acredita una calibración externa. | Declarar parámetros del escenario mientras los autores no aporten referencias de precios, fecha base y calibración. No atribuirlos a un convenio no localizado. |
| 7. Presupuesto | 2.400 planes por optimizador, incluida inicialización; A tiene uno y C dos independientes. Cinco pesos y tres ε estaban congelados antes de E1; hubo pilotos previos y comparación metodológica, no una prueba universal de suficiencia. | `CAMPAIGNS.md`, `docs/others/br-method-closure-20261204/PROTOCOL.md`, `INFORME_FINAL.md`, `docs/others/scientific-preparation-20261204/PROTOCOLO_COMPARACION_APLICADA.md`, configuraciones finales. | Describir diseño acotado y evidencia N8; no decir «sin pruebas previas» ni «cada estrategia recibe el mismo esfuerzo total». |
| 8. Explorer | Conserva código de selección A/B/C, WS/ε, cinco semillas, comprobaciones de identidad, referencias N8, líneas ε, capas separadas, zoom/exportación y reproductor con tours. Se retiraron vistas internas/cooperativas y conceptos antiguos. Todos los enlaces estáticos del HTML inspeccionado existen en el árbol remoto. | `remote/explorer/`, `EXPLORER_LINKS.json`. Auditoría estática; no se descargó toda la aplicación ni se validó su ejecución en navegador. | Revisión funcional en navegador antes de publicación; ver observaciones específicas abajo. No cambiar las dos webs en esta fase. |
| 9. Cifras | Los 22 CSV cotejados coinciden en filas y columnas comunes. El fichero de coeficientes traduce etiquetas, sin cambiar beta/se/p. Los 405 ε conservan 376 True y 29 False. | `TABLE_COMPARISON.json`, `READ_ONLY_SUMMARY.json`, `audit_tables.py`. Diferencias iniciales de emparejamiento eran fuentes distintas y traducciones; se corrigió el auditor, no los datos. | Se pueden enviar la tabla de cotejo y los scripts. La nueva Table S25 se reprodujo además mediante selección offline de los frentes E1: véase S25_CROSSCHECK.json y audit_s25.py. |
| 10. Código público | El repo de Mario contiene docs/data/figuras/JS, no la implementación Python de búsqueda, DP o modelos. Los paquetes fuente existen, pero no incluyen el respaldo histórico completo. | `REMOTE_INVENTORY.json`, `exports/MARIO_TRANSFER.json`. | Mantener pareto_project como fuente científica y Mario como suplemento editorial. Autores deben aprobar alcance/licencias antes de publicar código o paquetes. |
| 11–14. Título, autores, licencia, longitud | No son decisiones técnicas de esta auditoría. El título aprobado se conserva literalmente; no hay autorización para cambiarlo. | Manuscrito v4/documento de revisión/charter. | Decisión conjunta de los autores; no aplicada. |
| 15–19. CRediT, financiación, conflictos, IA, disponibilidad | Deben completarse con hechos y acuerdos de los autores. La visibilidad pública actual es comprobable; no existe DOI Zenodo verificado aquí. | Documento de Mario y metadatos remotos. | Preparar declaraciones tras confirmación humana; no inventar financiación, roles, conflictos o depósito. |
| 20–24. Edición y envío | La v4 integra interpretación por dominios y suplemento web S1–S10, no el PDF v2 S1–S9. El manuscrito v4 mantiene el alcance aplicado; la cita de tablas debe corresponder al nuevo índice. | PDF aportado, README remoto y docs S01–S10. 46 spans rojos extraídos en `V4_EDITORIAL_MARKS.json`; no son 46 tareas científicas distintas. | Mario puede completar redacción con estos datos. No actualizar automáticamente nuestro manuscrito o paquete Overleaf. |
| 25. Archetti/Speranza | Título, autores, revista, año, volumen, páginas y DOI de la v4 confirmados en fuente institucional y Crossref. | DOI 10.1007/s13675-014-0030-7; `BIBLIOGRAFIA_2025_2026.md`. | Puede conservarse; respalda contexto matheurístico, no demuestra nuestra DP. |

## Descartes almacenados: tabla utilizable con alcance explícito

| Dominio N50 | Caminos del recibo raw → usables | Descartes del recibo | Económicos identificados |
|---|---:|---:|---:|
| B10 driving | 3020 → 3004 | 16 | 0, correspondencia completa de los rechazados |
| B10 cycling | 6792 → 6175 | 617 | ≥160; 4 IDs pendientes |
| B10 walking | 3986 → 3870 | 116 | ≥14; 2 IDs pendientes |
| B04 driving | No hay recibo SUPPORT final r7 | No verificable | No verificable |
| B04 cycling | 5570 → 5481 | 89 | 13 |
| B04 walking | 3026 → 2996 | 30 | 2 |
| B08 driving | 3691 → 3691 | 0 | 0 en esta fase |
| B08 cycling | 6806 → 6587 | 219 | ≥24; 6 IDs pendientes |
| B08 walking | 5049 → 4894 | 155 | 61 |

Los 18 dominios N8/N20 figuran individualmente en el CSV: los recibos señalan conservación de particiones validadas, no un registro exhaustivo de todos sus descartes anteriores. Las sumas son caminos candidatos, no kilómetros recorridos por las soluciones. No se infiere que cada OD perdiera toda conexión o su alternativa de menor C. Un camino puede llevar varias etiquetas de adquisición; no se suman etiquetas como caminos distintos.

Los raw consultados conservan etiquetas `gamma_selector` y `guard_300` junto a las nominales. Su definición está en `configs/arc-definitive.json` y las preferencias archivadas, y demuestra reutilización de un pool ampliado. La valoración definitiva de E1 usa sus tasas congeladas, independientemente de la representación que adquirió un camino. Debe describirse esta procedencia antes de afirmar «hasta cuatro caminos generados para cada OD» como propiedad de todos los catálogos finales.

## Texto corto para selección de clientes

Delivery locations were sampled without replacement from numbered municipal postal addresses with an identifiable street, unambiguous neighborhood membership and a unique postal identity and coordinate. Sampling and synthetic positive parcel allocation were deterministic and independent of operating-cost or crash-involvement outcomes; documented eligibility replacements were applied consistently across modes before freezing the final instances.

Para N20/N50 la extensión original conserva N20 y añade 30 direcciones para N50, pero los cambios de elegibilidad posteriores pueden alterar esa relación: no afirmar anidamiento completo sin comparar las instancias finales. Las semillas 101/202/303/404/505 controlan optimización sobre instancias congeladas; no sustituyen las semillas de generación ni la referencia preliminar 42.

## Interpretación ciclista: limitación importante

La covariable SPF `carril_bici` indica presencia en un corredor. Su beta de cycling archivada es **+1.367821109639282**, no un efecto protector negativo. Es asociación de frecuencia condicionada a variables del modelo, sin denominador de exposición; tampoco demuestra que la infraestructura cause más siniestros. Por tanto no se puede justificar «C baja H porque usa más carriles bici y estos tienen menos accidentes» con ese coeficiente. La v4 ya plantea examinar el uso de infraestructura como trabajo futuro. Cualquier cálculo adicional debe separar instalación recorrida, contexto de la calle y soporte desconocido.

## Comparación v2 / v4 y tablas nuevas

La v4 cambia el estimando destacado: mediana de 27 medianas de diferencias emparejadas **4.1448915134913396 pp**, frente a la mediana de 135 pares **4.270355635687209 pp**. Ambos coinciden con el análisis secundario v2, son estimandos distintos. Intervalo bootstrap por dominios 2.0140636834162216–8.053169295461139 pp; 23 positivos/4 ceros; Wilcoxon condicional p=2.384185791015625e-7. No convertir la dependencia compartida entre barrios/modos en independencia poblacional demostrada.

El sobrecoste mediano de C al 5% es **0.8124353333333367 EUR / 2.15695027229712% respecto de A**, no necesariamente respecto de B. Se verificó en las selecciones originales. Las reducciones marginales B 5.95% y C 9.75% no se restan para obtener la mejora emparejada.

**Table S25 reproducida por lectura**: se seleccionaron alternativas de los frentes E1 archivados, sin nueva DP ni búsqueda. WS da 4.167568425839511 pp (135 pares), ε 4.351641206854228 pp (128 pares); con A común de menor coste se obtienen 3.9629794366215707 pp y 22/4/1 dominios, y con A de H mediana 5.218847792566304 pp y 23/4/0. Coinciden con los redondeos de Mario. Los presupuestos de 1% y 10% y sus recuentos también coinciden. En la referencia común se conserva el frente B de la semilla del A elegido, no se reoptimiza B. La receta y los desempates quedan en audit_s25.py; S25_CROSSCHECK.csv/JSON aportan respaldo que no estaba publicado en el remoto. Sigue siendo un análisis secundario post hoc, no una nueva ejecución ni prueba de independencia entre dominios.

En S4, «métodos dentro de A y C» debe leerse con precisión: A es la búsqueda económica; C contiene los dos optimizadores. La frase no debe sugerir que A tiene también tres búsquedas ε. Las alternativas físicas completas de B no son automáticamente frentes estrictos; el suplemento conserva correctamente esa advertencia.

## Explorer: alcance y comprobaciones pendientes

La adaptación elimina correctamente la capa cooperativa visible; quedan código/recursos cooperativos residuales y cadenas españolas en estados vacíos dentro de `route-explorer.js`. No prueban mezcla de resultados en el gráfico visible. Los controles exactos y de identidad siguen presentes. Los selectores y la lógica de reproducción no son byte-idénticos a nuestra versión porque se tradujeron/adaptaron: no se da por verificada equivalencia funcional solo por existir funciones del mismo nombre.

`application.js` remite antiguos anclajes `conceptos`/`metodo` a la sección de datos; se han retirado los conceptos interactivos, no es la misma regresión de anidamiento anterior. No falta contenido esencial para reproducir los resultados por ese retiro, pero se pierde el recurso pedagógico. El README recomienda servidor HTTP si el navegador restringe archivos locales. Antes de publicar: probar cero/un punto ε, cinco semillas combinadas, N8 exacto, rutas coincidentes, tours y reproducción repetida, y SVG/PNG. **NO VERIFICADO en navegador en esta auditoría**; no se editó ninguna web.

## Paquetes y respaldo

| ZIP original | Bytes | SHA-256 |
|---|---:|---|
| `exports/mario-project-source-20261208.zip` | 264959404 | `1deb366aad1f7d5e737daad6e4e046eff695ebb7e6ec7265ca9b6c514c09474d` |
| `exports/mario-final-prepared-inputs-20261208.zip` | 770604077 | `fc8eb0b1042dd9266d557a2a628304b2e900f13bdcfd2e760a71ef367f9415d3` |
| `exports/mario-glims-helpers-20261208.zip` | 14678 | `0a7d910463730e327ec1d16e305cb4d4d9b37add08139449e4b5a23d11fd922e` |

Se verificaron hashes contra `exports/MARIO_TRANSFER.json` y directorios centrales ZIP; no se extrajeron paquetes grandes ni se repitió un barrido CRC completo de todos sus payloads. Miembros: 1720/116/4 contando manifiestos. La entrega original registra 1719 fuentes y 115 miembros de inputs verificados. Su commit es `2ec5f48cfb33d018eb75cb48bbafa865e30c6ddb`, anterior a la v2 editorial: no afirmar que contiene el manuscrito v4.

La carpeta r3 contiene 6,069 archivos y 19,822,799,320 bytes (tamaño lógico; no espacio físico comprimido). Su inventario por categorías está en R3_DIRECTORY_INVENTORY.json. No se copió ni se calculó un hash recursivo nuevo.

El respaldo íntegro pendiente ya estaba documentado: **32 bases SQLite de certificados**, diarios históricos, snapshots y fuentes raw requieren transferencia aparte. El cuarto ZIP `reference-inputs-v1.zip` es una dependencia base, no un sustituto de los inputs finales. No se ha probado instalación ni reconstrucción en el ordenador de Mario.

## Reproducibilidad propuesta

1. Fijar commit de pareto_project y los manifiestos E1 como fuente de código/experimentos. Conservar los runtimes históricos por escenario, sin sustituirlos por main actual.
2. Fijar commit del suplemento de Mario como fuente editorial; documentar nombres traducidos y vinculación de tablas a archivos/hashes originales, además de la trazabilidad de las afirmaciones.
3. Compartir los paquetes existentes por un canal acordado y verificar hashes al recibir. Incorporar certificados/diarios necesarios solo tras decidir alcance y permisos; no duplicar todo E1 automáticamente en el suplemento.
4. Separar reproducción analítica desde tablas de la reproducción completa de adquisición/optimización. Esta auditoría solo efectuó lectura y tests sintéticos autorizados.
5. Revisar licencias OSM/municipales, GLIMS y permisos propios antes de publicar código o dar una licencia global. No se adoptó CC BY para todo el proyecto.

## Qué enviar ahora y qué falta

**Enviable ya:** este informe, auditoría DP, revisión bibliográfica y BibTeX propuesto, cotejo de 22 tablas, tabla de descartes con ausencias explícitas, selección de clientes, parámetros y hashes de los tres ZIP. Los archivos grandes siguen en su ubicación original, no se han subido.

**Cálculo/revisión adicional:** definición y medición de infraestructura ciclista; completar procedencias históricas de descartes si los autores consideran indispensable un total exhaustivo; revisión humana de los desempates y la receta reproducida de Table S25; prueba de navegador de la adaptación. No necesita nuevas optimizaciones para lo ya comprobado.

**Decisión humana:** hardware histórico, fuentes/precio base de costes, alcance/licencia de publicación de código, CRediT/financiación/conflictos/IA, correspondencia/autoría, aprobación del título vigente y versión final, repositorio/DOI y carta de envío. No atribuir a los 29 testigos externos los éxitos de las búsquedas ε originales.
## Alcance del paquete publicado

Los artefactos derivados propios están enumerados en el manifiesto de la entrega consolidada. Las referencias a remote/, extracción del PDF y marcas editoriales describen evidencia local no redistribuida; la guía explica sus dependencias. La publicación no incluye ni licencia de nuevo documentos de Mario, datos externos, ZIP grandes o bases SQLite.
