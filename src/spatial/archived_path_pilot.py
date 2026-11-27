"""At most one complete-tour validation for each of16 archived partial paths."""
import copy,csv,json,math,sys
from collections import Counter
from pathlib import Path
import requests
from shapely.geometry import LineString,Point
from shapely.ops import transform
from shapely.strtree import STRtree
from support import read,write,M
from isolation import sha
from path_diversity import preserve_shape
from transfer_and_archive_diagnostic import tour_signature,stable
from logistics import validate_routes
from observed_pareto import analyze,csv_write,LABEL

def close_xy(a,b,tolerance=1e-7):return max(abs(x-y) for x,y in zip(a,b))<=tolerance

def service_waypoints(body):
    return [body['waypoints'][i] for i in body.get('service_waypoint_indices',range(len(body['waypoints'])))]

def leg_groups(body):
    legs=body['routes'][0]['legs'];ends=body.get('service_leg_indices',list(range(len(legs))));start=0;groups=[]
    for end in ends:groups.append(legs[start:end+1]);start=end+1
    if start!=len(legs):raise ValueError('Unaccounted native legs')
    return groups

def arc_runs(legs):
    """Collapse only consecutive fragments of the same observable directed interval."""
    out=[]
    for leg in legs:
        ann=leg['annotation'];nodes=ann['nodes'];distances=ann['distance']
        if len(nodes)!=len(distances)+1:raise ValueError('Invalid annotations')
        for u,v,d in zip(nodes,nodes[1:],distances):
            if d<=1e-8:continue
            if out and out[-1][:2]==[str(u),str(v)]:out[-1][2]+=d
            else:out.append([str(u),str(v),float(d)])
    return out

def same_arcs(a,b,tolerance=.001):
    x,y=arc_runs(a),arc_runs(b)
    return len(x)==len(y) and all(p[:2]==q[:2] and abs(p[2]-q[2])<=tolerance for p,q in zip(x,y))

def geometry_legs(body):
    """Locate ordered service vertices with annotation progress as disambiguator."""
    xy=body['routes'][0]['geometry']['coordinates'];line=transform(M,LineString(xy));coords=list(line.coords)
    progress=[0.]
    for a,b in zip(coords,coords[1:]):progress.append(progress[-1]+Point(a).distance(Point(b)))
    groups=leg_groups(body);ann=[sum(sum(l['annotation']['distance']) for l in g) for g in groups];total=sum(ann)
    wps=service_waypoints(body);indices=[0];at=0.
    if not close_xy(xy[0],wps[0]['location']) or not close_xy(xy[-1],wps[-1]['location']):raise ValueError('Geometry endpoints do not match service stops')
    for j,w in enumerate(wps[1:-1]):
        at+=ann[j];expected=at/(total or 1)*progress[-1]
        options=[i for i in range(indices[-1]+1,len(xy)-1) if close_xy(xy[i],w['location'])]
        if not options:raise ValueError('Cannot identify service waypoint on archived geometry')
        options=[i for k,i in enumerate(options) if k==0 or abs(progress[i]-progress[options[k-1]])>.000001]
        ranked=sorted(options,key=lambda i:(abs(progress[i]-expected),i))
        if len(ranked)>1 and abs(abs(progress[ranked[0]]-expected)-abs(progress[ranked[1]]-expected))<.001:raise ValueError('Ambiguous service pass on repeated geometry')
        indices.append(ranked[0])
    indices.append(len(xy)-1)
    return [xy[a:b+1] for a,b in zip(indices,indices[1:])]

def same_geometry(a,b,allow_insertions=False):
    def cleaned(x):
        out=[]
        for p in x:
            if not out or not close_xy(p,out[-1]):out.append(p)
        return out
    x,y=cleaned(a),cleaned(b)
    if len(x)==len(y):return all(close_xy(p,q) for p,q in zip(x,y))
    if not allow_insertions or len(x)<len(y):return False
    # Preserve every original vertex and direction; only additional collinear
    # coordinates from the shaping constraint are allowed (6-decimal precision).
    cursor=0;progress=-1.
    for xy in x:
        if cursor<len(y) and close_xy(xy,y[cursor]):cursor+=1;progress=-1.;continue
        if cursor==0 or cursor>=len(y):return False
        segment=transform(M,LineString([y[cursor-1],y[cursor]]));point=Point(M(*xy));at=segment.project(point)
        if segment.distance(point)>.15 or at<=0 or at>=segment.length or at<progress:return False
        progress=at
    return cursor==len(y)

