from pathlib import Path
import json,hashlib,csv,re,math,subprocess
R=Path.cwd();O=R/'docs/others/mario-v4-review-20261221';D=R/'deliverables/mario-v4-scientific-consolidation-20261221'
def put(name,text):(D/name).write_text(text,encoding='utf-8')
base='../../docs/others/mario-v4-review-20261221/'
put('LEEME_MARIO.md',f'''# Vehicles — revisión científica consolidada para coautores

Esta entrega acompaña la versión 4, sin reemplazar el manuscrito de Overleaf ni su suplemento editorial. Es material **para revisión**, no aprobación de envío.

1. Leer [Resumen ejecutivo](RESUMEN_EJECUTIVO.md).
2. Revisar [Textos propuestos para la v4](PROPUESTAS_CAMBIOS_V4.md): cambios concretos en inglés con fuentes y límites.
3. Consultar [Respuesta detallada]({base}RESPUESTA_A_MARIO_20261221.md), [auditoría DP]({base}AUDITORIA_PROGRAMACION_DINAMICA.md) y [bibliografía]({base}BIBLIOGRAFIA_2025_2026.md).
4. Para repetir comprobaciones: [Guía de reproducción](GUIA_REPRODUCCION_MARIO.md) y [validación](CONSOLIDATION_VALIDATION.json).
5. Acordar [Pendientes humanos](PENDIENTES_HUMANOS.md).

Los informes y CSV derivados tienen una única ubicación canónica enlazada; descargar el repositorio conserva esos enlaces. Esta carpeta aislada no contiene todos los inputs experimentales. El manifiesto de entrega enumera y verifica los archivos propios incluidos, sin paquetes pesados ni documentos completos ajenos.

**Resultados originales:** 27 dominios, 135 comparaciones, 376/405 objetivos ε alcanzados. **Análisis derivados:** estimación por dominios y comprobación post hoc S25. **Comprobaciones sintéticas:** DP frente a enumeración, sin nuevas rutas ni ciencia experimental.

El código y los archivos experimentales siguen en pareto_project; el repositorio de material suplementario de Mario conserva su función editorial. No se modificó ninguno de sus archivos. La entrega a Mario requiere todavía la revisión de Santiago; no se ha enviado ningún mensaje.
''')
put('RESUMEN_EJECUTIVO.md','''# Resumen ejecutivo

La auditoría encuentra coherencia numérica en las columnas cotejadas de 22 CSV. Table S25 se reproduce desde frentes E1 archivados; sus variantes son análisis secundarios, no experimentos nuevos. Las cifras de 4,27 pp (135 pares) y 4,14 pp (27 medianas por dominio) corresponden a estimandos distintos.

Hay dos aclaraciones relevantes: el pool reutilizado conserva preferencias de adquisición adicionales a las cuatro nominales, y los registros identifican al menos 274 caminos rechazados con etiqueta económica. No demuestran que se haya eliminado el camino de menor C de cada OD. Los registros no permiten dar una attrición histórica exhaustiva para los 27 dominios.

La DP de plan fijo tiene un argumento condicional de corrección: estado suficiente, continuidad compatible y dominancia en C/H/duración dentro del mismo estado. Las 24 comparaciones sintéticas en cuatro kernels pasan; no constituyen una prueba universal ni acreditan optimalidad de la búsqueda de planes o de la red vial completa.

La presencia de infraestructura ciclista en un corredor no equivale a kilómetros recorridos por una instalación. El coeficiente positivo del SPF ciclista tampoco es causal. Medir ese porcentaje requiere definición y procesamiento adicional de geometrías archivadas.

E1, E2/E3, la v2, el manuscrito y las webs permanecen intactos. Se conservaron los hashes de protección y los tres ZIP originales. El cotejo CSV y S25 pasan en un venv nuevo sin dependencias; los tests DP pasan en el entorno existente. No se ha validado una instalación completa en el ordenador de Mario ni la adaptación web en navegador.
''')
put('PENDIENTES_HUMANOS.md','''# Pendientes para coautores

- Aprobar qué textos de PROPUESTAS_CAMBIOS_V4.md incorporar, sin alterar el título aprobado ni los resultados.
- Revisar la suficiencia del estado DP y sus límites numéricos; la evidencia sintética no sustituye el argumento matemático.
- Confirmar el hardware histórico y la procedencia/fecha base de los parámetros económicos. No inferir calibración externa de una etiqueta del catálogo.
- Decidir si hace falta completar los registros históricos de descartes. Los desconocidos permanecen explícitos.
- Definir, si se quiere medir, infraestructura físicamente recorrida frente a presencia contextual en una calle. No requiere una nueva optimización, pero sí procesamiento adicional autorizado.
- Revisar la interpretación exploratoria de Wilcoxon/bootstrap, la receta S25 y los desempates; no interpretar H ni sus reducciones como probabilidades o accidentes evitados.
- Leer íntegramente las referencias que se elijan; distinguir artículos y preprint. No se incorporaron automáticamente al artículo.
- Acordar licencias/permisos, respaldo y publicación del código/datos, CRediT, financiación, conflictos, IA, correspondencia y envío final.
- Validar el Explorer adaptado en navegador y la instalación de Mario cuando corresponda. Ninguna de ambas está acreditada por esta entrega.
''')
# Update only audit wording that became stale with the authorized consolidation.
p=O/'README.md';s=p.read_text(encoding='utf-8');s+='\n## Entrega consolidada\n\nPunto de entrada: [LEEME_MARIO](../../../deliverables/mario-v4-scientific-consolidation-20261221/LEEME_MARIO.md). La consolidación posterior está autorizada para publicación en la rama de revisión; las restricciones de no publicación de la fase inicial no describen esa fase posterior. Los archivos remote/, PDF/textos de Mario y metadatos externos completos permanecen locales, fuera del commit.\n';p.write_text(s,encoding='utf-8')
p=O/'RESPUESTA_A_MARIO_20261221.md';s=p.read_text(encoding='utf-8');s=s.replace('creada desde ese HEAD, sin commits.','creada desde ese HEAD. La publicación posterior autorizada se registra en la entrega consolidada.');s=s.replace('No se ha integrado otra rama, modificado E1 ni publicado nada.','No se ha integrado otra rama ni modificado E1. La publicación posterior se limita a esta auditoría propia.');p.write_text(s,encoding='utf-8')
# Explicit allowlist: no external payload, PDF text, remote repository copies, databases or snapshots.
names=['README.md','RESPUESTA_A_MARIO_20261221.md','AUDITORIA_PROGRAMACION_DINAMICA.md','BIBLIOGRAFIA_2025_2026.md','REFERENCIAS_PROPUESTAS.bib','CITAS_Y_AFIRMACIONES.csv','BIBLIOGRAPHIC_EVIDENCE_PUBLIC.json','SOURCE_SNAPSHOT.json','TABLE_COMPARISON.json','S25_CROSSCHECK.csv','S25_CROSSCHECK.json','PATH_REJECTIONS_27.csv','PATH_REJECTION_DETAILS.json','ECONOMIC_REJECTED_EXAMPLES.json','DP_TEST_RESULTS.json','CODE_LOCATIONS.csv','CURRENT_MACHINE.json','DOMAIN_ARTIFACTS.json','EXPORTS.json','EXPLORER_LINKS.json','PRESERVATION.json','R3_DIRECTORY_INVENTORY.json','READ_ONLY_SUMMARY.json','audit_rejections.py','audit_s25.py','audit_sources.py','audit_tables.py','test_dp_audit.py','verify_bibliography.py','fetch_mario_tables.py']
paths=[str((O/n).relative_to(R)).replace('\\','/') for n in names]+[str(p.relative_to(R)).replace('\\','/') for p in D.glob('*.md')]
(D/'PUBLICATION_FILES.json').write_text(json.dumps(paths,indent=2),encoding='utf-8')
print('Prepared',len(paths),'explicit publication paths')