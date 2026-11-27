"""Territory-first physical network and U2 support, independent of tested routes."""
import csv,hashlib,json,math,os,subprocess,sys
from collections import Counter,defaultdict
from pathlib import Path
import networkx as nx
import pandas as pd
import requests
from shapely.geometry import Point,LineString,MultiPoint,shape,mapping
from shapely.ops import transform,unary_union
from shapely.strtree import STRtree
from support import M,W,read,write,uid,signature,street,ROAD,assign_events
from isolation import sha

AXIS_HIGHWAYS=ROAD|{'pedestrian'}
YES={'yes','designated','permissive','official','destination','delivery'}
NO={'no','private','use_sidepath'}

def access(tags,mode):
    """Tag-based candidate graph, not a reproduction of OSRM Lua/turn rules."""
    keys={'driving':['motorcar','motor_vehicle','vehicle','access'],
          'cycling':['bicycle','vehicle','access'],'walking':['foot','access']}[mode]
    for key in keys:
        value=tags.get(key)
        if value in NO:return 'no_explicit'
        if value in YES:return 'yes_explicit'
    h=tags.get('highway')
    if mode=='driving' and h not in ROAD|{'motorway','trunk','motorway_link','trunk_link'}:return 'no_default'
    if mode in ('cycling','walking') and h in {'motorway','motorway_link'}:return 'no_default'
    if mode=='cycling' and h=='steps':return 'uncertain'
    if mode=='cycling' and h=='footway' and tags.get('footway')=='sidewalk':return 'uncertain'
    if h in {'construction','proposed','abandoned','platform'} or tags.get('construction'):return 'non_operational'
    return 'default_candidate'

def directions(tags,mode):
    one=tags.get('oneway') if mode!='walking' else tags.get('oneway:foot')
    if mode=='cycling':one=tags.get('oneway:bicycle',one)
    if one=='-1':return [False]
    if one in ('yes','1','true') or (mode!='walking' and one is None and tags.get('junction')=='roundabout'):return [True]
    return [True,False]

def physical_segments(data,domain):
    ways=[];membership=defaultdict(set)
    for w in data['ways']:
        if transform(M,LineString(w['coordinates'])).intersects(domain):ways.append(w)
    for w in ways:
        for node in set(w['nodes']):membership[node].add(w['id'])
    result={}
    for w in ways:
        refs=w['nodes'];repetitions=Counter(refs);cuts={0,len(refs)-1}
        cuts|={i for i,n in enumerate(refs) if len(membership[n])>1 or repetitions[n]>1}
        for a,b in zip(sorted(cuts),sorted(cuts)[1:]):
            nodes=refs[a:b+1];xy=w['coordinates'][a:b+1];g=transform(M,LineString(xy))
            if g.length<=1e-8 or not g.intersects(domain):continue
            sid=uid('P',[w['id'],min(tuple(nodes),tuple(reversed(nodes)))])
            # A repeated same-way sequence remains ambiguous, never silently overwritten.
            if sid in result:sid=uid('P',[w['id'],a,b,nodes])
            result[sid]=dict(id=sid,way=w['id'],way_version=w['version'],nodes=nodes,tags=w['tags'],geom=g,
                length_m=g.length,domain_m=g.intersection(domain).length,raw_signature=signature(w['tags']),
                area_boundary=w['tags'].get('area')=='yes',
                modal_access={m:access(w['tags'],m) for m in ('driving','cycling','walking')},
                modal_directions={m:directions(w['tags'],m) for m in ('driving','cycling','walking')})
    return result

