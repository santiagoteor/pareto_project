# Estado de entrega v2 — 9 diciembre 2026

COMPLETADO TÉCNICAMENTE; PENDIENTE DE REVISIÓN HUMANA. Rama local: review/vehicles-supervisor-v2-20261209; base d73c977 de review/vehicles-supervisor-20261209. Publicación de la rama v2 autorizada posteriormente; consultar VALIDACION_PUBLICACION.md. Sin merge a main.

Entregables: Vehicles_Overleaf_Supervisor_Review_v2.zip; Vehicles_Article_Supervisor_Review_v2.pdf (14 páginas); Vehicles_Supplementary_E1_Supervisor_Review_v2.pdf (10 páginas). Entrada editorial publicada: paper/vehicles/main.tex. project/ conserva una copia local de preparación, no necesaria en GitHub. Fuentes canónicas con finales de línea conservados según HEAD; git diff --check de paper/vehicles pasa. No se modificaron los archivos E1 protegidos ni la web; cambios previos staged E2/E3 se preservaron.

Validación: VALIDATION.json e INFORME_VALIDACION.md; fuentes científicas y limitaciones en AUDITORIA_FASE1.md. Los 75 archivos inventariados de v1 permanecen hash-idénticos. Veintitrés tablas suplementarias verificadas (14 impresas, 9 electrónicas); secciones S1–S9 y Figura S1 presentes. Sin referencias/citas indefinidas, caracteres ausentes ni desbordamientos. Avisos previos de plantilla documentados.

Análisis secundario: script analyze_evidence.py, plan y CSV/JSON en analysis/. Diferencias al 5 % emparejadas por semilla y agregadas por 27 dominios: mediana 4,14 pp, IC bootstrap 2,01–8,05; 23 positivos, cuatro ceros; W=0, p condicional 2,384185791015625e-7, biserial 1,00 sobre 23 no ceros. No sustituir los 4,27 pp oficiales de 135 parejas. Revisar independencia/simetría y carácter exploratorio antes de dar interpretación inferencial.

No se debe ejecutar de nuevo optimización, ajuste de tasas, OSRM o certificación para completar esta entrega. No repetir los scripts sobre las salidas existentes: contienen protecciones contra sobrescritura y actualizaciones canónicas ya aplicadas. Para cambios posteriores editar únicamente las fuentes de revisión y volver a compilar/validar en una carpeta nueva.

Pendientes humanos: interpretación del contraste y bootstrap; alcance/excepciones de aproximación espacial 50 m; fuente/año de precios y costes; aprobación de explicación SPF/EB y LL/MAE; revisión final de tablas electrónicas, bibliografía y autoría. La subida real a Overleaf no se ha probado ni autorizado externamente.

## Publicación técnica cerrada
Rama v2 publicada; primer push verificado en 72f5282b1270de5fae7959d70ccc3adfdf405c15. Siete enlaces principales HTTP 200. PR automática rechazada por permisos de integración (403); apertura manual y mensaje para colaboradores en VALIDACION_PUBLICACION.md. Sin merge ni release. Ciencia y v1 preservadas.
