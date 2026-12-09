"""Finalize derived tables and human-readable evidence; no scientific engine imports."""
from pathlib import Path
import json,csv,re,base64,gzip,statistics,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/publication-20261208';PAPER=ROOT/'paper/vehicles';OLD=Path('E:/UPV/Proyectos/Otros/ClaudeGPT/test/Scientific-Papers/Paper_Vehicles/03_methodology/chatgpt/paper')
def table(name,rows):
 with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def rows(name):return list(csv.DictReader((OUT/name).open(encoding='utf-8-sig')))
def main():
 metrics=[]
 for p in (ROOT/'research-explorer/reporting/publication').glob('*-domain.js'):
  s=p.read_text(encoding='utf-8');z=base64.b64decode(re.search(r'atob\(("[^"]+")\)',s)[1].strip('"'));d=json.loads(gzip.decompress(z));metrics.append(dict(case=d['case'],certified_physical=d['total_certified'],front_physical=d['front_physical_total'],raw_objective_vectors=len(d['front']),HV=d['HV'],reference_C=d['reference'][0],reference_H=d['reference'][1],source='docs/publication-20261208/domains/'+d['case']+'.json',scope='External certified union; never credited to a selected seed'))
 table('DOMAIN_METRICS.csv',metrics)
 trace=rows('CLAIM_TRACEABILITY.csv');trace.extend([
 dict(claim='Completed domains',source='docs/scientific-final/source/CONSOLIDATED_COMPLETION.json',field='domains',operation='length of sealed list',value=27),
 dict(claim='Paired comparisons',source='docs/scientific-final/source/CONSOLIDATED_COMPLETION.json',field='cases',operation='length of sealed list',value=135),
 dict(claim='Independent epsilon targets attained',source='docs/publication-20261208/EPSILON_ORIGINAL.csv',field='attained',operation='count true out of 405 original epsilon jobs',value=376),
 dict(claim='Missed targets with certified compatible witness',source='docs/publication-20261208/EPSILON_ORIGINAL.csv',field='attained,external_admissible_physical',operation='count false with external_admissible_physical > 0',value=29),
 dict(claim='Search wall time, seconds',source='docs/scientific-final/analysis/SUMMARY.json',field='case_seed_search_seconds',operation='sealed sum; not calendar duration',value=37794.10082049995),
 dict(claim='Weighted full exact N8 recovery',source='docs/scientific-final/analysis/SUMMARY.json',field='exact_recovery_by_method.weighted_sum.complete',operation='count; denominator 45 case-seed views',value=45),
 dict(claim='Epsilon full unconstrained exact N8 recovery',source='docs/scientific-final/analysis/SUMMARY.json',field='exact_recovery_by_method.epsilon_constraint.complete',operation='count; distinct from attaining all constrained optima',value=5),
 dict(claim='C economic boundary',source='resources/glims-dependency.json',field='functions.calculate_direct_route_operating_cost',operation='source-confirmed distance cost plus travel/service labor; preparation excluded from billed duration',value='C=c_km D + c_hour (T-r preparation)/60')])
 trace=list({r['claim']:r for r in trace}.values())
 table('CLAIM_TRACEABILITY.csv',trace)
 reg=json.loads((OLD/'bibliography/REFERENCE_REGISTER.json').read_text(encoding='utf-8'));citations=set()
 for p in (PAPER/'sections').glob('*.tex'):
  for group in re.findall(r'\\cite\{([^}]+)\}',p.read_text(encoding='utf-8')):citations.update(group.split(','))
 rr=[]
 for x in reg['references']:
  if x['id'] in citations:
   rr.append(dict(key=x['id'],title=x.get('title'),doi=x.get('doi'),reading_evidence=json.dumps({k:v for k,v in x.items() if any(t in k.lower() for t in ['read','status','verif','source'])},ensure_ascii=False),used_in=';'.join(p.name for p in (PAPER/'sections').glob('*.tex') if x['id'] in p.read_text(encoding='utf-8'))))
 table('CITATION_REGISTER.csv',rr)
 src=ROOT/'docs/scientific-final/analysis/FIGURAS_ARTICULO';figs=[]
 for p in (PAPER/'figures').glob('*.pdf'):
  original=src/p.name;assert p.read_bytes()==original.read_bytes();figs.append(dict(figure=p.name,source=original.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),selection='Representative predeclared seed 101 or all-five-seed budget figure; unchanged archived data'))
 table('FIGURE_TRACEABILITY.csv',figs)
 (OUT/'SUPERVISOR.md').write_text('''# Nota para revisión del supervisor

## Resultado principal

El estudio compara una referencia económica A, selección biobjetivo de caminos B manteniendo sus tours y orden, y planificación integrada C. La campaña principal está completa: 27 dominios, 135 comparaciones emparejadas y cinco semillas por dominio; 9 referencias exactas N8 y 18 preliminares N20/N50.

Con un margen de coste del 5 %, la reducción mediana de H es **5,95 % en B** y **9,75 % en C**. La ventaja adicional mediana calculada dentro de cada pareja es **4,27 puntos porcentuales**. No es la resta de las dos medianas. Hay 1.074 selecciones disponibles de 1.080; las seis ausencias corresponden a C sin sobrecoste.

Las búsquedas ε originales alcanzan **376/405 objetivos**. Los 29 no alcanzados disponen de testigos certificados compatibles externos: son limitaciones de recuperación de búsqueda, no pruebas de infactibilidad. Los testigos no se atribuyen a las ejecuciones originales. En N8 los 135 subproblemas alcanzan el coste admisible exacto a precisión numérica, aunque tres umbrales no reconstruyen necesariamente el frente global completo.

## Interpretación

La aportación es distinguir cuánto puede reducirse el índice histórico sin reorganizar entregas y qué beneficio adicional ofrece cambiar agrupaciones y órdenes. H suma contribuciones anuales de corredores e intersecciones, con componentes reportables por separado. No mide probabilidades personales ni accidentes evitados. Los modos tienen grupos y coeficientes diferentes; no deben ordenarse por seguridad absoluta. Las semillas describen variación algorítmica sobre demanda fija, no incertidumbre estadística urbana.

## Material para revisión

Research Explorer: research-explorer/index.html. Borrador completo: paper/vehicles/main.tex y main.pdf. Tablas y trazabilidad: docs/publication-20261208/. El proyecto ZIP es importable en un proyecto Overleaf nuevo. Los resultados cooperativos complementarios permanecen como capa externa separada, no sustituyen la campaña principal.

Antes de envío: confirmar autoría, afiliaciones/correspondencia, declaraciones editoriales y derechos/depósito; revisar interpretación estadística y selección final de figuras. La rama local no se fusiona. La distribución remota del paquete MDPI debe resolverse porque el repositorio es público y la plantilla está destinada a revisión/envío.
''',encoding='utf-8')
 (OUT/'README.md').write_text('''# Resultados, Explorer y manuscrito para revisión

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
python -B scripts/prepare_publication_manuscript.py
python -B scripts/finalize_publication_evidence.py
python -B research-explorer/build.py --reuse-data
python -B research-explorer/tests/browser_publication.py
```

La lectura de archivos SQLite grandes puede tardar varios minutos. Ningún comando anterior ejecuta optimización, DP, certificación física, ajuste estadístico ni OSRM. Los controles de hashes y el modo SQLite de solo lectura protegen las entradas. El empaquetado/compilación se documentan en BUILD_AND_RELEASE.md. Publicación no equivale a aprobación científica: el artículo requiere revisión humana.
''',encoding='utf-8')
 print(json.dumps(dict(domains=len(metrics),citation_records=len(rr),figures=len(figs),trace_rows=len(trace))))
if __name__=='__main__':main()