def build_units(segments,domain):
    """All named non-area street/installations; no route or accident argument."""
    coords={};graphs=defaultdict(nx.Graph);names=defaultdict(set);source=defaultdict(set)
    for s in segments.values():
        coords.update(zip(s['nodes'],s['geom'].coords));t=s['tags'];name=street(t.get('name'));sig=signature(t)
        if t.get('area')=='yes' or t.get('highway') not in AXIS_HIGHWAYS or not name:continue
        for a,b in zip(s['nodes'],s['nodes'][1:]):
            graphs[(name,sig)].add_edge(a,b);source[(name,sig,tuple(sorted((a,b))))].add(s['id'])
            names[(a,sig)].add(name);names[(b,sig)].add(name)
    gates={k for k,v in names.items() if len(v)>1};units={};axes={};unit_edges={};chain_records=[]
    for (name,sig),g in sorted(graphs.items(),key=lambda kv:repr(kv[0])):
        endpoints={n for n in g if (n,sig) in gates or g.degree(n)!=2};visited=set()
        for start in sorted(endpoints):
            for neighbor in sorted(g.neighbors(start)):
                if tuple(sorted((start,neighbor))) in visited:continue
                path=[start,neighbor];prev,cur=start,neighbor
                while cur not in endpoints:
                    nxt=next(n for n in g.neighbors(cur) if n!=prev)
                    if nxt in path:break
                    path.append(nxt);prev,cur=cur,nxt
                edges={tuple(sorted((a,b))) for a,b in zip(path,path[1:])};visited|=edges
                canonical=min(tuple(path),tuple(reversed(path)));axis=LineString([coords[n] for n in canonical])
                # Keep boundary-cut corridors visible but disable incomplete denominators.
                if axis.intersection(domain).length<=1e-6:continue
                refs=set().union(*(source[(name,sig,e)] for e in edges));ends=[]
                for node in (canonical[0],canonical[-1]):
                    if (node,sig) not in gates and g.degree(node)<3:continue # dead end is not an intersection
                    jid=uid('J',[sig,node]);ends.append(jid)
                    units.setdefault(jid,dict(id=jid,type='intersection',nodes=[node],signature=sig,
                        reference_km=None,denominator_valid=False,geom=Point(coords[node]).buffer(10).intersection(domain)))
                cid=uid('C',[name,sig,list(canonical)]);axes[cid]=axis;unit_edges[cid]=edges
                original=segments[sorted(refs)[0]]['tags'].get('name')
                duplicate=any(len(source[(name,sig,e)])!=1 for e in edges)
                units[cid]=dict(id=cid,type='corridor',name=original,name_key=name,nodes=list(canonical),signature=sig,
                    reference_segments=sorted(refs),end_intersections=ends,
                    duplicate_axis=duplicate,complete_axis=domain.covers(axis),
                    geom=axis.buffer(18,cap_style='flat').intersection(domain))
                chain_records.append(dict(unit=cid,osm_nodes=list(canonical),ways=sorted({segments[s]['way'] for s in refs}),
                    endpoint_kinds=['intersection' if (n,sig) in gates or g.degree(n)>=3 else 'terminal' for n in (canonical[0],canonical[-1])]))
        # Ring with no gate is retained as physical geometry, not fabricated corridor.
    js=defaultdict(list)
    for u in units.values():
        if u['type']=='intersection':js[tuple(u['signature'])].append(u['geom'])
    junction_union={s:unary_union(v) for s,v in js.items()}
    corridors=[u for u in units.values() if u['type']=='corridor']
    for u in corridors:
        u['geom']=u['geom'].difference(junction_union.get(tuple(u['signature']),Point().buffer(0)))
        length=axes[u['id']].intersection(u['geom']).length
        u.update(reference_km=length/1000,denominator_valid=length>1e-6 and u['complete_axis'] and not u['duplicate_axis'])
    # Do not accept coincident axes as distinct valid lengths.
    axis_ids=list(axes);tree=STRtree([axes[k] for k in axis_ids])
    for i,k in enumerate(axis_ids):
        for j in tree.query(axes[k]):
            j=int(j)
            if j<=i:continue
            v=axis_ids[j]
            if tuple(units[k]['signature'])==tuple(units[v]['signature']) and axes[k].intersection(axes[v]).length>1e-6:
                units[k]['denominator_valid']=units[v]['denominator_valid']=False
    ul=list(units.values());ut=STRtree([u['geom'] for u in ul]);relations=[]
    for s in segments.values():
        for ix in ut.query(s['geom']):
            u=ul[int(ix)];length=s['geom'].intersection(u['geom']).length
            if length<=1e-8:continue
            if signature(s['tags'])!=tuple(u['signature']):status='pending_signature'
            elif u['type']=='intersection':status='lineage' if set(s['nodes'])&set(u['nodes']) else 'pending_junction'
            elif s['tags'].get('area')=='yes':status='pending_area'
            elif u['duplicate_axis']:status='pending_duplicate_axis'
            elif {tuple(sorted((a,b))) for a,b in zip(s['nodes'],s['nodes'][1:])}&unit_edges[u['id']]:status='lineage'
            elif s['tags'].get('name') and street(s['tags']['name'])!=u['name_key']:status='rejected'
            else:status='pending_installation'
            relations.append(dict(segment=s['id'],way=s['way'],unit=u['id'],status=status,overlap_m=length,
                raw_signature=signature(s['tags']),source_area=s['tags'].get('area')=='yes'))
    return units,axes,relations,chain_records

def regional_events(raw,domain,segments,regions=None):
    """Unique expediente/year union; no row multiplication or source preference."""
    events=[];quality={};inputs=[];geoms=[s['geom'] for s in segments.values()];ss=list(segments.values());tree=STRtree(geoms)
    for year in (2024,2025):
        groups=defaultdict(list);counts={}
        for table in ('vehicles','persones'):
            path=raw/f'{year}_accidents_{table}_gu_bcn.csv';inputs.append(path);keys=set();n=0
            with path.open(encoding='utf-8-sig',newline='') as f:
                for ordinal,row in enumerate(csv.DictReader(f),2):
                    key=row['Numero_expedient'].strip()
                    if not key:raise ValueError('Empty original expediente')
                    groups[key].append((table,ordinal,row));keys.add(key);n+=1
            counts[table]=dict(rows=n,unique_accidents=len(keys))
        invalid=conflicts=regional=0;region_counts={name:dict(unique=0,coordinate_conflicts=0) for name in (regions or {})}
        for key,rows in sorted(groups.items()):
            locations=set()
            for _,_,r in rows:
                try:
                    x,y=float(r['Longitud_WGS84']),float(r['Latitud_WGS84'])
                    if math.isfinite(x+y) and 1<x<3 and 40<y<43:locations.add((x,y))
                except (ValueError,TypeError):pass
            if not locations:invalid+=1;continue
            for name,region in (regions or {}).items():
                if any(region.covers(Point(M(*xy))) for xy in locations):
                    region_counts[name]['unique']+=1;region_counts[name]['coordinate_conflicts']+=len(locations)!=1
            inside=[p for p in sorted(locations) if domain.covers(Point(M(*p)))]
            if not inside:continue
            regional+=1;conflict=len(locations)!=1;conflicts+=conflict
            # A representative location only indexes a disputed event; eligibility
            # remains false and all original coordinate alternatives are retained.
            xy=inside[0];point=Point(M(*xy));candidates=[]
            for ix in tree.query(point.buffer(30)):
                ix=int(ix);distance=point.distance(geoms[ix])
                if distance<=30:candidates.append(dict(segment=ss[ix]['id'],distance_m=distance))
            events.append(dict(year=year,expediente=key,lon=xy[0],lat=xy[1],street=rows[0][2]['Nom_carrer'],
                coordinate_conflict=conflict,coordinate_alternatives=sorted(locations),candidates=candidates,
                sources={t:[i for tab,i,_ in rows if tab==t] for t in ('vehicles','persones')}))
        quality[str(year)]=dict(tables=counts,union_unique=len(groups),without_valid_wgs84=invalid,regional_unique=regional,regional_coordinate_conflicts=conflicts,candidate_regions=region_counts)
    assert len(events)==len({(e['year'],e['expediente']) for e in events})
    return events,quality,inputs

