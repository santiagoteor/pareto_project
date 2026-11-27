"""Paired, mode-specific descriptive analysis of frozen contextual results."""
from collections import Counter
from pathlib import Path
import html,json
from support import read,write
from isolation import sha

MODE_GROUP={'driving':'motorised','cycling':'cycling','walking':'pedestrian'}


def sign(value):
    # Numerical equality tolerance only, not a scientific coverage/effect cutoff.
    return 0 if abs(value)<=1e-10 else 1 if value>0 else -1


def category(cost,proxy):
    c,p=sign(cost),sign(proxy)
    return {(-1,-1):'lower_cost_lower_proxy',(1,-1):'higher_cost_lower_proxy',
            (-1,1):'lower_cost_higher_proxy',(1,1):'higher_cost_higher_proxy'}.get((c,p),'tie_cost_or_proxy')


def sensitivity_status(primary,excluded):
    a,b=sign(primary),sign(excluded)
    if a==b:return 'stable_nonzero_direction' if a else 'stable_proxy_tie'
    if a and b:return 'direction_reversal'
    if a:return 'effect_disappears'
    return 'effect_emerges'


def unknown_signature(association):
    """Observable directed unresolved traversals, not universal internal arc IDs."""
    return Counter((p.get('segment'),p['u'],p['v'],p['rule'],round(p['osrm_m'],8))
                   for p in association['pieces'] if p['kind']=='unknown' and p['osrm_m']>1e-8)


def metrics(row,group):
    total=row['annotated_distance_m'];removed=row['additional_context_unspecified_level_m']
    return dict(cost_eur=row['cost_eur'],distance_km=row['distance_km'],duration_min=row['total_duration_min'],
                linear_proxy_events_per_year=row['corridor']['linear_observed_proxy_events_per_year'][group],
                nodal_unique_events=row['nodal']['confirmed_event_counts'][group],
                nodal_events_per_distinct_intersection_year=row['nodal']['confirmed_events_per_distinct_intersection_year'][group],
                confirmed_visits=row['nodal']['confirmed_visits'],pending_visits=row['nodal']['pending_visits'],
                context_coverage=row['context_supported_fraction'],corridor_coverage=row['corridor_context_fraction'],
                unknown_m=row['unassociated_context_m'],
                linear_proxy_excluding_new_unspecified_levels=row['sensitivity']['exclude_new_unspecified_levels']['linear_observed_proxy_events_per_year'][group],
                coverage_excluding_new_unspecified_levels=row['context_supported_fraction']-removed/total,
                unknown_m_excluding_new_unspecified_levels=row['unassociated_context_m']+removed,
                confirmed_corridor_events=row['corridor']['confirmed_event_counts'][group],
                candidate_corridor_events=row['corridor']['candidate_only_event_counts'][group],
                candidate_nodal_events=row['nodal']['candidate_only_event_counts'][group],
                candidate_union_events=row['candidate_event_union_counts'][group])


def paired(parent,variant,same_unknown_signature):
    if parent['mode']!=variant['mode'] or parent['delivery_order_identity']!=variant['delivery_order_identity']:
        raise ValueError('Pair must retain mode and logistics plan')
    group=MODE_GROUP[variant['mode']];a=metrics(parent,group);b=metrics(variant,group)
    delta={k:b[k]-a[k] if a[k] is not None and b[k] is not None else None for k in a}
    status=sensitivity_status(delta['linear_proxy_events_per_year'],delta['linear_proxy_excluding_new_unspecified_levels'])
    return dict(parent=parent['id'],variant=variant['id'],mode=variant['mode'],group=group,
                logistic_plan=variant['delivery_order_identity'],parent_path=parent['physical_identity'],variant_path=variant['physical_identity'],
                parent_metrics=a,variant_metrics=b,delta=delta,
                category=category(delta['cost_eur'],delta['linear_proxy_events_per_year']),
                level_sensitivity=status,same_unknown_directed_traversals=same_unknown_signature,
                same_pending_visit_count=a['pending_visits']==b['pending_visits'],
                descriptive_direction_stable=status=='stable_nonzero_direction',
                full_route_ordering_identifiable=False,
                interpretation='observed_partial_descriptor_only; unresolved support differs' if not same_unknown_signature else 'observed_partial_descriptor_only; matching unresolved intervals is not a validated full risk model')


