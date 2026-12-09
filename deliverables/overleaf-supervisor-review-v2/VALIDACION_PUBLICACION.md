# Validaci?n de publicaci?n ? v2 para revisi?n de supervisores, 9 de diciembre de 2026

## Resultado t?cnico
La entrega es navegable y reproduce sus an?lisis secundarios desde una copia aislada de las entradas publicables. No est? aprobada por Mario ni para env?o a la revista.

### Comprobado
- Clon Git limpio del commit `cdc0f9fd4bc4c85c99564f5efa1cacb03e8095af`: reproducción portable e integridad aprobadas usando solo archivos comprometidos. Clonación y comprobación duraron aproximadamente 121 s en este equipo; no es una estimación universal.
- Copia aislada sin outputs/, rates/, resources/ ni cach?s del proyecto original. Se us? Python 3.12.2 con `-I -B`, NumPy 1.26.2 y SciPy 1.13.0 ya instalados; no se instal? un nuevo entorno.
- Reproducci?n de los 135 pares y 27 agregados con el nuevo script portable. Concordancia de las medianas, bootstrap, Wilcoxon y tama?o del efecto dentro de 1e-10 puntos porcentuales.
- 270 componentes H conservados, residual m?ximo 1,4210854715202004e-13. Sin reevaluaci?n espacial.
- Cinco entradas verificadas por SHA-256, copias de presupuesto/tama?o contra MANIFEST.json original, CSV final contra FINAL_STATUS.json y evidencia E1 comprimida por hash de su flujo descomprimido. No se modific? ning?n manifiesto original.
- Prueba negativa en la copia desechable: un cambio de un byte produce un fallo expl?cito de integridad; la copia fue restaurada.
- Los 75 archivos v1 inventariados y las cuatro fuentes E1 protegidas conservan sus hashes.
- Art?culo (14 p?ginas) y suplemento (10) recompilados desde las fuentes del ZIP en la copia aislada. Texto de todas las p?ginas id?ntico al de los PDF entregados; sin errores, citas/referencias indefinidas, caracteres ausentes ni desbordamientos. El texto y los p?xeles de todas las p?ginas renderizadas a 72 dpi coinciden. Los archivos PDF no son byte-id?nticos tras recompilar (identificadores/metadatos de compilaci?n); ambos hashes constan en PUBLICATION_VALIDATION.json.
- ZIP con main.tex/supplementary.tex en ra?z, 63 entradas, dependencias locales, CRC y fuentes comprobados; sin auxiliares de compilaci?n, bases de datos, experimentos o web.

### L?mites expl?citos
- Se verific? copia aislada con dependencias existentes, no instalaci?n real en el PC de Mario ni descarga nueva de paquetes pip.
- No estaba disponible el ejecutable independiente xelatex. La compilaci?n local comprobada usa Tectonic con motor XeTeX/LaTeX. Seleccionar XeLaTeX en Overleaf es la instrucci?n del proyecto; no se ha probado una cuenta de Overleaf ni se ha modificado una.
- La integridad del archivo compacto E1 no equivale a recertificar todas las rutas o revisar todas las bases SQLite externas. La reejecuci?n completa de E1 requiere recursos adicionales; no forma parte de estos comandos.
- Persisten avisos previos de lineno.sty, versiones PDF de figuras y un p?rrafo underfull. No causan p?rdida de texto o desbordamiento observado.
- Las atribuciones y l?mites de licencias est?n documentados, pero no se ha realizado un dictamen jur?dico ni una revisi?n individual de todos los datasets originales.
- El uso inferencial de los 27 dominios, el alcance de la aproximaci?n de accesos y la justificaci?n monetaria de los costes requieren revisi?n cient?fica humana.

## Publicaci?n
Se prepara exclusivamente la rama review/vehicles-supervisor-v2-20261209, sin merge a main ni release definitiva. La lista completa de inclusi?n se conserva en ARCHIVOS_PUBLICACION.md. Los cambios staged de otros trabajos y Research Explorer se mantienen fuera del commit. La confirmaci?n del push y el SHA definitivo se comunicar?n tras publicar; este documento no los presupone.

## Procedimiento reproducible
Usar [REPRODUCIBILIDAD.md](REPRODUCIBILIDAD.md) y [reproduce_secondary.py](reproduce_secondary.py). Los comandos de an?lisis escriben ?nicamente en una carpeta nueva. No ejecutar los scripts locales originales que transformaban fuentes editoriales o depend?an de recursos de preparaci?n.
