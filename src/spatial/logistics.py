"""Read-only GLIMS consumer; all artifacts remain in this external experiment."""
import argparse,hashlib,html,json,sys,platform,math
from pathlib import Path
from dataclasses import asdict
from datetime import datetime,timezone
from collections import Counter
import pandas as pd
import requests
from shapely.geometry import Point,shape
from spatial import HistoricalEvaluator,read

HERE=Path(__file__).resolve().parent.parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clean(obj):
    if isinstance(obj,dict):return {str(k):clean(v) for k,v in obj.items()}
    if isinstance(obj,(list,tuple)):return [clean(v) for v in obj]
    if isinstance(obj,float) and not math.isfinite(obj):return None
    return obj
def write(p,obj):p.write_text(json.dumps(clean(obj),indent=2,ensure_ascii=False,default=str,allow_nan=False),encoding='utf-8')

def validate_routes(routes,demands,capacity):
    flat=[i for r in routes for i in r]
    if Counter(flat)!=Counter(range(1,len(demands)+1)):raise ValueError('Demand missing or duplicated')
    if any(sum(demands[i-1] for i in r)>capacity+1e-8 for r in routes):raise ValueError('Capacity exceeded')

def resolve_spatial_run(cfg,root=HERE):
    if cfg.get('routing_evaluator')=='osrm_u2':return (root/cfg['index_source']/'support').resolve()
    return (root/cfg['spatial_run']).resolve()

