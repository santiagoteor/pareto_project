"""Bounded, outcome-independent complete-tour requests; never splice OD legs."""
import itertools
import json
from pathlib import Path
import requests
from evaluator import ROOT, metres, read, sha
from solution_collection import stable


def orders(domain, maximum):
    n=len(domain.clients); cap=domain.adapter.rules.capacity
    existing={t.reference.order for t in domain.tours}
    candidates=[]
    def add(order):
        order=tuple(order)
        if order not in existing and order not in candidates and sum(domain.clients[i-1]['Demand'] for i in order)<=cap+1e-8:
            candidates.append(order)
    for i in range(1,n+1):add((i,))
    # Prefix/suffix closure of a fixed customer-index order supports verified
    # CWS merges. Alternate orders are ranked by a fixed hash, never outcomes.
    for length in range(2,n+1):
        for start in range(n-length+1):add(tuple(range(start+1,start+length+1)))
    extra=[]
    for length in (2,3):
        extra.extend(itertools.permutations(range(1,n+1),length))
    extra.sort(key=lambda x:stable(['bounded-complete-tours-001',list(x)]))
    for order in extra:add(order)
    return candidates[:maximum]


def expand(domains, config, out):
    out=Path(out)
    manifest=out/'expansion.json'
    if manifest.exists():
        records=read(manifest)
        for row in records['attempts']:
            if row['status']!='accepted':continue
            if row['group'] not in domains:continue
            d=domains[row['group']];record=out/row['record'];raw=out/row['raw']
            if sha(raw)!=row['raw_sha256'] or sha(record)!=row['record_sha256']:
                raise ValueError('Expanded catalogue evidence changed')
            r=read(record);body=read(raw)['payload'];order=r['routes'][0]['order']
            ref=d.catalogue.register(d.scenario,d.mode,order,body,raw,d.oracle.evaluators[d.mode].namespace,
                                     r['expected_service_snaps'],d.identity_namespace,(record,0))
            d.add(ref)
        return records
    out.mkdir(parents=True,exist_ok=True)
    generated=read(ROOT/'outputs/harmonized-generation/full/solutions.json')
    attempts=[];requests_used=0
    for key,d in sorted(domains.items()):
        snaps={};postal_distances={}
        for s in generated:
            if s['scenario_id']!=d.scenario or s['mode']!=d.mode:continue
            for t in s['tour_details']:
                for idx,point in zip([0]+t['customer_indices']+[0],t['service_points']):
                    if idx in snaps and metres(snaps[idx],point['location'])>.2:
                        raise ValueError('Frozen service snapping inconsistent')
                    snaps[idx]=point['location'];postal_distances[idx]=point['postal_snap_distance_m']
        chosen=orders(d,config['maximum_new_orders_per_group'])
        for serial,order in enumerate(chosen):
            if requests_used>=config['maximum_requests']:
                raise RuntimeError('Approved local request budget exhausted')
            indices=[0]+list(order)+[0];coords=[snaps[i] for i in indices]
            url=config['profiles'][d.mode]+'/route/v1/'+d.mode+'/'+';'.join(f'{x:.6f},{y:.6f}' for x,y in coords)
            params=dict(overview='full',geometries='geojson',annotations='nodes,distance,duration',steps='true',
                        alternatives='false',continue_straight='false')
            stem=stable([key,list(order)])
            raw=out/(stem+'.raw.json');record=out/(stem+'.tour.json')
            row=dict(group=key,order=list(order),raw=raw.name,record=record.name)
            try:
                response=requests.get(url,params=params,timeout=config['timeout_seconds']);requests_used+=1
                response.raise_for_status();body=response.json()
                raw.write_text(json.dumps(dict(url=url,params=params,payload=body),indent=2),encoding='utf-8')
                if body.get('code')!='Ok' or len(body.get('routes',[]))!=1:raise ValueError('OSRM returned no selected complete route')
                if len(body['waypoints'])!=len(coords) or any(metres(w['location'],xy)>.2 for w,xy in zip(body['waypoints'],coords)):
                    raise ValueError('Frozen service point drift exceeds existing quantization allowance')
                record.write_text(json.dumps(dict(summary=dict(mode=d.mode,scenario_id=d.scenario,instance_sha256=d.instance_hash),
                                                   routes=[dict(order=list(order),raw_file=raw.name)],
                                                   expected_service_snaps=coords,
                                                   postal_snap_distances_m=[postal_distances[i] for i in indices]),indent=2),encoding='utf-8')
                ref=d.catalogue.register(d.scenario,d.mode,order,body,raw,d.oracle.evaluators[d.mode].namespace,
                                         coords,d.identity_namespace,(record,0))
                before=len(d.tours);index=d.add(ref)
                row.update(status='accepted',tour_index=index,duplicate_physical=len(d.tours)==before,
                           raw_sha256=sha(raw),record_sha256=sha(record))
            except requests.RequestException as error:
                row.update(status='service_failure',reason=repr(error));attempts.append(row)
                manifest.write_text(json.dumps(dict(attempts=attempts,requests=requests_used,complete=False),indent=2),encoding='utf-8')
                raise RuntimeError('Routing service unavailable; expansion stopped without alternatives') from error
            except ValueError as error:
                row.update(status='rejected',reason=str(error))
            attempts.append(row)
        print('expanded',key,'tours',len(d.tours),'requested',len(chosen),flush=True)
    result=dict(attempts=attempts,requests=requests_used,complete=True,selection='fixed contiguous index orders then hash-ranked pairs/triples; capacity filter only')
    manifest.write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result


