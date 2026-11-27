"""Frozen-route applicability and archive census. No HTTP, routing or imputation."""
import argparse,csv,hashlib,json,math
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from shapely.geometry import shape
from shapely.ops import transform
from support import read,write,M,signature
from historical_geometry_diagnostic import feature,ROOT
from group_comparisons import MODE_GROUP

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def stable(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def tour_signature(body,order,clients):
    r=body['routes'][0];geometry=[]
    for xy in r['geometry']['coordinates']:
        if not geometry or xy!=geometry[-1]:geometry.append(xy)
    stops=[];indices=body.get('service_leg_indices',list(range(len(r['legs']))))
    for j,cid in enumerate(order):
        c=clients[cid-1];end=indices[j]
        # Annotation sums, not rounded leg totals. Preserve repeated service passes.
        distance=sum(sum(l['annotation']['distance']) for l in r['legs'][:end+1])
        stops.append((str(c['customer_id']),float(c['Demand']),round(distance,5)))
    return dict(geometry=geometry,deliveries=sorted(stops,key=lambda x:(x[2],x[0])))

def solution_signature(folder,row,clients):
    detail=read(folder/(row['id']+'.json'));tours=[]
    for route in detail['routes']:
        tours.append(tour_signature(read(folder/route['raw_file']),route['order'],clients))
    return stable([row['mode'],sorted(tours,key=lambda x:json.dumps(x,sort_keys=True))]),tours

def candidate_category(piece,units):
    candidates={e['unit'] for e in piece['evidence'] if e['status']!='rejected'}
    corridors={u for u in candidates if units[u]['type']=='corridor'}
    if candidates-corridors:return 'junction_or_boundary_candidates',corridors
    if len(corridors)==1:return 'single_unconfirmed_corridor',corridors
    if len(corridors)>1:return 'multiple_corridors',corridors
    return 'no_supported_unit',corridors

def load_csv(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def run(root,out):
    folders={k:root/'outputs'/v for k,v in dict(current='sant-antoni-multigraph-paths',plans='sant-antoni-solution-collection',context='sant-antoni-context-history',earlier='sant-antoni-plan-path-diversity',validation='historical-spatial-evaluation').items()}
    inputs={}
    for key in ('current','plans','context','earlier'):
        folder=folders[key]
        for name,h in read(folder/'SUCCESS.json')['outputs'].items():
            p=folder/name;assert sha(p)==h;inputs[str(p)]=h
    for p in (root/'outputs/sant-antoni-observed-pareto').rglob('*'):
        if p.is_file():inputs[str(p)]=sha(p)
    rows=read(folders['current']/'solutions.json');contexts={s['id']:s for s in read(folders['context']/'solutions.json')};clients=read(folders['current']/'instance.json')['clients']
    assert len(rows)==153 and len({r['physical_identity'] for r in rows})==153
    support=root/'outputs/sant-antoni-installation-correspondence/support'
    units={f['properties']['id']:f['properties'] for f in read(support/'units.geojson')['features']}
    segments={f['properties']['id']:f['properties'] for f in read(support/'segments.geojson')['features']}
    axes={f['properties']['unit']:transform(M,shape(f['geometry'])) for f in read(support/'axes.geojson')['features']}
    for n in ('units.geojson','axes.geojson','segments.geojson'):inputs[str(support/n)]=sha(support/n)
    valid=[u for u in units if units[u]['type']=='corridor' and units[u]['denominator_valid'] and units[u]['reference_km']>0]
    features={u:np.array(feature(units[u],axes,segments)) for u in valid}
    def attrs(uid):
        tags=[segments[k]['tags'] for k in units[uid]['reference_segments']]
        highway=Counter(t.get('highway','') for t in tags).most_common(1)[0][0]
        return highway,any(t.get('oneway') in ('yes','-1') for t in tags),tuple(units[uid]['signature'])
    attributes={u:attrs(u) for u in valid}
    folds=load_csv(folders['validation']/'spatial_folds.csv');fold_by={r['unit']:int(r['fold']) for r in folds if r['role']=='test'}
    train={f:[r['unit'] for r in folds if int(r['fold'])==f and r['role']=='train'] for f in range(5)}
    pred=load_csv(folders['validation']/'validation_predictions.csv');holdout={(r['unit'],r['group']):r for r in pred if r['period']=='reference_two_years' and r['method']=='comparable_osm'}
    for name in ('spatial_folds.csv','validation_predictions.csv'):inputs[str(folders['validation']/name)]=sha(folders['validation']/name)
    candidate_quality={}
    for u in valid:
        known=train[fold_by[u]];x=np.array([features[k] for k in known]);mean=x.mean(axis=0);scale=x.std(axis=0);scale[scale<1e-9]=1
        distances=np.linalg.norm((x-features[u])/scale,axis=1)
        exact=[k for k in known if attributes[k]==attributes[u]]
        candidate_quality[u]=dict(unit=u,purged_training_corridors=len(known),same_highway_direction_literal_signature=len(exact),nearest5_mean_standardized_distance=float(np.mean(np.sort(distances)[:5])),
                                  numerical_k5_same_attributes_available=len(exact)>=5,
                                  training_feature_range_violations=int(np.sum((features[u]<x.min(axis=0))|(features[u]>x.max(axis=0)))),
                                  target_identity_confirmed_for_unknown_route=False)
    plans=read(folders['plans']/'solutions.json');planids={r['id'] for r in plans};unknown=defaultdict(Counter);queries=defaultdict(Counter);solution_records=[];current_keys={};geometry_keys={};tour_keys=defaultdict(set);partitions=defaultdict(set);duplicates=[]
    for row in rows:
        folder=folders['plans'] if row['id'] in planids else folders['current'];detail=read(folder/(row['id']+'.json'));ctx=contexts[row['id']]
        assert detail['summary']==row and row['cost_eur']==ctx['cost_eur']
        key,tours=solution_signature(folder,row,clients)
        if key in current_keys:duplicates.append([current_keys[key],row['id']])
        current_keys[key]=row['id']
        geometry_keys[stable([row['mode'],sorted([dict(order=r['order'],geometry=body['geometry']) for r,body in zip(detail['routes'],tours)],key=lambda x:str(x['order']))])]=row['id']
        for tour in tours:tour_keys[row['mode']].add(stable(tour))
        partitions[row['mode']].add(stable(sorted(sorted(t['order']) for t in detail['routes'])))
        pieces=[p for t in detail['routes'] for p in t['ledger']];context=read(folders['context']/'associations'/(row['id']+'.json'))['pieces'];assert len(pieces)==len(context)
        for p,q in zip(pieces,context):
            if q['kind']!='unknown':continue
            d=p['osrm_m'];mode=row['mode'];unknown[mode]['unassociated_m']+=d;unknown[mode]['reason:'+q['rule']]+=d
            category,candidates=candidate_category(p,units);unknown[mode]['candidate_class:'+category]+=d
            s=segments.get(p.get('segment'));tags=s['tags'] if s else {}
            unknown[mode]['installation:'+tags.get('highway','unidentified')]+=d
            if s:unknown[mode]['physical_lineage_identified_m']+=d
            if tags.get('area')=='yes':unknown[mode]['area_contour_m']+=d
            if tags.get('name'):unknown[mode]['explicit_street_name_m']+=d
            if any(signature(tags)):unknown[mode]['has_any_level_signature_tag_m']+=d
            if category=='single_unconfirmed_corridor':
                uid=next(iter(candidates));queries[(mode,uid)]['traversal_m']+=d
                if uid in candidate_quality:
                    unknown[mode]['single_candidate_with_valid_features_m']+=d
                    if candidate_quality[uid]['numerical_k5_same_attributes_available']:unknown[mode]['single_candidate_k5_attribute_support_m']+=d
        unknown[row['mode']]['invalid_denominator_associated_m']+=ctx['corridor']['invalid_denominator_m']
        solution_records.append(dict(id=row['id'],mode=row['mode'],cost_eur=row['cost_eur'],distance_km=row['distance_km'],duration_min=row['total_duration_min'],plan=row['delivery_order_identity'],
                                     observed_linear=ctx['corridor']['linear_observed_proxy_events_per_year'][MODE_GROUP[row['mode']]],observed_nodal_unique=ctx['nodal']['confirmed_event_counts'][MODE_GROUP[row['mode']]],
                                     unassociated_m=ctx['unassociated_context_m'],unscored_invalid_denominator_m=ctx['corridor']['invalid_denominator_m'],estimated_route_component=None,estimated_route_m=0.,
                                     remaining_unscored_m=ctx['unassociated_context_m']+ctx['corridor']['invalid_denominator_m'],full_route_proxy=None))
    quality_rows=[];conditional_stats=[]
    for (mode,uid),length in sorted(queries.items()):
        cv=holdout.get((uid,MODE_GROUP[mode]));q=candidate_quality.get(uid)
        quality_rows.append(dict(mode=mode,unit_candidate=uid,traversal_m=length['traversal_m'],quality=q,
                                 conditional_holdout_confirmed_count=float(cv['actual_confirmed_count']) if cv else None,
                                 conditional_holdout_predicted_count=float(cv['predicted_confirmed_count']) if cv and cv['predicted_confirmed_count'] else None,
                                 prediction_is_attached_to_route=False,reason='a single geometric candidate is not a confirmed physical/contextual association'))
    for mode in MODE_GROUP:
        qr=[q for q in quality_rows if q['mode']==mode and q['conditional_holdout_predicted_count'] is not None]
        conditional_stats.append(dict(mode=mode,unique_candidate_corridors=len([q for q in quality_rows if q['mode']==mode]),with_purged_holdout=len(qr),
                                     conditional_mae_confirmed_count=float(np.mean([abs(q['conditional_holdout_predicted_count']-q['conditional_holdout_confirmed_count']) for q in qr])) if qr else None,
                                     defensibly_estimated_route_m=0,comparison='conditional candidate-unit test, not evidence of transfer to unknown route intervals'))
    # Audit every earlier complete solution archive without treating metadata as routes.
    archive=[]
    for folder in sorted((root/'outputs').iterdir()):
        path=folder/'solutions.json'
        if not path.exists() or folder in (folders['current'],folders['plans'],folders['context']):continue
        old=read(path)
        if not isinstance(old,list):continue
        counts=Counter();aliases=[]
        for row in old:
            if not isinstance(row,dict) or 'id' not in row:continue
            if row.get('instance_sha256')!=rows[0]['instance_sha256']:counts['different_or_undocumented_scenario']+=1;continue
            if not (folder/(row['id']+'.json')).exists():counts['metadata_only_no_complete_route_detail']+=1;continue
            try:key,tours=solution_signature(folder,row,clients)
            except (KeyError,FileNotFoundError):counts['incomplete_replay_evidence']+=1;continue
            matched=current_keys.get(key)
            if not matched:
                detail=read(folder/(row['id']+'.json'))
                gkey=stable([row['mode'],sorted([dict(order=r['order'],geometry=b['geometry']) for r,b in zip(detail['routes'],tours)],key=lambda x:str(x['order']))]);matched=geometry_keys.get(gkey)
                if matched:counts['geometry_service_order_matches_representation_difference']+=1
            if matched:counts['represented_complete_solution']+=1;aliases.append(dict(old=row['id'],current=matched,cost_difference=row['cost_eur']-next(s['cost_eur'] for s in rows if s['id']==matched)))
            else:counts['requires_review_not_claimed_recoverable']+=1
        archive.append(dict(folder=folder.name,counts=dict(counts),aliases=aliases))
    attempts=read(folders['plans']/'attempts.json');initial=read(folders['earlier']/'attempts.json');accepted=read(folders['current']/'attempts.json')
    evidence_key=lambda a:(a.get('base'),a.get('evidence',{}).get('raw_file'))
    native_evidence={evidence_key(a) for a in accepted if a['status']=='accepted'}
    rejects=[a for a in initial if a['status']=='unmergeable_annotations'];recovered=sum(evidence_key(a) in native_evidence for a in rejects)
    partial=[]
    for call in read(folders['current']/'http_manifest.json')['requests']:
        body=read(folders['current']/call['raw_file'])
        if len(body['waypoints'])!=2:continue
        mode=call['url'].split('/route/v1/')[1].split('/')[0]
        for idx,route in enumerate(body['routes'][2:],2):
            partial.append(dict(mode=mode,raw_file=call['raw_file'],route_index=idx,distance_m=route['distance'],duration_s=route['duration'],
                                origin=body['waypoints'][0]['location'],destination=body['waypoints'][1]['location'],status='archived_pair_path_only_not_validated_as_complete_tour',
                                recoverable_as_complete_solution_now=False))
    summary=dict(solutions=153,logistical_plans=58,by_mode=[dict(mode=m,solutions=sum(r['mode']==m for r in rows),plans=len({r['delivery_order_identity'] for r in rows if r['mode']==m}),
                                                            customer_partitions=len(partitions[m]),additional_path_solutions=sum(r['mode']==m and bool(r.get('parent_logistic_solution')) for r in rows),
                                                            unique_individual_tours=len(tour_keys[m]),unknown=dict(unknown[m])) for m in MODE_GROUP],
                 duplicate_effective_solutions=duplicates,conditional_comparability=conditional_stats,archive=archive,
                 collection_attempt_statuses=dict(Counter(a['status'] for a in attempts)),earlier_annotation_rejections=len(rejects),earlier_rejections_already_recovered=recovered,
                 unused_pair_paths=len(partial),unused_pair_paths_by_mode=dict(Counter(p['mode'] for p in partial)),
                 new_pareto_computed=False,reason_no_pareto='remaining unknown intervals lack a confirmed spatial target or valid reference denominator; conditional feature support cannot repair that',
                 route_generation_authorized=False,recommendation='no expansion now; later examine archived pair alternatives before authorizing at most30 additional complete solutions per mode, never a quota')
    write(out/'summary.json',summary);write(out/'conditional_candidate_quality.json',quality_rows);write(out/'solutions_observed_estimated_unknown.json',solution_records);write(out/'unused_pair_paths.json',partial)
    report(out,summary)
    for p,h in inputs.items():assert sha(p)==h,p
    write(out/'SUCCESS.json',dict(code_sha256=sha(__file__),inputs=inputs,outputs={str(p.relative_to(out)):sha(p) for p in out.iterdir() if p.is_file()}))
    return summary

def report(out,s):
    lines=['|Modalidad|Soluciones completas|Planes (orden/tours)|Particiones de clientes|Variantes de camino añadidas|Desconocido espacial km|Candidato único corredor km|Estimado defendiblemente km|','|---|---:|---:|---:|---:|---:|---:|---:|']
    for r in s['by_mode']:
        u=r['unknown'];lines.append(f"|{r['mode']}|{r['solutions']}|{r['plans']}|{r['customer_partitions']}|{r['additional_path_solutions']}|{u['unassociated_m']/1000:.3f}|{u.get('candidate_class:single_unconfirmed_corridor',0)/1000:.3f}|0|")
    text='''# Transferibilidad del estimador y revisión de rutas archivadas

'''+ '\n'.join(lines)+'''

**Recomendación:** mantener153 soluciones y el frente observado, sin estimación de rutas ni nuevas rutas por ahora. La carencia principal es asociación espacial/identidad de corredor o intersección, no solamente falta de un valor numérico. Un corredor candidato único por geometría sigue sin estar confirmado semánticamente: predecir su cuenta no acredita que el tramo de ruta pertenezca a él. No se calcula un frente completo estimado ni se rellena desconocido con cero.

La caracterización por modalidad conserva causas, instalaciones, nombres, firma, candidatos y denominadores. Los km se suman sobre soluciones alternativas y recorridos repetidos, no red única ni exposición. Invalid-denominator-associated es un hueco adicional del descriptor lineal, distinto de distancia sin asociación.

**Comparables:** para unidades candidatas con denominador válido se reutilizan folds purgados2024–2025, características OSM, normalización TRAIN y predicciones holdout anteriores; se cuentan comparables del mismo tipo principal/sentido/firma y distancia estandarizada. Cinco comparables de atributos permitirían ejecutar numéricamente k=5, no certifican transferencia ni una asociación. No se define un umbral científico de distancia de características. conditional_candidate_quality.json contiene pronósticos de corredores conocidos ocultados, NO valores asignados a intervalos de ruta. La validación original no demuestra representatividad de los desconocidos ni exactitud de posiciones/instalaciones. Estimado de ruta permanece null, no cero. La parte nodal sigue independiente; ningún tramo con candidatoJ recibe densidad de corredor.

**Archivo:** planes significa asignación a tours y orden de entrega; partición ignora orden. Diversidad de caminos significa recorridos distintos del mismo plan. Se verifican secuencias geométricas dirigidas, asignación de entregas y posiciones de servicio sobre distancia anotada, ignorando nombres de algoritmo y orden global de tours. Identidad de coste o de objetivos no implica duplicación física. Los proxies observados, costes y planes actuales no se recalculan.

La revisión distingue detalles completos reproducibles, metadata sin geometrías y escenarios de origen distinto. Las coincidencias auxiliares de geometría/orden se señalan cuando cambia la segmentación de anotaciones; no se certifican arcos internos OSRM ni igualdad de instalaciones paralelas no observables.

'''+f"Intentos originales: {s['collection_attempt_statuses']}. Rechazos anteriores por fusión de anotaciones: {s['earlier_annotation_rejections']}, ya recuperados con piernas nativas: {s['earlier_rejections_already_recovered']}. Alternativas parciales de pares no ensayadas como tour: {s['unused_pair_paths_by_mode']}.\n\n"+'''
Esas alternativas parciales no son soluciones de ocho clientes/61paquetes: concatenar pares puede infringir giros o cambiar snapping y tiempos. No se recuperan automáticamente. Las30 pruebas OD históricas son caminos de prueba, no planes logísticos completos. El baseline de depósito virtual se conserva y no se mezcla con Ecopol.

**Propuesta de ampliación, pendiente:** primero revisar las alternativas parciales archivadas sobre padres existentes. Una ejecución futura autorizada tendría que validar el tour completo con el perfil original, conservar entregas/servicio, comprobar capacidad y tiempo, reutilizar costes GLIMS y deduplicar recorridos dirigidos y asignación. Después, si hace falta diversidad, explorar alternativas/otros puntos de paso previamente fijados por topología y modalidad, sin seleccionar por siniestralidad favorable. Hasta30 soluciones completas adicionales por modalidad es techo piloto, no cuota ni aprobación. No hay evidencia para exigir30 y no puede prometerse cuántas sobrevivirían.

## Reproducción

Desde experiment/ con el intérprete base existente:
`python -B src/transfer_and_archive_diagnostic.py`

Salidas: summary.json (incluye revisión por archivo y aliases), conditional_candidate_quality.json, solutions_observed_estimated_unknown.json, unused_pair_paths.json. SUCCESS.json permite verificar fuentes congeladas. No HTTP/OSRM, rutas nuevas, cambios de U2, costes, accidentes, indicadores o repositorios externos. No se ha ejecutado suma ponderada/ε nuevamente: se conserva el frente observado porque no pasa el requisito espacial previo para un escenario estimado defendible.
'''
    (out/'README.md').write_text(text,encoding='utf-8')

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'outputs/transfer-and-route-archive-review');a=p.parse_args();out=a.output.resolve()
    if not out.is_relative_to(ROOT):raise ValueError('Output must stay in experiment')
    if (out/'SUCCESS.json').exists():
        meta=read(out/'SUCCESS.json');assert meta['code_sha256']==sha(__file__)
        for f,h in meta['inputs'].items():assert sha(f)==h,f
        for f,h in meta['outputs'].items():assert sha(out/f)==h,f
        print('Verified diagnostic, no routing or recalculation');return
    out.mkdir(parents=True,exist_ok=True);s=run(ROOT,out);print('COMPLETE',out,'solutions',s['solutions'])

if __name__=='__main__':main()
