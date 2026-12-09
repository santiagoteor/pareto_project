# Vehicles — v2 para revisión de supervisores, 9 de diciembre de 2026

Esta versión permite revisar el artículo, consultar sus fuentes y reproducir los análisis secundarios. **No está aceptada por Mario ni aprobada para envío a la revista.** El trabajo permanece en la rama `review/vehicles-supervisor-v2-20261209`; no se fusiona con main. Por ahora toda la entrega se centraliza en este repositorio.

## Leer primero

1. [Artículo PDF v2](deliverables/overleaf-supervisor-review-v2/Vehicles_Article_Supervisor_Review_v2.pdf) — 14 páginas.
2. [Suplemento PDF v2](deliverables/overleaf-supervisor-review-v2/Vehicles_Supplementary_E1_Supervisor_Review_v2.pdf) — 10 páginas, secciones S1–S9 y Figura S1.
3. [ZIP autocontenido para Overleaf](deliverables/overleaf-supervisor-review-v2/Vehicles_Overleaf_Supervisor_Review_v2.zip). Importar como proyecto nuevo; seleccionar XeLaTeX y main.tex. Para el suplemento, seleccionar temporalmente supplementary.tex. No se ha modificado ningún proyecto remoto de Overleaf.

Título: *Integrating Road Safety into Last-Mile Distribution Planning: A Multi-Objective Optimization Approach Using Open Data from Barcelona*.

## Pregunta y comparación científica
¿Cómo integrar información histórica relacionada con la seguridad vial en la planificación de última milla y qué compromisos aparecen entre coste e indicador histórico H?

- **A:** planificación orientada al coste.
- **B:** optimización biobjetivo de caminos físicos manteniendo agrupación y orden de A.
- **C:** optimización integrada de agrupaciones, órdenes y caminos.

Estas estrategias no son los métodos WS y ε-restricción: ambos son optimizadores activos independientes dentro del diseño.

H suma distancia de corredor por tasa histórica modal y episodios de visita a cruces físicos por su tasa anual. Sus unidades son equivalentes anuales de participación histórica asociados al itinerario. **No es una probabilidad individual de accidente, una medida causal de riesgo ni una estimación de accidentes evitados.** No ordena modos por seguridad real.

## Resultados que conviene conocer

La campaña E1 contiene 27 dominios, 135 comparaciones A/B/C y cinco semillas de búsqueda sobre cada instancia fija. Al 5 % de sobrecoste, las reducciones medianas oficiales de H son **5,95 % para B** y **9,75 % para C**; la mejora adicional emparejada es **4,27 puntos porcentuales**, no la resta de esas medianas marginales.

La nueva estadística secundaria agrega primero las cinco diferencias por dominio: mediana de **4,14 puntos**, intervalo bootstrap descriptivo del 95 % **2,01–8,05**. Es otro estimando y no sustituye los 4,27 puntos oficiales. El contraste firmado usa 23 dominios positivos y cuatro ceros; sus supuestos y límites están explicitados.

Las nueve referencias N8 son exactas dentro del multigrafo adquirido; las 18 N20/N50 son preliminares. De 405 objetivos ε, las búsquedas originales alcanzaron 376. Los testigos externos admisibles de los otros 29 no se atribuyen a éxitos de esas búsquedas. Los pilotos posteriores no se incorporan a esta entrega científica.

## Fuentes, comprobaciones y reproducción

- [Fuentes LaTeX canónicas](paper/vehicles/main.tex) y [suplemento editable](paper/vehicles/supplementary.tex).
- [Guía de reproducibilidad](deliverables/overleaf-supervisor-review-v2/REPRODUCIBILIDAD.md): comandos que solo leen archivos publicados y escriben en una carpeta nueva.
- [Auditoría de fuentes y estimandos](deliverables/overleaf-supervisor-review-v2/AUDITORIA_FASE1.md).
- [Validación editorial](deliverables/overleaf-supervisor-review-v2/INFORME_VALIDACION.md) y [validación de publicación desde copia aislada](deliverables/overleaf-supervisor-review-v2/VALIDACION_PUBLICACION.md).
- [Resumen numérico secundario](deliverables/overleaf-supervisor-review-v2/analysis/DOMAIN_STATISTICS.json) y [datos de presupuesto](paper/vehicles/supplementary/data/RESULTADOS_PRESUPUESTOS.csv).
- [Licencias y atribuciones](deliverables/overleaf-supervisor-review-v2/LICENCIAS_Y_ATRIBUCIONES.md).

El ZIP y los PDF v1 se conservan sin cambios en el equipo de origen; esta publicación añade v2 y no sustituye la evidencia E1. No contiene archivos temporales, bases de datos completas ni una nueva versión de Research Explorer.

## Qué revisar y cómo comentar

Revisar claridad de la contribución, discusión A/B/C y por modo/tamaño, interpretación SPF–EB y LL/MAE, alcance de H y presentación de resultados. Permanecen pendientes el uso inferencial del Wilcoxon/bootstrap con dominios dependientes, el alcance de la aproximación espacial de 50 m y sus excepciones, y la justificación/año monetario de los costes de escenario.

Enviar comentarios indicando sección y página, o comentar en la Pull Request de revisión cuando esté disponible. La aprobación científica, la autoría y las declaraciones editoriales finales requieren decisión humana; ni publicar esta rama ni superar las comprobaciones técnicas implica aprobación del manuscrito.
