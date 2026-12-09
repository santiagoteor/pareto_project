# Validación de publicación — v2 para revisión de supervisores, 9 de diciembre de 2026

## Resultado técnico
Entrega navegable y reproducible para revisión; no está aceptada por Mario ni aprobada para envío a la revista.

### Comprobado
- Copia aislada sin outputs/, rates/, resources/ ni cachés del proyecto original. Python 3.12.2 con `-I -B`, NumPy 1.26.2 y SciPy 1.13.0 existentes; no se instaló un nuevo entorno.
- Clon Git limpio del commit `cdc0f9fd4bc4c85c99564f5efa1cacb03e8095af`: reproducción e integridad aprobadas usando solo archivos comprometidos. Clonación y comprobación duraron aproximadamente 121 s en este equipo; no es una estimación universal.
- Reproducción de los 135 pares y 27 agregados: medianas, bootstrap, Wilcoxon y tamaño del efecto concordantes dentro de 1e-10 puntos porcentuales.
- 270 componentes H conservados, residual máximo 1,4210854715202004e-13, sin reevaluación espacial.
- Cinco entradas verificadas por SHA-256; presupuesto/tamaño contra MANIFEST.json original, CSV final contra FINAL_STATUS.json y evidencia E1 comprimida por hash del flujo descomprimido. No se modificó ningún manifiesto original.
- Prueba negativa en copia desechable: un cambio de un byte produce fallo explícito de integridad; la copia fue restaurada.
- Los 75 archivos v1 inventariados y las cuatro fuentes E1 protegidas conservan sus hashes.
- Artículo (14 páginas) y suplemento (10) recompilados desde las fuentes del ZIP en copia aislada. Texto y píxeles de las 24 páginas renderizadas a 72 dpi coinciden con los PDF entregados; sin errores, citas/referencias indefinidas, caracteres ausentes ni desbordamientos. Los PDF no son byte-idénticos tras recompilar por identificadores/metadatos; ambos hashes constan en PUBLICATION_VALIDATION.json.
- ZIP con main.tex/supplementary.tex en raíz, 63 entradas, dependencias locales y CRC comprobados; sin auxiliares de compilación, bases de datos, experimentos o web.

### Límites explícitos
- Se verificaron copias con dependencias existentes, no instalación real en el PC de Mario ni descarga nueva de paquetes pip.
- No estaba disponible el ejecutable independiente xelatex. Se comprobó Tectonic con motor XeTeX/LaTeX. Seleccionar XeLaTeX en Overleaf es la instrucción del proyecto; no se ha probado ni modificado una cuenta de Overleaf.
- Verificar el archivo compacto E1 no equivale a recertificar todas las rutas o revisar las bases SQLite externas. La reejecución completa requiere recursos adicionales y no forma parte de estos comandos.
- Persisten avisos previos de lineno.sty, versiones PDF de figuras y un párrafo underfull; no causan pérdida de texto o desbordamiento observado.
- Se documentaron atribuciones y restricciones, sin dictamen jurídico ni revisión individual de todos los datasets originales.
- El uso inferencial de los 27 dominios, el alcance de la aproximación de accesos y la justificación monetaria de los costes requieren revisión científica humana.

## Publicación
Push de `review/vehicles-supervisor-v2-20261209` completado y confirmado inicialmente en el commit `72f5282b1270de5fae7959d70ccc3adfdf405c15`. La revisión científica sigue pendiente; sin merge a main ni release definitiva. Los cambios posteriores a ese commit solo registran y corrigen esta documentación de publicación.

Los siete enlaces principales (entrada, dos PDF, ZIP, guía, auditoría y esta validación) devolvieron HTTP 200. La [lista de 71 archivos](ARCHIVOS_PUBLICACION.md) excluye E2/E3, Research Explorer, bases de datos, compilaciones y cachés. El índice y los cambios locales ajenos se preservaron.

**PR automática no creada:** la integración GitHub devolvió 403, `Resource not accessible by integration`. No se intentó eludir el permiso. [Abrir la PR manualmente](https://github.com/santiagoteor/pareto_project/compare/review/vehicles-supervisor-20261209...review/vehicles-supervisor-v2-20261209?expand=1), con base `review/vehicles-supervisor-20261209`, head `review/vehicles-supervisor-v2-20261209` y estado Draft. Título sugerido: «Revisión científica pendiente: Vehicles v2 para supervisores». No fusionar automáticamente.

## Mensaje para los supervisores

> Hola, Mario y equipo: ya está centralizada la v2 de Vehicles para vuestra revisión en [README_SUPERVISORES.md](../../README_SUPERVISORES.md). Allí están el artículo, el suplemento, el ZIP de Overleaf, la auditoría y los comandos para reproducir los análisis secundarios sin repetir optimización. Agradecería comentarios por sección y página sobre la contribución, la discusión, la interpretación de H y los contrastes estadísticos. Es una versión de revisión, no aprobada para envío; E1 permanece intacto y los nuevos resúmenes por dominio se distinguen de los resultados oficiales.

## Procedimiento reproducible
Usar [REPRODUCIBILIDAD.md](REPRODUCIBILIDAD.md) y [reproduce_secondary.py](reproduce_secondary.py), escribiendo solo en una carpeta nueva. Los scripts locales originales que transformaban fuentes o dependían de recursos de preparación no son el punto de entrada publicado.