def summarize(pairs):
    requested=('lower_cost_lower_proxy','higher_cost_lower_proxy','lower_cost_higher_proxy')
    examples={}
    for label in requested:
        found=[p for p in pairs if p['category']==label]
        # Deterministic largest absolute proxy difference, no new route selection.
        examples[label]=sorted(found,key=lambda p:(-abs(p['delta']['linear_proxy_events_per_year']),p['variant']))[0] if found else None
    changed=[p for p in pairs if p['level_sensitivity'] not in ('stable_nonzero_direction','stable_proxy_tie')]
    examples['direction_changes_or_disappears_with_levels']=sorted(changed,key=lambda p:p['variant'])[:3]
    # An example whose observed reduction cannot identify a whole-route reduction.
    vulnerable=[p for p in pairs if sign(p['delta']['linear_proxy_events_per_year'])<0 and not p['same_unknown_directed_traversals']]
    examples['partial_reduction_with_changed_unknown_support']=sorted(vulnerable,key=lambda p:(-abs(p['delta']['linear_proxy_events_per_year']),p['variant']))[0] if vulnerable else None
    return dict(pairs=len(pairs),categories=dict(Counter(p['category'] for p in pairs)),
                level_sensitivity=dict(Counter(p['level_sensitivity'] for p in pairs)),
                same_unknown_traversals=sum(p['same_unknown_directed_traversals'] for p in pairs),
                full_route_orderings_identifiable=0,
                by_mode=[dict(mode=m,group=g,pairs=sum(p['mode']==m for p in pairs),
                              categories=dict(Counter(p['category'] for p in pairs if p['mode']==m)),
                              level_sensitivity=dict(Counter(p['level_sensitivity'] for p in pairs if p['mode']==m))) for m,g in MODE_GROUP.items()],
                examples=examples)


def execute_groups(root,cfg,run,external):
    source=root/cfg['compare_modality_groups']['source'];inputs={}
    for name,h in read(source/'SUCCESS.json')['outputs'].items():
        path=source/name;assert sha(path)==h;inputs[str(path)]=h
    inputs[str(source/'SUCCESS.json')]=sha(source/'SUCCESS.json')
    rows=read(source/'solutions.json');assert len(rows)==153;by={r['id']:r for r in rows};assert len(by)==153
    previous=read(source/'path_comparisons.json');assert len(previous)==95
    signatures={}
    def unresolved(row):
        if row['id'] not in signatures:signatures[row['id']]=unknown_signature(read(source/'associations'/(row['id']+'.json')))
        return signatures[row['id']]
    pairs=[]
    for old in previous:
        parent,variant=by[old['parent']],by[old['solution']]
        assert variant['parent_logistic_solution']==parent['id']
        pair=paired(parent,variant,unresolved(parent)==unresolved(variant))
        assert abs(pair['delta']['cost_eur']-old['delta_cost_eur'])<1e-10
        assert abs(pair['delta']['linear_proxy_events_per_year']-old['delta_linear_observed_proxy'][pair['group']])<1e-10
        pairs.append(pair)
    assert len(pairs)==95 and len({p['variant'] for p in pairs})==95
    summary=summarize(pairs);write(run/'pairs.json',pairs);write(run/'summary.json',summary)
    render_table(run,pairs);update_summary(root,run,summary)
    for path,h in inputs.items():assert sha(Path(path))==h,'Frozen contextual result changed'
    write(run/'inputs_sha256.json',inputs)
    write(run/'regression.json',dict(source_solutions=153,paired_comparisons=95,cost_distance_duration_identity_changes=0,
                                   previous_group_delta_differences=0,event_changes=0,http_requests=0,routes_generated=0))
    return dict(status='complete_mode_group_paired_comparisons',pairs=95,source_solutions=153,http_requests=0,new_routes=0,regression_differences=0,pareto_declared=False)


