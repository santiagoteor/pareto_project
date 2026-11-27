"""Measured OSRM-first interval index, regression, and live profile-mode audit."""
import hashlib,json,math,os,statistics,sys,time
from collections import Counter,defaultdict
from pathlib import Path
import requests
from spatial import HistoricalEvaluator,read
from support import write
from isolation import sha
from workflow import compare
from osrm_index import IntervalIndex,evaluator_for_mode,match_class,fingerprint

def profiles_manifest(root,glims,observation):
    result={}
    for mode,row in observation['containers'].items():
        folder=glims/row['bind_relative_to_glims'];files={}
        for p in sorted(folder.glob('*.osrm*')):
            if p.is_file():files[str(p.relative_to(glims))]=sha(p)
        pbf=folder/(row['dataset'].replace('.osrm','.osm.pbf'))
        if pbf.exists():files[str(pbf.relative_to(glims))]=sha(pbf)
        result[mode]=dict(mode=mode,http_base=f"http://localhost:{row['port']}",file_sha256=files,
            container_image_observation=observation['image_id'],dataset=row['dataset'],algorithm=observation['algorithm'],
            lua_source_hash=None,identity='processed profile-specific files, not equality of original OSM node IDs')
    return result

def route_signature(body,keep_zero=False):
    r=body['routes'][0]
    geometry=r['geometry'];legs=[]
    if not keep_zero:
        coords=[]
        for xy in geometry['coordinates']:
            if not coords or xy!=coords[-1]:coords.append(xy)
        geometry={**geometry,'coordinates':coords}
    for l in r['legs']:
        ann=l['annotation'];row=dict(distance=l['distance'],duration=l['duration'])
        if keep_zero:row.update(nodes=ann['nodes'],distances=ann['distance'])
        else:row['positive_directed_intervals']=[list(x) for x in zip(ann['nodes'],ann['nodes'][1:],ann['distance']) if x[2]>1e-8]
        legs.append(row)
    return dict(distance=r['distance'],duration=r['duration'],geometry=geometry,
        waypoints=[w['location'] for w in body['waypoints']],legs=legs)

def step_mode_attribution(body,ledger):
    """Ordered annotation metres against step windows; retain rounding uncertainty."""
    windows={};index=0
    for leg_i,leg in enumerate(body['routes'][0]['legs']):
        steps=[];offset=0.
        for s in leg.get('steps',[]):
            end=offset+s['distance']
            if end>offset:steps.append((offset,end,s['mode']))
            offset=end
        at=0.
        for i,d in enumerate(leg['annotation']['distance']):
            modes=Counter()
            for lo,hi,mode in steps:
                length=max(0,min(at+d,hi)-max(at,lo))
                if length:modes[mode]+=length
            ann=leg['annotation'];duration=ann.get('duration',[None]*len(ann['distance']))[i]
            ranges=[dict(start_m=max(0,lo-at),end_m=min(d,hi-at),mode=mode) for lo,hi,mode in steps if min(at+d,hi)>max(at,lo)]
            windows[index]=dict(modes=dict(modes),mode_ranges=ranges,duration_s=duration,step_annotation_rounding_gap_m=abs(sum(modes.values())-d),
                steps_rounding_tolerance_m=.5,leg=leg_i,interval=i)
            index+=1;at+=d
    return windows

def align_step_windows(reference,live):
    """Align positive intervals in order; preserve archive zero intervals unchanged."""
    windows=step_mode_attribution(live,None);answer={};ref_index=live_index=0
    assert len(reference['routes'][0]['legs'])==len(live['routes'][0]['legs'])
    for old,new in zip(reference['routes'][0]['legs'],live['routes'][0]['legs']):
        a=old['annotation'];b=new['annotation'];positive_old=[(i,u,v,d) for i,(u,v,d) in enumerate(zip(a['nodes'],a['nodes'][1:],a['distance'])) if d>1e-8]
        positive_new=[(i,u,v,d) for i,(u,v,d) in enumerate(zip(b['nodes'],b['nodes'][1:],b['distance'])) if d>1e-8]
        import difflib
        old_keys=[tuple(x[1:]) for x in positive_old];new_keys=[tuple(x[1:]) for x in positive_new]
        for match in difflib.SequenceMatcher(None,old_keys,new_keys,autojunk=False).get_matching_blocks():
            for i in range(match.size):
                x,y=positive_old[match.a+i],positive_new[match.b+i]
                answer[ref_index+x[0]]=windows[live_index+y[0]]
        ref_index+=len(a['distance']);live_index+=len(b['distance'])
    return answer

