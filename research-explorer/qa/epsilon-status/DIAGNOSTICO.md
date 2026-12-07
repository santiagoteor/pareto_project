# Estado vacío de ε · N50/B10/driving/101

## Causa comprobada

No hay pérdida de soluciones en el exportador, la carga o los filtros: el frente independiente `fronts/epsilon.json` original está vacío y COMPLETE.json registra epsilon=0. El índice y el fragmento del Explorer conservan ese cero. El mensaje genérico del gráfico no explicaba que las búsquedas habían terminado sin alcanzar los umbrales.

Fuente exacta: `outputs/arc/scientific-final-20261205-unified-r3/cases/N50-B10-driving/101/`.

| Archivo original | ε | Completado | Apariciones retenidas | H mínimo retenido | Admisibles | Mejor admisible |
|---|---:|---|---:|---:|---:|---|
| epsilon/0.json; jobs/C-epsilon-0.json | 260.001701688033 | Sí | 8 | 273.62855734369566 | 0 | null |
| epsilon/1.json; jobs/C-epsilon-1.json | 260.65625605336396 | Sí | 13 | 274.88956333863075 | 0 | null |
| epsilon/2.json; jobs/C-epsilon-2.json | 261.3108104186949 | Sí | 17 | 276.25120125784423 | 0 | null |

Son tres subproblemas de una misma configuración y semilla, con 0/3 objetivos alcanzados. Las 38 apariciones retenidas corresponden a **32 soluciones físicas distintas**; no son el total de propuestas evaluadas. Una consulta SQLite en modo solo lectura encontró las 32 referencias físicas en la caché certificada indicada por COMPLETE.json y todas registran feasible=true. Factibilidad operativa no implica admisibilidad ε. No alcanzar estos límites no prueba que sean imposibles.

| Estrategia/procedencia | Soluciones archivadas | Vectores no dominados |
|---|---:|---:|
| B: DP biobjetivo del plan fijo de A | 2 | 2 |
| C: unión no dominada de métodos independientes | 9 | 9 |
| C: suma ponderada | 9 | 9 |
| C: ε-restricción admisible | 0 | 0 |

B no dispone de ejecuciones ε independientes: se obtiene mediante DP del plan fijo. Sus dos valores H son 302.6718597816644 y 287.3500673777928; ninguno satisface los tres umbrales anteriores. Las nueve soluciones de C proceden de suma ponderada. Los controles A/B/C afectan a las vistas de estrategias, no transfieren sus resultados a la vista exclusiva de ε.

## Comprobación de transporte de los registros

`export_epsilon_status.py` lee estos originales y dos controles, verifica los hashes COMPLETE/artifact_sha256 y compara identificadores y objetivos originales frente a los fragmentos ya existentes y sus conteos en final/index.js. No se ejecutó el exportador científico ni se modificó ningún archivo final/*.js. Se añade únicamente metadata de presentación en epsilon-status.js, con rutas y SHA256 verificables. El selector conserva su clasificación actual correcta.

| Caso de control | Subproblemas completados | Objetivos alcanzados | Soluciones ε en fuente/fragmento/gráfico |
|---|---:|---:|---:|
| N50-B10-driving-101 | 3 | 0/3 | 0 / 0 / 0 |
| N8-B10-driving-101 | 3 | 3/3 | 5 / 5 / 5 |
| N20-B10-driving-101 | 3 | 3/3 | 5 / 5 / 5 |

## Corrección mínima

`epsilon-empty-state.js` añade un mensaje específico y el detalle archivado para el escenario observado. No añade puntos. Para otros frentes ε vacíos sin detalle exportado indica explícitamente cero soluciones archivadas y ausencia de detalle de subproblemas. El mensaje desaparece al cambiar a un caso con soluciones. No se sustituyen las cifras por valores de otros métodos.

`explorer.js` incorpora una única llamada posterior al dibujo. application.template.html y build.py cargan los dos recursos con hashes; index.html se regenera editorialmente. La protección del cuerpo gráfico original excluye únicamente esa llamada nueva, conservando el SHA256 anterior para toda la lógica restante. El diseño y el reproductor no se cambian.

## Pruebas y reproducibilidad

- 7 pruebas de Explorer (incluidas las 5 anteriores y 2 nuevas): correctas. Cubren preservación SHA256, identidad y objetivos de los tres controles, hashes archivados, umbrales, exportación e idempotencia.
- 2 pruebas existentes del generador: correctas.
- Chrome real: caso exacto con B y C activados, mensaje 0/3 y 38/32, cero puntos; N8 y N20 con cinco puntos ε cada uno, selección de punto y geometría archivada; sin errores detectados.
- Captura inspeccionada: N50-B10-driving-101.png. Recibo de navegador: browser.json.

Desde la raíz, PowerShell:

```powershell
.\.venv\Scripts\python.exe -B research-explorer/export_epsilon_status.py
.\.venv\Scripts\python.exe -B research-explorer/build.py --reuse-data
.\.venv\Scripts\python.exe -B -m unittest discover -s research-explorer/tests -p "test_*.py"
.\.venv\Scripts\python.exe -B research-explorer/tests/browser_epsilon_status.py
```

No se repitieron experimentos, evaluación histórica ni adquisición OSRM. Se mantienen los archivos científicos originales y las geometrías aprobadas. Corrección en rama separada santiago/explorer-epsilon-status-20261207; sin fusión automática.
