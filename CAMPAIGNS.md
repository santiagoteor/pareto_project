# Ejecución y recuperación de campañas

## Entrada y salida oficiales

Consumidor final: `python -B run.py official`, no los comandos genéricos heredados `run --size` del README antiguo. Esos comandos preservan otra arquitectura y no deben usarse para reproducir E1.

```powershell
$cfg='configs/final-prepared/N20-B10-walking.json'
.\.venv\Scripts\python.exe -B run.py official --config $cfg --run-id mario-future-001 --seed 101 --validate-only
# Solo tras decisión explícita de ejecutar:
.\.venv\Scripts\python.exe -B run.py official --config $cfg --run-id mario-future-001 --seed 101
# Reanudación: repetir exactamente ese mismo comando, sin editar código/configuración.
Get-Content outputs/arc/official/mario-future-001/N20-B10-walking/101/COMPLETE.json
```

Caso, catálogo, partición, tasas, grupos físicos, economía, recursos, continuidad y fuentes deben coincidir. La salida se imprime en ruta absoluta. Un nuevo run-id separa las ejecuciones; no reutilizar nombres r3–r7. Cada semilla conserva su propio estado. El ejemplo no se ha ejecutado como nueva campaña en este handoff.

## Estrategias y métodos

|Componente|Implementación / entradas|Salida y dependencia|
|---|---|---|
|Inicialización|Execution.initialize, tres BR-G0 guiados por C/H/compromiso, DP y certificado|initialization.json; mismo pool prospectivo para métodos, sin compartir descubrimientos posteriores|
|A económica|Execution.search, alpha0 sin epsilon|jobs/A-cost.json y A.json; elige plan económico certificado|
|B caminos con plan fijo|execute_cell, DP completa del plan exacto de A|B.json; agrupa y ordena como A, cambia caminos físicos|
|C ponderada|cinco Execution.search independientes|jobs/C-weighted-0…4.json; fronts/weighted.json|
|C epsilon|tres límites originales y su guiado congelado|jobs/C-epsilon-0…2.json, epsilon/0…2.json, fronts/epsilon.json|
|Unión C|ParetoArchive sobre descubrimientos admisibles de los dos métodos|fronts/C.json; no es un tercer optimizador|

**No hay flags oficiales para ejecutar A, B, WS o epsilon aisladamente.** El consumidor orquesta A→B→C; los trabajos completos se omiten al reanudar. Las funciones internas permiten el smoke acotado documentado, no una interfaz científica nueva. No inventar `--strategy` o `--method`. Una ejecución independiente de B requiere el A certificado exacto; no sustituirlo por una secuencia arbitraria.

Semillas de optimización:101,202,303,404,505. Preliminar:42. Hash del intérprete:101. Semillas de generación de instancias quedan en sus manifests (master_seed20261118 y hashes de selección/demanda; ver INSTANCE_SEEDS.csv) y son distintas; nunca regenerar demanda al cambiar seed de búsqueda.

Presupuesto:2.400 planes completos por A y por cada método C, incluyendo planes iniciales contabilizados. C incluye dos métodos (hasta4.800 unidades sumadas), no un presupuesto igual a A. Cinco pesos0/.25/.5/.75/1; tres epsilon q=.25/.5/.75. 100 iteraciones máximas, paciencia20,12 candidatos. Cuotas por escalarización reparten el remanente; el coste computacional compartido de inicialización no equivale a búsquedas cooperativas.

Epsilon minimiza C sujeto a H≤epsilon. Factibilidad operativa no implica admisibilidad epsilon. Los límites vienen de referencias exactas N8 o preliminares seed42; nunca recalibrarlos con el frente final. El guard de adquisición no reemplaza la evaluación histórica definitiva.

## Checkpoints, certificados y cachés

`IDENTITY.json`, resolved-config.json, jobs/, plan-fronts/*.gz, presupuesto, COMPLETE.json y cache_domain trazan cada ejecución. El código compara identidad antes de continuar. COMPLETE comprueba SHA de artefactos; no desactivarlo ni regenerar hashes ante una discrepancia.

Los trabajos terminados y certificados se conservan. Un trabajo incompleto puede reiniciarse desde su seed original; no se promete recuperación de un estado de iteración no guardado. Ctrl+C es una interrupción solicitada, no borrar carpetas. Nunca iniciar dos procesos en el mismo run-id/caso/seed. Locks nativos y SQLite protegen escritura, pero no justifican concurrencia arbitraria.

Certificación independiente: src/arc_routing/certification.py, CertifiedStore y claves completas. Estado de certificados persistentes bajo cache/arc/scientific-final/certificates, con identidad que impide reutilizar resultados incompatibles. Reutilización exacta no amplía presupuesto ni transfiere incumbentes entre semillas. Las trayectorias/estados de búsqueda permanecen independientes.

Monitor: logs propios redirigidos con `*> outputs/mario-future-001.log`, Get-Process python y archivos jobs/COMPLETE. El consumidor final no proporciona un subcomando status independiente; no confundirlo con el controlador legado. Un COMPLETE íntegro certifica finalización, no optimalidad global.

La adquisición/preparación desde cero y los coordinadores históricos no son necesarios para reutilizar los27dominios. Los antiguos lanzadores se documentan como procedencia y no deben reanudarse: E1 está cerrada.