def state_distances(ledger,evaluator):
    values=Counter()
    for p in ledger:
        category=match_class(p)
        if p['state']=='unmatched_physical':
            count=len({s['id'] for s in evaluator.edges.get((p['u'],p['v']),[])})
            if count>1:category='ambiguous'
        values[category]+=p['osrm_m']
    return dict(values)

class LiveRoutes:
    def __init__(self,run,profiles,budget):
        self.run=run;self.profiles=profiles;self.budget=budget;self.log=[];self.cache={};(run/'live').mkdir(exist_ok=True)
    def get(self,mode,coords,label,enriched=False):
        formatted=';'.join(f'{x:.6f},{y:.6f}' for x,y in coords);key=fingerprint([mode,formatted,enriched])
        if key in self.cache:return self.cache[key]
        path=self.run/'live'/(label.replace(':','--')+('' if enriched else '-control')+'.json')
        params=dict(overview='full',geometries='geojson',annotations='nodes,distance,duration,speed,datasources,weight' if enriched else 'nodes,distance',steps='true' if enriched else 'false',continue_straight='false')
        if path.exists():body=read(path);cached=True
        else:
            if sum(not row['reused'] for row in self.log)>=self.budget:raise RuntimeError('Live OSRM budget exhausted')
            url=self.profiles[mode]['http_base']+'/route/v1/'+mode+'/'+formatted
            response=requests.get(url,params=params,timeout=90);response.raise_for_status();body=response.json();write(path,body);cached=False
        if body.get('code')!='Ok':raise RuntimeError('OSRM route failed: '+label)
        self.log.append(dict(mode=mode,label=label,coords=coords,file=str(path.relative_to(self.run)),sha256=sha(path),params=params,reused=cached,
            data_version=body.get('data_version'),enriched=enriched,step_modes=sorted({s['mode'] for l in body['routes'][0]['legs'] for s in l.get('steps',[])})))
        self.cache[key]=body;return body

