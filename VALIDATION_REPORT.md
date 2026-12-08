# Validación final de transferencia — 8 diciembre 2026

## Resultado de aceptación

**PASS_LOCAL para el núcleo ejecutable, análisis y figuras en Windows limpio; WARN para archivos B; BLOCKED para una réplica externa íntegra de todo el histórico.** No se ha probado el PC de Mario ni se declara un respaldo externo. No se repite E1/E2/E3 ni se ejecutan campañas completas.

|Requisito|Estado|Evidencia|
|---|---|---|
|Instalar en entorno Windows nuevo|PASS_LOCAL|Python3.12.2 x64, venv nuevo, requirements+analysis+editorial; pip check sin conflictos|
|Verificar inputs|PASS_LOCAL|88entradas únicas de27configs con SHA correcto;6.089artefactos sellados con SHA correcto; evidencia gzip/descomprimida correcta|
|Smoke de optimización pequeño|PASS_LOCAL|N8/B10/driving/101: inicialización, A, B y un WS/epsilon, certificación física real; sin resultados/checkpoints importados|
|Reproducir tablas publicadas|PASS_LOCAL|17/17CSV idénticos byte a byte; SUMMARY idéntico; parámetros estadísticos reutilizados como transcripciones archivadas, no reajustados|
|Generar figuras|PASS_LOCAL|64figuras desde evidencia compacta, más4editoriales vectoriales con SVG idénticos; PDFs pueden diferir en metadatos|
|Preparar ejecución/monitorización futura|PASS_LOCAL documental y validate-only|Consumidor oficial, run-id explícito,27configs, checkpoints y locks documentados; ninguna campaña completa nueva lanzada|
|Dominancia/archivos|PASS A/C/métodos; WARN B|135casos comprobados; solo21portfoliosB con263vectores señalados bajo la tolerancia de búsqueda; detalles abajo|
|Traslado de todas las bases físicas, fuentes originales y snapshots históricos|BLOCKED_TRANSFER|Inventariados, no copiados a almacenamiento externo ni íntegramente recertificados en esta sesión|
|Nueva adquisición OSRM, ajuste desde CSV/PBF y compilación LaTeX en el PC de Mario|BLOCKED_NOT_VALIDATED|No incluidos en la prueba mínima; no necesarios para reproducir los análisis/catálogos preparados|

## Smoke real observado

Duración medida desde carga de inputs hasta recibo: **49.55s**. Pico RSS: **602.4MiB**. Seis recorridos físicos certificados; B conserva2alternativas físicas, el WS muestreado6y el epsilon muestreado5admisibles. A: C=14.43795833333333, H=129.07891285259132. No confundir estas cantidades con una comparación científica completa ni con nuevos resultados de E1. Cero consultas OSRM.

Mismos inputs y parámetros aprobados: seed101,100iteraciones,patiencia20,presupuesto2.400por método. El smoke ejecuta solo un subproblema de cada método C usando su cuota original; no modifica la configuración científica. Datos aislados bajo cache/handoff-validation-20261208/checkout; outputs propios y SQLite nuevo. El acceso a GLIMS nativo y a resultados originales se prohibió en los procesos de ejecución/reproducción mediante guardas. Las tres funciones externas verificadas y el ZIP base son inputs, no descubrimientos importados.

La verificación de hashes leyó9.10GiB de inputs preparados y8.91GiB de artefactos sellados; tardó944.2s bajo la carga de instalación de esta máquina. No es un benchmark de optimización. Las mediciones archivadas registran pico de proceso de3.62GiB; puede ser acumulativo. Recomendaciones de RAM/almacenamiento en INSTALL_WINDOWS son orientativas, no mínimos medidos en otro PC.

## Hallazgo B que debe conservarse visible

21portfolios B de7dominios N20/N50 contienen263vectores dominados según framework.dominates (TOL=1e-9);242también son estrictamente dominados al comparar los valores finales archivados. No afecta al N8 comprobado. Máxima diferencia absoluta C entre los testigos elegidos:4.200000000764703e-05EUR; la diferencia H puede alcanzar0.4641630532919123. Todos esos recorridos siguen certificados como factibles.

Se verificó en código que objective_front poda con floats exactos, mientras ParetoArchive/framework aplica1e-9, y que B se almacena después de materializar/certificar sin el mismo paso final de archivo que C. Esa diferencia es compatible con los avisos; **no se ha reejecutado DP para atribuir individualmente cada caso**. Los testigos concretos, diferencias y estados están en B_NUMERICAL_ARCHIVE_FINDINGS.json. Ningún frente C/WS/epsilon presenta los avisos ni faltas de procedencia/cobertura en esta comprobación.

No se filtraron ni cambiaron los resultados. El análisis publicado se reproduce exactamente, incluido este comportamiento. Para el artículo conviene distinguir «alternativas certificadas B» de «vectores C–H no dominados de B» y acordar una convención numérica de presentación; cualquier corrección futura debe ser explícita y separada de E1. No se atribuye automáticamente efecto sobre HV o extremos ni se recomienda repetir la campaña por este hallazgo.

## Alcance no validado

- Las32bases físicas (15.595.675.648bytes) se inventariaron. No se recomputó su SHA completo ni se recertificaron todos sus tours. La auditoría histórica de474.088referencias se cita como evidencia previa, no como prueba nueva.
- Archivo completo de105directorios históricos: inventario de ubicaciones, no declaración de completitud o compatibilidad de cada campaña. Raw inputs y snapshots conservados localmente; copia externa pendiente.
- Actualizar/instalar tasas desde fuentes originales, reconstruir U2/PBF, desplegar perfiles OSRM originales o replicar legalidad/acceso físico no forma parte del smoke. No cambiar hashes para resolver incompatibilidades.
- LaTeX local depende de un Tectonic externo no empaquetado. El ZIP de Overleaf ya existente contiene plantilla/recursos; no se recompiló el artículo en esta entrega ni se cambió su título.
- No se ejecutó el conjunto entero de tests, una nueva campaña completa ni una reproducción independiente por otro investigador. Las11pruebas enfocadas pasaron; sus recibos indican alcance real.

## Documentación y transferencia

Los ocho documentos raíz y los CSV/JSON de docs/handoff-20261208 forman la guía canónica de transferencia. El ZIP de inputs finales se crea en exports/mario-final-prepared-inputs-20261208.zip; el ZIP base y el de helpers se transfieren por separado. El código de la rama se empaqueta después del commit local; ningún archivo se sube remotamente. Conservar los manifiestos y verificar los hashes al recibirlos.

## Verificación del paquete y preservación

El ZIP de27dominios contiene115miembros verificados por SHA leyendo el archivo final; tamaño770.604.077bytes. Ver INPUT_PACKAGE_CHECK.json. No se modificaron src/, experiments/, configs/, rates/, inputs/resultados sellados ni el manuscrito. Las únicas mejoras de código son auxiliares de transferencia y destinos configurables de los dos generadores editoriales, comprobados por igualdad de SVG. El commit local no incluye los19archivos ajenos previamente staged ni temporales de sesiones anteriores.