def graph_metrics(segments):
    answer={}
    for mode in ('driving','cycling','walking'):
        g=nx.DiGraph();states=Counter()
        for s in segments.values():
            state=s['modal_access'][mode];states[state]+=1
            if s['area_boundary'] or state.startswith('no') or state in ('non_operational','uncertain'):continue
            for a,b in zip(s['nodes'],s['nodes'][1:]):
                for forward in s['modal_directions'][mode]:g.add_edge(a,b) if forward else g.add_edge(b,a)
        weak=list(nx.weakly_connected_components(g));strong=list(nx.strongly_connected_components(g))
        answer[mode]=dict(nodes=len(g),directed_edges=g.number_of_edges(),weak_components=len(weak),strong_components=len(strong),
            largest_weak_fraction=max(map(len,weak),default=0)/(len(g) or 1),largest_strong_fraction=max(map(len,strong),default=0)/(len(g) or 1),
            installation_access_states=dict(states),interpretation='OSM tag candidate graph, not OSRM profile equivalence; no geometric links between disconnected nodes')
    return answer

def scope_candidates(glims,instance,origin,margin):
    features=read(glims/'data/barcelona/neighborhoods_limits.geojson')['features']
    with (glims/'results/barcelona/microhub_coverage/neighborhood_coverage.csv').open(encoding='utf-8-sig',newline='') as f:
        coverage={r['name']:r for r in csv.DictReader(f)}
    origin_point=Point(M(origin['lon'],origin['lat']))
    core_geoms={f['properties']['neighborhood']:transform(M,shape(f['geometry'])) for f in features}
    containing=next(name for name,g in core_geoms.items() if g.covers(origin_point))
    names=['Sant Antoni',containing];points=[origin_point]+[Point(M(c['Longitude'],c['Latitude'])) for c in instance['clients']]
    result=[]
    for name in dict.fromkeys(names):
        core=core_geoms[name];domain=core.union(MultiPoint(points)).convex_hull.buffer(margin)
        result.append(dict(name=name,core=core,domain=domain,core_km2=core.area/1e6,domain_km2=domain.area/1e6,
            origin_to_core_m=core.distance(origin_point),origin_in_core=core.covers(origin_point),
            demand_clients_in_core=sum(core.covers(p) for p in points[1:]),published_geographical_coverage=coverage.get(name),
            availability='same municipality-wide 2024/2025 vehicles/persons sources; quality checked after selection, never ranked by accidents'))
    return result

def choose_scope(candidates,accessibility):
    """Lexicographic rule fixed before reading event counts or route probes."""
    eligible=[c for c in candidates if all(accessibility[c['name']][m] for m in ('driving','cycling','walking'))]
    if not eligible:raise RuntimeError('No candidate has bidirectional OSRM access for all three representative points')
    return sorted(eligible,key=lambda c:(-c['demand_clients_in_core'],c['domain_km2'],c['name']))[0]

def outside_traversal_length(geometry,domain):
    """Clip each ordered traversal, never the union of a retraced route."""
    return sum(LineString([a,b]).difference(domain).length for a,b in zip(geometry.coords,list(geometry.coords)[1:]) if a!=b)

