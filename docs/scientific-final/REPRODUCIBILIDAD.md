# Reproducción del análisis final

## Alcance y fuentes

La campaña está cerrada: 27 dominios, 135 comparaciones, 9 exactos N8 y 18 referencias preliminares. No ejecutar lanzadores de recuperación para analizarla. La auditoría de 474.088 referencias de certificados en 32 bases no cuenta soluciones únicas ni equivale a una nueva certificación geométrica.

`SOURCE_MANIFEST.json` conserva procedencia y SHA256. `evidence.json` es un paquete compacto de frentes, referencias, reportes y métricas; las geometrías, tasas, instancias, clientes y SQLite originales no se modifican. Se distingue cada semilla y estrategia. No se transfieren descubrimientos entre búsquedas.

## Instalación Windows PowerShell

```powershell
git clone https://github.com/santiagoteor/pareto_project.git
cd pareto_project
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-analysis.txt
.\.venv\Scripts\python.exe -B run.py analysis analyze
.\.venv\Scripts\python.exe -B run.py analysis figures
```

El análisis de evidencia compacta no necesita OSRM, GLIMS ni las bases SQLite. Requiere que evidence.json haya sido distribuido con sus hashes. Para reconstruir esa evidencia desde los resultados pesados locales: `python -B run.py analysis freeze`; verifica artefactos sellados y solo lee SQLite cuando falta una exportación. No ejecutar freeze en un clon sin resultados originales. Linux: previsto para el análisis compacto, todavía no validado.

## Notebooks

Instalar el kernel en el propio entorno (`python -m ipykernel install --sys-prefix --name vehicles-final --display-name "Vehicles final"`). Ejecutar 00 con Run All. Para validación automatizada, establecer JUPYTER_PATH al share/jupyter del entorno y ejecutar `python -B scripts/validate_final_notebooks.py`. Cada archivo usa un kernel nuevo. Los notebooks no adquieren caminos ni optimizan.

## Distribución y respaldo

`python -B scripts/package_final_analysis.py --output E:\TRANSFER\vehicles-final-analysis.zip` crea un paquete nuevo sin sobrescribir otro. Incluye manifiesto SHA256; es copia local, no respaldo externo. Copiar después a almacenamiento independiente y verificar el hash del ZIP. No se ha creado ni declarado un respaldo externo.

Para reproducir la campaña o consultar toda geometría hacen falta los artefactos originales enumerados por CONSOLIDATED_COMPLETION y SOURCE_MANIFEST, dominios preparados (`catalogue`, `instance`, `partition`, seis RateBundles y grupos físicos según cada MANIFEST), SQLite completos y snapshots originales. No duplicar bases por semilla. Los snapshots conservan la identidad histórica; una ejecución científica nueva utiliza el consumidor oficial con un nuevo run-id, no la cadena r3–r7.

## Ejecución científica nueva (no necesaria para análisis)

Consultar docs/OFFICIAL_ROUTING.md y los archivos preparados de cada dominio. `python -B run.py official --config PATH --run-id ID --seed 101 --validate-only` comprueba entradas; quitar validate-only ejecuta una búsqueda nueva. Repetir el mismo comando reanuda con identidad estricta, omitiendo trabajos completos. Un trabajo interrumpido sin checkpoint de búsqueda reinicia solo ese trabajo con su semilla original. No prometer reanudación a mitad de una iteración. El consumidor usa lock y escrituras atómicas. Nunca cambiar la fuente congelada de una ejecución activa.

Las instrucciones históricas de README/REPRODUCIBILITY para otros motores se conservan como evidencia, no constituyen el flujo de esta campaña final. Los recursos de adquisición OSRM, perfiles y derechos de distribución deben empaquetarse por separado antes de afirmar reproducción completa desde cero.
