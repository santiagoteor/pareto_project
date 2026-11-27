"""Independent street-environment descriptors over frozen OSRM/U2 traversals.

No routing, index mutation, event reassignment, exposure model or scalar risk.
"""
from collections import Counter,defaultdict
from portable_runtime import Path
import copy,html,json,math
from shapely.geometry import LineString,Point,shape
from shapely.ops import substring,transform
from spatial import HistoricalEvaluator
from support import read,write,M,street,signature
from correspondence import parallel_metrics
from isolation import sha

GROUPS=('all','motorised','cycling','pedestrian','unclassifiable')


class EventGroups:
    def __init__(self,events):
        self.events={};self.groups={g:set() for g in GROUPS}
        self.confirmed=defaultdict(set);self.candidates=defaultdict(set)
        for e in events:
            key=f"{int(e['year'])}|{e['expediente']}"
            if key in self.events or key!=e['event_id']:raise ValueError('Duplicated/inconsistent accident identity')
            self.events[key]=e;self.groups['all'].add(key)
            flags=e['participation']
            for group in ('motorised','cycling','pedestrian'):
                if flags[group]:self.groups[group].add(key)
            if not any(flags.values()):self.groups['unclassifiable'].add(key)
            loc=e['spatial_assignment']
            if loc['unit'] is not None:
                if loc['state'] not in ('corridor','intersection'):raise ValueError('Unknown confirmed assignment state')
                self.confirmed[loc['unit']].add(key)
            else:
                for uid in set(loc['candidates']):self.candidates[uid].add(key)
        assert sum(map(len,self.confirmed.values()))==len(set().union(set(),*self.confirmed.values()))

    def selected(self,units,uncertain=False):
        table=self.candidates if uncertain else self.confirmed
        return set().union(set(),*(table[u] for u in units))

    def counts(self,ids):return {g:len(set(ids)&self.groups[g]) for g in GROUPS}

    def describe(self,lengths,units,years=2):
        """Counts are sets; density integral is explicitly a repeated-traversal proxy."""
        valid={u:l for u,l in lengths.items() if units[u]['denominator_valid'] and units[u]['reference_km']>0}
        ids=self.selected(lengths);possible=self.selected(lengths,True)-ids
        reference_km=sum(units[u]['reference_km'] for u in valid)
        result=dict(confirmed_event_counts=self.counts(ids),candidate_only_event_counts=self.counts(possible),
                    distinct_corridors=len(lengths),distinct_reference_km=reference_km,
                    evaluable_traversal_m=sum(valid.values()),invalid_denominator_m=sum(l for u,l in lengths.items() if u not in valid))
        # Denominator comprises entire distinct U2 reference corridors touched, not route km.
        valid_ids=self.selected(valid)
        result['confirmed_events_per_distinct_reference_km_year']={g:len(valid_ids&self.groups[g])/reference_km/years if reference_km>0 else None for g in GROUPS}
        result['linear_observed_proxy_events_per_year']={g:sum(len(self.confirmed[u]&self.groups[g])*length/1000/units[u]['reference_km']/years for u,length in valid.items()) if valid else None for g in GROUPS}
        result['full_route_proxy']=None
        return result


