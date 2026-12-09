# Instalación Windows

Python 3.12 x64 y Git. Usar una ruta corta en disco NTFS, por ejemplo C:\Vehicles\pareto_project; no una carpeta de sincronización activa. Los catálogos grandes necesitan espacio adicional y las rutas largas de Windows pueden causar fallos de extracción. Los comandos no requieren activar PowerShell scripts.

## Código y entorno

Recibir esta rama exacta por copia o paquete Git local; todavía no está subida. Si ya está disponible para el investigador:

```powershell
git clone https://github.com/santiagoteor/pareto_project.git
cd pareto_project
# Cambiar a la rama/commit de la entrega recibida; no asumir que main los contiene.
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip --isolated install --index-url https://pypi.org/simple -r requirements.txt -r requirements-analysis.txt
.\.venv\Scripts\python.exe -m pip check
```

`requirements.txt` fija el núcleo; `requirements-analysis.txt` añade matplotlib y notebooks. Para el pipeline original de ajuste/lectura PBF, opcional y no necesario para este handoff: `pip install -r requirements-data.txt`. Ese ajuste desde datos originales no está certificado por las pruebas de esta entrega. No actualizar dependencias para intentar reproducir un snapshot.

## Recursos de búsqueda: no necesarios para analizar archivos compactos

Recibir `reference-inputs-v1.zip`. Hash esperado en `resources/reference-inputs.json`. Hace falta también la entrega de inputs preparados de la campaña final; el ZIP base no la reemplaza.

```powershell
Get-FileHash C:\TRANSFER\reference-inputs-v1.zip -Algorithm SHA256
# Opcional para instalación sin acceso GitHub a GLIMS:
Expand-Archive C:\TRANSFER\mario-glims-helpers-20261208.zip -DestinationPath .
.\.venv\Scripts\python.exe -B scripts/prepare_resources.py --archive C:\TRANSFER\reference-inputs-v1.zip
# Extraer final-prepared-inputs.zip en la raíz, conservando sus rutas relativas.
Expand-Archive C:\TRANSFER\mario-final-prepared-inputs-20261208.zip -DestinationPath .
$env:PYTHONHASHSEED='101'
.\.venv\Scripts\python.exe -B run.py official --config configs/final-prepared/N8-B10-driving.json --run-id mario-install-check --seed 101 --validate-only
```

`prepare_resources.py` verifica miembros, construye un índice SQLite nuevo y obtiene tres funciones GLIMS fijadas por hash/AST. Puede requerir acceso al repositorio GLIMS o credenciales Git existentes; nunca guardar tokens en archivos. Se pueden recibir las tres fuentes externas ya verificadas bajo `external/glims-sources/`, preservando hashes y autorización de uso. No copiar una instalación nativa cualquiera: dos archivos de routing nativos difieren de los helpers fijados. GLIMS permanece en solo lectura.

Las configuraciones finales usan rutas relativas, algunas con separadores Windows, y PYTHONHASHSEED=101 para el fingerprint del índice. No editar hashes para adaptar una copia incompatible. GLIMS_ROOT y PROJECTS_ROOT son configurables para flujos heredados; con inputs portables y economic.json no debe necesitarse la instalación completa de GLIMS. No hace falta OSRM para búsquedas sobre catálogos ya adquiridos. Nuevas adquisiciones requieren datasets/perfiles originales, no solo Docker instalado.

## Comprobaciones pequeñas

```powershell
.\.venv\Scripts\python.exe -B -m unittest tests.test_final_analysis tests.test_final_consumer
.\.venv\Scripts\python.exe -B scripts/handoff_smoke.py --out outputs/mario-install-smoke
```

El smoke usa únicamente N8/B10/driving/101: inicialización, A, B y un subproblema de cada método C. Conserva configuración, 100 iteraciones, paciencia20 y la contabilidad original; no es una comparación científica completa. Rechaza sobrescribir su recibo final. Revisar SMOKE.json y jobs/. No se lanzan N20/N50.

## Recursos

Entradas preparadas: 9.10 GiB; 32 bases físicas registradas: aproximadamente14.53 GiB, además de fuentes/resultados/journals/snapshots. Dejar margen para entorno, descompresión y análisis. Recomendación operativa: 16 GiB RAM o más, archivo de paginación administrado por Windows y espacio libre de decenas de GiB; no es un mínimo demostrado en el PC de Mario. Medidas y límites exactos en VALIDATION_REPORT.md. Empezar con un solo proceso; no lanzar consumidores concurrentes sobre la misma salida/base.

## Manuscrito y navegador

Chrome es opcional, configurable con CHROME_EXECUTABLE para las pruebas del Explorer. Abrir research-explorer/index.html localmente. El ZIP de Overleaf contiene todos los recursos de compilación; seleccionar main.tex y XeLaTeX/BibTeX. La compilación local usada fue Tectonic0.17.0 en una ruta externa no distribuida. `publication_review_vector_pdf.py` necesita PyMuPDF y Arial de Windows; esa dependencia se fija separadamente en requirements-editorial.txt (PyMuPDF1.26.7). No se afirma que la reconstrucción editorial completa esté instalada por los dos requirements principales.

## Regenerar las cuatro figuras editoriales sin sobrescribir las originales

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-editorial.txt
# $out es la carpeta nueva de reproducción de REPRODUCIBILITY.md.
$env:PUBLICATION_EVIDENCE_ROOT=(Resolve-Path $out).Path
$env:PUBLICATION_FIGURE_OUT="$PWD/outputs/editorial-$stamp"
.\.venv\Scripts\python.exe -B scripts/publication_review_figures.py
.\.venv\Scripts\python.exe -B scripts/publication_review_vector_pdf.py
```

Los defaults editoriales se conservan; las variables anteriores aíslan los derivados. Se validó que los cuatro SVG reproducidos son idénticos a los originales.

Entorno completo probado: versiones transitivas en docs/handoff-20261208/installed-requirements.txt. Para fijarlas todas en otro entorno Python3.12 x64, usar ese archivo con pip install -r. No instalar el repositorio con pip -e: la interfaz validada se ejecuta desde la raíz con run.py.

## Copia local exacta sin publicación remota

Recibir estos cuatro archivos desde exports/ del origen: mario-project-source-20261208.zip, reference-inputs-v1.zip, mario-final-prepared-inputs-20261208.zip y mario-glims-helpers-20261208.zip. El recibo exports/MARIO_TRANSFER.json contiene hashes y alcance; no es un respaldo íntegro de todas las campañas históricas.

```powershell
Expand-Archive C:\TRANSFER\mario-project-source-20261208.zip -DestinationPath C:\Vehicles\pareto_project
Set-Location C:\Vehicles\pareto_project
# Continuar con py -3.12 -m venv .venv e INSTALL_WINDOWS.md.
```

El ZIP de código conserva bytes de los archivos versionados y un HANDOFF_SOURCE.json con commit y SHA. No contiene .git, credenciales, entornos, caches ni resultados pesados. Para trabajar con Git, usar el repositorio y la rama cuando se autorice su publicación; esta entrega no se ha subido.