def render_table(run,pairs):
    headers=['Plan padre → camino','Modalidad / grupo','Coste EUR: padre → variante (Δ)','km: padre → variante (Δ)',
             'min: padre → variante (Δ)','Proxy lineal eventos/año: padre → variante (Δ)',
             'Eventos nodales únicos 2024–25: padre → variante (Δ)',
             'Cobertura contextual: padre → variante (Δ p.p.)','No asociado m: padre → variante (Δ)',
             'Sin niveles nuevos: proxy padre → variante (Δ)','Sin niveles nuevos: cobertura padre → variante (Δ p.p.)',
             'Sin niveles nuevos: no asociado m padre → variante (Δ)','Visitas pendientes: padre → variante',
             'Eventos candidatos unión: padre → variante','Sensibilidad de dirección','Categoría descriptiva','Tramos desconocidos idénticos']
    page='''<!doctype html><meta charset="utf-8"><title>95 parejas: coste y participación histórica</title>
<style>body{font:14px system-ui;margin:20px}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:7px}thead{position:sticky;top:0;background:#eef3f8}td{white-space:nowrap}p{max-width:1100px}</style>
<h1>95 parejas: mismo plan, distinto camino</h1>
<p>Δ = variante − padre. driving→motorised; cycling→cycling; walking→pedestrian. Grupos superpuestos. Proxy lineal parcial de eventos históricos/año; recuentos nodales únicos del periodo separados. Cobertura incluye corredores contextuales e intersecciones respaldadas; no asociado incluye ambos tipos de huecos. Ningún dato desconocido se imputa a cero. Sin suma lineal/nodal ni Pareto.</p>
<p>La sensibilidad excluye únicamente asociaciones contextuales NUEVAS con nivel no especificado, no todas las firmas desconocidas del soporte anterior. Igual signo es estabilidad descriptiva ante esta prueba, no comparabilidad de recorrido completo. Todas las parejas tienen distinta composición de tramos desconocidos. La igualdad numérica usa tolerancia 1e−10 para coma flotante, no un umbral científico de cobertura. Datos completos y precisión original en <a href="pairs.json">pairs.json</a>.</p><table><thead><tr>'''+''.join('<th>'+h+'</th>' for h in headers)+'</tr></thead><tbody>'
    for p in pairs:
        a,b,d=p['parent_metrics'],p['variant_metrics'],p['delta']
        def cell(key,digits=3,factor=1):
            if a[key] is None or b[key] is None:return 'sin dato'
            return f"{a[key]*factor:.{digits}f} → {b[key]*factor:.{digits}f} ({d[key]*factor:+.{digits}f})"
        cells=[p['parent']+' → '+p['variant'],p['mode']+' / '+p['group'],cell('cost_eur',6),cell('distance_km'),cell('duration_min'),cell('linear_proxy_events_per_year',6),cell('nodal_unique_events',0),cell('context_coverage',3,100),cell('unknown_m'),cell('linear_proxy_excluding_new_unspecified_levels',6),cell('coverage_excluding_new_unspecified_levels',3,100),cell('unknown_m_excluding_new_unspecified_levels'),cell('pending_visits',0),cell('candidate_union_events',0),p['level_sensitivity'],p['category'],str(p['same_unknown_directed_traversals'])]
        page+='<tr>'+''.join('<td>'+html.escape(c)+'</td>' for c in cells)+'</tr>'
    (run/'table.html').write_text(page+'</tbody></table>',encoding='utf-8')