class CorridorContext:
    """Explicitly named/aligned street context without installation equivalence."""
    def __init__(self,support,history,options):
        self.ev=HistoricalEvaluator(support,history);self.units=self.ev.units;self.options=options
        self.axes={f['properties']['unit']:transform(M,shape(f['geometry'])) for f in read(support/'axes.geojson')['features']}
        self.cache={};self.proofs={}

    def classify(self,p):
        key=(p['state'],p.get('unit'),p.get('segment'),p.get('u'),p.get('v'),p.get('edge_start_m'),p.get('edge_end_m'),tuple((e['unit'],e['status']) for e in p['evidence']))
        if key in self.cache:return self.cache[key]
        value=self._classify(p);self.cache[key]=value;return value

    def _classify(self,p):
        if p['osrm_m']<=1e-8:return dict(kind='zero',unit=None,rule='zero_distance')
        if p['state']=='accepted':
            return dict(kind=self.units[p['unit']]['type'],unit=p['unit'],rule='existing_strict_layer_support',additional=False)
        if p.get('source_area'):return dict(kind='unknown',unit=None,rule='area_contour')
        if p.get('segment') is None or p.get('edge_start_m') is None:return dict(kind='unknown',unit=None,rule=p['state'])
        # Pending intersections are never relabelled as linear corridors.
        if any(self.units[e['unit']]['type']=='intersection' and e['status']!='rejected' for e in p['evidence']):
            return dict(kind='unknown',unit=None,rule='pending_intersection_or_boundary')
        segment=self.ev.segment_map[p['segment']];tags=segment['tags']
        if tags.get('area')=='yes':return dict(kind='unknown',unit=None,rule='area_contour')
        if not tags.get('name'):return dict(kind='unknown',unit=None,rule='no_explicit_street_name')
        line=LineString([self.ev.coords[p['u']],self.ev.coords[p['v']]])
        part=substring(line,p['edge_start_m'],p['edge_end_m'])
        if part.geom_type!='LineString':return dict(kind='unknown',unit=None,rule='nonlinear_partial')
        matches=[];reasons=[]
        for e in p['evidence']:
            if e['status']=='rejected':continue
            unit=self.units[e['unit']]
            if unit['type']!='corridor':continue
            if not unit['complete_axis'] or unit['duplicate_axis']:
                reasons.append('invalid_axis');continue
            if signature(tags)!=tuple(unit['signature']):
                reasons.append('literal_level_conflict');continue
            if street(tags['name'])!=unit['name_key']:
                reasons.append('different_street_name');continue
            axis=self.axes[unit['id']];metrics=parallel_metrics(part,axis)
            if metrics is None or metrics['absolute_cosine']<self.options['minimum_absolute_cosine'] or metrics['maximum_vertex_distance_m']>self.options['maximum_axis_distance_m']:
                reasons.append('not_aligned_in_existing_band');continue
            if not unit['geom'].buffer(self.options['geometry_tolerance_m']).covers(part):
                reasons.append('outside_original_corridor_limits');continue
            proof=dict(rule='explicit_same_street_aligned_within_original_u2_limits',segment=p['segment'],way=segment['way'],unit=unit['id'],
                       literal_signature=list(signature(tags)),level_is_unspecified=not any(signature(tags)),
                       geometry=metrics,source_direction=[p['u'],p['v']],installation_tags=tags,
                       exposure_equivalence=False,additional=True,kind='corridor')
            matches.append(proof)
        if len(matches)==1:
            proof=matches[0]
            key=f"{p['segment']}|{p['u']}|{p['v']}|{p['edge_start_m']}|{p['edge_end_m']}|{proof['unit']}"
            self.proofs[key]=proof
            return dict(kind='corridor',unit=proof['unit'],rule=proof['rule'],additional=True,level_is_unspecified=proof['level_is_unspecified'],proof_key=key)
        return dict(kind='unknown',unit=None,rule='multiple_context_corridors' if len(matches)>1 else (sorted(set(reasons))[0] if reasons else 'no_supported_corridor'))


