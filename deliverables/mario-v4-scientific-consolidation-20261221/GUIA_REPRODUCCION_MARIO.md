# Guía de reproducción para Mario

## Alcance

Esta entrega contiene informes propios y tablas derivadas; **no es autónoma respecto al respaldo experimental completo**. No requiere OSRM para ninguna comprobación descrita. Tampoco ejecuta optimización ni certificación física nueva. E1 permanece sellado; S25 es análisis secundario y los ejemplos DP son sintéticos.

Trabajar desde la raíz de `pareto_project` de esta rama. Un clon Git no incluye automáticamente evidence.json, los runtimes congelados, catálogos raw, los tres ZIP ni las bases SQLite. Las rutas relativas siguientes requieren esos archivos cuando se indica. No activar los controladores de campaña para reproducir estas tablas.

## 1. Recepción de los ZIP originales

Recibir los archivos por el canal acordado, fuera de Git. Sustituir solo el directorio de transferencia en este comando:

```powershell
Get-FileHash -Algorithm SHA256 C:\TRANSFER\mario-project-source-20261208.zip
Get-FileHash -Algorithm SHA256 C:\TRANSFER\mario-final-prepared-inputs-20261208.zip
Get-FileHash -Algorithm SHA256 C:\TRANSFER\mario-glims-helpers-20261208.zip
```

Comparar con estos SHA-256:

- Source: `1deb366aad1f7d5e737daad6e4e046eff695ebb7e6ec7265ca9b6c514c09474d` (264959404 bytes).
- Prepared: `fc8eb0b1042dd9266d557a2a628304b2e900f13bdcfd2e760a71ef367f9415d3` (770604077 bytes).
- Helpers: `0a7d910463730e327ec1d16e305cb4d4d9b37add08139449e4b5a23d11fd922e` (14678 bytes).

El manifiesto original es `exports/MARIO_TRANSFER.json`. El paquete base `reference-inputs-v1.zip` no sustituye los inputs preparados finales. No se repitió la extracción completa de estos ZIP; se verificaron hashes contra el recibo original y sus directorios centrales.

## 2. Cotejo de los 22 CSV

Requiere las fuentes locales enumeradas en `docs/others/mario-v4-review-20261221/TABLE_COMPARISON.json` y las tablas públicas de Mario fijadas por commit. Las fuentes combinan E1 original y análisis secundarios v2, distinguidos en ese fichero. Los CSV ajenos no se redistribuyen en esta entrega.

```powershell
python -B docs/others/mario-v4-review-20261221/fetch_mario_tables.py
python -B docs/others/mario-v4-review-20261221/audit_tables.py
```

El primer comando verifica SHA-256; solo descarga los CSV ausentes desde el commit fijado. El segundo usa biblioteca estándar y produce 22 estados MATCH en columnas comunes, con nombres de coeficientes traducidos explícitamente. No valida columnas eliminadas ni representa una comparación byte a byte de CSV traducidos.

## 3. Table S25

Requiere `docs/scientific-final/evidence.json`, SHA-256 `f7af56a1c96efea1e8dcb708c091e555c26f70b68ded02bee2a0289e29268772`. Si solo se dispone de su gzip versionado, descomprimirlo a ese nombre y comprobar el hash antes de continuar. No escribir sobre una copia distinta sin revisar.

```powershell
python -B docs/others/mario-v4-review-20261221/audit_s25.py
```

Usa exclusivamente biblioteca estándar. Lee los frentes retenidos, no calcula DP. Produce S25_CROSSCHECK.csv/JSON en la carpeta de auditoría. Referencia común: se usa B de la semilla que produjo el A elegido. Los desempates y tolerancias están en el script. Se espera 4.27/4.14 pp para la comparación principal y 3.96/5.22 pp para las dos referencias comunes, con valores completos en el JSON. Prever memoria adicional al cargar el JSON de aproximadamente 125 MB; no es una medición de memoria del optimizador.

## 4. DP sintética

Requiere el código del proyecto, sus fixtures de tests, dependencias científicas existentes y cuatro snapshots bajo `research/runtime-snapshots/`: unified-r3, b04-recovery, pending-recovery-r4 y logical-od-recovery-r7 (nombres completos en el test). No están incluidos en esta entrega documental; recibirlos del respaldo preservando sus identidades.

```powershell
.\.venv\Scripts\python.exe -B docs/others/mario-v4-review-20261221/test_dp_audit.py
```

Debe terminar OK y generar 24 registros `equal=true` en DP_TEST_RESULTS.json. En origen se ha ejecutado con el entorno existente `cache/handoff-validation-20261208/.venv`, no se afirma que todas sus dependencias estén instaladas en el ordenador de Mario. No se certifican rutas reales.

## 5. Descartes

Consultar PATH_REJECTIONS_27.csv y las limitaciones del informe. La reproducción completa de `audit_rejections.py` requiere ijson y los SUPPORT/MANIFEST y catálogos raw que cita cada fila. No requiere OSRM. No es posible recuperar contadores ausentes simplemente ejecutando el script. El total histórico no verificable no debe transformarse en cero.

## 6. Validación y archivos no incluidos

`CONSOLIDATION_VALIDATION.json` registra las verificaciones realmente ejecutadas, incluido el entorno estándar limpio y las limitaciones. El manifiesto de entrega comprueba integridad documental, no sustituye certificados científicos. Permanecen locales los PDF/textos de Mario, remote/, metadatos externos con resúmenes completos, paquetes grandes, snapshots y 32 bases SQLite. No se ha otorgado una nueva licencia global ni validado instalación independiente de Mario.

Revisión recomendada: LEEME → resumen → propuestas v4 → informe científico → guía/validación → decisiones humanas. No hace falta ejecutar nada para leer los resultados ya cotejados.
Para verificar la entrega documental tras clonar/descargar el repositorio completo:

```powershell
python -B deliverables/mario-v4-scientific-consolidation-20261221/verify_delivery.py
```

El manifiesto excluye su propio hash para evitar autorreferencia. Los scripts de construcción/consolidación son auxiliares del mantenedor y requieren su registro local de preservación; no son pasos necesarios para Mario.