def bearing_option(bearing):return f'{int(round(bearing))%360},10'

def normalized_response(body,shape_index,original):
    b=copy.deepcopy(body);n=len(original['routes'][0]['legs']);nl=len(b['routes'][0]['legs']);nw=len(b['waypoints']);original_nw=len(original['waypoints'])
    if nl==n:
        if nw==original_nw+1:del b['waypoints'][shape_index+1]
        elif nw!=original_nw:raise ValueError('Unexpected silent-waypoint serialization')
    elif nl==n+1 and nw==original_nw+1:b=preserve_shape(b,shape_index)
    else:raise ValueError('Cannot map returned legs to original service stops')
    return b

def validate_substitution(original,body,partial,leg_index):
    oldwps,newwps=service_waypoints(original),service_waypoints(body)
    if len(oldwps)!=len(newwps) or any(not close_xy(a['location'],b['location']) for a,b in zip(oldwps,newwps)):raise ValueError('Service snapping changed')
    old,new=leg_groups(original),leg_groups(body)
    if len(old)!=len(new):raise ValueError('Number of service legs changed')
    oldgeo,newgeo=geometry_legs(original),geometry_legs(body)
    for i,(a,b) in enumerate(zip(old,new)):
        if i==leg_index:
            if not same_arcs(b,partial.get('legs',[partial])):raise ValueError('OSRM did not retain the archived alternative directed path')
            if not same_geometry(newgeo[i],partial['geometry']['coordinates'],allow_insertions=True):raise ValueError('Target geometry differs from archived candidate')
        else:
            if not same_arcs(a,b) or not same_geometry(oldgeo[i],newgeo[i]):raise ValueError(f'Unaffected leg {i} changed')
            for field in ('distance','duration'):
                if abs(sum(l[field] for l in a)-sum(l[field] for l in b))>.2:raise ValueError(f'Unaffected leg {i} {field} changed')
    return dict(unchanged_other_legs=len(old)-1,archived_target_geometry_preserved=True,archived_target_directed_annotations_preserved=True,service_snapping_preserved=True)

def choose_shape(partial,parent,node_tree):
    xy=partial['geometry']['coordinates'];parent_line=transform(M,LineString(parent['routes'][0]['geometry']['coordinates']));options=[]
    for i,(a,b) in enumerate(zip(xy,xy[1:])):
        pa,pb=Point(M(*a)),Point(M(*b));length=pa.distance(pb)
        if length<2:continue
        mid=[(a[0]+b[0])/2,(a[1]+b[1])/2];point=Point(M(*mid))
        # Interior of a geometry edge, avoiding known OSM nodes: not a new stop/turn.
        if len(node_tree.query(point.buffer(1)))>0:continue
        deviation=point.distance(parent_line)
        if deviation<.2:continue
        bearing=math.degrees(math.atan2((b[0]-a[0])*math.cos(math.radians(mid[1])),b[1]-a[1]))%360
        options.append((deviation,length,-i,mid,bearing))
    if not options:raise ValueError('No distinct interior constraint clear of known OSM nodes')
    best=max(options,key=lambda x:x[:3]);return best[3],best[4]

def complete_key(mode,orders,bodies,clients):
    return stable([mode,sorted([tour_signature(b,r,clients) for r,b in zip(orders,bodies)],key=lambda x:json.dumps(x,sort_keys=True))])

