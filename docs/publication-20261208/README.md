# Resultados, Explorer y manuscrito para revisión

- EPSILON_ORIGINAL.csv: los 405 objetivos, extremos originales, fuentes, resultados independientes y testigos externos.
- INITIAL_POOLS.csv y RUN_BASES_AND_METRICS.csv: 135 pools compartidos y 1.215 trabajos (135 económicos, 675 ponderados C, 405 ε C); no se inventa una identidad física para incumbentes registrados solo como plan/objetivos.
- INDIVIDUAL_FRONTS.csv y DOMAIN_METRICS.csv: archivos individuales y unión certificada externa con referencias HV originales. El HV de dominio nunca sustituye al de una ejecución.
- selections/ y domains/: evidencia derivada completa local. Archivos voluminosos excluidos de Git; sus fuentes selladas se conservan. La web emplea representación comprimida y contexto visual muestreado, no métricas muestreadas.
- CLAIM_TRACEABILITY.csv, CITATION_REGISTER.csv y FIGURE_TRACEABILITY.csv: afirmación/campo/operación/valor, lectura bibliográfica previa y figuras fuente.
- browser/: capturas y recibo de pruebas reales de Chrome; pdf-review/: inspección editorial.
- SUPERVISOR.md: nota breve de resultados y límites. AUTHOR_REVIEW.md: decisiones humanas pendientes.

## Reproducción de los derivados (sin experimentos)

Desde la raíz, con el entorno existente y las fuentes archivadas:

```powershell
python -B scripts/publication_results.py
python -B scripts/compact_publication_web.py
python -B scripts/encode_publication_web.py
python -B scripts/prepare_publication_context.py
python -B scripts/enrich_publication_provenance.py
python -B scripts/prepare_publication_manuscript.py
python -B scripts/finalize_publication_evidence.py
python -B research-explorer/build.py --reuse-data
python -B research-explorer/tests/browser_publication.py
```

La lectura de archivos SQLite grandes puede tardar varios minutos. Ningún comando anterior ejecuta optimización, DP, certificación física, ajuste estadístico ni OSRM. Los controles de hashes y el modo SQLite de solo lectura protegen las entradas. El empaquetado/compilación se documentan en BUILD_AND_RELEASE.md. Publicación no equivale a aprobación científica: el artículo requiere revisión humana.
