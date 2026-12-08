# Reproducción sin nuevas optimizaciones

Consultar VALIDATION_REPORT.md para las comprobaciones realmente realizadas. No ejecutar freeze ni análisis en carpetas científicas originales.

## Evidencia compacta, tablas y figuras

```powershell
$py='.\.venv\Scripts\python.exe'
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss'
$out="outputs/reproduction-$stamp"
New-Item -ItemType Directory -Path $out | Out-Null
Copy-Item docs/scientific-final/evidence.json.gz,docs/scientific-final/SOURCE_MANIFEST.json -Destination $out
& $py -B run.py analysis analyze --out $out
& $py -B scripts/handoff_reproduce.py --analysis "$out/analysis"
& $py -B run.py analysis figures --out $out
Get-Content "$out/analysis/SUMMARY.json"
```

El analizador verifica el hash del contenido descomprimido y usa la evidencia gzip si no hay evidence.json. El análisis produce27dominios,135comparaciones,1.080consultas de presupuesto,1.074selecciones disponibles y135filas de comparación exacta. La recuperación de todo el frente exacto N8 es45/45 por WS,5/45 por epsilon y45/45 por la unión C; no equivale a comparar el mismo número de subproblemas. Las figuras son derivadas; sus PDFs pueden cambiar de hash por metadatos/fechas sin cambiar coordenadas. Comparar datos/valores y manifiestos, no exigir identidad binaria de imágenes recién exportadas.

```powershell
& $py -B -m unittest tests.test_final_analysis tests.test_final_consumer
# Solo con todos los recursos transferidos:
& $py -B scripts/handoff_audit.py --out "outputs/audit-$stamp" --verify-prepared --verify-sealed
```

La auditoría devuelve error si faltan o cambian entradas/artefactos exigidos. Enumera hashes, fuentes,27configs y directorios históricos. No certifica físicamente de nuevo ni transforma ausencias en0. En un clon sin outputs/cache originales la auditoría completa debe señalar faltantes; el análisis compacto sigue siendo independiente.

## Qué se verifica y dónde

- Inputs: PREPARED_INPUTS.csv y hashes de cada config. Fuente compacta: SOURCE_MANIFEST y evidence.json.gz.
- Resultados sellados: SEALED_SOURCES.csv (artefactos referenciados por6089entradas del manifiesto); COMPLETE y snapshots conservan identidad. Las bases físicas requieren transferencia adicional.
- C y H: objetivos archivados finitos; recálculo físico independiente se realiza en el smoke sobre soluciones nuevas de instalación. No se confunde con recertificar474.088referencias históricas.
- Dominancia y pairing: RESULTADOS_ABC, COMPARACIONES_EMPAREJADAS y VALIDACION_N8 regeneradas. Las coordenadas exactas provienen de los mismos archivos; los planes físicos empatados no se colapsan como evidencia.
- Epsilon: SUBPROBLEMAS_EPSILON.csv/ADMISIBILIDAD_EPSILON.csv y docs/publication-20261208/EPSILON_ORIGINAL.csv conservan405subproblemas y29fallos. La lista separada MISSED_EPSILON.csv incluye su procedencia y testigos, sin atribuírselos al optimizador original.
- Referencia exacta:9dominios N8 y135subproblemas; exactitud limitada al catálogo adquirido, recursos y reglas. N20/N50 son referencias preliminares.
- Agregados: comparar SUMMARY.json y las tablas CSV nuevas con docs/scientific-final/analysis/. La comparación se hace por contenido de celdas, no por el orden accidental de archivos de un sistema.
- Material suplementario: paper/vehicles/supplementary.tex, supplementary/, referencias y tablas de análisis. El material editorial actual conserva el título del supervisor; no depende del reajuste de modelos.

El replay completo de todos los tours y la reconstrucción original PBF/CSV→U2 no se declaran verificados en otro PC. Requieren datos, reglas congeladas y dependencias adicionales detalladas en DATA_MANIFEST.md.

Las tres tablas MODEL/OPERATIONAL de parámetros se copian como transcripciones archivadas con hash: no son nuevos ajustes. El materializador añade los desgloses físicos previamente exportados y los405subproblemas desde sus JSON validados, sin SQLite. La reconstrucción original de esos parámetros no se atribuye al analizador compacto.

## Dominancia y procedencia de los frentes

```powershell
.\.venv\Scripts\python.exe -B scripts/handoff_archive_checks.py --out outputs/mario-archive-checks.json
```

La comprobación devuelve aviso/error no nulo al encontrar los21archivos B documentados en VALIDATION_REPORT.md; no implica que deban cambiarse los archivos. Compara los valores originales sin redondear; C/WS/epsilon pasan. El algoritmo auxiliar de prefijos se contrastó con el mismo predicado de dominancia original en pruebas de equivalencia.