def update_summary(root,run,summary):
    relative=run.relative_to(root).as_posix()
    lines=['|Modalidad / grupo|Parejas|Menor coste / menor proxy|Mayor coste / menor proxy|Menor coste / mayor proxy|Mayor coste / mayor proxy|Empate|','|---|---:|---:|---:|---:|---:|---:|']
    for r in summary['by_mode']:
        c=r['categories'];lines.append(f"|{r['mode']} / {r['group']}|{r['pairs']}|{c.get('lower_cost_lower_proxy',0)}|{c.get('higher_cost_lower_proxy',0)}|{c.get('lower_cost_higher_proxy',0)}|{c.get('higher_cost_higher_proxy',0)}|{c.get('tie_cost_or_proxy',0)}|")
    examples=[]
    labels={'lower_cost_lower_proxy':'Menor coste y menor proxy','higher_cost_lower_proxy':'Mayor coste y menor proxy','lower_cost_higher_proxy':'Menor coste y mayor proxy'}
    for key,label in labels.items():
        p=summary['examples'][key]
        if p is None:examples.append(f'- {label}: no existe en las 95 parejas.');continue
        a,b,d=p['parent_metrics'],p['variant_metrics'],p['delta']
        examples.append(f"- {label}: {p['parent']} → {p['variant']} ({p['group']}): coste {a['cost_eur']:.6f} → {b['cost_eur']:.6f} EUR (Δ {d['cost_eur']:+.6f}); proxy {a['linear_proxy_events_per_year']:.6f} → {b['linear_proxy_events_per_year']:.6f} eventos históricos/año (Δ {d['linear_proxy_events_per_year']:+.6f}); cobertura {a['context_coverage']:.3%} → {b['context_coverage']:.3%}; no asociado {a['unknown_m']:.2f} → {b['unknown_m']:.2f} m. Nodal {a['nodal_unique_events']} → {b['nodal_unique_events']} eventos únicos del grupo, separado.")
    text=f'''# Coste y siniestralidad histórica por grupo modal: resumen actual

[Tabla única de las 95 parejas]({relative}/table.html) · [Datos completos de esa tabla]({relative}/pairs.json) · [Resumen reproducible]({relative}/summary.json).

Se reutilizan íntegramente las 153 soluciones y la evaluación contextual sellada, sin nuevas rutas, costes, asociaciones o accidentes. driving usa motorised, cycling usa cycling y walking usa pedestrian. Son proxies de participación histórica, no lesiones de repartidores ni exposición individual. Grupos superpuestos, sin duplicación dentro de cada grupo. Motorised incluye VMP con motor y ferrocarril documentados, y cycling no identifica exclusivamente cargobicicletas de reparto.

## Resultado de las 95 comparaciones con el mismo plan padre

'''+ '\n'.join(lines)+'''

Δ siempre es variante menos padre. Las categorías usan el proxy lineal observado, sin sumar el componente nodal; no son dominancia ni una frontera. Tolerancia1e-10 solo para igualdad numérica, sin umbrales científicos de cobertura.

## Ejemplos reales

'''+ '\n'.join(examples)+f'''

Ejemplos elegidos reproduciblemente por mayor diferencia absoluta del proxy dentro de cada categoría y desempate por ID. No se generan ni seleccionan rutas nuevas.

## Sensibilidad y comparabilidad

{summary['level_sensitivity'].get('stable_nonzero_direction',0)} diferencias no nulas conservan signo al excluir asociaciones contextuales nuevas con nivel no especificado; {summary['level_sensitivity'].get('stable_proxy_tie',0)} empates siguen siendo empates. No existen inversiones de signo ni efectos que desaparezcan o emerjan en esta colección bajo esa sensibilidad. La magnitud y cobertura sí pueden cambiar: se muestran los valores de ambos escenarios en cada pareja.

**Ninguna de las 95 parejas conserva idéntica composición observable de tramos desconocidos.** La prueba compara multisets de intervalos dirigidos sin asociación (segmento, nodos ordenados, causa y longitud), conservando repeticiones; no compara solo un porcentaje agregado ni presupone IDs universales de arcos. Igual signo en esta sensibilidad es estabilidad del descriptor parcial, no cancelación demostrada de lo desconocido. Las 95 comparaciones de recorrido completo siguen sin ser identificables; ni siquiera una menor longitud desconocida garantiza menor carga histórica allí. Visitas pendientes y candidatos inciertos del mismo grupo se mantienen separados. Excluir niveles nuevos no resuelve niveles desconocidos heredados ni errores/candidatos de localización de accidentes.

Proxy lineal: suma por corredor de longitud recorrida en km × accidentes confirmados del grupo/(km de referencia × 2 años), unidades eventos históricos/año como descriptor parcial. Repeticiones incrementan el descriptor, no los recuentos únicos de accidentes. Nodal: accidentes únicos del grupo en intersecciones con visitas confirmadas, periodo2024–2025, además de visitas pendientes; no se multiplica por visitas ni se suma al lineal. Los candidatos conservan identidad y no se reparten entre unidades. La cobertura contextual combina corredores e intersecciones respaldadas, no equivale a exposición específica de instalaciones. La tabla incluye distancia, duración, coste, proxies, nodal, cobertura, longitud no asociada y sensibilidad de ambos miembros, con sus diferencias.

## Decisión metodológica

Hay señal descriptiva suficiente para estudiar un compromiso coste–proxy parcial de participación histórica, pero **no para adoptar todavía un segundo objetivo de siniestralidad del recorrido completo**. La limitación concreta prioritaria es que las alternativas cambian el soporte desconocido: optimizar una suma parcial puede favorecer caminos con menos información. Antes de optimizar debe aprobarse y validarse un tratamiento comparable del soporte incompleto (o delimitar explícitamente un objetivo restringido a soporte común y conservar la parte excluida como limitación). No se propone un umbral arbitrario ni imputación cero. Resolver solo las asociaciones nuevas de nivel no especificado no basta: el signo es estable aquí y el soporte desconocido restante sigue cambiando. También queda decidir científicamente cómo tratar las intersecciones sin suma arbitraria. Estos resultados no establecen probabilidad de lesión ni seguridad causal entre modalidades.

## Ejecutar y verificar

Desde Scientific-Papers, PowerShell:

```powershell
$env:GLIMS_ROOT='E:\\UPV\\Proyectos\\GLIMS'
$env:HYBRID_ROOT='E:\\UPV\\Proyectos\\hybrid-lastmile-sim'
& Paper_Vehicles/03_methodology/chatgpt/e0-runtime/.venv/Scripts/python.exe -B Paper_Vehicles/03_methodology/chatgpt/experiment/run.py all --config Paper_Vehicles/03_methodology/chatgpt/experiment/config/group-comparisons.json
```

La salida sellada se verifica sin recalcular. `test --config ...` ejecuta pruebas; `verify --config ...` verifica una salida anterior sin modificarla. [Código](src/group_comparisons.py), [pruebas](tests/test_group_comparisons.py). No dependencias nuevas, HTTP, optimización, commit, push o merge.

Fuentes inmutables: [tabla153](outputs/sant-antoni-context-history/tables.html), [formulación contextual y límites](outputs/sant-antoni-context-history/RESULTADOS.md), [153 planes/caminos originales](outputs/sant-antoni-multigraph-paths/RESULTADOS.md), [atributos de accidentes](outputs/sant-antoni-accident-participation/RESULTADOS.md). No se reabren auditorías ni se modifica el índice OSRM–U2. El resumen actual se actualiza aquí; no se crea otra serie de informes.
'''
    (root/'README.md').write_text(text,encoding='utf-8')