def execute_index(root,cfg,run,external):
    glims=external['GLIMS_ROOT'];source=(root/cfg['index_source']).resolve();history=Path(cfg['history_root'])
    for name,h in read(source/'SUCCESS.json')['outputs'].items():assert sha(source/name)==h
    for path,h in read(source/'inputs_sha256.json').items():assert sha(path)==h
    support=source/'support';reference=HistoricalEvaluator(support,history)
    started=time.perf_counter();observation=read(root/'docs/osrm-runtime-observation.json')
    profiles=profiles_manifest(root,glims,observation);hash_seconds=time.perf_counter()-started;write(run/'profile_manifest.json',profiles)
    territorial=root/'outputs/sant-antoni-alternative-route-validation';design=read(territorial/'probe_design.json');scope=read(territorial/'scope_selection.json')
    origin=scope['origin'];live=LiveRoutes(run,profiles,cfg['http_budget']);tasks=[]
    direction_routes={r['route'] for r in read(source/'direction_access_diagnosis.json')['details'] if r['direction_contradiction']}
    for old in read(source/'route_tests.json'):
        rid=old['route'];target=design['targets'][old['target']];coords=[(origin['lon'],origin['lat'])]
        if old['via']!='direct':
            a=design['anchors'][old['via']];coords.append((a['lon'],a['lat']))
        coords += [(target['Longitude'],target['Latitude']),(origin['lon'],origin['lat'])]
        tasks.append(dict(id=rid,mode=old['mode'],archive=territorial/'raw'/(rid+'.json'),coords=coords,kind='probe'))
    logistic=root/'outputs/sant-antoni-ecopol-origin';instance=read(logistic/'baseline/instance.json');sol_details={}
    for s in read(logistic/'solutions.json'):
        detail=read(logistic/'baseline'/(s['id']+'.json'));sol_details[s['id']]=detail
        for i,r in enumerate(detail['routes']):
            coords=[(instance['depot']['lon'],instance['depot']['lat'])]
            coords += [(instance['clients'][j-1]['Longitude'],instance['clients'][j-1]['Latitude']) for j in r['order']]
            coords += [coords[0]]
            tasks.append(dict(id=f"{s['id']}:{i+1}",mode=s['mode'],archive=logistic/'baseline'/r['raw_file'],coords=coords,kind='solution_tour',solution=s['id']))
    store=IntervalIndex(run/'osrm_u2.sqlite');indexed={m:evaluator_for_mode(support,history,m,store,profiles,reference) for m in profiles}
    regressions=[];live_changes=[];representations=[];timings=[];summaries=[];new_ledgers={};legacy_ledgers={};bodies={};live_bodies={};full_scores={};raw_rows=[]
    try:
        for task in tasks:
            rid,mode=task['id'],task['mode'];archive=read(task['archive']);current=live.get(mode,task['coords'],rid)
            bodies[rid]=archive;body=archive
            differences=compare(route_signature(archive,True),route_signature(current,True),rid,tolerance=1e-8)
            if rid in direction_routes:
                enriched=live.get(mode,task['coords'],rid,enriched=True);live_bodies[rid]=enriched
                representations+=compare(route_signature(archive,True),route_signature(enriched,True),rid,tolerance=1e-8)
            live_changes+=differences
            if differences:raise AssertionError('Live OSRM changed an archived route; preserve old backend and inspect live_changes')
            start=time.perf_counter();old=reference.geometry_ledger(archive,rid);legacy_s=time.perf_counter()-start
            start=time.perf_counter();cold=indexed[mode].geometry_ledger(body,rid);cold_s=time.perf_counter()-start
            start=time.perf_counter();warm=indexed[mode].geometry_ledger(body,rid);warm_s=time.perf_counter()-start
            regressions+=compare(old,cold,rid+'.cold');regressions+=compare(old,warm,rid+'.warm')
            legacy_ledgers[rid]=old;new_ledgers[rid]=warm
            start=time.perf_counter();before=reference.evaluate_solution([old],'reference','2024-2025');legacy_score_s=time.perf_counter()-start
            start=time.perf_counter();after=indexed[mode].evaluate_solution([warm],'reference','2024-2025');indexed_score_s=time.perf_counter()-start
            regressions+=compare(before,after,rid+'.evaluation');full_scores[rid]=after
            timings.append(dict(route=rid,kind=task['kind'],mode=mode,legacy_geometry_s=legacy_s,first_pass_index_geometry_s=cold_s,warm_index_geometry_s=warm_s,
                legacy_score_s=legacy_score_s,indexed_score_s=indexed_score_s))
            categories=state_distances(warm,indexed[mode]);total=sum(p['osrm_m'] for p in warm)
            assert abs(total-sum(sum(l['annotation']['distance']) for l in body['routes'][0]['legs']))<1e-5
            summaries.append(dict(route=rid,kind=task['kind'],mode=mode,distance_m=body['routes'][0]['distance'],annotation_m=total,
                before=state_distances(old,reference),after=categories,evaluable_m=after['lengths_m'].get('corridor',0)+after['lengths_m'].get('intersection',0),
                accepted_visits=after['accepted_visits'],pending_visits=after['pending_visits']))
            for p in warm:
                cls=match_class(p)
                if p['state']=='unmatched_physical' and len({s['id'] for s in indexed[mode].edges.get((p['u'],p['v']),[])})>1:cls='ambiguous'
                raw_rows.append(dict(mode=mode,namespace=indexed[mode].namespace,classification=cls,**p))
            print(rid,'legacy',round(legacy_s,4),'warm_index',round(warm_s,4),'seconds',flush=True)
        write(run/'live_requests.json',live.log);write(run/'route_comparison.json',summaries);write(run/'mapping_ledger.json',raw_rows)
        write(run/'regression.json',dict(differences=regressions,live_route_changes=live_changes,compared_tours=len(tasks),representation_differences=representations))
        if regressions:raise AssertionError('Index differs from canonical mapping')
        costs=compare_solution_costs(root,run,cfg,external,indexed,new_ledgers,sol_details,logistic,source)
        conservation=accident_conservation(territorial,support);write(run/'accident_conservation.json',conservation)
        discrepancies=audit_direction_modes(source,bodies,live_bodies,legacy_ledgers);write(run/'cycling_direction_resolution.json',discrepancies)
        write(run/'timings.json',timings)
        # Verify disk persistence by reopening independently and replaying probes.
        store.flush();disk=IntervalIndex(run/'osrm_u2.sqlite',read_only=True);disk_evaluators={m:evaluator_for_mode(support,history,m,disk,profiles,reference) for m in profiles}
        for task in tasks:
            assert not compare(new_ledgers[task['id']],disk_evaluators[task['mode']].geometry_ledger(bodies[task['id']],task['id']))
        disk_summary=disk.summary();disk.close();write(run/'persistence_replay.json',disk_summary)
        # Throughput measurement: 1000 evaluations of the 30 distinct archived probes,
        # not 1000 newly generated routes or independence claims.
        probe_tasks=[t for t in tasks if t['kind']=='probe'];bench=[];start=time.perf_counter();checkpoint=start
        for i in range(cfg['benchmark_evaluations']):
            task=probe_tasks[i%len(probe_tasks)];ev=indexed[task['mode']];t=time.perf_counter()
            ledger=ev.geometry_ledger(bodies[task['id']],f'benchmark-{i}')
            value=ev.evaluate_solution([ledger],'reference','2024-2025')
            assert abs(sum(value['lengths_m'].values())-sum(p['osrm_m'] for p in ledger))<1e-5
            bench.append(time.perf_counter()-t)
            if time.perf_counter()-checkpoint>35:print('BENCHMARK',i+1,'/',cfg['benchmark_evaluations'],flush=True);checkpoint=time.perf_counter()
        elapsed=time.perf_counter()-start
        benchmark=dict(evaluations=len(bench),distinct_routes=len(probe_tasks),elapsed_s=elapsed,routes_per_s=len(bench)/elapsed,
            median_s=statistics.median(bench),p95_s=sorted(bench)[int(.95*(len(bench)-1))],
            scope='hot-cache ordered mapping plus linear/nodal scoring for one scenario/period; no OSRM HTTP, GLIMS optimization or new route generation',
            interval_index=store.summary(),visit_cache_bound_per_mode=64,interval_memory_bound=store.memory_entries,profile_hashing_s=hash_seconds)
        write(run/'benchmark.json',benchmark)
        old_time=sum(t['legacy_geometry_s'] for t in timings);new_time=sum(t['warm_index_geometry_s'] for t in timings)
        selected='osrm_index' if new_time<old_time and not regressions else 'canonical_mapper'
        decision=dict(selected_backend=selected,regression_differences=len(regressions),coverage_gain_m=0.,
            legacy_geometry_total_s=old_time,warm_index_geometry_total_s=new_time,geometry_speedup=old_time/new_time,
            rationale='persistent per-profile provenance and faster repeated mapping, with exact semantic regression; no coverage inflation',
            supported_scope='observed intervals plus on-demand canonical mapping of new intervals, not full OSRM graph export')
        write(run/'integration_decision.json',decision)
        index_report(run,summaries,timings,benchmark,decision,discrepancies,costs,conservation)
        inputs=dict(read(source/'inputs_sha256.json'))
        for name,h in read(source/'SUCCESS.json')['outputs'].items():inputs[str(source/name)]=h
        for task in tasks:inputs[str(task['archive'])]=sha(task['archive'])
        inputs[str(root/'docs/osrm-runtime-observation.json')]=sha(root/'docs/osrm-runtime-observation.json')
        for profile in profiles.values():
            for name,h in profile['file_sha256'].items():inputs[str(glims/name)]=h
        inputs[str(territorial/'support/event_states.json')]=sha(territorial/'support/event_states.json')
        write(run/'inputs_sha256.json',inputs)
        return dict(status='complete_osrm_u2_index_regression',selected_backend=selected,probes=30,complete_solutions=6,
            unique_live_route_queries=len(live.log),live_route_changes=len(live_changes),regressions=len(regressions),
            preserved_event_ids=conservation['unique_events'],index_intervals=store.summary()['intervals'],benchmark_evaluations=len(bench))
    finally:
        write(run/'live_requests.json',live.log)
        write(run/'live_route_changes.json',live_changes)
        write(run/'live_response_representation_differences.json',representations)
        store.close()

