# Integraci?n final de la implementaci?n aprobada

## Estado y alcance

El investigador adopta BR-G0 geom?trica, H1, inicializaci?n com?n prospectiva, DP biobjetivo y optimizadores ponderado/epsilon activos e independientes. Se ha preparado su implementaci?n can?nica en la rama santiago/final-integration-20261204. No se ha ejecutado ninguna campa?a cient?fica nueva. Los 11casos/264trabajos anteriores, snapshots, instancias, tasas y cat?logos permanecen intactos. Las b?squedas sint?ticas de regresi?n no son nuevos resultados cient?ficos.

## Arquitectura oficial

Ver docs/OFFICIAL_ROUTING.md y CHECKS.md. `run.py official` llama a experiments.official_routing; src/arc_routing contiene b?squeda, inicializaci?n, DP, certificaci?n y almac?n. La entrada no depende de docs/others ni snapshots experimentales. Consume seis entradas preparadas expl?citas por caso con SHA256 y reglas/?ndice congelados, no frentes anteriores. Las configuraciones de ejemplo A/B/C mantienen sus umbrales, semillas prospectivas, endpoint espec?fico, presupuestos y costes originales. Cada escalarizaci?n recibe el mismo pool certificado y un motor DP/archivo nuevo; no recibe planes descubiertos posteriormente por otra b?squeda.

La certificaci?n conserva el replay para cada nueva soluci?n final de trabajo, incluso si otro m?todo podr?a dominarla. No se ha demostrado que aplazarla hasta el frente conjunto sea equivalente para detectar errores; esa opci?n NO se adopta. La factibilidad f?sica y la admisibilidad epsilon permanecen diferenciadas.

## Inventario

- Incorporado: H1 y soporte de pool previamente validados; inicializaci?n de tres gu?as extra?da al m?dulo oficial; consumidor, configuraciones, empaquetado y tests de recuperaci?n.
- Duplicidades eliminadas: validate_rows, certify y annotate tienen una ?nica definici?n en src. Los experimentos anteriores importan alias; su AST can?nico coincide con el runtime r2 (FUNCTION_EQUIVALENCE.json).
- Nuevas salidas: una copia SQLite de cada soluci?n f?sica y certificado, referencias ordenadas por trabajo, registros completos F(S), historias y frentes compactos. La consolidaci?n lee cada manifiesto una vez; el almacenamiento masivo no se vuelve a leer para cada m?todo. La exportaci?n expandida sigue disponible con --export.
- Conservado como hist?rico: pilotos, BR-T0/V1?V3, comparaci?n br_method_closure, comandos previos, configuraciones, todos los resultados y snapshots. No se borran archivos ?nicos para aparentar limpieza. No son rutas oficiales de producci?n. Los cambios locales previos del Explorer y .editorconfig se excluyen del commit de esta tarea.
- Estad?stica/espacio: ning?n cambio en rates/, reglas espaciales, datos ni GLIMS. main remoto b4fba0b ya incorpora PR11/12/13/15. PR14 y PR16 siguen abiertos seg?n API y sus commits son ancestros de la integraci?n actual. No se han detectado ramas estad?sticas remotas con commits pendientes respecto al HEAD recuperado. La rama de presentaci?n contiene un commit equivalente por patch-id, y se conserva.

## Comprobaciones y l?mites de independencia

CHECKS.md detalla entregas, carga, duraci?n/preparaci?n/servicio, OD/giros, C y H. DP verifica recursos/estados, BR filtra candidatos y acepta con la preferencia del subproblema, y el replay vuelve a componer f?sicamente. El replay comparte datos y funci?n econ?mica: no es una validaci?n estad?stica externa ni prueba de legalidad global.

La clave de reutilizaci?n contiene el plan y cada orden/camino f?sico, no solamente C/H. El dominio incluye cat?logo, instancia, partici?n, tasas completas, reglas, res?menes/endpoint de visitas, fuentes de c?digo/certificador y funci?n econ?mica. Se rechazan claims inconsistentes de recursos/objetivos o desacuerdo entre plan, tours y caminos aplanados. Los certificados de lotes tienen cotas m?ximas de error de lote, sin atribuirles mediciones individuales inventadas.

## Validaci?n efectuada

- 40regresiones enfocadas aprobadas: H1, selecci?n/independencia del pool, equivalencia con el procedimiento manual validado, DP/episodios, archivo, certificados, JSON/exportaci?n, cierre/reapertura de SQLite, dos y m?s trabajos consecutivos, interrupci?n entre trabajos y en un lote, reanudaci?n sin repetir completados y rechazo de identidades distintas.
- Dominio B cargado y hash original verificado por CLI oficial sin optimizaci?n; A y C se verifican mediante carga enfocada/replay (estado final de A en PROGRESS.json).
- Replays reales acotados B y C: hasta40filas por tres trabajos existentes; igualdad exacta de las filas reconstruidas, frentes de muestra y mejor coste de cada epsilon; reapertura sin nuevo replay. No constituyen reejecuci?n completa de las 264optimizaciones ni una demostraci?n emp?rica de todos los futuros frentes.
- El fingerprint hist?rico usa repr de mapas: se conserva PYTHONHASHSEED=101 de los controladores originales. El primer intento con hash aleatorio fue rechazado correctamente; no se sustituy? el fingerprint para hacerlo pasar.
- El paquete contiene17archivos preparados/configuraciones con hashes verificados. No incluye resultados de optimizaci?n. Se complementa con los recursos versionados originales. No se ha repetido una instalaci?n Linux ni un clon limpio completo en otra m?quina; se documentan sus pasos y dependencias.