def path_choices(domains,profiles,out,options=None):
    """Bounded complete-tour diversification, fixed rules before history.

    Retains all accepted/dominated candidates and rejected attempts. Only the
    first registered physical path per order belongs to the fixed-path control.
    """
    from path_diversity import preserve_shape
    from shapely.geometry import LineString
    from shapely.ops import transform
    from spatial import M
    options=options or dict(parents_per_group=1,legs_per_parent=1,alternative_indices=[1],via_fractions=[.5],maximum_requests=18,parent_selection='first')
    out=Path(out);manifest=out/'path_choices.json'
    if manifest.exists():
        result=read(manifest)
        if not result.get('complete',False):raise RuntimeError('Incomplete path generation; inspect failed execution')
        for row in result['attempts']:
            if row['status']!='accepted' or row['group'] not in domains:continue
            d=domains[row['group']];raw=Path(row['raw_file']);record=Path(row['record_file'])
            if sha(raw)!=row['raw_sha256'] or sha(record)!=row['record_sha256']:raise ValueError('Path evidence changed')
            ref=d.catalogue.register(d.scenario,d.mode,row['order'],read(raw)['payload'],raw,d.oracle.evaluators[d.mode].namespace,
                                     row['expected_service_snaps'],d.identity_namespace,(record,0))
            d.add(ref)
        return result
    out.mkdir(parents=True,exist_ok=True);attempts=[];queries=[];used=0
    def query(url,params):
        nonlocal used
        file=out/(stable([url,params])+'.http.json')
        if file.exists():return read(file)['payload']
        if used>=options['maximum_requests']:raise RuntimeError('Path request budget exceeded')
        used+=1
        response=requests.get(url,params=params,timeout=30);response.raise_for_status();body=response.json()
        file.write_text(json.dumps(dict(url=url,params=params,payload=body)),encoding='utf-8');queries.append(dict(file=file.name,sha256=sha(file)))
        if body.get('code')!='Ok':raise ValueError('OSRM did not return Ok')
        return body
    def node_word(body):
        word=[]
        for leg in body['routes'][0]['legs']:
            for n in leg['annotation']['nodes']:
                if not word or word[-1]!=str(n):word.append(str(n))
        return word
    for key,d in sorted(domains.items()):
        parents=sorted(set(i for p in d.source_plans for i in p),key=lambda i:(-len(d.tours[i].reference.order),stable([key,list(d.tours[i].reference.order)])))
        if options.get('parent_selection')=='first':parents=[max(d.source_plans[0],key=lambda i:len(d.tours[i].reference.order))]
        for parent in parents[:options['parents_per_group']]:
            t=d.tours[parent];entry=d.catalogue.resolve(d.candidate((parent,)),t.reference);baseline=entry['body'];r=baseline['routes'][0];points=entry['service_snaps']
            legs=sorted(range(len(r['legs'])),key=lambda i:(-r['legs'][i]['distance'],i))[:options['legs_per_parent']]
            for leg in legs:
                params=dict(overview='full',geometries='geojson',annotations='nodes,distance,duration',steps='true',alternatives='3',continue_straight='false')
                host=profiles[d.mode];url=host+'/route/v1/'+d.mode+'/'+';'.join(f'{x:.6f},{y:.6f}' for x,y in [points[leg],points[leg+1]])
                pair=query(url,params)
                for alt_index in options['alternative_indices']:
                    basic=dict(group=key,parent_tour=parent,order=list(t.reference.order),pair_leg=leg,alternative_index=alt_index)
                    if len(pair.get('routes',[]))<=alt_index:
                        attempts.append(dict(basic,status='no_pair_alternative_returned'));continue
                    geometry=pair['routes'][alt_index]['geometry']['coordinates']
                    for fraction in options['via_fractions']:
                        row=dict(basic,via_fraction=fraction);via=geometry[round((len(geometry)-1)*fraction)];coords=points[:leg+1]+[via]+points[leg+1:]
                        url=host+'/route/v1/'+d.mode+'/'+';'.join(f'{x:.6f},{y:.6f}' for x,y in coords)
                        full_params=dict(params,alternatives='false');original=query(url,full_params);body=preserve_shape(original,leg)
                        stem=stable([key,parent,leg,alt_index,fraction]);raw=out/(stem+'.raw.json');record=out/(stem+'.tour.json')
                        raw.write_text(json.dumps(dict(url=url,params=full_params,payload=body,unmodified_osrm_response=original)),encoding='utf-8')
                        snaps=[body['waypoints'][i]['location'] for i in body['service_waypoint_indices']]
                        if len(snaps)!=len(points) or any(metres(a,b)>.2 for a,b in zip(snaps,points)):
                            attempts.append(dict(row,status='rejected_service_snap_change',raw_file=str(raw)));continue
                        line=transform(M,LineString(body['routes'][0]['geometry']['coordinates']));word=node_word(body);duplicate=False
                        for old in d.tours:
                            if old.reference.order!=t.reference.order:continue
                            old_body=d.catalogue.resolve(d.candidate((d.tours.index(old),)),old.reference)['body']
                            distance=line.hausdorff_distance(transform(M,LineString(old_body['routes'][0]['geometry']['coordinates'])))
                            if word==node_word(old_body) or (distance<=.2 and abs(body['routes'][0]['distance']-old_body['routes'][0]['distance'])<=2.):duplicate=True;break
                        row['parent_hausdorff_m']=line.hausdorff_distance(transform(M,LineString(r['geometry']['coordinates'])))
                        if duplicate:
                            attempts.append(dict(row,status='duplicate_or_not_demonstrably_distinct',raw_file=str(raw)));continue
                        record.write_text(json.dumps(dict(summary=dict(mode=d.mode,scenario_id=d.scenario,instance_sha256=d.instance_hash),routes=[dict(order=list(t.reference.order),raw_file=raw.name)])),encoding='utf-8')
                        ref=d.catalogue.register(d.scenario,d.mode,t.reference.order,body,raw,d.oracle.evaluators[d.mode].namespace,points,d.identity_namespace,(record,0))
                        before=len(d.tours)
                        try:
                            index=d.add(ref);row.update(status='accepted' if len(d.tours)>before else 'duplicate',tour_index=index,
                                                       raw_file=str(raw),record_file=str(record),raw_sha256=sha(raw),record_sha256=sha(record),expected_service_snaps=points)
                        except ValueError as error:row.update(status='rejected',reason=str(error),raw_file=str(raw))
                        attempts.append(row)
        print('path diversification',key,'accepted',sum(a['group']==key and a['status']=='accepted' for a in attempts),flush=True)
    result=dict(attempts=attempts,requests=used,queries=queries,options=options,complete=True,
                selection='parent orders by client-count then fixed hash; longest legs; predefined alternative indices/via fractions; no history selection')
    manifest.write_text(json.dumps(result,indent=2),encoding='utf-8');return result