def compare_solution_costs(root,run,cfg,external,indexed,ledgers,details,logistic,source):
    sys.path.insert(0,str(external['GLIMS_ROOT']))
    from glims.common.cost_utils import load_cost_parameters,calculate_direct_route_operating_cost
    from logistics import validate_routes
    instance=read(logistic/'baseline/instance.json');demands=[float(c['Demand']) for c in instance['clients']]
    prices=load_cost_parameters(external['GLIMS_ROOT']/'data/cost_parameters.csv');rows=[]
    old={r['id']:r for r in read(source/'solutions.json')}
    for s in read(logistic/'solutions.json'):
        detail=details[s['id']];validate_routes(detail['plan']['routes'],demands,s['capacity_packages'])
        prefix=cfg['modes'][s['mode']]['cost_prefix']
        cost=calculate_direct_route_operating_cost(distance_km=s['distance_km'],total_duration_min=s['total_duration_min'],route_count=s['tours'],
            route_start_time_per_route_min=s['preparation_min'],cost_per_km=prices[prefix+'_cost_per_km'],labor_cost_per_hour=prices[prefix+'_labor_cost_per_hour'])[2]
        assert abs(cost-s['cost_eur'])<1e-8
        ordered=[ledgers[f"{s['id']}:{i+1}"] for i in range(len(detail['routes']))]
        h=indexed[s['mode']].evaluate_solution(ordered,'reference','2024-2025')
        differences=compare(old[s['id']]['historical'],dict(solution=s['id'],**h))
        if differences:raise AssertionError('Solution historical evaluation changed: '+s['id'])
        rows.append(dict(solution=s['id'],mode=s['mode'],customers=len(demands),packages=sum(demands),tours=s['tours'],
            distance_km=s['distance_km'],duration_min=s['total_duration_min'],before_cost_eur=s['cost_eur'],after_cost_eur=cost,
            historical=h,historical_differences=differences,route_plan_unchanged=True,
            classes=state_distances([p for ll in ordered for p in ll],indexed[s['mode']])))
    write(run/'solutions.json',rows);return rows