## Rendimiento medido y estimaciones

El C anterior midi?2184,56s de certificaci?n de trabajos y171,25s del pool sobre3582,78s totales:65,8% contando ambos. Las36585certificaciones repetidas/99347filas repetidas son recuentos, no porcentajes autom?ticamente ahorrables de tiempo.

Benchmark final acotado: cuarenta recorridos C reales solicitados tres veces (120apariciones,80reutilizaciones), carga de reutilizaci?n expl?cita y NO tres b?squedas nuevas:

| Magnitud | Replay/escritura anterior | Almac?n y referencias |
|---|---:|---:|
| Tiempo total observado | 3.738s | 1.753s |
| Bytes de salida, incluida SQLite | 3380880 | 870828 |

Reducci?n observada en esa carga: 53.1% tiempo y 74.2% almacenamiento. RSS m?ximo del proceso: 825.3MiB, incluyendo la carga de contexto; no se midi? una reducci?n aislada de memoria. El buffer de replay nuevo se limita a64filas, pero el pool y el archivo del optimizador conservan la memoria requerida por el m?todo aprobado.

El primer prototipo por fila result? m?s lento en muestras sin repeticiones; BENCHMARK-B/C.json y validate_storage.py conservan esa evidencia. Se sustituy? por lotes de hasta64, evitando recalcular la preparaci?n del validador para cada fila. Sus mediciones iniciales no se presentan como prestaciones finales. No hay un ahorro final medido de la campa?a C completa ni de una carga ?ntegramente ?nica; SQLite/claims pueden a?adir overhead cuando no hay reutilizaci?n. No se promete aceleraci?n universal. El benchmark de reutilizaci?n antecede a las dos comprobaciones adicionales de consistencia plan/tours/caminos; estas pasan regresi?n pero su coste separado no se ha medido.

## Recuperaci?n y reproducibilidad

Lotes SQLite FULL confirmados conservan certificados aunque el trabajo quede interrumpido. Un manifiesto completo se escribe at?micamente despu?s de certificar; sin ?l se repite solo esa b?squeda con la misma semilla, reutilizando certificados f?sicos v?lidos, no su trayectoria. Se comprueba dominio antes de omitir COMPLETE. La consolidaci?n de manifiestos es repetible y no crea descubrimientos ni cambia la dominancia. No se han importado resultados hist?ricos como nuevas soluciones.

Comandos exactos y clon limpio: docs/OFFICIAL_ROUTING.md. ZIP local: docs/others/final-integration-20261204/official-prepared-inputs.zip; hashes: PACKAGE_VALIDATION.json. El paquete base adicional est? identificado en resources/reference-inputs.json. OSRM no es necesario para los dominios ya adquiridos.

## Integraci?n GitHub y pendientes

La API de GitHub rechaz? crear el PR con HTTP403, Resource not accessible by integration. No se intenta eludir permisos ni protecciones. Se preparar?n commits y push ordinario de la rama; si el bloqueo persiste, el investigador debe crear/revisar/fusionar desde:
https://github.com/santiagoteor/pareto_project/compare/main...santiago/final-integration-20261204

La lista exacta de commits, main remoto y estado del push se registra en INTEGRATION.json. No se borran ramas ?nicas, de colaboradores o asociadas a worktrees/cambios locales. Las ramas reproducibles se mantienen hasta completar revisi?n/integraci?n. No hay autorizaci?n para campa?a definitiva, N50 ni comparaci?n aplicada A/B/C; esa es la siguiente decisi?n cient?fica, no una tarea lanzada por esta consolidaci?n.


## Estado de entrega

C?digo y documentaci?n publicados en origin/santiago/final-integration-20261204. Commits de implementaci?n18e6f69 y de documentaci?nfa15c59, m?s la correcci?n validada de preservaci?n de diarios interrumpidos identificada en INTEGRATION.json. La creaci?n del PR por la integraci?n sigue bloqueada por HTTP403; main remoto permanece b4fba0b. No se ha fusionado ni eliminado ninguna rama.

Acci?n humana concreta: abrir https://github.com/santiagoteor/pareto_project/pull/new/santiago/final-integration-20261204, seleccionar base main, pegar PR_BODY.md, completar revisi?n/protecciones y fusionar normalmente. Confirmar despu?s que los commits de PR14/16 son ancestros de main y cerrar los PR redundantes solo si GitHub no los reconoce autom?ticamente. No usar force push ni bypass.

Una regresi?n adicional conserva un diario de intento incompleto bajo nombre interrupted antes de reiniciar solo ese trabajo; los dos tests afectados pasan. No se han lanzado nuevas b?squedas cient?ficas. Los cambios locales del Explorer y .editorconfig permanecen sin stage ni commit.