def execute_pilot(root,cfg,run,external):
    from osrm_index import open_configured_index,evaluator_for_mode
    from spatial import HistoricalEvaluator
    from context_history import CorridorContext,EventGroups,evaluate_solution
    from index_experiment import state_distances
    sys.path.insert(0,str(external['GLIMS_ROOT']))
    from glims.common.cost_utils import calculate_direct_route_operating_cost,load_cost_parameters
    from glims.common import constants
    opts=cfg['archived_path_pilot'];source=root/opts['source'];plans=root/opts['plans'];context_source=root/opts['context_source']
    inputs={}
    for folder in (source,plans,context_source,root/opts['archive_review'],root/'outputs/sant-antoni-observed-pareto'):
        for name,h in read(folder/'SUCCESS.json')['outputs'].items():assert sha(folder/name)==h;inputs[str(folder/name)]=h
    original=read(source/'solutions.json');contexts={r['id']:r for r in read(context_source/'solutions.json')};instance=read(source/'instance.json');clients=instance['clients'];demands=[float(c['Demand']) for c in clients]
    assert len(original)==153 and sum(demands)==61 and len(clients)==8
    plan_rows=read(plans/'solutions.json');plan_ids={r['id'] for r in plan_rows};partial_rows=read(root/opts['archive_review']/'unused_pair_paths.json');assert len(partial_rows)==16
    assert Counter(p['mode'] for p in partial_rows)==Counter(dict(driving=2,cycling=6,walking=8))
    bodies_cache={};detail_cache={}
    def load(row):
        if row['id'] not in detail_cache:
            folder=plans if row['id'] in plan_ids else source;d=read(folder/(row['id']+'.json'));detail_cache[row['id']]=d;bodies_cache[row['id']]=[read(folder/r['raw_file']) for r in d['routes']]
        return detail_cache[row['id']],bodies_cache[row['id']]
    seen={}
    for row in original:
        d,b=load(row);key=complete_key(row['mode'],d['plan']['routes'],b,clients)
        assert key not in seen;seen[key]=row['id']
    support=(root/cfg['index_source']/'support').resolve();history=Path(cfg['history_root']);reference=HistoricalEvaluator(support,history)
    context=CorridorContext(support,history,read(root/'config/context-history.json')['context_history']);events=EventGroups(read(root/'outputs/sant-antoni-accident-participation/events_enriched.json'))
    index,profiles=open_configured_index(run,cfg,root,external['GLIMS_ROOT'])
    node_tree=STRtree([Point(xy) for xy in reference.coords.values()])
    costs=load_cost_parameters(external['GLIMS_ROOT']/'data/cost_parameters.csv')
    needed_models={m['model'] for m in cfg['modes'].values()}
    with (external['GLIMS_ROOT']/'data/model_parameters.csv').open(encoding='utf-8-sig',newline='') as f:capacities={r['modelo']:float(r['capacidad']) for r in csv.DictReader(f) if r['modelo'] in needed_models}
    for p in plan_rows:
        modeconfig=cfg['modes'][p['mode']]
        assert p['capacity_packages']==capacities[modeconfig['model']]
        assert p['preparation_min']==float(getattr(constants,modeconfig['preparation_constant']))
        assert p['service_min_per_stop']==constants.SERVICE_TIME_PER_STOP_MIN
    raw=run/'raw';raw.mkdir(exist_ok=True);results=[];valid=[];calls=[];mode_serial=Counter()
    try:
        for item in partial_rows:
            mode=item['mode'];mode_serial[mode]+=1;cid=f'{mode}-P{mode_serial[mode]:02d}';record=dict(candidate=cid,mode=mode,source_raw=item['raw_file'],source_route_index=item['route_index'],status='No evaluable',reason='')
            try:
                pair_body=read(source/item['raw_file']);partial=pair_body['routes'][item['route_index']]
                matches=[]
                for parent in sorted((p for p in plan_rows if p['mode']==mode),key=lambda p:p['id']):
                    detail,bodies=load(parent)
                    for ti,body in enumerate(bodies):
                        w=body['waypoints']
                        for li,(a,b) in enumerate(zip(w,w[1:])):
                            if close_xy(a['location'],item['origin']) and close_xy(b['location'],item['destination']):matches.append((parent,ti,li))
                if not matches:raise ValueError('No compatible original plan/tour with the archived ordered stop pair')
                parent,ti,li=matches[0];detail,bodies=load(parent);oldbody=bodies[ti];orders=detail['plan']['routes'];tour=orders[ti]
                record.update(parent=parent['id'],tour=ti+1,leg=li,origin=item['origin'],destination=item['destination'])
                validate_routes(orders,demands,parent['capacity_packages'])
                coordinates=[(instance['depot']['lon'],instance['depot']['lat'])]+[(clients[i-1]['Longitude'],clients[i-1]['Latitude']) for i in tour]+[(instance['depot']['lon'],instance['depot']['lat'])]
                via,bearing=choose_shape(partial,oldbody,node_tree);coordinates.insert(li+1,via)
                hints=[w['hint'] for w in oldbody['waypoints']];hints.insert(li+1,'')
                bearings=['']*len(coordinates);bearings[li+1]=bearing_option(bearing)
                radii=['unlimited']*len(coordinates);radii[li+1]='1'
                service=[i for i in range(len(coordinates)) if i!=li+1]
                params=dict(overview='full',geometries='geojson',annotations='nodes,distance',steps='false',continue_straight='false',alternatives='false',hints=';'.join(hints),bearings=';'.join(bearings),radiuses=';'.join(radii),waypoints=';'.join(map(str,service)))
                url=f'http://localhost:{dict(driving=5010,cycling=5011,walking=5012)[mode]}/route/v1/{mode}/'+';'.join(f'{x:.6f},{y:.6f}' for x,y in coordinates)
                path=raw/(cid+'-response.json');record['request']=dict(url=url,params=params,via=via,via_is_delivery=False)
                if opts.get('response_archive'):
                    archive=root/opts['response_archive'];frozen=read(archive/'SUCCESS.json')['outputs']
                    response_path=archive/'raw'/path.name
                    assert sha(response_path)==frozen[str(Path('raw')/path.name)]
                    prior=next(r for r in read(archive/'candidates.json') if r['candidate']==cid)
                    assert record['request']==prior['request'],'Replay must preserve the same candidate request'
                    response=read(response_path);write(path,response)
                elif path.exists():response=read(path)
                else:
                    assert len(calls)<16
                    calls.append(dict(candidate=cid,url=url,params=params))
                    try:
                        http=requests.get(url,params=params,timeout=60);response=http.json();write(path,response)
                        if http.status_code==400 and response.get('code') in ('InvalidQuery','InvalidOptions'):raise RuntimeError('OSRM request formatting rejected; stop before candidate evaluation: '+str(response))
                        http.raise_for_status()
                    except requests.RequestException as error:record['reason']='Local OSRM validation unavailable: '+str(error);results.append(record);continue
                if response.get('code')!='Ok':record['status']='Incompatible o inválido';record['reason']='OSRM '+str(response.get('code'));results.append(record);continue
                body=normalized_response(response,li,oldbody)
                try:proof=validate_substitution(oldbody,body,partial,li)
                except ValueError as error:record['status']='Incompatible o inválido';record['reason']=str(error);results.append(record);continue
                proposed=list(bodies);proposed[ti]=body
                times=[b['routes'][0]['duration']/60+len(r)*parent['service_min_per_stop']+parent['preparation_min'] for b,r in zip(proposed,orders)]
                if max(times)>constants.MAX_ROUTE_DURATION_MIN+1e-8:record['status']='Incompatible o inválido';record['reason']='GLIMS maximum tour duration exceeded';results.append(record);continue
                key=complete_key(mode,orders,proposed,clients)
                if key in seen:record['status']='Duplicado';record['reason']='Same effective paths and delivery assignment as '+seen[key];results.append(record);continue
                km=sum(b['routes'][0]['distance'] for b in proposed)/1000;minutes=sum(times);mc=cfg['modes'][mode];prefix=mc['cost_prefix']
                assert parent['cost_per_km']==costs[prefix+'_cost_per_km'] and parent['labor_per_hour']==costs[prefix+'_labor_cost_per_hour']
                dc,lc,cost=calculate_direct_route_operating_cost(distance_km=km,total_duration_min=minutes,route_count=len(orders),route_start_time_per_route_min=parent['preparation_min'],cost_per_km=parent['cost_per_km'],labor_cost_per_hour=parent['labor_per_hour'])
                oldcost=calculate_direct_route_operating_cost(distance_km=parent['distance_km'],total_duration_min=parent['total_duration_min'],route_count=parent['tours'],route_start_time_per_route_min=parent['preparation_min'],cost_per_km=parent['cost_per_km'],labor_cost_per_hour=parent['labor_per_hour'])[2]
                assert abs(oldcost-parent['cost_eur'])<1e-8
                sid='pilot-'+cid;ev=evaluator_for_mode(support,history,mode,index,profiles,reference)
                ledgers=[ev.geometry_ledger(b,f'{sid}:{i+1}') for i,b in enumerate(proposed)];historical=ev.evaluate_solution(ledgers,'reference','2024-2025');flat=[p for ll in ledgers for p in ll];annotated=sum(p['osrm_m'] for p in flat)
                accepted=historical['lengths_m'].get('corridor',0)+historical['lengths_m'].get('intersection',0)
                summary=dict(parent,id=sid,parent_logistic_solution=parent['id'],pilot_candidate=cid,physical_identity=key,distance_km=km,total_duration_min=minutes,travel_min=sum(b['routes'][0]['duration'] for b in proposed)/60,cost_eur=cost,distance_cost_eur=dc,labor_cost_eur=lc,
                             historical=historical,annotated_distance_m=annotated,spatial_coverage_fraction=accepted/annotated,tour_max_duration_min=max(times),mapping_class_distance_m=state_distances(flat,ev))
                route_details=[]
                for i,(b,ledger) in enumerate(zip(proposed,ledgers)):
                    name=f'{sid}-tour-{i+1}.json';write(raw/name,b);route_details.append(dict(raw_file='raw/'+name,order=orders[i],ledger=ledger,total_min=times[i]))
                csummary,associations=evaluate_solution(summary,dict(routes=route_details),context,events)
                write(run/(sid+'.json'),dict(summary=summary,context=csummary,original_plan=detail['plan'],plan_metrics_are_original_reference=True,routes=route_details,substitution_proof=proof,candidate_provenance=record))
                write(run/(sid+'-context.json'),associations)
                record.update(status='Integrado y válido',reason='Same archived target and unaffected legs validated by OSRM/profile and directed geometry/annotations',solution=sid,cost_eur=cost,distance_km=km,duration_min=minutes,coverage=csummary['context_supported_fraction'],delta_cost_eur=cost-parent['cost_eur'],delta_distance_km=km-parent['distance_km'],delta_duration_min=minutes-parent['total_duration_min'],delta_coverage=csummary['context_supported_fraction']-contexts[parent['id']]['context_supported_fraction'])
                valid.append(dict(solution=summary,context=csummary,proof=proof));seen[key]=sid
            except (ValueError,KeyError,IndexError) as error:record['reason']=str(error)
            results.append(record)
            print(cid,record['status'],record['reason'],flush=True)
    finally:index.close()
    assert len(results)==16
    write(run/'candidates.json',results);write(run/'new_solutions.json',valid);write(run/'http_manifest.json',dict(count=len(calls),requests=calls,max_complete_candidates=16,alternatives_requested=False))
    csv_write(run/'candidates.csv',[{k:v for k,v in r.items() if k!='request'} for r in results])
    compare=pareto_compare(root,run,original,contexts,valid)
    write(run/'comparison.json',compare);write(run/'inputs_sha256.json',inputs)
    for path,h in inputs.items():assert sha(Path(path))==h,path
    for p in [external['GLIMS_ROOT']/'data/cost_parameters.csv',external['GLIMS_ROOT']/'data/model_parameters.csv']:inputs[str(p)]=sha(p)
    for profile in profiles.values():
        for name,h in profile['file_sha256'].items():inputs[str(external['GLIMS_ROOT']/name)]=h
    write(run/'inputs_sha256.json',inputs)
    render(run,results,compare)
    return dict(status='complete_controlled_archived_path_pilot',candidates=16,new_valid_solutions=len(valid),states=dict(Counter(r['status'] for r in results)),original_solutions=153,official_set_changed=False,http_requests=len(calls))