def accident_conservation(territorial,support):
    states=read(territorial/'support/event_states.json');indicators=read(support/'indicators.json');summaries=[];expected=None
    for scenario,events in states.items():
        keys={(e['year'],e['expediente']) for e in events};assert len(keys)==len(events)==1391
        if expected is None:expected=keys
        assert keys==expected
        assigned=[e for e in events if e['unit'] is not None];assert len({(e['year'],e['expediente']) for e in assigned})==len(assigned)
        counts=Counter(e['unit'] for e in assigned)
        combined=[r for r in indicators if r['scenario']==scenario and r['period']=='2024-2025']
        assert sum(r['resolved_events'] for r in combined)==len(assigned)
        for r in combined:assert r['resolved_events']==counts[r['unit']]
        summaries.append(dict(scenario=scenario,unique=len(keys),assigned_once=len(assigned),uncertain_or_outside=len(events)-len(assigned)))
    return dict(unique_events=len(expected),scenarios=summaries,
        assignment_unchanged=True,index_contains_accident_assignments=False,
        interpretation='intervals reference unit IDs; they do not create new accident assignments; repeated route traversals are not new events')

def audit_direction_modes(source,bodies,live_bodies,ledgers):
    segments={f['properties']['id']:f['properties'] for f in read(source/'support/segments.geojson')['features']}
    rows=[];totals=Counter()
    for rid,body in bodies.items():
        if not rid.startswith('cycling-') or rid not in ledgers or rid not in live_bodies:continue
        ledger=ledgers[rid];windows=align_step_windows(body,live_bodies[rid]);by_interval=defaultdict(list)
        for p in ledger:by_interval[p['interval']].append(p)
        for p in ledger:
            s=segments.get(p.get('segment'))
            if not s or p['osrm_m']<=1e-8:continue
            forward=(p['u'],p['v']) in set(zip(s['nodes'],s['nodes'][1:]))
            if forward in s.get('modal_directions',{}).get('cycling',[True,False]):continue
            # Only the original 30-probe discrepancies are the 97.5m reference.
            if ':' in rid:continue
            parts=by_interval[p['interval']];geometric=[q for q in parts if 'edge_start_m' in q]
            lo=min(q['edge_start_m'] for q in geometric);hi=max(q['edge_end_m'] for q in geometric)
            distance=sum(q['osrm_m'] for q in parts);a=(p['edge_start_m']-lo)*distance/(hi-lo);b=(p['edge_end_m']-lo)*distance/(hi-lo)
            if p['interval'] not in windows:
                status='unresolved_enriched_endpoint_representation';totals[status]+=p['osrm_m']
                rows.append(dict(route=rid,interval=p['interval'],u=p['u'],v=p['v'],segment=s['id'],metres=p['osrm_m'],status=status));continue
            modes=Counter();info=windows[p['interval']]
            for interval in info['mode_ranges']:
                length=max(0,min(b,interval['end_m'])-max(a,interval['start_m']))
                modes[interval['mode']]+=length
            pushing=modes.get('pushing bike',0);other=sum(v for k,v in modes.items() if k!='pushing bike')
            if pushing>=p['osrm_m']-1e-6 and other<=1e-6:status='pushing_bike_exact_step_window'
            elif pushing>=p['osrm_m']-.5 and other<=.5:status='pushing_bike_with_step_distance_rounding'
            else:status='still_unresolved_or_other_step_mode'
            totals[status]+=p['osrm_m'];rows.append(dict(route=rid,interval=p['interval'],u=p['u'],v=p['v'],segment=s['id'],way=s['way'],
                metres=p['osrm_m'],tags=s['tags'],ordered_step_modes_m=dict(modes),status=status,
                duration_s=info['duration_s'],rounding_tolerance_m=.5))
    expected=read(source/'direction_access_diagnosis.json')['by_mode']['cycling']['contradiction_m']
    assert abs(sum(totals.values())-expected)<1e-5
    return dict(reference_discrepancy_m=expected,classification_metres=dict(totals),intervals=rows,
        evidence='live OSRM steps mode plus ordered annotation intervals on unchanged archived paths',
        implications='pushing bike is not cycling against a one-way; do not change oneway tags or merge profiles. Step mode describes OSRM model, not proof of physical/legal access for a loaded cargo bike.')