def evaluate_solution(summary,detail,context,events):
    lengths=defaultdict(float);strict=defaultdict(float);without_new_unknown_level=defaultdict(float)
    reasons=Counter();intersection_m=0.;strict_m=0.;total=0.;new_m=0.;unknown_level_m=0.;piece_records=[]
    for route_i,route in enumerate(detail['routes']):
        for p in route['ledger']:
            d=p['osrm_m'];total+=d;assignment=context.classify(p)
            if p['state']=='accepted':strict_m+=d
            if assignment['kind']=='corridor':
                uid=assignment['unit'];lengths[uid]+=d
                if not assignment.get('additional'):
                    strict[uid]+=d;without_new_unknown_level[uid]+=d
                else:
                    new_m+=d
                    if assignment['level_is_unspecified']:unknown_level_m+=d
                    else:without_new_unknown_level[uid]+=d
            elif assignment['kind']=='intersection':intersection_m+=d
            else:reasons[assignment['rule']]+=d
            piece_records.append(dict(tour=route_i+1,interval=p['interval'],u=p['u'],v=p['v'],segment=p.get('segment'),osrm_m=d,**assignment))
    assert abs(total-summary['annotated_distance_m'])<1e-5
    assert abs(strict_m/total-summary['spatial_coverage_fraction'])<1e-10
    assert abs(sum(lengths.values())+intersection_m+sum(reasons.values())-total)<1e-5
    # Existing episodes/entry-exit validation remain the sole nodal visit authority.
    nodes=summary['historical']['nodal_component']
    node_ids={n['unit'] for n in nodes if n['accepted_visits']>0}
    pending_node_ids={n['unit'] for n in nodes if n['pending_visits']>0}-node_ids
    node_events=events.selected(node_ids);pending_node_events=events.selected(pending_node_ids)
    possible_node_events=events.selected(node_ids|pending_node_ids,True)-node_events
    corridor_events=events.selected(lengths)
    assert not (corridor_events&node_events),'Confirmed events cannot be assigned to both corridor and intersection'
    unique_candidates=events.selected(set(lengths)|node_ids|pending_node_ids,True)-(corridor_events|node_events)
    keep=('id','mode','delivery_order_identity','physical_identity','parent_logistic_solution','tours','packages','distance_km','total_duration_min','cost_eur','instance_sha256','generation')
    result={k:summary[k] for k in keep if k in summary}
    result.update(annotated_distance_m=total,strict_supported_m=strict_m,strict_supported_fraction=strict_m/total,
                  context_corridor_m=sum(lengths.values()),intersection_supported_m=intersection_m,
                  additional_context_corridor_m=new_m,additional_context_unspecified_level_m=unknown_level_m,
                  context_supported_fraction=(sum(lengths.values())+intersection_m)/total,
                  corridor_context_fraction=sum(lengths.values())/total,
                  unassociated_context_m=sum(reasons.values()),not_associated_to_corridor_m=total-sum(lengths.values()),
                  unknown_causes_m=dict(reasons),corridor=events.describe(lengths,context.units),
                  nodal=dict(confirmed_distinct_units=len(node_ids),confirmed_visits=sum(n['accepted_visits'] for n in nodes),pending_visits=sum(n['pending_visits'] for n in nodes),
                             confirmed_event_counts=events.counts(node_events),confirmed_events_at_pending_visit_units=events.counts(pending_node_events),
                             candidate_only_event_counts=events.counts(possible_node_events),
                             confirmed_events_per_distinct_intersection_year={g:len(node_events&events.groups[g])/len(node_ids)/2 if node_ids else None for g in GROUPS}),
                  candidate_event_union_counts=events.counts(unique_candidates),
                  sensitivity=dict(strict_route_associations=events.describe(strict,context.units),exclude_new_unspecified_levels=events.describe(without_new_unknown_level,context.units)))
    return result,dict(corridor_traversal_m=dict(lengths),strict_corridor_traversal_m=dict(strict),pieces=piece_records)


def frozen_inputs(folder,inputs):
    manifest=read(folder/'SUCCESS.json')
    for name,h in manifest['outputs'].items():
        path=folder/name
        if sha(path)!=h:raise ValueError('Changed frozen input: '+str(path))
        inputs[str(path)]=h
    inputs[str(folder/'SUCCESS.json')]=sha(folder/'SUCCESS.json')