def main(run,offline=False):
    ex=read(run/'execution.json');cfg=ex['config'];glims=Path(ex['glims_root']);sys.path.insert(0,str(glims))
    from glims.routing.osrm_router import CapacityAwareOsrmRouter
    from glims.routing import osrm_client
    from glims.common import constants
    from glims.common.cost_utils import load_cost_parameters,calculate_direct_route_operating_cost
    from glims.simulation.data_loader import load_demand_instance
    from glims.simulation.exporters import build_route_detail_rows
    spatial_run=resolve_spatial_run(cfg);history=(HERE/cfg['history_root']).resolve()
    evaluator=HistoricalEvaluator(spatial_run,history)
    reference_evaluator=evaluator;spatial_index=None;index_profiles=None
    if cfg.get('routing_evaluator')=='osrm_u2':
        from osrm_index import open_configured_index
        spatial_index,index_profiles=open_configured_index(run,cfg,HERE,glims)
    inputs=[history/'e0-run-v1/domain.geojson',history/'e0-run-v1/segments.geojson',history/'e0-4-rules-v1/close_rules.py',
            spatial_run/'units.geojson',spatial_run/'relations.json',spatial_run/'indicators.json',
            glims/cfg['demand_file'],glims/'data/model_parameters.csv',glims/'data/cost_parameters.csv']
    manifest=spatial_run/'SUCCESS.json'
    if not manifest.exists():manifest=spatial_run.parent/'SUCCESS.json'
    if manifest.exists():inputs.append(manifest)
    for name in ('segments.geojson','visit_rules.json'):
        if (spatial_run/name).exists():inputs.append(spatial_run/name)
    hashes={str(p):digest(p) for p in inputs}
    instance=read(Path(cfg['instance_source']));dlon=instance['depot']['lon'];dlat=instance['depot']['lat']
    if cfg.get('origin_record'):
        from origin import replace_origin
        instance=replace_origin(instance,glims,cfg['origin_record'])
        dlon=instance['depot']['lon'];dlat=instance['depot']['lat']
    clients=pd.DataFrame(instance['clients']);demands=clients.Demand.astype(float).tolist()
    write(run/'instance.json',instance);instance_hash=digest(run/'instance.json')
    costs=load_cost_parameters(glims/'data/cost_parameters.csv')
    models=pd.read_csv(glims/'data/model_parameters.csv').set_index('modelo')
    osrm_client.configure_osrm_matrix_cache(enabled=True,directory=run/'cache')
    raw=run/'raw';raw.mkdir(exist_ok=True);route_cache={};requests_made=[];solutions=[];sensitivity=[];failures=[];attempts=[]
    collection=bool(cfg.get('solution_collection'));seen_orders={};seen_physical={}
    session=requests.Session();original_request=session.request
    # GLIMS and the external rich-annotation requests share this read-only local budget.
    original_global=requests.sessions.Session.request
    def counted(self,method,url,*a,**kw):
        if not url.startswith(('http://localhost:','http://127.0.0.1:')):raise RuntimeError('Non-local HTTP forbidden')
        if len(requests_made)>=cfg['http_budget']:raise RuntimeError('HTTP budget exhausted')
        requests_made.append(dict(method=method,url=url,params=kw.get('params'),utc=datetime.now(timezone.utc).isoformat()))
        return original_global(self,method,url,*a,**kw)
    requests.sessions.Session.request=counted
    if offline:
        failures=read(run/'failures.json') if (run/'failures.json').exists() else [dict(error='Offline replay requested')]
        requests_made=read(run/'http_manifest.json')['requests'] if (run/'http_manifest.json').exists() else []
    for mode,mc in ([] if offline else cfg['modes'].items()):
        if spatial_index is not None:
            from osrm_index import evaluator_for_mode
            evaluator=evaluator_for_mode(spatial_run,history,mode,spatial_index,index_profiles,reference_evaluator)
        router=CapacityAwareOsrmRouter(cfg['city']);capacity=float(models.loc[mc['model'],'capacidad'])
        prep=float(getattr(constants,mc['preparation_constant']))
        from solution_collection import candidates,delivery_order_identity,physical_identity
        for candidate in candidates(cfg,mode,router,clients,demands,capacity,prep,dlon,dlat):
            algorithm=candidate['algorithm'];sid=candidate['id'];generation=candidate['generation']
            try:
                if candidate['plan'] is None:raise ValueError(candidate.get('error','Plan generation failed'))
                plan=candidate['plan']
                validate_routes(plan.routes,demands,capacity)
                order_key=delivery_order_identity(mode,plan.routes,instance['clients'])
                if collection and order_key in seen_orders:
                    attempts.append(dict(id=sid,mode=mode,status='duplicate_delivery_order',representative=seen_orders[order_key],generation=generation));continue
                ledgers=[];route_details=[];route_bodies=[];travel_s=0.;distance_m=0.;max_snap=0.
                for ri,route in enumerate(plan.routes):
                    coords=[(dlon,dlat)]+[(float(clients.iloc[i-1].Longitude),float(clients.iloc[i-1].Latitude)) for i in route]+[(dlon,dlat)]
                    formatted=';'.join(f'{x:.6f},{y:.6f}' for x,y in coords);key=hashlib.sha256((mode+'|'+formatted).encode()).hexdigest()
                    if key not in route_cache:
                        path=raw/(key+'.json')
                        if path.exists():body=read(path)
                        else:
                            response=requests.get(f'{osrm_client.get_osrm_host(cfg["city"],mode)}/route/v1/{mode}/{formatted}',
                                params=dict(overview='full',geometries='geojson',annotations='nodes,distance',steps='false',continue_straight='false'),timeout=90)
                            response.raise_for_status();body=response.json()
                            if body.get('code')!='Ok':raise ValueError(body.get('code'))
                            write(path,body)
                        route_cache[key]=body
                    body=route_cache[key];r=body['routes'][0]
                    route_bodies.append(body)
                    ledger=evaluator.geometry_ledger(body,f'{sid}:{ri+1}');ledgers.append(ledger)
                    annotated=sum(p['osrm_m'] for p in ledger)
                    if abs(annotated-r['distance'])>max(2.,.001*r['distance']):raise ValueError('Annotation length not conserved')
                    max_snap=max(max_snap,max(w.get('distance',0.) for w in body['waypoints']))
                    actual_min=r['duration']/60+len(route)*constants.SERVICE_TIME_PER_STOP_MIN+prep
                    if actual_min>constants.MAX_ROUTE_DURATION_MIN+1e-6:raise ValueError('Actual route duration infeasible')
                    travel_s+=r['duration'];distance_m+=r['distance']
                    route_details.append(dict(raw_file=str((raw/(key+'.json')).relative_to(run)),order=route,
                        distance_m=r['distance'],travel_s=r['duration'],total_min=actual_min,ledger=ledger))
                real_key=physical_identity(mode,plan.routes,route_bodies,instance['clients'],getattr(evaluator,'namespace',None)) if collection else None
                if collection and real_key in seen_physical:
                    representative=seen_physical[real_key];seen_orders[order_key]=representative
                    attempts.append(dict(id=sid,mode=mode,status='duplicate_physical_solution',representative=representative,generation=generation));continue
                total_min=travel_s/60+len(clients)*constants.SERVICE_TIME_PER_STOP_MIN+len(plan.routes)*prep
                prefix=mc['cost_prefix'];ckm=costs[prefix+'_cost_per_km'];ch=costs[prefix+'_labor_cost_per_hour']
                dc,lc,cost=calculate_direct_route_operating_cost(distance_km=distance_m/1000,total_duration_min=total_min,
                    route_count=len(plan.routes),route_start_time_per_route_min=prep,cost_per_km=ckm,labor_cost_per_hour=ch)
                combos=sorted({(r['scenario'],r['period']) for r in evaluator.indicators})
                evaluations=[dict(solution=sid,**evaluator.evaluate_solution(ledgers,s,p)) for s,p in combos]
                for e in evaluations:
                    assert abs(sum(e['lengths_m'].values())-sum(p['osrm_m'] for ll in ledgers for p in ll))<1e-5
                sensitivity+=evaluations
                baseline=next(e for e in evaluations if e['scenario']=='reference' and e['period']=='2024-2025')
                accepted=baseline['lengths_m'].get('corridor',0)+baseline['lengths_m'].get('intersection',0)
                result=dict(id=sid,mode=mode,algorithm=algorithm,instance_sha256=instance_hash,packages=sum(demands),
                    capacity_packages=capacity,tours=len(plan.routes),distance_km=distance_m/1000,total_duration_min=total_min,
                    travel_min=travel_s/60,preparation_min=prep,service_min_per_stop=constants.SERVICE_TIME_PER_STOP_MIN,
                    cost_eur=cost,distance_cost_eur=dc,labor_cost_eur=lc,cost_per_km=ckm,labor_per_hour=ch,
                    economic_boundary='departure through return; excludes preparation and upstream/fixed/facility costs',
                    feasibility='GLIMS parcel-count and duration constraints only; physical shipment feasibility unknown',
                    maximum_snap_m=max_snap,spatial_coverage_fraction=accepted/(distance_m or 1),
                    matrix_distance_km=plan.total_distance_km,matrix_duration_min=plan.total_duration_min,
                    matrix_route_distance_delta_km=distance_m/1000-plan.total_distance_km,historical=baseline)
                if collection:
                    from index_experiment import state_distances
                    flat=[p for ll in ledgers for p in ll];annotated=sum(p['osrm_m'] for p in flat)
                    unscored=sum(p['osrm_m'] for p in flat if p['state']!='accepted' or (evaluator.units[p['unit']]['type']=='corridor' and not evaluator.units[p['unit']]['denominator_valid']))
                    result.update(physical_identity=real_key,delivery_order_identity=order_key,generation=generation,
                        annotated_distance_m=annotated,unknown_distance_m=unscored,spatial_coverage_fraction=accepted/annotated,
                        mapping_class_distance_m=state_distances(flat,evaluator),tour_max_duration_min=max(r['total_min'] for r in route_details),tour_loads=plan.route_loads)
                    seen_orders[order_key]=sid;seen_physical[real_key]=sid
                    attempts.append(dict(id=sid,mode=mode,status='accepted',representative=sid,generation=generation,physical_identity=real_key))
                solutions.append(result)
                write(run/(sid+'.json'),dict(summary=result,plan=asdict(plan),routes=route_details,
                    glims_export=build_route_detail_rows(city=cfg['city'],neighborhood_name='Sant Antoni',model_code=mc['model'],
                        leg='common_origin_delivery',vehicle_type=mc['vehicle'],depot_name='virtual_common',plan=plan,clients=clients,
                        depot_latitude=dlat,depot_longitude=dlon,add_geometry=False)))
                print(sid,'EUR',round(cost,4),'km',round(distance_m/1000,4),'coverage',round(result['spatial_coverage_fraction'],4),flush=True)
            except Exception as error:
                import traceback
                traceback.print_exc();failures.append(dict(solution=sid,error=repr(error)))
                if collection:attempts.append(dict(id=sid,mode=mode,status='failed',generation=generation,error=repr(error)))
    requests.sessions.Session.request=original_global
    if spatial_index is not None:spatial_index.close()
    for module in list(sys.modules.values()):
        path=getattr(module,'__file__',None)
        if path and Path(path).resolve().is_relative_to(glims):hashes[str(Path(path).resolve())]=digest(Path(path))
    for p,h in hashes.items():assert digest(Path(p))==h,'Input changed'
    write(run/'inputs_sha256.json',hashes)
    write(run/'solutions.json',solutions);write(run/'sensitivity.json',sensitivity);write(run/'failures.json',failures)
    if collection:write(run/'attempts.json',attempts)
    write(run/'http_manifest.json',dict(requests=requests_made,count=len(requests_made),unique_rich_routes=len(route_cache),glims_cache=osrm_client.get_osrm_cache_stats()))
    write(run/'environment.json',dict(python=sys.version,platform=platform.platform(),glims_root=str(glims),
        packages={m:__import__('importlib.metadata',fromlist=['version']).version(m) for m in ['pandas','numpy','shapely','pyproj','requests','Pillow']}))
    if not solutions:
        raise RuntimeError('No logistic solutions: inspect failures.json')
    else:pass
