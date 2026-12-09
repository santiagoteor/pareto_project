# Compilación, revisión y distribución

## Compilar

Desde paper/vehicles, en una instalación LaTeX:

```powershell
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
```

La compilación local utilizó Tectonic 0.17.0, XeTeX/BibTeX, la caché TeX ya disponible y los logotipos convertidos existentes. El código de la plantilla oficial no se modifica. xetex_compat.tex selecciona sus equivalentes PDF; pdfLaTeX conserva el flujo original. No se instaló un modelo, dependencia científica ni servicio.

## Revisar y empaquetar

Los recibos finales registran PDF, fuentes, claves citadas, referencias cruzadas, términos editoriales excluidos y SHA256. PDF_REVIEW.json registra las páginas renderizadas e inspeccionadas. MAIN.md no es una fuente alternativa: main.tex y sections/ son el proyecto de revisión generado desde el borrador editorial previo, con las modificaciones registradas en el generador.

ZIP: paper/vehicles-overleaf.zip. Importar en un proyecto Overleaf nuevo, elegir main.tex y compilar. No contiene SQLite, catálogos OSRM, caches ni datos brutos. No existe conexión autorizada a un proyecto Overleaf previo y no se afirma que el documento ya esté alojado allí.

## Versionado

Rama editorial: santiago/publication-results-20261208. Se realizan commits locales separados de derivados, Explorer, manuscrito y controles de entrega. El staging anterior de E2/E3 y .editorconfig permanece ajeno a estos commits. No se hace merge a main ni push destructivo.

El repositorio remoto es público. La subida del paquete editorial se conserva pendiente por las condiciones de distribución de la plantilla y la revisión de derechos/declaraciones. Consultar AUTHOR_REVIEW.md antes de publicación. La URL del repositorio no equivale a una entrega Overleaf ni a un depósito de datos completo.
