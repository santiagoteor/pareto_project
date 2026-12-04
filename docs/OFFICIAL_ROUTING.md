# Implementaci?n oficial de rutas biobjetivo ? 4 diciembre 2026

DEC-077 adopta BR-G0 geom?trica, H1 corregido, inicializaci?n com?n prospectiva mediante coste/H/compromiso, DP biobjetivo y b?squedas ponderada/epsilon independientes. No hay Split, giant tours, NSGA-II, guiado adaptativo ni intercambio posterior de incumbentes. Esta consolidaci?n no autoriza ejecutar la campa?a definitiva.

## C?digo y ejecuci?n

- `src/arc_routing/certified_search.py`: BR-CWS/ILS existente; H1 conserva 6 guiados+2 aleatorios de los 8 locales, adem?s de 4 reconstrucciones.
- `src/arc_routing/initialization.py`: mismo procedimiento validado de tres preoptimizaciones BR-G0/DP (alpha 0/.5/1); no selecci?n retrospectiva. Se carga su coste completo.
- `src/arc_routing/combined_history.py`, `path_dp.py`, `dp_search.py`: DP, episodios y aceptaci?n existentes sin cambios.
- `src/arc_routing/certification.py`: ?nica definici?n can?nica de replay f?sico/anotaci?n. Los m?dulos hist?ricos importan alias compatibles.
- `src/arc_routing/certified_store.py`: almacenamiento SQLite ?nico por dominio y ejecuci?n, con recorridos/certificados y apariciones compactas. Las coincidencias de C/H NO identifican recorridos.
- `experiments/official_routing.py`: consumidor oficial, sin importaci?n de snapshots, optimizaciones anteriores ni docs/others. Consume ?nicamente entradas preparadas expl?citas con hashes. Los motores DP son nuevos para cada escalarizaci?n. Solo el pool de partida es com?n; sus tres gu?as reutilizan etiquetas exactas como en el procedimiento validado.

```powershell
python -B run.py official --config configs/official-routing-B.json --run-id MI-ID-EXPLICITO --seed 101 --validate-only
# Solo cuando se autorice una ejecuci?n cient?fica nueva:
python -B run.py official --config configs/official-routing-B.json --run-id MI-ID-EXPLICITO --seed 101
# Reanudaci?n: exactamente el mismo comando, configuraci?n, c?digo y run-id.
# Exportaci?n completa opcional (duplica datos solo como producto de intercambio):
python -B run.py official --config configs/official-routing-B.json --run-id MI-ID-EXPLICITO --seed 101 --export
```

A/B/C son dominios preparados de contraste, no nuevos barrios. Los ejemplos configuran 100 iteraciones, paciencia20, 12 candidatos, cinco pesos y tres epsilon congelados, 480/800 planes por subproblema, semillas101/202/303/404/505. No se han ejecutado esas configuraciones oficiales como campa?a. Preservan el seed de generaci?n separado y el endpoint adaptive aprobado solo para A. El consumidor arranca autom?ticamente con PYTHONHASHSEED=101 para respetar el fingerprint repr del ?ndice hist?rico. No se relaja ese hash.

## Salidas y recuperaci?n

`outputs/arc/official/{run-id}/{case}/{seed}/`: IDENTITY.json, resolved-config.json, initialization.json, solutions.sqlite, jobs/ (referencias ordenadas, historia y m?tricas), plan-fronts/, pool-journals/, method-fronts/, epsilon_best.json, front.json, PROGRESS.json, COMPLETE.json.

Cada soluci?n se identifica por plan, agrupaci?n, orden de tours y secuencias efectivas de caminos. Cambiar objetivos/recursos con la misma identidad produce error. El dominio incluye entradas, tasas completas, partici?n, res?menes de visita, reglas, fuente econ?mica, certificador, configuraci?n y fuentes can?nicas. Cambiar el c?digo impide continuar un run existente; se necesita otro run-id. No hay migraci?n silenciosa.

SQLite FULL/commit por hasta64 filas y manifiestos at?micos permiten conservar certificados previos a una interrupci?n; un trabajo incompleto vuelve a buscar desde su seed original, no desde un checkpoint inventado. Un lock impide dos consumidores del mismo caso. COMPLETE no se sobrescribe y se verifica la identidad antes de omitirlo. La consolidaci?n lee cada manifiesto una vez; no vuelve a parsear archivos de geometr?a por m?todo. La exportaci?n expandida es deliberadamente opcional.

## Clon limpio y recursos

```powershell
git clone https://github.com/santiagoteor/pareto_project.git
cd pareto_project
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B scripts/prepare_resources.py --archive E:\TRANSFER\reference-inputs-v1.zip
# Extraer official-prepared-inputs.zip en la ra?z y comprobar OFFICIAL_INPUT_MANIFEST.json.
.\.venv\Scripts\python.exe -B run.py official --config configs/official-routing-B.json --run-id comprobacion --seed 101 --validate-only
```

El clon contiene c?digo/configuraciones, NO grandes entradas privadas ni resultados. El ZIP de recursos original conserva soporte U2 y dependencias versionadas GLIMS; el paquete adicional lleva solamente los seis archivos preparados por caso y sus configuraciones, nunca frentes/checkpoints. Las rutas pueden conservar nombres de outputs antiguos porque son ubicaciones de entradas inmutables: no se lee ning?n resultado de b?squeda en esas carpetas. Preparar el paquete desde la m?quina con evidencia:

```powershell
python -B scripts/package_official_inputs.py --config configs/official-routing-A.json --config configs/official-routing-B.json --config configs/official-routing-C.json --output E:\TRANSFER\official-prepared-inputs.zip
```

No se necesita OSRM para evaluar estos dominios adquiridos. Nueva adquisici?n no forma parte del consumidor. Un clon sin los artefactos requeridos falla expl?citamente. La validaci?n en esta sesi?n es Windows con recursos locales; no se afirma una nueva instalaci?n completa ni validaci?n Linux. Ver `docs/others/final-integration-20261204/` para l?mites y medidas.

## Implementaciones conservadas

`experiments/br_method_closure.py`, `br_comparison.py`, los pilotos, las variantes V0?V3/BR-T0 y los comandos previos permanecen como reproducci?n hist?rica, NO como alternativas oficiales de producci?n. No se borran configuraciones, ramas ?nicas, snapshots ni resultados necesarios para reconstruirlos. Las implementaciones estad?sticas y espaciales de colaboradores permanecen intactas. Los cambios locales ajenos del Explorer no pertenecen a esta integraci?n.