def execute_territory(root,cfg,run,external):
    from origin import original_record
    from spatial import HistoricalEvaluator
    from figures import Figure
    glims=external['GLIMS_ROOT'];sys.path.insert(0,str(glims))
    from glims.routing import osrm_client
    from glims.simulation.microhub_coverage import calculate_microhub_demand_coverage
    from glims.simulation.m3_eligibility import _distances
    instance=read(Path(cfg['instance_source']));row=original_record(glims,cfg['origin_record'])
    origin=dict(lon=float(row['Longitude']),lat=float(row['Latitude']),record=row)
    candidates=scope_candidates(glims,instance,origin,cfg['territory_margin_m'])
    if cfg.get('reuse_territory_run'):
        import shutil
        reuse=(root/cfg['reuse_territory_run']).resolve()
        for name,h in read(reuse/'SUCCESS.json')['outputs'].items():assert sha(reuse/name)==h
        for directory in ('raw','cache'):
            (run/directory).mkdir(exist_ok=True)
            for path in (reuse/directory).iterdir():
                if path.is_file() and not (run/directory/path.name).exists():shutil.copy2(path,run/directory/path.name)
        if not (run/'osm_extract.json').exists():shutil.copy2(reuse/'osm_extract.json',run/'osm_extract.json')
    osrm_client.configure_osrm_matrix_cache(enabled=True,directory=run/'cache')
    raw_routes=run/'raw';raw_routes.mkdir(exist_ok=True);requests_log=[];original_request=requests.sessions.Session.request
    def limited(self,method,url,*args,**kwargs):
        if not url.startswith(('http://localhost:','http://127.0.0.1:')):raise RuntimeError('Only existing local OSRM allowed')
        if len(requests_log)>=cfg['http_budget']:raise RuntimeError('HTTP budget exhausted')
        requests_log.append(dict(method=method,url=url,params=kwargs.get('params')))
        return original_request(self,method,url,*args,**kwargs)
    requests.sessions.Session.request=limited
    try:
        with (glims/'data/barcelona/centros_cc.csv').open(encoding='utf-8-sig',newline='') as f:warehouses=list(csv.DictReader(f))
        with (glims/cfg['origin_record']['source']).open(encoding='utf-8-sig',newline='') as f:
            classified=list(csv.DictReader(f))
        documented_microhubs=[r for r in classified if r['Type']=='Microhub']
        logistics=[dict(name=r['Location'],lat=float(r['Latitude']),lon=float(r['Longitude']),source='centros_cc.csv') for r in warehouses]
        for r in classified:
            if any(r.get(k)=='True' for k in ('Has_Distribution_Center','Has_Warehouse','Has_Last_Mile_Station')):
                logistics.append(dict(name=r['Company']+' '+r['Location'],lat=float(r['Latitude']),lon=float(r['Longitude']),source='records_classified.csv',ID=r['ID']))
        # Shortlist by geodesic proximity, without assuming operator compatibility.
        df=pd.DataFrame([dict(Latitude=x['lat'],Longitude=x['lon']) for x in logistics])
        distances=_distances(df,pd.DataFrame([dict(Latitude=origin['lat'],Longitude=origin['lon'])]))[:,0]
        supply=sorted(zip(logistics,distances),key=lambda x:(x[1],x[0]['name']))[:3]
        endpoints=[(origin['lon'],origin['lat'])]+[(c['Longitude'],c['Latitude']) for c in instance['clients']]
        reps=[transform(W,c['core'].representative_point()) for c in candidates]
        endpoints += [(p.x,p.y) for p in reps]+[(s['lon'],s['lat']) for s,d in supply]
        accessibility={c['name']:{} for c in candidates};matrices={};matrix_rows=[]
        for mode in ('driving','cycling','walking'):
            d,t=osrm_client.osrm_distance_duration_table(endpoints,host=osrm_client.get_osrm_host('barcelona',mode),profile=mode)
            matrices[mode]=(d,t)
            matrix_rows.append(dict(mode=mode,coords=endpoints,distance_km=[[float(v) if math.isfinite(v) else None for v in row] for row in d],duration_min=[[float(v) if math.isfinite(v) else None for v in row] for row in t]))
            for i,c in enumerate(candidates):accessibility[c['name']][mode]=bool(math.isfinite(d[0,9+i]) and math.isfinite(d[9+i,0]))
        write(run/'accessibility_matrices.json',matrix_rows)
        selected=choose_scope(candidates,accessibility);domain=selected['domain'];core=selected['core']
        print('Territorial scope selected before reading accidents:',selected['name'],selected['domain_km2'],'km2',flush=True)
        # Extract once for the union of candidate envelopes, retain selected domain
        # for network construction; never read all Barcelona into a derived network.
        bbox=transform(W,unary_union([c['domain'] for c in candidates])).bounds
        extracted=run/'osm_extract.json';pbf=glims/'data/osrm/barcelona.osm.pbf'
        if not extracted.exists():
            orchestrator=read(run/'execution.json')['orchestrator']
            subprocess.run([orchestrator,'-B',str(root/'src/extract_osm.py'),'--pbf',str(pbf),'--bbox',*map(str,bbox),'--output',str(extracted)],check=True)
        data=read(extracted)
        for c in candidates:
            n=0;km=0
            for w in data['ways']:
                if w['tags'].get('area')=='yes':continue
                length=transform(M,LineString(w['coordinates'])).intersection(c['domain']).length
                if length>0:n+=1;km+=length/1000
            c['physical_non_area_ways']=n;c['physical_installation_km']=km
        segments=physical_segments(data,domain);support=run/'support';support.mkdir(exist_ok=True)
        units,axes,relations,chains=build_units(segments,domain)
        def fc(items):return dict(type='FeatureCollection',features=items)
        write(support/'segments.geojson',fc([dict(type='Feature',geometry=mapping(transform(W,s['geom'])),properties={k:v for k,v in s.items() if k!='geom'}) for s in segments.values()]))
        write(support/'units.geojson',fc([dict(type='Feature',geometry=mapping(transform(W,u['geom'])),properties={k:v for k,v in u.items() if k!='geom'}) for u in units.values()]))
        write(support/'axes.geojson',fc([dict(type='Feature',geometry=mapping(transform(W,g)),properties=dict(unit=k)) for k,g in axes.items()]))
        write(support/'domain.geojson',fc([dict(type='Feature',geometry=mapping(transform(W,g)),properties=dict(kind=k)) for k,g in [('neighborhood',core),('territory_with_margin',domain)]]))
        write(support/'relations.json',relations);write(support/'chains.json',chains)
        events,quality,input_csvs=regional_events(Path(os.environ[cfg['raw_data_env']]),domain,segments,{c['name']:c['domain'] for c in candidates})
        write(support/'assignments.json',events)
        indicators,event_counts,event_states=assign_events(units,axes,segments,Path(cfg['history_root']),events)
        write(support/'indicators.json',indicators);write(support/'event_states.json',event_states)
        write(support/'event_conservation.json',event_counts);write(run/'accident_quality.json',quality)
        network=graph_metrics(segments);write(run/'connectivity.json',network)
        coverage=calculate_microhub_demand_coverage(pd.DataFrame(instance['clients']),pd.DataFrame([dict(Latitude=origin['lat'],Longitude=origin['lon'])]),cfg['coverage_radius_m'])
        warehouse_report=[]
        for i,(s,hd) in enumerate(supply):
            idx=9+len(candidates)+i
            warehouse_report.append(dict(**s,haversine_to_microhub_m=float(hd),osrm_driving_km=float(matrices['driving'][0][idx,0]),
                osrm_driving_min=float(matrices['driving'][1][idx,0]),operational_supply_relationship='unknown'))
        scope=dict(selected=selected['name'],rule='bidirectional representative OSRM accessibility for every mode, then maximum unchanged customers inside neighborhood, then minimum envelope area; no accident input',
            margin_m=cfg['territory_margin_m'],domain_definition='convex hull of whole neighborhood, documented origin and unchanged customers, plus fixed 300m detour margin; test paths do not select units',
            candidates=[{**{k:v for k,v in c.items() if k not in ('core','domain')},'osrm_access':accessibility[c['name']]} for c in candidates],
            origin=origin,coverage=coverage,warehouses=warehouse_report,other_documented_microhubs=documented_microhubs,
            facility_capacity=None,facility_availability=None,nearest_warehouse_not_evidence_of_contract=True)
        write(run/'scope_selection.json',scope)
        # Reference all network data before route generation; no selection from probes.
        network_hashes={n:sha(support/n) for n in ('segments.geojson','units.geojson','relations.json','axes.geojson')}
        evaluation=HistoricalEvaluator(support,Path(cfg['history_root']))
        route_rows,ledgers,sensitivity=probe_routes(cfg,run,glims,origin,instance,core,domain,segments,evaluation,osrm_client)
        assert network_hashes=={n:sha(support/n) for n in network_hashes}
        write(run/'route_tests.json',route_rows);write(run/'route_ledgers.json',ledgers);write(run/'sensitivity.json',sensitivity)
        # Fixed-support regression against a known archived probe protects evaluator changes.
        reference=root/'outputs/sant-antoni-ecopol-origin'
        for name,h in read(reference/'SUCCESS.json')['outputs'].items():assert sha(reference/name)==h
        write(run/'http_manifest.json',dict(requests=requests_log,count=len(requests_log),budget=cfg['http_budget']))
        validation=dict(status='complete_exploratory_territorial_network',neighborhood=selected['name'],domain_km2=domain.area/1e6,
            physical_segments=len(segments),corridors=sum(u['type']=='corridor' for u in units.values()),intersections=sum(u['type']=='intersection' for u in units.values()),
            valid_linear_denominators=sum(u.get('denominator_valid',False) for u in units.values()),events=len(events),
            area_reference_segments=sum(segments[s]['area_boundary'] for u in units.values() if u['type']=='corridor' for s in u['reference_segments']),
            source_missing_references=data['missing_reference_ways_encountered'],route_tests=len(route_rows),sensitivity_rows=len(sensitivity),
            network_unchanged_after_routes=True,network_selected_before_accidents=True,
            interpretation='candidate reusable support; semantic/modal uncertainties are not resolved by coverage')
        assert validation['area_reference_segments']==0
        territory_report(run,scope,validation,route_rows,segments,units,domain)
        inputs=[pbf,glims/cfg['origin_record']['source'],glims/'data/barcelona/centros_cc.csv',glims/'data/barcelona/neighborhoods_limits.geojson',
            glims/'results/barcelona/microhub_coverage/neighborhood_coverage.csv',glims/'results/barcelona/microhub_coverage/municipal_coverage.csv',
            Path(cfg['instance_source']),Path(cfg['history_root'])/'reproducible-pilot-v1/config.json',*input_csvs]
        hashes={str(p):sha(p) for p in inputs}
        for module in list(sys.modules.values()):
            path=getattr(module,'__file__',None)
            if path and Path(path).resolve().is_relative_to(glims):hashes[str(Path(path).resolve())]=sha(path)
        write(run/'inputs_sha256.json',hashes)
        return validation
    finally:requests.sessions.Session.request=original_request

