# Consolidaci?n del Research Explorer ? 7 diciembre 2026

## Preservaci?n y alcance

Referencia: versi?n instalada g aprobada, incluidos sus cambios locales. Antes de editar se archiv? el ?rbol completo con SHA256 verificados contra cada miembro del ZIP:

`E:\UPV\Proyectos\Vehicles\research-explorer-history\approved-g-20261207T102531\approved-g.zip`

El MANIFEST.json adyacente conserva la identidad Git original y los archivos no confirmados. Es una copia local, no una copia remota. `tests/approved-source.json` permite verificar los datos exportados, geometr?as, estad?sticas y reproductor aprobados; tambi?n protege el cuerpo de las funciones gr?ficas y estad?sticas de g. Las diferencias del reproductor respecto a Git previo corresponden a g instalado: esta consolidaci?n no las reescribe.

## Una aplicaci?n y sus fuentes

`index.html` ofrece seis ?reas con navegaci?n com?n: estudio, datos/metodolog?a, explorador, an?lisis, validaci?n/fuentes y archivo. `application.template.html`, `application.css` y `application.js` son la fuente can?nica. `final.html` es una redirecci?n compatible. El generador conserva los m?dulos cient?ficos originales mediante `template.html` ? `methodology.html` y `archivo-experimental.html`, integrados con `embedded-page.js` bajo la misma navegaci?n. Las secciones originales siguen disponibles: problema, Barcelona, SPF/EB, H combinado, metodolog?a, aprendizaje, validaci?n, Pareto y biblioteca. Los registros hist?ricos se mantienen identificados como tales; no se fusionan sus resultados con la campa?a actual.

Se conservan controles, ABC, WS/?, no dominadas, referencia escalonada, cinco semillas, boxplots, presupuesto, glosario, exportaciones y datos reales. El reproductor conserva calles, l?mites oficiales, rutas, tours individuales, selecci?n, foco territorial/completo y reproducci?n repetida. Mantiene como m?ximo tres representantes deduplicados y dibuja la alternativa inspeccionada.

Los recursos usan hashes de contenido generados, no revisiones manuales a?g. La cach? del consumidor mantiene un ?nico fragmento de escenario/semilla y elimina los scripts din?micos ya cargados. No se carga el cat?logo entero de geometr?as al inicio. Cada fragmento conserva su contenido cient?fico completo; no se ha cambiado el formato de datos.

`final-app.js`, `final-template.html`, README_NUEVA_WEB y pruebas particulares de parches se retiraron del flujo y se conservaron en `retired/` junto a la copia anterior. No se borr? evidencia cient?fica ?nica. Las fuentes y pruebas activas est?n en esta carpeta y `scripts/check_final_explorer.py` delega en la nueva comprobaci?n de navegador.

## Validaci?n

- Cinco pruebas de preservaci?n, navegaci?n/recursos e idempotencia; dos pruebas existentes de generaci?n: **7/7 correctas**.
- Chrome real: **29 comprobaciones correctas**, consola y recursos instrumentados sin errores detectados.
- Nueve combinaciones cubren todos los tama?os, barrios y modos; semillas individuales y conjunta, WS/?/ND/ABC, mapas y l?mites, tours, repetici?n y referencia escalonada.
- Navegaci?n cient?fica y archivo; apertura HTTP y directa `file://`, incluida metodolog?a integrada.
- Sin desbordamiento horizontal de p?gina a 1366?768, 1920?1080 y 390?844; navegaci?n m?vil desplazable.
- Capturas inspeccionadas: `qa/consolidation/after-1366.png`, `after-390.png`, `after-map.png`; tambi?n se conserva 1920 y las capturas anteriores.

No se afirma revisi?n manual exhaustiva de las 135 comparaciones ni de cada control hist?rico. Los enlaces locales de recursos se verifican; enlaces externos y cada ancla hist?rica no se recorrieron exhaustivamente. No se ejecutaron experimentos, ajuste estad?stico, OSRM ni exportadores cient?ficos.

## Medici?n antes/despu?s

Milisegundos, una sesi?n por medici?n, perfil Chrome limpio y cach? del sistema de archivos caliente. Comparaci?n descriptiva, no benchmark estad?stico; las diferencias no justifican una afirmaci?n general de aceleraci?n.

| Operaci?n | g antes (ms) | Consolidada (ms) |
|---|---:|---:|
| initial  | 2144.0 | 1892.8 |
| scenario N8-B04-walking-303 | 171.2 | 197.4 |
| scenario N50-B08-cycling-101 | 415.6 | 373.8 |
| scenario N20-B10-driving-101 | 132.6 | 165.6 |
| seed  | 174.6 | 162.8 |
| point_selection  | 105.1 | 76.6 |
| map_render  | 34.2 | 25.0 |

En la misma secuencia comparable: heap V8 antes **39,504,168 bytes**, despu?s **39,259,044 bytes**; recursos transferidos antes **2,832,439 bytes**, despu?s **2,837,891 bytes**. Son heap JavaScript y transferencias, no memoria total del proceso ni disco del proyecto.

Tras pruebas adicionales de rutas voluminosas y apertura de m?dulos hist?ricos: heap **515,323,856 bytes**, tras GC diagn?stico **342,612,764 bytes**. Esta carga es distinta y no se compara con el antes. Los m?dulos cient?ficos se cargan bajo demanda y conservan sus datos completos; su memoria sigue siendo una limitaci?n. No se fuerza GC en la aplicaci?n. Resultados exactos y condiciones: `qa/consolidation/before.json` y `after.json`.

## Instalaci?n, revisi?n y publicaci?n

Abrir `E:\UPV\Proyectos\Vehicles\pareto_project\research-explorer\index.html`. Conservar la carpeta completa. Comandos de generaci?n editorial, pruebas y servidor opcional: README.md. No requiere dependencias web nuevas ni backend. Compatible con edici?n HTML/CSS/JavaScript ordinaria por otros asistentes. No hay despliegue p?blico realizado.

Rama de revisi?n: `santiago/explorer-consolidation-20261207`; commit y push limitados al Explorer y su verificador. No se fusiona main. `.editorconfig` ajeno a esta tarea permanece sin modificar ni incluir. Modelos, tasas, optimizaci?n, resultados, manuscrito y procesos cient?ficos quedan fuera del cambio.
