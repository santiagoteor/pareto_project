"""Profile-validated path diversity; no local reconstruction of the OSRM graph."""
import copy, hashlib, json, sys
from pathlib import Path
import requests
from support import read, write
from isolation import sha
from solution_collection import physical_identity, delivery_order_identity


def preserve_shape(body, index):
    """Keep OSRM partial intervals intact; distinguish service from shaping vias."""
    result=copy.deepcopy(body)
    count=len(result['routes'][0]['legs'])
    result['service_leg_indices']=[i for i in range(count) if i!=index]
    result['service_waypoint_indices']=[i for i in range(count+1) if i!=index+1]
    result['non_service_waypoint_indices']=[index+1]
    return result


def path_key(body):
    """Geometry plus directed annotations, retaining parallel and repeated paths."""
    r=body['routes'][0]
    return hashlib.sha256(json.dumps([r['geometry'],[l['annotation'] for l in r['legs']]],sort_keys=True).encode()).hexdigest()


def execute_paths(root,cfg,run,external):
    from logistics import validate_routes
    from spatial import HistoricalEvaluator
    from osrm_index import open_configured_index,evaluator_for_mode
    from index_experiment import state_distances
    sys.path.insert(0,str(external['GLIMS_ROOT']))
    from glims.routing import osrm_client
    from glims.common.cost_utils import calculate_direct_route_operating_cost
    from glims.common.constants import MAX_ROUTE_DURATION_MIN
    settings=cfg['path_diversity'];source=root/settings['source']
    inputs={str(source/name):h for name,h in read(source/'SUCCESS.json')['outputs'].items()}
    for name,h in inputs.items():assert sha(Path(name))==h
    instance=read(source/'instance.json');write(run/'instance.json',instance)
    customers=instance['clients'];demands=[float(c['Demand']) for c in customers]
    depot=(instance['depot']['lon'],instance['depot']['lat'])
    support=(root/cfg['index_source']/'support').resolve();history=Path(cfg['history_root'])
    reference=HistoricalEvaluator(support,history)
    index,profiles=open_configured_index(run,cfg,root,external['GLIMS_ROOT'])
    raw=run/'raw';raw.mkdir(exist_ok=True)
    calls=[];attempts=[];rows=read(source/'solutions.json');sensitivity=[];seen={r['physical_identity'] for r in rows}
    baseline_ids={r['id'] for r in rows};baselines=copy.deepcopy(rows);pair_cache={};full_cache={}

    def query(mode,coords,alternatives):
        formatted=';'.join(f'{x:.6f},{y:.6f}' for x,y in coords)
        params=dict(overview='full',geometries='geojson',annotations='nodes,distance',steps='false',continue_straight='false',alternatives=str(alternatives))
        url=f'{osrm_client.get_osrm_host(cfg["city"],mode)}/route/v1/{mode}/{formatted}'
        key=hashlib.sha256(json.dumps([url,params],sort_keys=True).encode()).hexdigest();path=raw/(key+'.json')
        if path.exists():return read(path),str(path.relative_to(run))
        if len(calls)>=cfg['http_budget']:raise RuntimeError('HTTP budget exhausted')
        response=requests.get(url,params=params,timeout=90);response.raise_for_status();body=response.json()
        calls.append(dict(url=url,params=params,code=body.get('code'),routes=len(body.get('routes',[])),raw_file=str(path.relative_to(run))))
        write(path,body)
        if body.get('code')!='Ok':raise RuntimeError(str(body))
        return body,str(path.relative_to(run))

    try:
        for mode in cfg['modes']:
            ev=evaluator_for_mode(support,history,mode,index,profiles,reference)
            selected=sorted((r for r in baselines if r['mode']==mode),key=lambda r:r['id'])[:settings['plans_per_mode']]
            for base in selected:
                detail=read(source/(base['id']+'.json'));orders=detail['plan']['routes']
                validate_routes(orders,demands,base['capacity_packages'])
                bodies=[read(source/r['raw_file']) for r in detail['routes']]
                for tour_i,order in enumerate(orders):
                    coords=[depot]+[(customers[i-1]['Longitude'],customers[i-1]['Latitude']) for i in order]+[depot]
                    # Direct multi-stop alternatives are observed, not presumed supported.
                    full,_=query(mode,coords,settings['pair_alternatives'])
                    proposals=[(dict(full,routes=[r]),dict(method='full_tour_alternatives',route_index=j)) for j,r in enumerate(full['routes'][1:],1)]
                    for leg_i,(a,b) in enumerate(zip(coords,coords[1:])):
                        pair_id=(mode,tuple(a),tuple(b))
                        if pair_id not in pair_cache:pair_cache[pair_id]=query(mode,[a,b],settings['pair_alternatives'])[0]
                        pair=pair_cache[pair_id]
                        for alt_i,alt in enumerate(pair['routes'][1:1+settings['max_shapes_per_leg']],1):
                            xy=alt['geometry']['coordinates']
                            if len(xy)<3:continue
                            # Deterministic interior vertex, independent of cost/history.
                            shape=xy[len(xy)//2];shaped=coords[:leg_i+1]+[shape]+coords[leg_i+1:]
                            full_key=(mode,json.dumps(shaped))
                            if full_key not in full_cache:full_cache[full_key]=query(mode,shaped,'false')
                            candidate,raw_file=full_cache[full_key]
                            evidence=dict(method='OSRM_pair_alternative_midpoint_then_full_tour',leg=leg_i,pair_alternative=alt_i,shape=shape,raw_file=raw_file)
                            try:proposals.append((preserve_shape(dict(candidate,routes=[candidate['routes'][0]]),leg_i),evidence))
                            except ValueError as error:attempts.append(dict(base=base['id'],status='unmergeable_annotations',evidence=evidence,error=str(error)))
                    for body,evidence in proposals:
                        # Service stops must retain the original snapped locations.
                        if any(sum((x-y)**2 for x,y in zip(w['location'],v['location']))>1e-12 for w,v in zip([body['waypoints'][i] for i in body.get('service_waypoint_indices',range(len(body['waypoints'])))],bodies[tour_i]['waypoints'])):
                            attempts.append(dict(base=base['id'],status='changed_service_snap',evidence=evidence));continue
                        candidate_bodies=list(bodies);candidate_bodies[tour_i]=body
                        identity=physical_identity(mode,orders,candidate_bodies,customers,ev.namespace)
                        if identity in seen:
                            attempts.append(dict(base=base['id'],status='duplicate_effective_path',evidence=evidence));continue
                        durations=[b['routes'][0]['duration']/60+len(o)*base['service_min_per_stop']+base['preparation_min'] for b,o in zip(candidate_bodies,orders)]
                        if max(durations)>MAX_ROUTE_DURATION_MIN+1e-8:
                            attempts.append(dict(base=base['id'],status='duration_infeasible',evidence=evidence));continue
                        sid=f'{mode}-path-{len(rows)-len(baselines)+1:03d}'
                        ledgers=[ev.geometry_ledger(b,f'{sid}:{i+1}') for i,b in enumerate(candidate_bodies)]
                        annotated=sum(p['osrm_m'] for ll in ledgers for p in ll)
                        distance=sum(b['routes'][0]['distance'] for b in candidate_bodies)/1000
                        assert abs(annotated-distance*1000)<max(2*len(orders),distance)
                        total=sum(durations)
                        dc,lc,cost=calculate_direct_route_operating_cost(distance_km=distance,total_duration_min=total,route_count=len(orders),route_start_time_per_route_min=base['preparation_min'],cost_per_km=base['cost_per_km'],labor_cost_per_hour=base['labor_per_hour'])
                        evaluations=[dict(solution=sid,**ev.evaluate_solution(ledgers,s,p)) for s,p in sorted({(r['scenario'],r['period']) for r in ev.indicators})]
                        for e in evaluations:assert abs(sum(e['lengths_m'].values())-annotated)<1e-5
                        historical=next(e for e in evaluations if e['scenario']=='reference' and e['period']=='2024-2025')
                        accepted=sum(historical['lengths_m'].get(k,0) for k in ('corridor','intersection'))
                        flat=[p for ll in ledgers for p in ll]
                        unknown=sum(p['osrm_m'] for p in flat if p['state']!='accepted' or (ev.units[p['unit']]['type']=='corridor' and not ev.units[p['unit']]['denominator_valid']))
                        result=dict(base,id=sid,parent_logistic_solution=base['id'],diversity='path',physical_identity=identity,distance_km=distance,total_duration_min=total,travel_min=sum(b['routes'][0]['duration'] for b in candidate_bodies)/60,cost_eur=cost,distance_cost_eur=dc,labor_cost_eur=lc,historical=historical,spatial_coverage_fraction=accepted/annotated,annotated_distance_m=annotated,unknown_distance_m=unknown,mapping_class_distance_m=state_distances(flat,ev),tour_max_duration_min=max(durations),path_evidence=evidence)
                        result['generation']=dict(family='profile_validated_path_alternative',parent=base['generation'])
                        stored=[]
                        for i,b in enumerate(candidate_bodies):
                            name=f'{sid}-tour-{i+1}.json';write(raw/name,b)
                            stored.append(dict(raw_file='raw/'+name,order=orders[i],total_min=durations[i],ledger=ledgers[i]))
                        write(run/(sid+'.json'),dict(summary=result,plan=detail['plan'],routes=stored,plan_metrics_are_original_matrix_reference=True))
                        seen.add(identity);rows.append(result);sensitivity+=evaluations
                        attempts.append(dict(base=base['id'],id=sid,status='accepted',evidence=evidence))
    finally:index.close()
    # Frozen logistic baselines remain exact; do not regenerate or rewrite them.
    assert rows[:len(baselines)]==baselines
    assert len({r['physical_identity'] for r in rows})==len(rows)
    write(run/'solutions.json',rows);write(run/'sensitivity.json',sensitivity);write(run/'attempts.json',attempts);write(run/'http_manifest.json',dict(requests=calls,count=len(calls)))
    summary=[]
    for mode in cfg['modes']:
        for kind in ('logistic','path'):
            group=[r for r in rows if r['mode']==mode and (r['id'] in baseline_ids)==(kind=='logistic')]
            summary.append(dict(mode=mode,diversity=kind,solutions=len(group),logistic_plans=len({r['delivery_order_identity'] for r in group}),feasible=len(group),cost_min=min((r['cost_eur'] for r in group),default=None),cost_max=max((r['cost_eur'] for r in group),default=None),coverage_min=min((r['spatial_coverage_fraction'] for r in group),default=None),coverage_max=max((r['spatial_coverage_fraction'] for r in group),default=None)))
    write(run/'summary.json',summary)
    for module in list(sys.modules.values()):
        path=getattr(module,'__file__',None)
        if path and Path(path).resolve().is_relative_to(external['GLIMS_ROOT']):inputs[str(Path(path).resolve())]=sha(Path(path))
    for profile in profiles.values():
        for name,h in profile['file_sha256'].items():inputs[str(external['GLIMS_ROOT']/name)]=h
    write(run/'inputs_sha256.json',inputs)
    render(run,summary,attempts)
    return dict(status='complete_plan_and_path_diversity',solutions=len(rows),additional_path_solutions=len(rows)-len(baselines),unchanged_logistic_baselines=len(baselines),http_requests=len(calls),pareto_declared=False)


def render(run,summary,attempts):
    from collections import Counter
    table=['|Modo|Diversidad|Soluciones|Planes logÃ­sticos|Factibles|Coste EUR|Cobertura|','|---|---|---:|---:|---:|---|---|']
    for s in summary:
        costs='â€”' if s['cost_min'] is None else f"{s['cost_min']:.3f}â€“{s['cost_max']:.3f}"
        coverage='â€”' if s['coverage_min'] is None else f"{s['coverage_min']:.1%}â€“{s['coverage_max']:.1%}"
        table.append(f"|{s['mode']}|{s['diversity']}|{s['solutions']}|{s['logistic_plans']}|{s['feasible']}|{costs}|{coverage}|")
    text='''# Diversidad de planes y caminos

GLIMS osrm_route_geometry devuelve payload.routes[0]; no conserva alternativas. El adaptador anterior tambiÃ©n seleccionaba routes[0]. Se conservan los 58 planes CWS/ILS/controles anteriores, sin recalcular sus costes.

Se eligen por ID los primeros seis planes por modalidad, antes de observar costes o accidentes. OSRM alternatives=3 se comprueba en tours y pares consecutivos. Cada alternativa de par propone su vÃ©rtice interior central como punto de paso; OSRM calcula de nuevo el tour completo con ese punto, validando conectividad, giros y permisos de su propio perfil. El punto de paso se marca como no servicio; se conservan sus piernas, waypoints, intervalos parciales, distancias, duraciones y nodos originales sin fusionar anotaciones. No se aÃ±aden entregas ni tiempos de servicio allÃ­. Se rechazan cambios del snapping de clientes ; las anotaciones parciales permanecen tal como las devuelve OSRM, sin inferir una conexi?n a partir de sus extremos. No se concatenan caminos de pares independientes.

No se reconstruye ni simplifica el multigrafo: cada modalidad mantiene su namespace, secuencia dirigida de nodos, geometrÃ­a y linaje/instalaciones/niveles del Ã­ndice. Los nodos anotados no son IDs de arcos internos; instalaciones paralelas indistinguibles siguen inciertas. Los permisos provienen del perfil OSRM, no de proximidad U2. Las alternativas son una muestra del servidor, no todos los caminos factibles ni una garantÃ­a especÃ­fica de accesibilidad fÃ­sica para una cargobicicleta cargada.

'''+ '\n'.join(table)+'\n\nEstados de propuestas: '+str(dict(Counter(a['status'] for a in attempts)))+'''

Diversidad logÃ­stica cuenta planes de entregas/orden/tours; diversidad de caminos cuenta soluciones adicionales bajo los mismos planes. Los planes representados en las filas path se superponen con logistic y no deben sumarse. Cada variante cambia un solo tour de su padre; no se enumera el producto cartesiano de todos los caminos. SelecciÃ³n y cap fijados en config/path-diversity.json.

La factibilidad es por paquetes y tiempos GLIMS; no acredita masa/volumen, flota ni disponibilidad real de Ecopol. Costes recalculados con calculate_direct_route_operating_cost y parÃ¡metros del escenario padre, incluyendo viaje/servicio y excluyendo preparaciÃ³n como antes. No se valora un desvÃ­o con la matriz del camino mÃ¡s corto. Los campos matrix_* y plan son referencias originales, no mÃ©tricas de la variante; las mÃ©tricas reales estÃ¡n en summary/routes y los cuerpos OSRM archivados.

El Ã­ndice evalÃºa cada pasada y conserva lineal, nodal, visitas y desconocidos separados; no reasigna accidentes, no imputa cero ni define riesgo individual/Pareto. solutions.json conserva las 58 filas originales y las variantes; sensitivity.json contiene las 27 evaluaciones por variante nueva (las anteriores siguen en la fuente inmutable). RegresiÃ³n de fuentes y perfiles por hash, pruebas automÃ¡ticas y estado externo registrados. ReproducciÃ³n: run.py all --config config/path-diversity.json; una salida sellada se verifica sin consultas.
'''
    (run/'RESULTADOS.md').write_text(text,encoding='utf-8')