def index_report(run,rows,timings,benchmark,decision,direction,solutions,conservation):
    import html
    from figures import Figure
    summaries=[]
    for mode in ('driving','cycling','walking'):
        rr=[r for r in rows if r['kind']=='probe' and r['mode']==mode];before=Counter();after=Counter()
        for r in rr:before.update(r['before']);after.update(r['after'])
        summaries.append(dict(mode=mode,total_m=sum(r['annotation_m'] for r in rr),before=dict(before),after=dict(after),
            accepted_visits=sum(r['accepted_visits'] for r in rr),pending_visits=sum(r['pending_visits'] for r in rr)))
    write(run/'mode_comparison.json',summaries)
    lines=['|Modo|Metros anotados|Confirmados por linaje|Contextuales|Ambiguos|Sin correspondencia|Visitas confirmadas/pendientes|',
           '|---|---:|---:|---:|---:|---:|---:|']
    for r in summaries:
        a=r['after'];lines.append(f"|{r['mode']}|{r['total_m']:.1f}|{a.get('confirmed',0):.1f}|{a.get('contextual',0):.1f}|{a.get('ambiguous',0):.1f}|{a.get('unmatched',0):.1f}|{r['accepted_visits']}/{r['pending_visits']}|")
    fig=Figure(1250,540,'OSRM-U2 persistent index: same semantics, faster repeated mapping')
    fig.text(30,85,'Legacy geometry mapping (grey) and hot index (blue); same 30 probes plus complete-solution tours',17)
    for i,mode in enumerate(('driving','cycling','walking')):
        rr=[t for t in timings if t['mode']==mode];old=sum(t['legacy_geometry_s'] for t in rr);new=sum(t['warm_index_geometry_s'] for t in rr)
        y=165+i*110;fig.text(30,y,mode,22);fig.rect(220,y-28,550,16,'#bcbcbc');fig.rect(220,y-7,550*new/old,16,'#3264a8')
        fig.text(820,y,f'{old:.3f} -> {new:.3f} s',20)
    fig.text(30,515,'This compares mapping time only; full ordered nodal scoring is included separately in the benchmark.',16)
    out=run/'figures';out.mkdir(exist_ok=True);fig.save(out,'index_performance')
    heads=['route','kind','mode','annotation_m','evaluable_m','accepted_visits','pending_visits']
    table='<tr>'+''.join('<th>'+k+'</th>' for k in heads)+'</tr>'
    for r in rows:table+='<tr>'+''.join('<td>'+html.escape(str(r[k]))+'</td>' for k in heads)+'</tr>'
    (run/'tables.html').write_text('<meta charset="utf-8"><h1>OSRM–U2: comparación cuantitativa</h1><table border="1">'+table+'</table>',encoding='utf-8')
    text=f'''# Integración OSRM–U2: resultado técnico

**Mecanismo seleccionado: {decision['selected_backend']}.** El índice SQLite persiste intervalos anotados de OSRM, no presume IDs universales de arcos internos. Claves separadas por modalidad, hashes del dataset procesado y soporte U2, nodos ordenados, distancia anotada y extremos snapped cuando son parciales. Guarda instalación, geometría, etiquetas, nivel literal, sentido, procedencia y clasificación. Una aparición repetida usa su propio registro de recorrido; no se deduplica distancia ni visita.

La capa U2/OSM e indicadores es independiente y no cambia. En un intervalo nuevo se ejecuta la función canónica de correspondencia y se incorpora su resultado, también si es ambiguo o desconocido. No se fuerza proximidad ni se equiparan exposiciones. La cobertura semántica no aumenta: mejora la trazabilidad persistente y el coste de evaluaciones repetidas.

'''+ '\n'.join(lines)+f'''

Metros sumados sobre diez pruebas por modo, con repeticiones. Las30 rutas y las seis soluciones completas se contrastan con los servicios actuales5010/5011/5012: geometrías, nodos, distancia, duración y planes/costes GLIMS permanecen idénticos a los archivados. Los tours compartidos entre soluciones se consultan una sola vez. Las visitas confirmadas/pendientes y puntuaciones históricas son iguales al mecanismo anterior. regression.json contiene cero diferencias. No se acepta mayor cobertura a costa de semántica.

Rendimiento: tiempo total de construcción geométrica anterior{decision['legacy_geometry_total_s']:.3f}s frente a índice caliente{decision['warm_index_geometry_total_s']:.3f}s, factor{decision['geometry_speedup']:.1f}. timings.json separa construcción fría, caliente y evaluación de componentes. El benchmark ejecuta{benchmark['evaluations']} evaluaciones ordenadas completas (mapeo y componentes lineal/nodal para un escenario/periodo) sobre30 rutas distintas repetidas, no mil rutas nuevas: {benchmark['elapsed_s']:.2f}s, {benchmark['routes_per_s']:.2f}rutas/s; mediana{benchmark['median_s']:.4f}s, p95{benchmark['p95_s']:.4f}s. No incluye HTTP, optimización ni todos los escenarios. La memoria está acotada; se comprueba reapertura del índice y reproducción desde disco sin recalcular correspondencias. benchmark.json/persistence_replay.json registran aciertos y fallos.

Los97.497075m de cycling discrepantes con la lectura simple de oneway se contrastan con los pasos ordenados del servicio. Resultado por metros: {json.dumps(direction['classification_metres'])}. El servicio distingue cycling y pushing bike; se conserva incertidumbre de redondeo de distancias de pasos. No se modifican sentidos ni se asume que una cargobicicleta cargada pueda empujarse por cualquier instalación. Ver cycling_direction_resolution.json.

Accidentes: {conservation['unique_events']}identidades únicas, mismas asignaciones por escenario, como máximo una unidad confirmada por evento. Los intervalos del índice no almacenan nuevas asignaciones de accidentes: solo IDs U2. Contextos paralelos no son réplicas de eventos ni equivalencia de exposición. Corredores y nodos permanecen separados y el score completo sigue nulo donde falta información.

Versiones: profile_manifest.json registra hashes de todos los archivos procesados OSRM por modalidad y los PBF de esos perfiles; imagen Docker observada y algoritmoMLD. El hash del Lua exacto de extracción no está disponible: no se inventa ni se equipara a la imagen por defecto. Las respuestas live conservan modos/datasources y data_version cuando existe. La inspección de Docker fue de lectura; los montajes existentes RW no se reconfiguraron. external_difference.json comprueba ausencia de cambios en GLIMS/hybrid-lastmile-sim. Caché e índice están exclusivamente en Paper_Vehicles.

**¿Miles de rutas?** Sí como arquitectura incremental de evaluación y trazabilidad: reutiliza intervalos, conserva orden/visitas y computa solo intervalos nuevos. El benchmark mide1000 evaluaciones sobre el corpus, sin garantizar el mismo rendimiento para1000 caminos inéditos. No es un volcado completo del grafo OSRM; rutas fuera del soporte o instalaciones ambiguas conservan desconocidos. Permanecen cruces sin incidencia confirmada, carriles/aceras sin prueba de ambas puertas, contornos y niveles/linajes ambiguos. Por ello la arquitectura técnica es reutilizable, pero no habilita por sí sola una frontera coste–riesgo científica: faltan definición aprobada del segundo objetivo y tratamiento de los tramos/visitas pendientes.

Uso activo: config/osrm-index.json y run.py all --config config/osrm-index.json. El adaptador GLIMS usa evaluator_for_mode y abre una copia propia del índice semilla solo cuando integration_decision.json acredita regresión superada. Datos procesados distintos invalidan la vinculación. El mapeador anterior se conserva como implementación canónica única para fallos de caché y referencia de pruebas, no como otro sistema semántico duplicado. No se genera optimización Pareto definitiva ni se añaden costes.
'''
    (run/'RESULTADOS.md').write_text(text,encoding='utf-8')

