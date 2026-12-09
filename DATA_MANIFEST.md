# Entradas y dependencias de datos

## Niveles de transferencia

1. **Código + evidencia compacta**: fuentes versionadas, docs/scientific-final/evidence.json.gz (~49.6MB), SOURCE_MANIFEST.json, análisis, web y manuscrito. Permite análisis/figuras sin OSRM. No contiene todo el respaldo científico pesado.
2. **Recursos base portables**: exports/reference-inputs-v1.zip (75.317.091bytes), SHA256 registrado en resources/reference-inputs.json. Incluye suporte espacial/índice/economía y datos preparados; no sustituye los catálogos finales.
3. **27 dominios finales**:88archivos únicos,9.775.787.973bytes. Catálogo, instancia, partición, tasas de corredores/cruces y grupos físicos; rutas y SHA en configs/final-prepared/*.json y PREPARED_INPUTS.csv. Conservar directorios relativos aunque se llamen outputs; estos archivos son entradas inmutables, no resultados importados por la búsqueda.
4. **Archivo de investigación completo**: raw_data/, research/, outputs/, cache/, snapshots, journals y32bases físicas. No están en Git; transferir separadamente y conservar identificadores. Los CSV oficiales, PBF y GeoJSON no se alteran.

Los seis RateBundles de producción y cruces_fisicos.json usados por la campaña están fijados por cada config, no por el contenido que tenga actualmente rates/. Desconocidos/null no se sustituyen por0. Los parámetros estadísticos, modelos SPF/EB y asignaciones pertenecen a la entrega estadística; no se reajustan para instalar.

## Preparación de paquetes en el PC de origen

Comando existente, pesado y no ejecutado automáticamente por este handoff:

```powershell
$inputArgs=@()
Get-ChildItem configs/final-prepared/*.json | ForEach-Object { $inputArgs+=@('--config',('configs/final-prepared/'+$_.Name)) }
.\.venv\Scripts\python.exe -B scripts/package_official_inputs.py @inputArgs --output E:\TRANSFER\final-prepared-inputs.zip
```

La herramienta verifica SHA, conserva rutas y rechaza sobrescritura; OFFICIAL_INPUT_MANIFEST.json queda dentro. Recibir/copiar también el ZIP base. Para conservación íntegra no basta ese paquete: ver RESULTS_MANIFEST y registros históricos.

## Dependencias externas

- Tres helpers GLIMS en resources/glims-dependency.json: commit451e6d87038f78296feede3726d8c0155eec83a6; fuente y AST verificados por glims_dependency.py. La instalación nativa local no es intercambiable byte a byte con esos archivos. No se redistribuyen sin resolver derechos de acceso/uso; se pueden obtener mediante prepare_resources.py.
- OSRM driving5010/cycling5011/walking5012: solo adquisición nueva. Catálogos preparados no requieren servidor. Datos procesados/versiones de perfiles y restricciones de giro deben preservarse si se pretende regenerar la adquisición; un PBF aislado no garantiza el mismo multigrafo.
- Geometría U2/contexto y economic.json del paquete base son dependencias incluso al cargar un catálogo preparado: load_prepared reconstruye el índice de visitas y comprueba su hash.
- Fuentes originales Open Data BCN y OSM conservan atribución/licencias en resources/NOTICE.md y documentación científica. No declarar que se reconstruye todo desde fuentes públicas si faltan transformaciones/decisiones humanas.

La tabla completa está en docs/handoff-20261208/audit/PREPARED_INPUTS.csv; disponibilidad no significa transferencia realizada. El origen todavía debe entregar archivos pesados y un almacenamiento independiente.

## Paquete realmente preparado en esta entrega

`exports/mario-final-prepared-inputs-20261208.zip`:770.604.077bytes, SHA256 `fc8eb0b1042dd9266d557a2a628304b2e900f13bdcfd2e760a71ef367f9415d3`.115miembros de datos/configuración (88inputs y27configs), todos verificados de nuevo por SHA al leer el ZIP. No contiene resultados de optimización. Se mantienen aparte los recursos base, helpers GLIMS y el código.