def probe_routes(cfg,run,glims,origin,instance,core,domain,segments,evaluator,osrm_client):
    """Fixed OD/waypoint families; no use of history or route quality in selection."""
    available={}
    for s in segments.values():
        if s['area_boundary'] or s['tags'].get('highway') not in ROAD:continue
        for node,xy in zip(s['nodes'],s['geom'].coords):
            if core.covers(Point(xy)):available[node]=xy
    if not available:raise RuntimeError('No reference nodes for probes')
    xmin,ymin,xmax,ymax=core.bounds
    center=core.representative_point();targets_xy={
        'west':(xmin+.15*(xmax-xmin),center.y),'east':(xmax-.15*(xmax-xmin),center.y),
        'south':(center.x,ymin+.15*(ymax-ymin)),'north':(center.x,ymax-.15*(ymax-ymin))}
    anchors={}
    for label,xy in targets_xy.items():
        node=min(available,key=lambda n:(Point(available[n]).distance(Point(xy)),n))
        p=Point(W(*available[node]));anchors[label]=dict(node=node,lon=p.x,lat=p.y)
    originp=Point(M(origin['lon'],origin['lat']))
    ranked=sorted(instance['clients'],key=lambda c:(Point(M(c['Longitude'],c['Latitude'])).distance(originp),str(c['customer_id'])))
    selected={'near':ranked[0],'far':ranked[-1]}
    write(run/'probe_design.json',dict(rule='two fixed targets (nearest/farthest unchanged customer), direct closed OD and four fixed cardinal via nodes; independent of coverage and accidents',
        anchors=anchors,targets=selected,operational_status='routing probes only, not capacity-feasible delivery solutions or new demand scenarios'))
    rows=[];all_ledgers={};sensitivity=[]
    combos=sorted({(r['scenario'],r['period']) for r in evaluator.indicators})
    for mode in ('driving','cycling','walking'):
        for target_name,customer in selected.items():
            for via in ('direct',*anchors):
                rid=f'{mode}-{target_name}-{via}'
                coords=[(origin['lon'],origin['lat'])]
                if via!='direct':coords.append((anchors[via]['lon'],anchors[via]['lat']))
                coords += [(customer['Longitude'],customer['Latitude']),(origin['lon'],origin['lat'])]
                formatted=';'.join(f'{x:.6f},{y:.6f}' for x,y in coords)
                path=run/'raw'/(rid+'.json')
                if path.exists():body=read(path)
                else:
                    response=requests.get(f'{osrm_client.get_osrm_host("barcelona",mode)}/route/v1/{mode}/{formatted}',
                        params=dict(overview='full',geometries='geojson',annotations='nodes,distance',steps='false',continue_straight='false'),timeout=90)
                    response.raise_for_status();body=response.json();write(path,body)
                if body.get('code')!='Ok':raise RuntimeError(rid+': '+body.get('code','missing code'))
                ledger=evaluator.geometry_ledger(body,rid);all_ledgers[rid]=ledger
                r=body['routes'][0];total=sum(p['osrm_m'] for p in ledger)
                annotation=sum(sum(l['annotation']['distance']) for l in r['legs'])
                assert abs(total-annotation)<1e-5
                if abs(annotation-r['distance'])>max(2.,.001*r['distance']):raise AssertionError('OSRM distance conservation: '+rid)
                evaluations=[dict(route=rid,**evaluator.evaluate_solution([ledger],scenario,period)) for scenario,period in combos]
                sensitivity+=evaluations
                result=next(e for e in evaluations if e['scenario']=='reference' and e['period']=='2024-2025')
                assert abs(sum(result['lengths_m'].values())-total)<1e-5
                confirmed=result['lengths_m'].get('corridor',0)+result['lengths_m'].get('intersection',0)
                linear_valid=sum(p['osrm_m'] for p in ledger if p['state']=='accepted' and evaluator.units[p['unit']]['type']=='corridor' and evaluator.units[p['unit']]['denominator_valid'])
                nodal=result['lengths_m'].get('intersection',0)
                fullgeom=transform(M,shape(r['geometry']))
                signatures=[]
                for l in r['legs']:
                    ns=[str(n) for n in l['annotation']['nodes']]
                    signatures.extend(zip(ns,ns[1:]))
                fingerprint=hashlib.sha256(json.dumps(signatures).encode()).hexdigest()
                rows.append(dict(route=rid,mode=mode,target=target_name,via=via,distance_m=r['distance'],annotation_m=annotation,
                    travel_min=r['duration']/60,confirmed_u2_fraction=confirmed/(total or 1),
                    evaluable_support_fraction=(linear_valid+nodal)/(total or 1),
                    linear_valid_m=linear_valid,nodal_confirmed_m=nodal,unscored_m=total-linear_valid-nodal,
                    lengths_m=result['lengths_m'],outside_domain_geometry_m=outside_traversal_length(fullgeom,domain),
                    maximum_snap_m=max(w.get('distance',0) for w in body['waypoints']),fingerprint=fingerprint,
                    accepted_visits=result['accepted_visits'],pending_visits=result['pending_visits'],
                    linear_partial_lower=result['historical_linear_partial_lower'],linear_partial_upper=result['historical_linear_partial_upper'],
                    full_route_historical_estimate=None,historical=result))
                print(rid,round(r['distance']),f"confirmed {confirmed/(total or 1):.1%}",flush=True)
    return rows,all_ledgers,sensitivity