def execute_adapter_validation(root,cfg,run,external):
    """Exercise the actual GLIMS consumer with the selected persistent backend."""
    import contextlib,shutil
    from logistics import main as logistics_main
    old=root/'outputs/sant-antoni-ecopol-origin'
    for folder in ('raw','cache'):
        (run/folder).mkdir(exist_ok=True)
        for p in (old/'baseline'/folder).iterdir():
            if p.is_file() and not (run/folder/p.name).exists():shutil.copy2(p,run/folder/p.name)
    ex=read(run/'execution.json');ex['glims_root']=str(external['GLIMS_ROOT']);write(run/'execution.json',ex)
    with (run/'logistics.log').open('w',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):logistics_main(run)
    assert not read(run/'failures.json')
    actual=read(run/'solutions.json');reference={s['id']:s for s in read((root/cfg['index_source'])/'solutions.json')};costs={s['id']:s for s in read(old/'solutions.json')}
    differences=[];plans=[]
    for s in actual:
        for k in ('cost_eur','distance_km','total_duration_min','tours','packages'):
            differences+=compare(costs[s['id']][k],s[k],s['id']+'.'+k)
        differences+=compare(reference[s['id']]['historical'],s['historical'],s['id']+'.historical')
        before=read(old/'baseline'/(s['id']+'.json'))['plan']['routes'];after=read(run/(s['id']+'.json'))['plan']['routes']
        assert before==after;plans.append(dict(solution=s['id'],same_plan=True))
    assert len(actual)==6 and not differences
    decision=read((root/cfg['index_decision']).resolve());assert decision['selected_backend']=='osrm_index'
    write(run/'production_validation.json',dict(backend='osrm_index',differences=differences,plans=plans,
        scope='actual GLIMS CWS/ILS consumer, same demand/origin, copied validated index, no new objective or costs'))
    inputs=read(run/'inputs_sha256.json')
    for key in ('index_decision','index_profile_manifest','index_seed'):
        p=(root/cfg[key]).resolve();inputs[str(p)]=sha(p)
    write(run/'inputs_sha256.json',inputs)
    (run/'RESULTADOS.md').write_text('# Adaptador GLIMS con índice primario\n\nSe ejecutó el consumidor real de GLIMS con CWS/ILS y el índice OSRM–U2 seleccionado. Seis planes, distancias, tiempos, costes y componentes históricos idénticos a las referencias, sin nuevas consultas: matrices y geometrías archivadas reutilizadas. La semilla se copia a esta ejecución antes de escribir. No cambia la asignación de accidentes ni se declara Pareto. Véase production_validation.json, solutions.json y el benchmark del experimento de integración.\n',encoding='utf-8')
    return dict(status='complete_glims_primary_index_validation',backend='osrm_index',solutions=6,regressions=0,new_costs=False)