def execute_context(root,cfg,run,external):
    options=cfg['context_history'];source=root/options['source'];logistic=root/options['logistic_source'];attributes=root/options['attribute_source']
    inputs={}
    for folder in (source,logistic,attributes):frozen_inputs(folder,inputs)
    support=(root/cfg['index_source']/'support').resolve()
    frozen_inputs(support.parent,inputs)
    original=read(source/'solutions.json');assert len(original)==153
    original_copy=copy.deepcopy(original);events=EventGroups(read(attributes/'events_enriched.json'));assert len(events.events)==1391
    context=CorridorContext(support,Path(cfg['history_root']),options)
    assert all(u in context.units for u in events.confirmed)
    out=run/'associations';out.mkdir(exist_ok=True);rows=[]
    source_ids={s['id'] for s in read(logistic/'solutions.json')}
    for s in original:
        parent=logistic if s['id'] in source_ids else source
        detail=read(parent/(s['id']+'.json'))
        assert detail['summary']==s
        row,relations=evaluate_solution(s,detail,context,events);rows.append(row)
        write(out/(s['id']+'.json'),relations)
        print(s['id'],f"strict={row['strict_supported_fraction']:.3%}",f"context={row['context_supported_fraction']:.3%}",flush=True)
    assert original==original_copy
    assert len({r['physical_identity'] for r in rows})==153
    for row,s in zip(rows,original):
        for key in ('distance_km','total_duration_min','cost_eur','physical_identity','delivery_order_identity','instance_sha256'):
            assert row[key]==s[key]
    write(run/'solutions.json',rows);write(run/'context_proofs.json',context.proofs)
    classification=[]
    for key,e in events.events.items():
        classification.append(dict(event_id=key,year=e['year'],expediente=e['expediente'],groups=[g for g in GROUPS[1:] if key in events.groups[g]],
                                   spatial_assignment=e['spatial_assignment'],participation_incomplete=e['unknown_or_unclassified_vehicle']))
    write(run/'event_classification.json',classification)
    groups_year=[]
    for year in (2024,2025):
        for state in sorted({e['spatial_assignment']['state'] for e in events.events.values()}):
            selected={k for k,e in events.events.items() if e['year']==year and e['spatial_assignment']['state']==state}
            groups_year.append(dict(year=year,spatial_state=state,**events.counts(selected)))
    write(run/'events_by_year_group_certainty.json',groups_year)
    write(run/'event_conservation.json',dict(unique_events=len(events.events),participation_groups={g:len(ids) for g,ids in events.groups.items()},
             states=dict(Counter(e['spatial_assignment']['state'] for e in events.events.values())),
             confirmed_unique=sum(map(len,events.confirmed.values())),uncertain_candidate_events=len(set().union(set(),*events.candidates.values())),
             reassigned_events=0,group_counts_are_nonadditive=True,injury_attributions_added=0))
    summaries=mode_summary(rows);comparisons=compare_paths(rows);write(run/'summary.json',summaries);write(run/'path_comparisons.json',comparisons)
    render_context(run,rows,summaries,comparisons,events)
    # Recheck the inputs at exit, including the strict SQLite index and all prior results.
    for path,h in inputs.items():assert sha(Path(path))==h,'Input changed during contextual evaluation'
    write(run/'inputs_sha256.json',inputs)
    write(run/'regression.json',dict(solutions=153,identity_cost_distance_duration_differences=0,strict_coverage_differences=0,strict_index_modified=False,
                                   event_reassignments=0,http_requests=0,new_routes=0))
    return dict(status='complete_contextual_historical_evaluation',solutions=153,unique_events=1391,additional_context_proofs=len(context.proofs),http_requests=0,regression_differences=0,pareto_declared=False)


def mode_summary(rows):
    result=[]
    for mode in ('driving','cycling','walking'):
        group=[r for r in rows if r['mode']==mode];total=sum(r['annotated_distance_m'] for r in group)
        result.append(dict(mode=mode,solutions=len(group),strict_distance_weighted_fraction=sum(r['strict_supported_m'] for r in group)/total,
                           context_distance_weighted_fraction=sum(r['context_corridor_m']+r['intersection_supported_m'] for r in group)/total,
                           corridor_distance_weighted_fraction=sum(r['context_corridor_m'] for r in group)/total,
                           context_fraction_min=min(r['context_supported_fraction'] for r in group),context_fraction_max=max(r['context_supported_fraction'] for r in group),
                           additional_context_m=sum(r['additional_context_corridor_m'] for r in group),
                           linear_all_min=min(r['corridor']['linear_observed_proxy_events_per_year']['all'] for r in group),
                           linear_all_max=max(r['corridor']['linear_observed_proxy_events_per_year']['all'] for r in group),
                           nodal_all_min=min(r['nodal']['confirmed_event_counts']['all'] for r in group),nodal_all_max=max(r['nodal']['confirmed_event_counts']['all'] for r in group)))
    return result


