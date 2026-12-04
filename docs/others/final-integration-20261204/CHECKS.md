# Correspondencia de restricciones y comprobaciones

| Comprobaci?n | DP fija | BR-CWS/ILS | Certificaci?n independiente | Reutilizaci?n oficial |
|---|---|---|---|---|
| Entregar cada cliente una vez | Counter en plan_front | propuestas can?nicas completas; DP final | Counter sobre plan | mismo plan y tours en clave; certificado previo |
| Capacidad por tour | fixed_tour/load | filtro screen/rebuild + DP | vuelve a sumar Demand | dominio incluye instancia y reglas |
| Duraci?n, preparaci?n, servicio | extensi?n de etiquetas y l?mite por tour | acepta solo factibles de DP | reconstrucci?n desde caminos f?sicos | claims exactos y dominio econ?mico |
| Orden, OD y continuidad | opciones dirigidas y continuation_valid | guiado no acredita; DP decide | comprueba OD y giros entre cada par | orden de tours/caminos y cat?logo hasheados |
| C | coeficientes aditivos GLIMS | preferencia C/H sin alterar C | recalcula con funci?n GLIMS y distancia/duraci?n | hash de funci?n econ?mica, reglas y claims |
| H lineal/nodal | coeficientes + estado de frontera, cierre | selecci?n ponderada/violaci?n epsilon; archivo de descubrimientos | replay de episodios y partici?n completa | tasas, partici?n, res?menes, c?digo y endpoint congelados |
| Dominancia | recursos solo en estados compatibles; frente C/H entre tours | archivo conservador; aceptaci?n independiente | NO demuestra ?ptimo global ni dominancia exacta de toda la red | no se cambia ning?n predicado |
| Admisibilidad epsilon | selecci?n de etiquetas | preferencia por violaci?n/coste | factibilidad f?sica NO equivale a admisibilidad epsilon | filtro de cada trabajo al consolidar |

La certificaci?n no es independiente de los datos: comparte cat?logo, reglas y funci?n econ?mica. S? recompone recorridos, magnitudes y episodios en lugar de confiar en la suma de etiquetas DP. No prueba legalidad vial completa, acierto estad?stico o ausencia de errores comunes a ambas implementaciones.

Se elimina solo replay redundante de una soluci?n f?sica id?ntica, no la comprobaci?n de una soluci?n nueva. El validador can?nico conserva literalmente el AST de validate_rows/certify/annotate del runtime r2. No se aplaza la certificaci?n hasta el frente global: una soluci?n posteriormente dominada podr?a revelar un error que debe detectarse. Cada archivo final por trabajo se certifica antes de declararlo completo.

El almac?n conserva certificados de lotes de hasta 64 filas: los errores m?ximos del lote son cotas conservadoras para sus miembros, no errores medidos individualmente. Cada lote se confirma transaccionalmente. Un trabajo interrumpido sin manifiesto completo se repite con la misma semilla; certificados v?lidos ya confirmados pueden reutilizarse. No se importa su trayectoria ni un incumbent parcial.
