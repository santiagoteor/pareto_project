# Reproducibilidad de Vehicles v2

V2 para revisión de supervisores, 9 de diciembre de 2026. Estos comandos **no ejecutan optimización, OSRM, ajuste estadístico ni certificación física**.

## Tres niveles distintos

1. **Reproducción secundaria:** volver a obtener las tablas de diferencias y componentes H leyendo datos publicados. Es el procedimiento verificado aquí.
2. **Integridad de E1:** comprobar hashes existentes de tablas y del archivo comprimido de evidencia. No es una nueva certificación de cientos de miles de rutas.
3. **Reejecución completa de E1:** requiere dominios físicos, servicios/recursos de encaminamiento, bases de certificados y runtimes originales. No se ejecuta en esta guía. La copia compacta no contiene todos esos recursos; véase [documentación E1](../../docs/scientific-final/REPRODUCIBILIDAD.md).

## Entorno y copia limpia

Verificado con Python 3.12.2, NumPy 1.26.2 y SciPy 1.13.0. El script portable no requiere pandas, GLIMS ni módulos científicos del proyecto. Se comprobó también desde un clon Git limpio del commit cdc0f9fd4bc4c85c99564f5efa1cacb03e8095af; las estadísticas y los hashes concordaron usando únicamente archivos comprometidos. Las versiones quedan fijadas en [requirements-reproduction.txt](requirements-reproduction.txt). La comprobación aislada usa el intérprete existente; no equivale a certificar la instalación en el PC de Mario.

Desde PowerShell, con Git y Python 3.12 disponibles:

```powershell
git clone --single-branch --branch review/vehicles-supervisor-v2-20261209 https://github.com/santiagoteor/pareto_project.git
cd pareto_project
py -3.12 -m venv .venv-v2-review
.\.venv-v2-review\Scripts\python.exe -m pip install -r deliverables/overleaf-supervisor-review-v2/requirements-reproduction.txt
.\.venv-v2-review\Scripts\python.exe -B deliverables/overleaf-supervisor-review-v2/reproduce_secondary.py --verify-only
.\.venv-v2-review\Scripts\python.exe -B deliverables/overleaf-supervisor-review-v2/reproduce_secondary.py --output-dir ..\vehicles-v2-reproduccion-01
```

La carpeta de salida debe ser **nueva**. El script se niega a sobrescribir una carpeta existente y a escribir dentro de fuentes preservadas. Puede ejecutarse desde cualquier directorio: resuelve sus entradas por su ubicación dentro del repositorio, sin rutas absolutas del ordenador original. Los caminos históricos almacenados en algunos CSV son procedencia, no dependencias que se deban seguir.

## Datos de entrada y autoridad de los hashes

[RESULTADOS_PRESUPUESTOS.csv](../../paper/vehicles/supplementary/data/RESULTADOS_PRESUPUESTOS.csv) contiene 1.080 selecciones originales de presupuesto (1.074 disponibles). Es una copia byte a byte del archivo canónico E1. [BY_SIZE.csv](../../paper/vehicles/supplementary/data/BY_SIZE.csv) conserva el resumen original por tamaño. El script compara ambos contra los hashes **ya existentes** de [analysis/MANIFEST.json](../../docs/scientific-final/analysis/MANIFEST.json); no redefine ese manifiesto.

Además compara FINAL_RESULTS_135.csv con FINAL_STATUS.json y comprueba por streaming que la descompresión de evidence.json.gz coincide con el SHA-256 original declarado en el manifiesto. No crea ni sobrescribe evidence.json. [REPRODUCTION_INPUTS.json](REPRODUCTION_INPUTS.json) conserva las rutas relativas y hashes de entrada de la revisión. Los originales E1 permanecen sin cambios.

La verificación no afirma que todas las bases SQLite externas estén disponibles ni vuelve a certificar físicamente las rutas. Los resultados secundarios esperados están en [analysis/DOMAIN_STATISTICS.json](analysis/DOMAIN_STATISTICS.json), con su procedencia y [plan de análisis](analysis/ANALYSIS_PLAN.md).

## Definición exacta del análisis

Para presupuesto del 5 %, emparejar B y C por dominio y semilla:

`R_kds = 100 (H_Ads - H_kds) / H_Ads`; `Delta_ds = R_Cds - R_Bds`.