def compare_paths(rows):
    by_id={r['id']:r for r in rows};result=[]
    for r in rows:
        if 'parent_logistic_solution' not in r:continue
        b=by_id[r['parent_logistic_solution']]
        assert r['delivery_order_identity']==b['delivery_order_identity']
        result.append(dict(solution=r['id'],parent=b['id'],mode=r['mode'],same_logistic_plan=True,
                           delta_cost_eur=r['cost_eur']-b['cost_eur'],delta_distance_km=r['distance_km']-b['distance_km'],
                           delta_context_coverage=r['context_supported_fraction']-b['context_supported_fraction'],
                           delta_linear_observed_proxy={g:r['corridor']['linear_observed_proxy_events_per_year'][g]-b['corridor']['linear_observed_proxy_events_per_year'][g] for g in GROUPS},
                           delta_confirmed_corridor_events={g:r['corridor']['confirmed_event_counts'][g]-b['corridor']['confirmed_event_counts'][g] for g in GROUPS},
                           delta_confirmed_nodal_events={g:r['nodal']['confirmed_event_counts'][g]-b['nodal']['confirmed_event_counts'][g] for g in GROUPS},
                           delta_pending_visits=r['nodal']['pending_visits']-b['nodal']['pending_visits'],full_route_ordering_valid=False))
    return result


