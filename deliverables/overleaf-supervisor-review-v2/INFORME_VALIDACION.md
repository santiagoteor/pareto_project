# Informe de validación — Vehicles v2

## Entrega
**COMPILADA Y VERIFICADA PARA SEGUNDA REVISIÓN DE SUPERVISORES.** No es una aprobación para envío. Rama local `review/vehicles-supervisor-v2-20261209`, creada desde `review/vehicles-supervisor-20261209` (base `d73c977905327be0b1dbff3d2006574985ed0099`). Publicación de la rama de revisión autorizada posteriormente; véase VALIDACION_PUBLICACION.md para el estado actual. No se fusiona con main ni se conecta ninguna cuenta de Overleaf.

- Vehicles_Overleaf_Supervisor_Review_v2.zip: fuentes autocontenidas, main.tex y supplementary.tex en raíz; README_OVERLEAF.md, MDPI, bibliografía, figuras y CSV.
- Vehicles_Article_Supervisor_Review_v2.pdf: 14 páginas.
- Vehicles_Supplementary_E1_Supervisor_Review_v2.pdf: 10 páginas.
- AUDITORIA_FASE1.md: fuentes, especificación estadística, política espacial, estimandos y limitaciones.
- analysis/: script/entradas derivadas y resultados secundarios reproducibles; archivos fuente y anclas de línea en SOURCE_LOCATIONS.csv.
- reproduce_secondary.py y REPRODUCIBILIDAD.md: entrada portable publicada para reproducir los análisis. Los scripts originales de preparación se conservan localmente, pero no son necesarios para esta reproducción y no se publican como comandos portables.

## Cambios científicos y editoriales
Se mantienen título aprobado, A/B/C, WS/ε, H y C, dominio adquirido, semillas y presupuestos originales. Se amplían NB2, covariables, k, Bayes empírico, asignación fraccionaria y cruces físicos. Los 45 términos se verificaron contra modelos de producción coincidentes con la entrega original. La tabla temporal presenta los seis casos: EB mejora LL, pero historia bruta mejora MAE. Se explican ambos suelos de LL y la separación respecto a MAE y calibración.

El nuevo análisis al 5 % usa RESULTADOS_PRESUPUESTOS.csv, no los extremos de COMPARACIONES_EMPAREJADAS.csv. Primero se agregan las cinco diferencias emparejadas por dominio. Mediana adicional en 27 dominios: **4,14 pp**, IC bootstrap descriptivo 95 % **2,01–8,05**. Son 23 diferencias positivas y cuatro ceros; W=0, p bilateral exacta condicional=2,384185791015625e-7, efecto biserial=1,00 en los 23 no ceros. No son 100 % de reducción. Los **4,27 pp oficiales** sobre 135 pares se conservan como estimando distinto, junto a B **5,95 %** y C **9,75 %**. No se presupone que los dominios sean independientes o representativos: p e IC son exploratorios y condicionados al benchmark, no evidencia causal o poblacional.

La descomposición H usa 270 filas B/C ya almacenadas. Máximo residual al sumar componentes: 1,4210854715202004e-13. No se reconstruyó A ni se atribuyeron cambios restando medianas de componentes. Se añade interpretación operativa de capacidades y tours sin ordenar modos por seguridad.

La asociación de 50 m no se cambió: se documentan su alcance lateral, piezas paralelas largas admisibles, excepciones de nivel y falta de validación externa de la tolerancia. Los cero registros nuevos en preparaciones heredadas no se reinterpretan como ausencia de aproximaciones.

Las referencias principales a CSV se sustituyeron por 23 tablas suplementarias formales: 14 impresas y nueve electrónicas. Las secciones S1–S9 y Figura S1 siguen presentes. Tres referencias de métodos se verificaron y añadieron; Kerby se cita en Comprehensive Psychology según su aviso de republicación, conservando DOI. Los estados de acceso se documentan sin afirmar lecturas completas inexistentes.

## Comprobaciones de integridad y compilación
Se comprobó la inmutabilidad de todos los archivos de v1 inventariados en PRESERVATION.json y de evidence.json, analysis/MANIFEST.json, FINAL_RESULTS_135.csv y FINAL_STATUS.json. Todos los CSV y vectores originales incluidos permanecen idénticos a v1; se agregan solo tablas secundarias nuevas. E1/E2/E3 y sus configuraciones/certificados permanecen intactos. No hubo optimización, OSRM, ajuste estadístico, evaluación espacial ni certificación nueva.

Las fuentes editoriales canónicas de paper/vehicles se actualizaron después de compilar las copias v2; sus versiones previas están en before-canonical/. Las adiciones derivadas se guardan en supplementary/data/ sin sobrescribir los CSV existentes. No se modificó Research Explorer ni los cambios staged de otros trabajos.