def pareto_compare(root,run,original,contexts,valid):
    options=read(root/'config/observed-pareto.json')['observed_pareto'];old=read(root/'outputs/sant-antoni-observed-pareto/summary.json');output=[];selections=[]
    for mode in ('driving','cycling','walking'):
        group=dict(driving='motorised',cycling='cycling',walking='pedestrian')[mode]
        base=[dict(id=r['id'],cost=r['cost_eur'],proxy=contexts[r['id']]['corridor']['linear_observed_proxy_events_per_year'][group]) for r in original if r['mode']==mode]
        additions=[dict(id=v['solution']['id'],cost=v['solution']['cost_eur'],proxy=v['context']['corridor']['linear_observed_proxy_events_per_year'][group]) for v in valid if v['solution']['mode']==mode]
        before=analyze(base,options);after=analyze(base+additions,options)
        expected=next(r['front_ids'] for r in old['by_mode_scenario'] if r['mode']==mode and r['scenario']=='observed');assert before['front']==expected
        output.append(dict(mode=mode,label=LABEL,original_solutions=len(base),new_solutions=len(additions),front_before=before['front'],front_after=after['front'],new_nondominated=sorted(set(after['front'])-set(before['front'])),original_left=sorted(set(before['front'])-set(after['front'])),weighted_before=len(before['weighted_recovered']),weighted_after=len(after['weighted_recovered']),epsilon_before=len(before['epsilon_recovered']),epsilon_after=len(after['epsilon_recovered']),partial_descriptor_only=True))
        for scenario,a in [('original153',before),('original_plus_pilot',after)]:
            selections.extend(dict(mode=mode,scenario=scenario,**s) for s in a['selections'])
    csv_write(run/'method_selections.csv',selections)
    return output