def render_context(run,rows,summaries,comparisons,events):
    heads=['id','mode','delivery_order_identity','physical_identity','distance_km','total_duration_min','cost_eur','strict_supported_fraction','context_supported_fraction','corridor_context_fraction','context_corridor_m','intersection_supported_m','unassociated_context_m','additional_context_unspecified_level_m']
    flattened=[]
    for r in rows:
        x={k:r[k] for k in heads}
        for g in GROUPS:
            for target,source in [('corridor_confirmed','confirmed_event_counts'),('corridor_candidates','candidate_only_event_counts'),('linear_proxy_per_year','linear_observed_proxy_events_per_year'),('events_per_reference_km_year','confirmed_events_per_distinct_reference_km_year')]:x[target+'_'+g]=r['corridor'][source][g]
            x['nodal_confirmed_'+g]=r['nodal']['confirmed_event_counts'][g];x['nodal_candidates_'+g]=r['nodal']['candidate_only_event_counts'][g]
        x['confirmed_visits']=r['nodal']['confirmed_visits'];x['pending_visits']=r['nodal']['pending_visits'];flattened.append(x)
    write(run/'table_153.json',flattened)
    columns=list(flattened[0]);page='<meta charset="utf-8"><style>table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:5px}thead{position:sticky;top:0;background:white}</style><h1>153 soluciones: entorno histórico, no riesgo individual</h1><p>Longitudes anotadas y pasadas repetidas. Componentes y desconocidos separados. Ver RESULTADOS.md para unidades y límites. No sumar grupos superpuestos.</p><table><thead><tr>'+''.join('<th>'+h+'</th>' for h in columns)+'</tr></thead><tbody>'
    for r in flattened:page+='<tr>'+''.join('<td>'+html.escape(str(r[h]))+'</td>' for h in columns)+'</tr>'
    (run/'tables.html').write_text(page+'</tbody></table>',encoding='utf-8')
    lines=['|Modalidad|Soluciones|Cobertura anterior ponderada|Cobertura contextual ponderada|Solo corredores|Metros adicionales*|Proxy lineal observado (eventos/año)|','|---|---:|---:|---:|---:|---:|---:|']
    for s in summaries:lines.append(f"|{s['mode']}|{s['solutions']}|{s['strict_distance_weighted_fraction']:.2%}|{s['context_distance_weighted_fraction']:.2%}|{s['corridor_distance_weighted_fraction']:.2%}|{s['additional_context_m']:.1f}|{s['linear_all_min']:.3f}–{s['linear_all_max']:.3f}|")
    # Deterministic examples after evaluating every path: largest absolute proxy changes per mode.
    examples=[]
    for mode in ('driving','cycling','walking'):
        group=[c for c in comparisons if c['mode']==mode]
        examples.extend(sorted(group,key=lambda c:(-abs(c['delta_linear_observed_proxy']['all']),c['solution']))[:2])
    write(run/'examples.json',examples)
    ex=['|Padre → camino alternativo|Δ coste EUR|Δ km|Δ proxy lineal observado eventos/año|Δ accidentes nodales confirmados|Δ cobertura (p.p.)|','|---|---:|---:|---:|---:|---:|']
    for e in examples:ex.append(f"|{e['parent']} → {e['solution']}|{e['delta_cost_eur']:+.3f}|{e['delta_distance_km']:+.3f}|{e['delta_linear_observed_proxy']['all']:+.3f}|{e['delta_confirmed_nodal_events']['all']:+d}|{100*e['delta_context_coverage']:+.2f}|")
    text='''# Entorno vial histórico de las 153 soluciones

Evaluación adicional e independiente, sin rutas nuevas, consultas OSRM, modificación del índice ni cambios de costes. Las 153 identidades, distancias, tiempos, costes y coberturas anteriores se conservan exactamente. Los accidentes no se reasignan.

## Cobertura y modalidades

'''+ '\n'.join(lines)+'''

*Metros sumados sobre soluciones alternativas, no longitud de red única ni de una operación simultánea. Los resúmenes están ponderados por metros anotados; no son medias simples. La cobertura anterior corresponde a la capa OSRM–U2 archivada, que ya incluía relaciones context_accepted: no significa identidad estricta de instalación en todos los metros. La nueva cobertura suma corredores asociados al entorno más intersecciones con soporte anterior; «solo corredores» excluye intersecciones. Longitud no asociada = metros anotados menos corredores menos intersecciones; not_associated_to_corridor_m incluye además las intersecciones.

## Regla contextual independiente

Se conservan los tramos aceptados anteriores. En pendientes con instalación/intervalo físico identificados se exige: nombre explícito normalizado igual al del corredor; eje completo no duplicado; misma firma literal layer/level/bridge/tunnel; alineación absoluta ≥0,95; distancia al eje ≤18,25m; intervalo contenido en el límite U2 original con tolerancia geométrica de 0,25m; un único corredor elegible. Son tolerancias heredadas de las reglas existentes, sin ampliar soporte. No se aceptan relaciones previamente rechazadas, contornos de áreas, segmentos sin nombre, linaje múltiple/ausente o límites de intersección pendientes. No se buscan corredores nuevos por cercanía ni se modifican permisos o sentidos. La capa expresa contexto de una calle, no equivalencia de calzada, acera y carril bici. Las firmas totalmente vacías permanecen «nivel no especificado», sin equipararlas a cero ni crear conexiones: sus nuevas asociaciones pueden excluirse en sensibilidad.

context_proofs.json conserva instalación OSM, way, dirección, etiquetas, métricas, firma y regla. associations/ conserva la asignación de cada pasada y los metros de cada unidad. Las piezas desconocidas mantienen causa explícita y no reciben valor histórico cero. Las intersecciones y visitas usan exclusivamente las comprobaciones de entrada/salida/reentrada archivadas; no se promueven visitas pendientes por la nueva asociación de corredores.

## Participación y conservación

'''+str({g:len(events.groups[g]) for g in GROUPS})+'''

Grupos superpuestos: motorizado incluye vehículos de carretera, VMP con motor y ferrocarril registrados; no es «furgonetas». Ciclista incluye bicicleta y pedaleo asistido; no identifica reparto con cargobicicleta. Peatonal depende de personas registradas como peatones. No clasificable significa ausencia de cualquiera de los tres grupos documentados, no ausencia real de participación; los registros parcialmente desconocidos se identifican aparte. Cada evento mantiene (año, expediente). No se usan ni atribuyen lesiones o pesos de gravedad. events_by_year_group_certainty.json y event_classification.json conservan los recuentos y certeza originales.

## Indicadores exploratorios y unidades

Para grupo g y corredor u, N[u,g] cuenta accidentes únicos espacialmente asignados; T=2 años. K[u] es la longitud de referencia existente en km y L[s,u] la longitud recorrida asociada en km, con repeticiones y parciales conservados.

1. Densidad del conjunto de corredores tocados: D[s,g]=|unión de eventos confirmados de esos corredores|/(T·suma K[u]), eventos/(km de referencia·año). Se usa la longitud COMPLETA de cada corredor distinto, no solamente el fragmento recorrido; tocar una parte incluye su contexto completo. Valores solo sobre denominadores válidos.
2. Proxy lineal observado P[s,g]=suma_u L[s,u]·N[u,g]/(K[u]·T), eventos históricos/año como descriptor de recorrido. Las repeticiones aumentan P, pero no duplican la tabla ni los recuentos únicos de accidentes. No es número de accidentes esperados o evitados. Es un proxy PARCIAL condicionado a la longitud asociada: full_route_proxy permanece null.
3. Nodal: accidentes únicos de intersecciones con visitas confirmadas, más visitas confirmadas/pendientes por separado. Normalización descriptiva por número de intersecciones distintas y dos años (eventos/intersección/año), sin mezclar con longitud ni multiplicar accidentes por visitas.

Los conjuntos confirmados se mantienen separados de eventos inciertos cuyos candidatos intersectan unidades recorridas. Estos últimos se cuentan una sola vez por grupo en cada conjunto de solución; no se asignan a corredores, no se suman a P ni se reparten. Los conjuntos candidatos de corredor e intersección pueden solaparse: candidate_event_union_counts proporciona su unión sin doble cómputo. Los totales de grupos tampoco son sumables.

## Sensibilidad y comparaciones de caminos

Cada fila conserva: asociaciones de la capa anterior; contexto adicional; alternativa que excluye asociaciones NUEVAS con firmas de nivel completamente vacías; eventos confirmados frente a candidatos inciertos. No se interpreta la sensibilidad de candidatos como un límite superior completo: faltan accidentes no localizables y longitud de ruta desconocida.

Se comparan primero las 95 variantes con su padre de idéntico plan logístico. Ejemplos seleccionados después de evaluar todos: dos mayores cambios absolutos del proxy lineal por modalidad, con desempate por ID (no muestra aleatoria ni selección de rutas nuevas).

'''+ '\n'.join(ex)+'''

path_comparisons.json conserva las 95 diferencias, incluidos cambios de cobertura, eventos nodales y visitas pendientes. Un proxy menor con cobertura distinta no demuestra menor siniestralidad del recorrido completo. Los rangos por modalidad describen esta colección desigual de planes, no un efecto causal modal; no se clasifican modalidades por seguridad ni se declara dominancia/Pareto.

## Límites y reproducción

Faltan exposición por modo, intensidad de tráfico, denominadores vehículo-km/persona-km y vínculo individual de lesión del repartidor; hay subregistro y dos años históricos, localización/nivel inciertos, unidades/segmentación sensibles y cobertura desigual. No hay transferencia demostrada entre participación en accidentes y exposición de una instalación o profesión. Los costes y la factibilidad por paquetes originales no acreditan masa/volumen ni operación real de Ecopol. No se cambia el objetivo científico.

Comando canónico: run.py all --config config/context-history.json. Tablas: tables.html/table_153.json; detalle reproducible: solutions.json, associations/, context_proofs.json, event_conservation.json, regression.json, tests.log, manifiestos y hashes. La salida sellada se verifica sin repetir cálculos. GLIMS, hybrid y fuentes históricas permanecen en lectura.
'''
    (run/'RESULTADOS.md').write_text(text,encoding='utf-8')