def territory_report(run,scope,v,rows,segments,units,domain):
    from figures import Figure
    import html
    out=run/'figures';out.mkdir(exist_ok=True);stats=[]
    for mode in ('driving','cycling','walking'):
        rr=[r for r in rows if r['mode']==mode]
        stats.append(dict(mode=mode,routes=len(rr),unique_paths=len({r['fingerprint'] for r in rr}),
            confirmed_min=min(r['confirmed_u2_fraction'] for r in rr),confirmed_max=max(r['confirmed_u2_fraction'] for r in rr),
            evaluable_min=min(r['evaluable_support_fraction'] for r in rr),evaluable_max=max(r['evaluable_support_fraction'] for r in rr),
            unscored_total_m=sum(r['unscored_m'] for r in rr),pending_visits=sum(r['pending_visits'] for r in rr),
            max_outside_domain_m=max(r['outside_domain_geometry_m'] for r in rr)))
    write(run/'coverage_by_mode.json',stats)
    f=Figure(1250,1290,'Territory-first U2: independent alternative-route probes')
    f.text(30,82,'Confirmed physical-unit relation (grey); evaluable linear/nodal support (blue). Unknown is not zero.',17)
    for i,r in enumerate(rows):
        y=125+i*36;f.text(28,y,r['route'],16)
        f.rect(285,y-19,590*r['confirmed_u2_fraction'],8,'#bbbbbb');f.rect(285,y-9,590*r['evaluable_support_fraction'],8,'#3264a8')
        f.text(920,y,f"{r['confirmed_u2_fraction']:.1%} / {r['evaluable_support_fraction']:.1%}",16)
    f.save(out,'alternative_routes')
    g=Figure(1100,1100,'Reusable physical network: Sant Antoni to Mercat del Ninot')
    xmin,ymin,xmax,ymax=domain.bounds;scale=min(940/(xmax-xmin),910/(ymax-ymin))
    def project(xy):return (80+(xy[0]-xmin)*scale,1010-(xy[1]-ymin)*scale)
    for s in segments.values():g.line([project(xy) for xy in s['geom'].coords],color='#c7c7c7' if not s['area_boundary'] else '#efcfaa',width=1)
    for ftr in read(run/'support/axes.geojson')['features']:
        line=transform(M,shape(ftr['geometry']));g.line([project(xy) for xy in line.coords],color='#3264a8',width=1)
    if domain.geom_type=='Polygon':g.line([project(xy) for xy in domain.exterior.coords],color='#222222',width=2)
    xy=project(M(scope['origin']['lon'],scope['origin']['lat']));g.circle(*xy,7,'#b22222');g.text(xy[0]+12,xy[1],'Ecopol',17)
    g.text(35,1065,'Blue: reference chains. Grey: physical installations. Orange: area boundaries (no street length).',15);g.save(out,'territorial_network')
    headers=['route','mode','distance_m','travel_min','confirmed_u2_fraction','evaluable_support_fraction','unscored_m','accepted_visits','pending_visits']
    table='<tr>'+''.join('<th>'+k+'</th>' for k in headers)+'</tr>'
    for r in rows:table+='<tr>'+''.join('<td>'+html.escape(str(r[k]))+'</td>' for k in headers)+'</tr>'
    (run/'tables.html').write_text('<meta charset="utf-8"><style>td,th{padding:6px;border:1px solid #ccc}table{border-collapse:collapse}</style><h1>Rutas alternativas, soporte territorial fijo</h1><table>'+table+'</table>',encoding='utf-8')
    lines=['|Modalidad|Pruebas|Caminos distintos|Correspondencia U2 confirmada|Soporte evaluable|', '|---|---:|---:|---:|---:|']
    for s in stats:lines.append(f"|{s['mode']}|{s['routes']}|{s['unique_paths']}|{s['confirmed_min']:.1%}–{s['confirmed_max']:.1%}|{s['evaluable_min']:.1%}–{s['evaluable_max']:.1%}|")
    candidates=['|Ámbito candidato|Microhub al barrio (m)|Clientes dentro del barrio|Envolvente km²|Instalaciones lineales km¹|', '|---|---:|---:|---:|---:|']
    for c in scope['candidates']:candidates.append(f"|{c['name']}|{c['origin_to_core_m']:.0f}|{c['demand_clients_in_core']}|{c['domain_km2']:.3f}|{c['physical_installation_km']:.1f}|")
    supply=scope['warehouses'][0]
    text=f'''# Red experimental territorial reutilizable

**Ámbito principal: {scope['selected']} conectado con Ecopol—Mercat del Ninot.** Se conserva la demanda de ocho clientes/61 paquetes. Envolvente: convex hull del barrio completo, origen y clientes, más300m de margen en todas direcciones; {v['domain_km2']:.3f}km². El soporte se construye con todas las instalaciones OSM locales del ámbito antes de generar las rutas alternativas. No depende de las seis soluciones ni de sus recuentos históricos.

'''+ '\n'.join(candidates)+f'''

¹Longitud de instalaciones físicas distintas, incluyendo aceras y carriles separados; **no es denominador de corredores**. Ambos candidatos pasan accesibilidad OSRM de ida/vuelta al punto interior representativo en las tres modalidades. Se elige por máximo número de clientes actuales dentro del barrio y después menor envolvente, antes de leer accidentes. L'Antiga Esquerra contiene Ecopol, pero requeriría cambiar clientes o una envolvente mayor para la demanda actual; no se descarta por siniestralidad. El origen está a unos700m del límite de Sant Antoni. Si cambia la población de demanda, deberá repetirse esta selección.

Origen documentado: ID2353, coordenadas originales exactas de records_classified.csv. Se conserva capacidad/disponibilidad real desconocida. El catálogo también documenta Vanapedal, sin evidencia operativa adicional que lo haga un origen mejor para estos clientes. Los archivos locales de cobertura describen áreas bajo radios de simulación, no capacidad logística; el radio3km es Haversine. Los ocho clientes están dentro. El catálogo de warehouses/depósitos y tipos logísticos se compara por proximidad y tres ubicaciones se comprueban mediante matrices OSRM. Primer candidato por distancia Haversine: {supply['name']}, {supply['haversine_to_microhub_m']:.0f}m; distancia OSRM driving{str(supply['osrm_driving_km'])}km. No implica contrato de suministro con Ecopol, capacidad ni coste operativo nuevo. Ver scope_selection.json y accessibility_matrices.json.

Red: {v['physical_segments']} segmentos físicos con way/version/nodos ordenados, etiquetas, firma literal layer/level/bridge/tunnel, dirección y accesibilidad modal candidata; {v['corridors']} corredores y {v['intersections']} intersecciones. {v['valid_linear_denominators']} denominadores lineales válidos. Un único PBF local se recorre para una caja limitada a las envolventes comparadas; no se descarga ni reconstruye Barcelona. Los contornos quedan como geometrías físicas, nunca como ejes. Anillos sin puertas y elementos sin nombre siguen visibles, pero no se fabrican unidades semánticas. Extremos sin cruce no se convierten en intersecciones. Intersecciones próximas no se fusionan por distancia. No se crean conexiones entre nodos distintos o niveles diferentes.

La red candidata de cada modo usa etiquetas y sentidos OSM; no reproduce todas las restricciones de giro ni perfiles Lua de OSRM. connectivity.json declara componentes débiles/fuertes sin conectar islas artificialmente. Las matrices y pruebas OSRM verifican accesibilidad efectiva en una muestra, no certifican cada arco. La pertenencia U2 confirmada exige linaje exacto de eje/nodo y firma compatible; instalaciones alternativas y bandas superpuestas siguen pendientes, aunque ello reduzca cobertura. No se homologan niveles ausentes con0. Las asignaciones geométricas por proximidad no se convierten en semántica confirmada.

Accidentes: {v['events']} eventos únicos2024–2025 en el ámbito, unión por año/expediente de vehículos/personas sin unión muchos-a-muchos. Los mismos archivos municipales permiten comparar ambos candidatos; accident_quality.json registra disponibilidad y discrepancias **después** de la selección. Una discrepancia de coordenadas impide asignación confirmada. Se conservan radios10/20/30m, bandas de borde, firmas y conjuntos de candidatos según reglas anteriores; cada evento figura una sola vez por escenario. Corredores e intersecciones conservan componentes distintas. Los935 eventos del dominio anterior no se usan como si cubrieran todo el nuevo territorio: se prepara el subconjunto regional directamente de los originales en lectura.

'''+ '\n'.join(lines)+f'''

Pruebas: dos OD cliente cercano/lejano con regreso al origen y variantes por cuatro nodos cardinales fijados dentro del núcleo, iguales para las tres modalidades. Son pruebas de enrutamiento, no nuevas soluciones de reparto con capacidad declarada. {len(rows)} consultas de rutas planificadas; duplicados de camino se informan, no se hacen pasar por alternativas distintas. Red y relaciones conservan exactamente sus hashes tras las pruebas. route_ledgers.json conserva parciales y repeticiones; las visitas usan episodios entrada/salida/reentrada y no cuentan vértices. Distancia anotada se conserva al fragmentar y se contrasta con distancia OSRM redondeada. {len(rows)*27} evaluaciones de sensibilidad.

La cobertura U2 confirmada y el soporte efectivamente evaluable se informan aparte: un corredor sin denominador íntegro no permite puntuación lineal. Tramos fuera del margen, sin linaje, ambiguos o de nivel incierto no reciben cero. El score histórico completo sigue null. Una envolvente superior por candidatos no es un reparto conjunto de eventos; no se suman lineal y nodal ni se interpreta probabilidad de lesión. No se añaden costes.

**Decisión sobre Pareto:** ya existe una red territorial reutilizable para generar y auditar numerosas alternativas dentro de la envolvente. No se recomienda aún una frontera científica comparativa de los tres modos usando puntuaciones parciales: primero deben resolverse las relaciones semánticas pendientes relevantes, validar accesibilidad de los arcos usados por el futuro generador y establecer un dominio de rutas íntegramente evaluables o un tratamiento científico aprobado de la incertidumbre. No basta aumentar un porcentaje ni descartar calles por accidentes. Se puede iniciar la generación exploratoria y validación de alternativas, manteniendo fuera la optimización definitiva.

Ejecución, tests, manifiestos de entradas/salidas y estado de ambos repositorios externos quedan registrados; anteriores experimentos no se modifican. Reproducción: run.py all --config config/territory.json con GLIMS_ROOT, HYBRID_ROOT y BCN_RAW_DATA definidos según README.
'''
    (run/'RESULTADOS.md').write_text(text,encoding='utf-8')