Tectonic 0.17.0, motor XeTeX ya disponible. Artículo y suplemento compilan sin errores, citas/referencias indefinidas, caracteres ausentes ni cajas desbordadas. Los 23 números de tabla, S1–S9 y Figura S1 se verificaron contra el auxiliar generado. Revisión visual de todas las páginas y ampliaciones de tablas estadísticas. Se conservan fuera del ZIP los logs y vistas de revisión. ZIP verificado por CRC y hashes de cada entrada.

## Advertencias y revisión humana pendiente
1. Acordar si se mantiene el contraste inferencial y cómo se enmarca: los 27 dominios comparten barrios, red y tasas, y no son una muestra aleatoria. El Wilcoxon presupone signos independientes bajo un nulo simétrico; el bootstrap no cubre incertidumbre de coeficientes o demanda.
2. Revisar la presentación y las implicaciones de la aproximación de accesos de 50 m, especialmente excepciones de nivel. No se hizo una nueva validación de terreno ni sensibilidad de la tolerancia y no se aisló su contribución a H en cada solución seleccionada.
3. Confirmar procedencia, año monetario y justificación operativa de los costes de escenario; no se inventó calibración de mercado ni una referencia bibliográfica para esos valores.
4. Revisar con el responsable estadístico la explicación NB2/cuasi-verosimilitud, agrupación física y contraste LL/MAE. Las tasas y modelos no se tocaron.
5. Revisar finalmente la numeración y contenido de las tablas electrónicas, bibliografía y autoría antes del envío. No se realizó una nueva revisión bibliográfica exhaustiva.
6. Persisten avisos previos de plantilla: UTF-8 en lineno.sty, PDF 1.7 de figuras frente a salida predeterminada 1.5 y un párrafo underfull. No causan pérdida de texto ni desbordamientos observados. La importación real en Overleaf no se ha probado; seleccionar XeLaTeX siguiendo el README.

## Archivos incluidos
- `build_assets/logo-mdpi.pdf`
- `build_assets/logo-updates.pdf`
- `build_assets/PROVENANCE.json`
- `Definitions/journalnames.tex`
- `Definitions/logo-mdpi.eps`
- `Definitions/logo-orcid.pdf`
- `Definitions/logo-updates.eps`
- `Definitions/mdpi.bst`
- `Definitions/mdpi.cls`
- `Definitions/mdpi_apacite.bst`
- `Definitions/mdpi_apacite.sty`
- `Definitions/mdpi_chicago.bst`
- `Definitions/unicode.tex`
- `figures/budget-sensitivity.pdf`
- `figures/methodology-overview.pdf`
- `figures/planning-ABC.pdf`
- `figures/search-exact.pdf`
- `frontmatter.tex`
- `main.tex`
- `PACKAGE_MANIFEST.json`
- `preamble.tex`
- `README_OVERLEAF.md`
- `references.bib`
- `sections/01.tex`
- `sections/02.tex`
- `sections/03.tex`
- `sections/04.tex`
- `sections/05.tex`
- `sections/06.tex`
- `sections/07.tex`
- `sections/08.tex`
- `sections/09.tex`
- `SOURCE_PROVENANCE.json`
- `SUPPLEMENT_REFERENCE_MAP.json`
- `supplementary/data/BY_SIZE.csv`
- `supplementary/data/CLAIM_TRACEABILITY.csv`
- `supplementary/data/COMPARACIONES_EMPAREJADAS.csv`
- `supplementary/data/DOMAIN_AGGREGATES_27.csv`
- `supplementary/data/DOMAIN_STATISTICS.json`
- `supplementary/data/EPSILON_ORIGINAL.csv`
- `supplementary/data/FINAL_RESULTS_135.csv`
- `supplementary/data/FINAL_STATUS.json`
- `supplementary/data/H_COMPONENT_SUMMARY.csv`
- `supplementary/data/H_COMPONENTS_5PCT_270.csv`
- `supplementary/data/INITIAL_POOLS.csv`
- `supplementary/data/INVENTARIO_DEFINITIVO.csv`
- `supplementary/data/MODEL_METADATA.csv`
- `supplementary/data/MODEL_PARAMETERS.csv`
- `supplementary/data/OPERATIONAL_PARAMETERS.csv`
- `supplementary/data/PAIRED_5PCT_135.csv`
- `supplementary/data/RESULTADOS_PRESUPUESTOS.csv`
- `supplementary/data/ROBUSTEZ_SEMILLAS.csv`
- `supplementary/data/RUN_BASES_AND_METRICS.csv`
- `supplementary/data/SEEDS_AND_COSTS_27.csv`
- `supplementary/data/SELECTED_OPERATIONAL_SUMMARY.csv`
- `supplementary/data/SUBPROBLEMAS_EPSILON.csv`
- `supplementary/data/TEMPORAL_VALIDATION_6.csv`
- `supplementary/data/VALIDATION_COMPARISONS_ORIGINAL.csv`
- `supplementary/data/VALIDATION_METRICS_ORIGINAL.csv`
- `supplementary/expanded-e1.tex`
- `supplementary/figures/N50-budget-robustness.pdf`
- `supplementary.tex`
- `xetex_compat.tex`