def render(run,results,comparison):
    lines=['|Candidato|Modalidad|Padre / tour / tramo|Estado|Motivo|','|---|---|---|---|---|']
    for r in results:lines.append(f"|{r['candidate']}|{r['mode']}|{r.get('parent','—')} / {r.get('tour','—')} / {r.get('leg','—')}|{r['status']}|{r['reason']}|")
    text='''# Piloto controlado de16 caminos parciales archivados

Conjunto experimental separado. No incorporación automática a las153 soluciones. Selección de padre = primer plan logístico original compatible por ID, primer tour/tramo con igual par dirigido de snapping. Una sola consulta completa por candidato, alternatives=false, sin búsqueda adicional. Una restricción interior procede del camino archivado; hints fijan las paradas y orientación/radio restringen ese punto. No es una entrega.

'''+ '\n'.join(lines)+'''

## Resultados

'''+json.dumps(comparison,ensure_ascii=False,indent=2)+'''

El camino objetivo debe coincidir en geometría ordenada y anotaciones dirigidas con la alternativa archivada. Se permite solo añadir un vértice de punto de paso sobre un segmento existente (0,15m por precisión de coordenadas), conservando todos los vértices originales, dirección y avance monótono; no se admite retroceso. Los demás tramos deben conservar geometría y anotaciones sin esa excepción; servicio/snapping y órdenes de todos los tours quedan intactos. Tolerancias numéricas: coordenadas1e-7grados, distancia de intervalo1mm, métricas de piernas0,2m/0,2s por redondeo. Los puntos interiores se mantienen a más de1m de nodos OSM conocidos para no introducir una parada en un giro. Se verifica el tour devuelto por el perfil original, sin concatenar caminos independientes. Un fallo de coincidencia se descarta sin intentar otra alternativa. La validación es relativa a los perfiles procesados actuales, no certificación externa de normativa/accesibilidad real.

Capacidad/entregas y límite temporal GLIMS se comprueban. Coste = llamada a función GLIMS con parámetros originales y frontera económica original; no se añaden conceptos. Geometría dirigida, asignación y posición de servicio deduplican frente a153 y al piloto. Los indicadores usan índice copiado al piloto y capa contextual vigente, eventos2024–25 sin reasignación ni imputación. Lineal parcial, nodal y desconocidos separados. La densidad no es probabilidad individual. Índice original, U2 y fuentes se conservan con hashes.

candidates.csv/candidates.json contienen16 estados y deltas respecto al padre. new_solutions.json y detalles contienen únicamente soluciones válidas del piloto, con cuerpos OSRM y procedencia. comparison.json y method_selections.csv comparan153 frente a153+piloto por modalidad con suma ponderada/ε y las mismas tolerancias; los indicadores nodales no entran en la escalarización. La normalización ponderada se recalcula dentro de cada conjunto/modalidad, no representa preferencias validadas. Es un frente exploratorio condicionado al soporte observado, no optimización definitiva de seguridad.

La ausencia de coincidencia exacta no demuestra que el camino parcial sea ilegal; demuestra que no se pudo integrarlo conservando todo lo exigido con la única consulta autorizada. Una respuesta local no disponible es No evaluable, no un rechazo científico del camino.

Documentación API consultada: https://project-osrm.org/docs/v5.24.0/api/ (route, hints, annotations, waypoints, continue_straight). No se presupone que alternatives enumere caminos ni que anotaciones sean IDs universales de arcos. No se modifica GLIMS ni contenedores.

Reproducción desde Scientific-Papers: run.py all --config Paper_Vehicles/03_methodology/chatgpt/experiment/config/archived-path-pilot.json, con el entorno y variables GLIMS_ROOT/HYBRID_ROOT existentes. La salida sellada verifica sin repetir consultas. Pruebas específicas test_archived_path_pilot.py. El conjunto piloto queda pendiente de revisión y no autoriza ampliación posterior.
'''
    (run/'README.md').write_text(text,encoding='utf-8')
