"""Controlled use of GLIMS CWS/ILS and explicit experimental visit orders."""
import hashlib,itertools,json,shutil,contextlib
from dataclasses import replace
from pathlib import Path
from collections import Counter

def stable(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def delivery_order_identity(mode,routes,customers):
    return stable([mode,sorted(tuple(str(customers[i-1]['customer_id']) for i in route) for route in routes)])

def physical_identity(mode,routes,bodies,customers,namespace):
    tours=[]
    for route,body in zip(routes,bodies):
        r=body['routes'][0];at=0.;deliveries=[];nodes=[];geometry=[]
        for i in route:
            c=customers[i-1];end=body.get('service_leg_indices',list(range(len(r['legs']))))[len(deliveries)]
            at=sum(l['distance'] for l in r['legs'][:end+1])
            deliveries.append([str(c['customer_id']),float(c['Demand']),round(at,6)])
        for leg in r['legs']:
            ann=leg['annotation']
            nodes += [[str(a),str(b),round(float(d),8)] for a,b,d in zip(ann['nodes'],ann['nodes'][1:],ann['distance']) if d>1e-8]
        for xy in r['geometry']['coordinates']:
            if not geometry or list(xy)!=geometry[-1]:geometry.append(list(xy))
        tours.append(dict(deliveries=sorted(deliveries,key=lambda x:(x[2],x[0])),directed_intervals=nodes,geometry=geometry,
            snapped_waypoints=[body['waypoints'][i]['location'] for i in body.get('service_waypoint_indices',range(len(body['waypoints'])))]))
    return stable(dict(mode=mode,profile_namespace=namespace,tours=sorted(tours,key=lambda t:json.dumps(t,sort_keys=True))))

def canonicalize_plan(plan,permutation):
    updates=dict(routes=[[permutation[i-1]+1 for i in route] for route in plan.routes])
    inverse={old:new for new,old in enumerate(permutation)}
    for name in ('client_snap_distances_m','client_last_meter_access_distances_m','client_last_meter_access_times_min'):
        values=getattr(plan,name,[])
        if len(values)==len(permutation):updates[name]=[values[inverse[i]] for i in range(len(permutation))]
    return replace(plan,**updates)

def visit_order_variants(routes,maximum):
    """Rotations/reversals of existing tours; no new partition or optimizer."""
    choices=[]
    for route in routes:
        values=set()
        for base in (list(route),list(reversed(route))):
            for k in range(len(base)):values.add(tuple(base[k:]+base[:k]))
        choices.append(sorted(values))
    variants=list(itertools.product(*choices))
    # Fixed hash order and cap, independent of costs, histories, or feasibility outcome.
    variants.sort(key=lambda x:stable(x))
    return [[list(t) for t in v] for v in variants[:maximum]]

def candidates(cfg,mode,router,clients,demands,capacity,prep,dlon,dlat):
    campaign=cfg.get('solution_collection');serial=0;base_cws=None;n=len(clients)
    common=dict(depot_latitude=dlat,depot_longitude=dlon,transport_mode=mode,vehicle_capacity=capacity,
        route_start_time_per_route_min=prep,show_progress=False,exclude_unroutable_clients=False,last_meter_access_enabled=False)
    def build(algorithm,permutation,settings,label):
        nonlocal serial
        serial+=1;sid=f'{mode}-{serial:03d}' if campaign else f'{mode}-{algorithm}'
        metadata=dict(family=label,algorithm=algorithm,input_order=[str(clients.iloc[i].customer_id) for i in permutation],settings=settings)
        try:
            plan=router.build_capacity_plan(clients=clients.iloc[permutation].reset_index(drop=True),
                client_demands=[demands[i] for i in permutation],routing_algorithm=algorithm,**common,**settings)
            return dict(id=sid,algorithm=algorithm,plan=canonicalize_plan(plan,permutation),generation=metadata)
        except Exception as error:return dict(id=sid,algorithm=algorithm,plan=None,generation=metadata,error=repr(error))
    identity=list(range(n))
    if not campaign:
        for algorithm in cfg['algorithms']:
            yield build(algorithm,identity,dict(ils_max_iterations=cfg['ils_iterations'],ils_max_iterations_without_improvement=cfg['ils_no_improvement'],ils_random_seed=cfg['seed']),'original')
        return
    # Baselines are included before diversification, enabling direct regression checks.
    item=build('cws',identity,{},'baseline_cws');base_cws=item['plan'];yield item
    yield build('ils',identity,dict(ils_max_iterations=cfg['ils_iterations'],ils_max_iterations_without_improvement=cfg['ils_no_improvement'],ils_random_seed=cfg['seed']),'baseline_ils')
    permutations=[identity,list(reversed(identity)),identity[1:]+identity[:1],identity[3:]+identity[:3]]
    for order in permutations:
        for reverse in campaign['cws_route_reversal']:
            yield build('cws',order,dict(cws_allow_route_reversal=reverse),'cws_input_order_and_reversal')
    for seed in campaign['ils_seeds']:
        for restricted in campaign['ils_restricted_relocate']:
            yield build('ils',identity,dict(ils_max_iterations=campaign['ils_iterations'],ils_max_iterations_without_improvement=campaign['ils_no_improvement'],
                ils_random_seed=seed,ils_restricted_relocate=restricted),'ils_seed_and_existing_neighborhood')
    if base_cws is None:return
    # GLIMS utilities check the controlled-order candidates on the same matrices.
    from glims.common.routing_utils import calculate_route_durations,calculate_route_loads,calculate_routes_matrix_cost
    from glims.routing.route_plan import OsrmRoutePlan
    from glims.common.constants import SERVICE_TIME_PER_STOP_MIN,MAX_ROUTE_DURATION_MIN
    distance,duration=router.get_matrices(dlat,dlon,clients,mode)
    for routes in visit_order_variants(base_cws.routes,campaign['maximum_controlled_orders']):
        serial+=1;sid=f'{mode}-{serial:03d}';times=calculate_route_durations(duration,routes,route_start_time_per_route_min=prep)
        loads=calculate_route_loads(routes,demands)
        metadata=dict(family='controlled_visit_order_of_glims_cws_tours',algorithm='cws',base_routes=base_cws.routes,
            intervention='cyclic rotations and reversals only; same customer partition; GLIMS feasibility/cost functions',selection='fixed hash order, no outcome-based selection')
        if any(v>MAX_ROUTE_DURATION_MIN+1e-8 for v in times) or any(v>capacity+1e-8 for v in loads):
            yield dict(id=sid,algorithm='cws',plan=None,generation=metadata,error='Controlled visit order fails existing GLIMS constraints');continue
        rd=[calculate_routes_matrix_cost(distance,[r]) for r in routes]
        plan=OsrmRoutePlan(transport_mode=mode,vehicle_capacity=capacity,routes=routes,total_distance_km=sum(rd),total_duration_min=sum(times),
            route_durations_min=times,route_distances_km=rd,route_loads=loads,route_start_time_per_route_min=prep,
            service_time_min=len(clients)*SERVICE_TIME_PER_STOP_MIN+len(routes)*prep,routing_algorithm='cws',base_stop_service_time_min=len(clients)*SERVICE_TIME_PER_STOP_MIN)
        yield dict(id=sid,algorithm='cws',plan=plan,generation=metadata)

def execute_collection(root,cfg,run,external):
    from support import read,write
    from logistics import main as logistics_main
    from isolation import sha
    old=root/'outputs/sant-antoni-indexed-glims-evaluation'
    for name,h in read(old/'SUCCESS.json')['outputs'].items():assert sha(old/name)==h
    for folder in ('raw','cache'):
        (run/folder).mkdir(exist_ok=True)
        for p in (old/folder).iterdir():
            if p.is_file() and not (run/folder/p.name).exists():shutil.copy2(p,run/folder/p.name)
    ex=read(run/'execution.json');ex['glims_root']=str(external['GLIMS_ROOT']);write(run/'execution.json',ex)
    with (run/'generation.log').open('w',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):logistics_main(run)
    solutions=read(run/'solutions.json');assert len({s['physical_identity'] for s in solutions})==len(solutions)
    summary=[]
    for mode in cfg['modes']:
        rows=[s for s in solutions if s['mode']==mode];assert len(rows)>1,'No actual diversity for '+mode
        summary.append(dict(mode=mode,distinct_solutions=len(rows),tours_min=min(s['tours'] for s in rows),tours_max=max(s['tours'] for s in rows),
            cost_min_eur=min(s['cost_eur'] for s in rows),cost_max_eur=max(s['cost_eur'] for s in rows),
            coverage_min=min(s['spatial_coverage_fraction'] for s in rows),coverage_max=max(s['spatial_coverage_fraction'] for s in rows),
            unknown_distance_min_m=min(s['unknown_distance_m'] for s in rows),unknown_distance_max_m=max(s['unknown_distance_m'] for s in rows)))
    write(run/'summary.json',summary);render_collection(run,summary,solutions)
    inputs=read(run/'inputs_sha256.json')
    for key in ('index_seed','index_decision','index_profile_manifest','instance_source'):
        p=(root/cfg[key]).resolve();inputs[str(p)]=sha(p)
    for profile in read((root/cfg['index_profile_manifest']).resolve()).values():
        for name,h in profile['file_sha256'].items():inputs[str(external['GLIMS_ROOT']/name)]=h
    write(run/'inputs_sha256.json',inputs)
    attempts=read(run/'attempts.json')
    return dict(status='complete_distinct_logistics_collection',solutions=len(solutions),attempts=len(attempts),summary=summary,
        served_customers=8,served_packages=61,duplicate_attempts=sum(a['status'].startswith('duplicate') for a in attempts),
        invalid_attempts=sum(a['status']=='failed' for a in attempts),cost_model='unchanged GLIMS departure-to-return',pareto_declared=False)

def render_collection(run,summary,solutions):
    import html
    from figures import Figure
    from support import read
    table=['|Modalidad|Soluciones distintas|Tours|Coste GLIMS (â‚¬)|Cobertura U2|','|---|---:|---:|---:|---:|']
    for s in summary:table.append(f"|{s['mode']}|{s['distinct_solutions']}|{s['tours_min']}â€“{s['tours_max']}|{s['cost_min_eur']:.3f}â€“{s['cost_max_eur']:.3f}|{s['coverage_min']:.1%}â€“{s['coverage_max']:.1%}|")
    heads=['id','mode','algorithm','tours','distance_km','total_duration_min','cost_eur','spatial_coverage_fraction','unknown_distance_m','physical_identity']
    page='<meta charset="utf-8"><style>td,th{padding:6px;border:1px solid #ccc}table{border-collapse:collapse}</style><h1>Soluciones completas distintas: mismos8 clientes/61 paquetes</h1><table><tr>'+''.join('<th>'+h+'</th>' for h in heads)+'</tr>'
    for s in solutions:page+='<tr>'+''.join('<td>'+html.escape(str(s[h]))+'</td>' for h in heads)+'</tr>'
    (run/'tables.html').write_text(page+'</table>',encoding='utf-8')
    fig=Figure(1200,680,'Distinct complete delivery solutions: GLIMS operating cost')
    colors={'driving':'#3264a8','cycling':'#24845b','walking':'#b56523'};maximum=max(s['cost_eur'] for s in solutions)
    for i,mode in enumerate(colors):
        rows=sorted((s for s in solutions if s['mode']==mode),key=lambda s:(s['cost_eur'],s['id']));y=170+i*170
        fig.text(30,y,mode,22)
        for j,s in enumerate(rows):
            x=260+750*s['cost_eur']/maximum;fig.circle(x,y+(j%4)*16,5,colors[mode])
        fig.text(260,y+95,f"{len(rows)} distinct plans; EUR {min(s['cost_eur'] for s in rows):.3f}â€“{max(s['cost_eur'] for s in rows):.3f}",18)
    fig.text(30,650,'Cost comparison only. Historical linear/nodal and unknown components remain separate; no Pareto frontier.',16)
    out=run/'figures';out.mkdir(exist_ok=True);fig.save(out,'collection_costs')
    attempts=read(run/'attempts.json');failed=[a for a in attempts if a['status']=='failed']
    text=f'''# ColecciÃ³n de soluciones completas desde Ecopol

{len(attempts)} intentos, {len(solutions)} soluciones fÃ­sicamente distintas bajo la identidad declarada; {sum(a['status'].startswith('duplicate') for a in attempts)} duplicados y {len(failed)} intentos rechazados/fallidos, conservados en attempts.json/failures.json. Se mantiene la misma instancia de ocho clientes y61 paquetes, el origen original ID2353 y la frontera econÃ³mica GLIMS.

'''+ '\n'.join(table)+'''

Se exploran Ãºnicamente CWS/ILS de GLIMS: cuatro Ã³rdenes de entrada, permitir/no permitir inversiÃ³n en CWS, semillas ILS y vecindario restringido/no restringido ya disponibles. AdemÃ¡s se evalÃºan rotaciones/inversiones controladas de visitas dentro de los tours CWS, sin cambiar asignaciÃ³n entre tours ni introducir otro optimizador. Su cap y orden hash se fijan antes de observar costes o historia. Estos controles pueden producir peores recorridos deliberadamente: una colecciÃ³n no es una frontera ni una selecciÃ³n por resultados favorables. generator provenance acompaÃ±a cada intento.

Se usa GLIMS para cargas, tiempos de matrices y costes. Cada soluciÃ³n vÃ¡lida visita cada cliente exactamente una vez y entrega61 paquetes, con capacidades300/60/20 por tour, preparaciÃ³n15/5/5min, servicio5min/parada y lÃ­mite480min/tour. Se valida de nuevo el tiempo usando la ruta OSRM real, no solo matrices. No se presupone disponibilidad de flota, masa/volumen o capacidad operativa de Ecopol. Los tours pueden ser turnos o recursos distintos; no se inventa una restricciÃ³n de flota.

La deduplicaciÃ³n ignora el nombre del algoritmo, semilla, identificador y orden de los tours. Conserva sentido y repeticiones del recorrido, perfil OSRM, entregas y posiciÃ³n de servicio a lo largo del recorrido. Se hace primero por orden canÃ³nico de entregas (misma consulta determinista) y finalmente por intervalos dirigidos/geometrÃ­a y asignaciÃ³n efectiva. Igual coste no implica igual soluciÃ³n; invertir un recorrido no es duplicado automÃ¡tico. Entregas colocadas en el mismo punto de recorrido se ordenan por ID para no crear diferencias nominales. Los alias de algoritmos/semillas apuntan a su representante en attempts.json.

Se calculan distancias/duraciones/operating costs con funciones y catÃ¡logo GLIMS sin aÃ±adir comisiones, depreciaciÃ³n, mantenimiento, suministro o costes fijos. Incluye viaje y servicio; excluye preparaciÃ³n de la frontera econÃ³mica, aunque los minutos totales sÃ­ incluyen preparaciÃ³n. No se aplica una tarifa real no documentada de Ecopol. No se modifican velocidades de perfiles.

El Ã­ndice OSRMâ€“U2 se copia a esta ejecuciÃ³n y se reutiliza incrementalmente para los recorridos nuevos. Se conservan por separado clases confirmadas/contextuales/ambiguas/desconocidas, densidad lineal histÃ³rica parcial, eventos por unidad nodal y visitas confirmadas/pendientes. El score completo sigue null; ausencia de cobertura no es cero riesgo. sensitivity.json conserva nueve escenarios y tres periodos por soluciÃ³n. Los atributos de participaciÃ³n de accidentes no fuerzan instalaciones ni nuevas asignaciones.

ObstÃ¡culos cientÃ­ficos: correspondencias y visitas pendientes, intervalos fuera de soporte o ambiguos, y definiciÃ³n no aprobada del segundo objetivo/exposiciÃ³n modal. La factibilidad fÃ­sica de pedidos y medios tampoco estÃ¡ documentada. No se hace ranking de seguridad ni suma lineal/nodal ni se declara Pareto. La generaciÃ³n actual estÃ¡ expresamente autorizada aun con incertidumbre, que se conserva en cada resultado.

ReproducciÃ³n: README, run.py all --config config/collection.json. solutions.json y los detalles por soluciÃ³n contienen planes, metadatos de generaciÃ³n, ledger y descomposiciÃ³n histÃ³rica; tables.html/figures para revisiÃ³n. ParÃ¡metros, pruebas, hashes, HTTP y estado externo antes/despuÃ©s registrados. Las fuentes y resultados anteriores no se alteran. No hay commit/push/merge.
'''
    (run/'RESULTADOS.md').write_text(text,encoding='utf-8')