No se utilizan los extremos de COMPARACIONES_EMPAREJADAS.csv como sustitutos del presupuesto. Se calcula primero `D_d = mediana de las cinco Delta_ds` para cada dominio y después la mediana de los 27 D_d.

- Mediana oficial de 135 diferencias: **4,270355635687209 pp**.
- Mediana de 27 agregados: **4,1448915134913396 pp**.
- Bootstrap percentil, 20.000 réplicas de 27 dominios con reemplazo, análisis seed 20261209: intervalo 95 % **[2,0140636834162216; 8,053169295461139]**. B y C usan los mismos índices de remuestreo; los cinco resultados por dominio se mantienen agrupados.
- Wilcoxon bilateral: ceros exactos excluidos, empates con rango promedio. Distribución condicional exacta de sumas de rangos mediante convolución entera: W+=276, W-=0, W=0, 23 no ceros y cuatro ceros, **p=2,384185791015625e-7**.
- Efecto biserial pareado `(W+ - W-) / (W+ + W-) = 1,00` sobre 23 no ceros. No significa una reducción del 100 % de H.

La tolerancia de concordancia entre lectores de CSV es **1e-10 puntos porcentuales**; no se redondea para el cálculo. La semilla de análisis no modifica las semillas originales de búsqueda, instancia ni demanda.

Los dominios comparten barrios, red y tasas, y no son una muestra aleatoria. El contraste supone signos independientes y simetría bajo el nulo. Por ello p e intervalos son resúmenes exploratorios condicionados al benchmark, no evidencia causal o poblacional ni propagación de incertidumbre de las tasas.

## Descomposición H

El script selecciona las 270 filas B/C al 5 %, conserva sus identificadores y verifica que `corridor_H + intersection_H = H` hasta error de coma flotante (residual máximo observado **1,4210854715202004e-13**). No calcula nuevos coeficientes, asociaciones ni visitas. No reconstruye componentes A que no estén en esa tabla.

La salida nueva contiene PAIRED_5PCT_135.csv, DOMAIN_AGGREGATES_27.csv, H_COMPONENTS_5PCT_270.csv y RESULTADOS_REPRODUCIDOS.json. Este último confirma concordancia con v2 e integridad de las entradas. Los CSV reproducidos son vistas portables de las mismas estadísticas, no sustituyen los originales.

## LaTeX y Overleaf

[Fuentes canónicas](../../paper/vehicles/main.tex), [suplemento](../../paper/vehicles/supplementary.tex) y [ZIP importable](Vehicles_Overleaf_Supervisor_Review_v2.zip). El ZIP contiene todos los recursos necesarios, con main.tex en la raíz y sin auxiliares de compilación. Importar como proyecto nuevo; usar XeLaTeX. Seleccionar supplementary.tex para el suplemento y volver después a main.tex.

Se ha comprobado localmente la compilación con **Tectonic 0.17.0, motor XeTeX/LaTeX**. No estaba disponible el ejecutable independiente xelatex ni se probó una cuenta real de Overleaf. La validación no afirma lo contrario. Con Tectonic ya instalado, estos comandos se ejecutan desde la raíz y usan directorios de salida nuevos:

```powershell
New-Item -ItemType Directory -Force ..\vehicles-v2-tex-main, ..\vehicles-v2-tex-supplement
tectonic --untrusted --keep-logs --keep-intermediates --outdir ..\vehicles-v2-tex-main paper/vehicles/main.tex
tectonic --untrusted --keep-logs --keep-intermediates --outdir ..\vehicles-v2-tex-supplement paper/vehicles/supplementary.tex
```

Tectonic resuelve BibTeX automáticamente. No se requiere ningún cálculo científico para obtener las figuras: se incluyen sus vectores originales. Los PDF pueden diferir en metadatos de fecha o motor aunque el contenido sea idéntico. La correspondencia fuente–PDF y las limitaciones de entorno constan en [VALIDACION_PUBLICACION.md](VALIDACION_PUBLICACION.md).

## Revisión ampliada de fuentes

[AUDITORIA_FASE1.md](AUDITORIA_FASE1.md) y [SOURCE_LOCATIONS.csv](analysis/SOURCE_LOCATIONS.csv) documentan modelos y preparación originales. Parte de esas rutas apunta a recursos históricos externos no incluidos en una copia compacta: son evidencia de la auditoría realizada, no prerrequisitos del script portable. Los scripts originales de preparación que editan fuentes o acceden a salidas locales no son el punto de entrada publicado para reproducir estadísticas.
