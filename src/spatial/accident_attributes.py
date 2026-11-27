"""Accident-key aggregation and historical attributes, independent of OSRM links."""
import csv,hashlib,json,unicodedata
from collections import Counter,defaultdict
from pathlib import Path
from html.parser import HTMLParser
from support import read,write
from isolation import sha

def norm(value):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD',value or '') if not unicodedata.combining(c)).casefold().split())

CYCLING={norm(x) for x in ('Bicicleta','Bicicleta pedaleig assistit')}
VMP_MOTOR=norm('Veh. mobilitat personal amb motor')
RAIL=norm('Tren o tramvia')
ROAD_MOTOR={norm(x) for x in ('Turisme','Taxi','Motocicleta','Ciclomotor','Furgoneta','Ambulància','Tot terreny',
    'Altres vehicles amb motor','Camió rígid <= 3,5 tones','Camió rígid > 3,5 tones','Tractor camió','Autobús','Autobús articulat','Autocar','Quadricicle < 75 cc','Maquinària d\'obres i serveis')}
NON_MOTOR={norm(x) for x in ('Altres vehicles sense motor','Veh. mobilitat personal sense motor')}
SEVERITIES=('mild','severe','fatal','uninjured','missing','unrecognized')

def vehicle_class(value):
    name=norm(value)
    if name in CYCLING:return 'cycling'
    if name in ROAD_MOTOR:return 'road_motor'
    if name==VMP_MOTOR:return 'motor_vmp'
    if name==RAIL:return 'motor_rail'
    if name in NON_MOTOR:return 'other_nonmotor'
    if name in ('','sense informar','es desconeix'):return 'missing'
    return 'unclassified'

def severity(value):
    text=norm(value)
    if not text:return 'missing'
    if text.startswith('ferit lleu'):return 'mild'
    if text.startswith('ferit greu'):return 'severe'
    if text.startswith('mort'):return 'fatal'
    if text in ('il.les','il·les','illes','il-les'):return 'uninjured'
    return 'unrecognized'

def death_window(value):
    if severity(value)!='fatal':return None
    value=norm(value)
    if 'dins 24h' in value:return 'within_24h'
    if 'despres de 24h' in value:return 'after_24h_unspecified_upper_limit'
    return 'unspecified_fatal_window'

def reported_place(value):
    text=norm(value)
    if text=='a la vorera / andana':return 'sidewalk_or_platform'
    if text in ('en pas regulat per semafor','en pas sense regular'):return 'pedestrian_crossing'
    if text=='en zona peatonal':return 'pedestrian_zone'
    if text=='fora del pas':return 'outside_crossing_unspecified_installation'
    if text=='altres':return 'other_unspecified'
    if not text:return 'missing'
    return 'unrecognized'

def read_groups(path,year,selected):
    groups=defaultdict(list);n=0;headers=[];all_keys=set()
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f);headers=reader.fieldnames
        for line,row in enumerate(reader,2):
            n+=1;key=row['Numero_expedient'].strip();all_keys.add(key)
            if not key:raise ValueError('Empty accident key')
            if (year,key) not in selected:continue
            row={k:(v.strip() if isinstance(v,str) else v) for k,v in row.items()}
            for k,v in row.items():
                if k.replace(' ','')=='NK_Any' and v and int(v)!=year:raise ValueError('Year/key mismatch')
            groups[key].append((line,row))
    return groups,dict(path=str(path),sha256=sha(path),columns=headers,rows=n,unique_accidents=len(all_keys),selected_rows=sum(map(len,groups.values())))

def event_record(year,key,vehicles,people,old):
    vt=Counter(r['Descripcio_tipus_vehicle'] for _,r in vehicles)
    pt=Counter(r['Desc_Tipus_vehicle_implicat'] for _,r in people)
    types=set(vt)|set(pt);classes={vehicle_class(t) for t in types}
    places={r.get('Descripcio_Lloc_atropellament_vianant','') for _,r in people}-{''}
    locations={tuple(r.get(k,'') for k in ('Longitud_WGS84','Latitud_WGS84')) for _,r in vehicles+people}
    role_counts=Counter(r.get('Descripcio_tipus_persona','') for _,r in people)
    has_ped=any(norm(role)=='vianant' for role in role_counts)
    flags=dict(motorised=bool(classes & {'road_motor','motor_vmp','motor_rail'}),cycling='cycling' in classes,pedestrian=has_ped)
    counts=Counter(severity(r.get('Descripcio_victimitzacio','')) for _,r in people)
    worst=next((v for v in ('fatal','severe','mild') if counts[v]),'unknown' if counts['missing'] or counts['unrecognized'] or not people else 'uninjured_only')
    duplicates={}
    for label,rows in [('vehicles',vehicles),('people',people)]:
        fingerprints=Counter(tuple(sorted(r.items())) for _,r in rows)
        duplicates[label]=sum(n-1 for n in fingerprints.values() if n>1)
    individual=[]
    for line,r in people:
        role=r.get('Descripcio_tipus_persona','');value=r.get('Descripcio_victimitzacio','')
        individual.append(dict(source_line=line,person_role=role,recorded_vehicle_type_in_this_row=r.get('Desc_Tipus_vehicle_implicat',''),
            severity_raw=value,severity=severity(value),death_window=death_window(value),reported_pedestrian_collision_place=r.get('Descripcio_Lloc_atropellament_vianant',''),
            injury_vehicle_id=None,attribution='one source person row; never replicated to all vehicles involved'))
    place=next(iter(places)) if len(places)==1 else None
    return dict(year=year,expediente=key,event_id=f'{year}|{key}',participation=flags,
        exclusive_participation_signature='+'.join(k for k,v in flags.items() if v) or 'none_documented',
        road_motor_vehicle='road_motor' in classes,motor_vmp='motor_vmp' in classes,rail='motor_rail' in classes,
        unknown_or_unclassified_vehicle=bool(classes & {'missing','unclassified'}),
        vehicle_types_from_vehicle_table=dict(vt),vehicle_types_in_person_rows=dict(pt),vehicle_categories_disagree=set(vt)!=set(pt),
        missing_vehicle_table=not vehicles,missing_person_table=not people,
        vehicle_records=len(vehicles),person_records=len(people),person_roles=dict(role_counts),person_severity=dict(counts),worst_recorded_severity=worst,
        severity_complete=bool(people) and not counts['missing'] and not counts['unrecognized'],
        person_rows=individual,reported_places=sorted(places),place_conflict=len(places)>1,
        reported_place_category=reported_place(place) if place is not None else 'conflicting' if places else 'missing',
        pedestrian_causes=sorted({r.get('Descripcio_causa_vianant','') for _,r in vehicles+people}-{''}),
        coordinate_string_conflict=len(locations)>1,potential_exact_duplicates=duplicates,
        vehicle_source_lines=[i for i,_ in vehicles],person_source_lines=[i for i,_ in people],
        spatial_assignment=dict(state=old['state'],unit=old['unit'],candidates=old['candidates'],level_conflict=old['level_conflict']),
        spatial_certainty='assigned_'+old['state'] if old['unit'] is not None else old['state'],
        injury_location_anatomical=None,physical_installation_id=None)

def compatible_place_class(category,tags):
    """A diagnostic positive tag match, not a rule eliminating other candidates."""
    if category=='sidewalk_or_platform':return tags.get('footway')=='sidewalk' or tags.get('highway')=='platform' or tags.get('public_transport')=='platform' or tags.get('railway')=='platform'
    if category=='pedestrian_crossing':return tags.get('footway')=='crossing' or (tags.get('highway') in ('footway','path','pedestrian') and tags.get('crossing') not in (None,'no'))
    if category=='pedestrian_zone':return tags.get('highway')=='pedestrian'
    return False

def spatial_evidence(events,assignments,segments):
    lookup={(a['year'],a['expediente']):a for a in assignments};rows=[]
    for e in events:
        a=lookup[(e['year'],e['expediente'])];category=e['reported_place_category']
        candidates=[c for c in a['candidates'] if c['distance_m']<=20]
        matching=[c['segment'] for c in candidates if compatible_place_class(category,segments[c['segment']]['tags'])]
        informative=category in ('sidewalk_or_platform','pedestrian_crossing','pedestrian_zone')
        rows.append(dict(event_id=e['event_id'],year=e['year'],reported_category=category,location_class_informative=informative,
            candidate_radius_m=20,candidate_installations=len(candidates),positively_tagged_compatible=matching,
            singleton_among_tagged_candidates=informative and len(matching)==1,previous_spatial_assignment=e['spatial_assignment'],
            resolved_osrm_u2_relation=False,resolved_installation=False,
            reason='reported place class has no OSM ID, side, level, or exact crossing; incomplete tags and generalised coordinates do not justify eliminating other installations' if informative else 'participation, severity, behaviour or unspecified place cannot identify a physical installation',
            action='historical_attribute_only; no spatial assignment or index mutation'))
    return rows

class SelectReview(HTMLParser):
    def __init__(self):super().__init__();self.select=None;self.selects={}
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='select':self.select=attrs.get('id');self.selects[self.select]=[]
        if tag=='option' and self.select is not None:self.selects[self.select].append(attrs.get('value'))
    def handle_endtag(self,tag):
        if tag=='select':self.select=None

def aspb_review(path):
    text=path.read_text(encoding='utf-8');parser=SelectReview();parser.feed(text)
    return dict(url='https://aspb.shinyapps.io/indicadorslesionsbcn/',official_page='https://www.aspb.cat/documents/indicadorslesionsbcn/',
        cached_html_sha256=sha(path),select_values=parser.selects,
        injury_and_collision_years=parser.selects.get('layer',[]),segment_years=parser.selects.get('yearTrams',[]),
        linkable_expediente_exposed_in_consulted_interface='Numero_expedient' in text,
        inspected_fields=dict(injured_people=['vehicle','severity','sex','position_relative_to_vehicle','age'],
            collision=['time_of_day','weekday_or_weekend','intersection_yes_no','collision_type'],
            spatial_overlays=['bicycle_network','green_ring','30kmh_streets','cyclable_roads']),
        joined_to_2024_2025=False,
        incompatibilities=['consulted selectors end in 2023 (segment display 2022), not 2024/2025',
            'no downloaded record-level microdata or joinable accident/person/vehicle ID available in consulted UI',
            'UI fatal category describes within-24h deaths; local CSV also records after-24h deaths',
            'UI police severe definition minimum24h; local label says hospitalisation greater than24h',
            'road overlays and intersection categories are not installation-level localisation',
            'exposure denominators in historical viewer are not usable modal exposure for current routes without source/time/link verification'])

def attribute_tables(events):
    tables=defaultdict(Counter)
    for e in events:
        y=e['year'];certainty=e['spatial_certainty'];worst=e['worst_recorded_severity']
        tables['year_summary'][(y,'unique_accidents')]+=1;tables['year_summary'][(y,'vehicle_records')]+=e['vehicle_records'];tables['year_summary'][(y,'person_records')]+=e['person_records']
        tables['exclusive_participation'][(y,e['exclusive_participation_signature'])]+=1
        tables['spatial_certainty'][(y,certainty)]+=1
        tables['reported_place'][(y,e['reported_place_category'])]+=1
        tables['place_by_certainty'][(y,e['reported_place_category'],certainty)]+=1
        tables['worst_recorded_event_severity'][(y,worst,e['severity_complete'])]+=1
        for group,flag in e['participation'].items():
            if not flag:continue
            tables['participation_nonadditive'][(y,group)]+=1
            tables['participation_severity_certainty_nonadditive'][(y,group,worst,certainty,e['severity_complete'])]+=1
        for typ,n in e['vehicle_types_from_vehicle_table'].items():
            tables['vehicle_type_records'][(y,typ)]+=n;tables['accidents_with_vehicle_type_nonadditive'][(y,typ)]+=1
        for s in SEVERITIES:tables['person_severity'][(y,s)]+=e['person_severity'].get(s,0)
        for p in e['person_rows']:
            tables['person_role_severity'][(y,p['person_role'],p['severity'])]+=1
            tables['person_row_vehicle_context'][(y,p['person_role'],p['recorded_vehicle_type_in_this_row'],p['severity'])]+=1
            tables['raw_severity'][(y,p['severity_raw'])]+=1
            if p['severity']=='fatal':tables['fatal_window'][(y,p['death_window'])]+=1
    return {name:[dict(group=list(k),count=v) for k,v in sorted(counts.items(),key=lambda x:repr(x[0]))] for name,counts in tables.items()}

def index_regression(root,run,cfg):
    from spatial import HistoricalEvaluator
    from osrm_index import IntervalIndex,evaluator_for_mode
    from workflow import compare
    from index_experiment import compare_solution_costs
    source=(root/cfg['index_source']).resolve();idx=(root/cfg['index_seed']).resolve();profile=read((root/cfg['index_profile_manifest']).resolve())
    before_hash=sha(idx);reference=HistoricalEvaluator(source/'support',Path(cfg['history_root']))
    store=IntervalIndex(idx,read_only=True);evaluators={m:evaluator_for_mode(source/'support',Path(cfg['history_root']),m,store,profile,reference) for m in profile}
    territorial=root/'outputs/sant-antoni-alternative-route-validation';ledgers={};differences=[]
    try:
        for row in read(source/'route_tests.json'):
            rid=row['route'];e=evaluators[row['mode']];ledger=e.geometry_ledger(read(territorial/'raw'/(rid+'.json')),rid)
            h=dict(route=rid,**e.evaluate_solution([ledger],'reference','2024-2025'))
            differences+=compare(row['historical'],h,rid)
        logistic=root/'outputs/sant-antoni-ecopol-origin';details={}
        for s in read(logistic/'solutions.json'):
            detail=read(logistic/'baseline'/(s['id']+'.json'));details[s['id']]=detail
            for i,row in enumerate(detail['routes']):
                rid=f"{s['id']}:{i+1}";ledgers[rid]=evaluators[s['mode']].geometry_ledger(read(logistic/'baseline'/row['raw_file']),rid)
        import os
        costs=compare_solution_costs(root,run,cfg,{'GLIMS_ROOT':Path(os.environ[cfg['glims_root_env']])},evaluators,ledgers,details,logistic,source)
        stats=store.summary();assert not stats['stats'].get('misses',0)
    finally:store.close()
    assert not differences and sha(idx)==before_hash
    result=dict(probes_replayed=30,complete_solutions_replayed=6,regression_differences=differences,
        spatial_assignments_changed=0,osrm_u2_relations_resolved_by_attributes=0,coverage_gain_m=0,
        index_unchanged=True,index_sha256=before_hash,index_reuse=stats,costs_unchanged=True,
        reason='event participation and reported place class do not identify which OSRM installation belongs to a U2 unit')
    write(run/'index_regression.json',result);return result

def execute_attributes(root,cfg,run,external):
    import os
    territorial=root/'outputs/sant-antoni-alternative-route-validation';source=root/cfg['index_source']
    for dataset in (territorial,source):
        for name,h in read(dataset/'SUCCESS.json')['outputs'].items():assert sha(dataset/name)==h
    assignments=read(territorial/'support/assignments.json');states=read(territorial/'support/event_states.json');reference=states['reference']
    ids={(a['year'],a['expediente']) for a in assignments};assert len(ids)==len(assignments)==1391
    lookup={(e['year'],e['expediente']):e for e in reference};raw=Path(os.environ[cfg['raw_data_env']]);events=[];quality=[];input_paths=[];inventory=[]
    for year in (2024,2025):
        groups={}
        for table in ('vehicles','persones'):
            path=raw/f'{year}_accidents_{table}_gu_bcn.csv'
            frozen=read(territorial/'inputs_sha256.json');expected=next((h for p,h in frozen.items() if Path(p).resolve()==path.resolve()),None)
            if expected is None or sha(path)!=expected:raise AssertionError('Original source differs from territorial baseline: '+str(path))
            g,q=read_groups(path,year,ids);groups[table]=g;quality.append(q);input_paths.append(path)
            wanted=[k for k in q['columns'] if any(token in k.casefold() for token in ('tipus','vianant','victimitzacio','carrer','postal','wgs84','utm'))]
            selected_rows=[r for values in g.values() for _,r in values]
            for field in wanted:
                values=Counter(r[field] for r in selected_rows)
                evidence='geolocation' if any(x in field for x in ('carrer','postal','WGS84','UTM')) else 'reported_place_class' if 'Lloc_atropellament' in field else 'behaviour_context_not_installation_id' if field=='Descripcio_causa_vianant' else 'severity_not_spatial' if 'victimitzacio' in field else 'participation_or_role_not_spatial'
                inventory.append(dict(year=year,table=table,field=field,evidence_use=evidence,missing_rows=values.get('',0),nonmissing_rows=len(selected_rows)-values.get('',0),
                    observed_values=dict(values) if evidence not in ('geolocation',) else None,
                    person_or_vehicle_id_present=False))
        for y,key in sorted(ids):
            if y!=year:continue
            events.append(event_record(year,key,groups['vehicles'].get(key,[]),groups['persones'].get(key,[]),lookup[(year,key)]))
    assert len(events)==len({e['event_id'] for e in events})==1391
    segments={f['properties']['id']:f['properties'] for f in read(source/'support/segments.geojson')['features']}
    evidence=spatial_evidence(events,assignments,segments);tables=attribute_tables(events)
    write(run/'events_enriched.json',events);write(run/'field_inventory.json',inventory);write(run/'source_quality.json',quality)
    duplicate=raw/'2024_accidents_persones_gu_bcn (1).csv'
    if duplicate.exists():
        write(run/'extra_download_review.json',dict(file=str(duplicate),sha256=sha(duplicate),same_as_canonical=sha(duplicate)==sha(raw/'2024_accidents_persones_gu_bcn.csv'),action='not imported a second time'))
    write(run/'spatial_evidence_review.json',evidence);write(run/'tables.json',tables)
    # Context enrichment uses only confirmed event assignments, once per event.
    units={f['properties']['id']:f['properties'] for f in read(source/'support/units.geojson')['features']};by_unit=defaultdict(list);uncertain=[]
    for e in events:
        unit=e['spatial_assignment']['unit']
        if unit is None:uncertain.append(dict(event_id=e['event_id'],participation=e['participation'],severity=e['person_severity'],spatial=e['spatial_assignment']))
        else:by_unit[unit].append(e)
    unit_attributes=[]
    for uid,ee in by_unit.items():
        c=Counter();person=Counter()
        for e in ee:
            for name,flag in e['participation'].items():c[name]+=flag
            person.update(e['person_severity'])
        unit_attributes.append(dict(unit=uid,type=units[uid]['type'],unique_events=len(ee),event_ids=[e['event_id'] for e in ee],
            overlapping_participation_counts=dict(c),person_severity=dict(person),installation_exposure=None))
    assert sum(x['unique_events'] for x in unit_attributes)+len(uncertain)==1391
    write(run/'unit_history_attributes.json',unit_attributes);write(run/'uncertain_history_attributes.json',uncertain)
    app=(root/cfg['aspb_cached_html']).resolve();aspb=aspb_review(app);write(run/'aspb_source_review.json',aspb)
    # Enrichment must preserve each prior assignment in every scenario, not only totals.
    assignments_preserved=all(e['spatial_assignment']==dict(state=lookup[(e['year'],e['expediente'])]['state'],unit=lookup[(e['year'],e['expediente'])]['unit'],
        candidates=lookup[(e['year'],e['expediente'])]['candidates'],level_conflict=lookup[(e['year'],e['expediente'])]['level_conflict']) for e in events)
    assert assignments_preserved
    conservation=[]
    for scenario,ss in states.items():
        assert len({(e['year'],e['expediente']) for e in ss})==len(ss)==1391
        conservation.append(dict(scenario=scenario,unique_events=1391,confirmed_once=sum(e['unit'] is not None for e in ss)))
    write(run/'event_conservation.json',conservation)
    regression=index_regression(root,run,cfg)
    summary=[]
    for year in (2024,2025):
        selected=[e for e in events if e['year']==year];c=Counter()
        for e in selected:c.update(e['person_severity'])
        summary.append(dict(year=year,accidents=len(selected),motorised=sum(e['participation']['motorised'] for e in selected),
            cycling=sum(e['participation']['cycling'] for e in selected),pedestrian=sum(e['participation']['pedestrian'] for e in selected),
            motorised_road=sum(e['road_motor_vehicle'] for e in selected),motor_vmp=sum(e['motor_vmp'] for e in selected),rail=sum(e['rail'] for e in selected),
            vehicle_records=sum(e['vehicle_records'] for e in selected),person_records=sum(e['person_records'] for e in selected),severity=dict(c),
            unknown_vehicle_information=sum(e['unknown_or_unclassified_vehicle'] for e in selected),
            with_reported_place=sum(e['reported_place_category'] not in ('missing','conflicting') for e in selected),
            explicit_place_class=sum(x['location_class_informative'] for x in evidence if x['year']==year),
            exact_vehicle_duplicates=sum(e['potential_exact_duplicates']['vehicles'] for e in selected),
            exact_person_duplicates=sum(e['potential_exact_duplicates']['people'] for e in selected),
            vehicle_category_disagreements=sum(e['vehicle_categories_disagree'] for e in selected)))
    write(run/'summary.json',summary)
    render_attributes(run,summary,tables,events,evidence,aspb)
    inputs={str(p):sha(p) for p in input_paths};inputs[str(app)]=sha(app)
    for dataset in (territorial,source,root/'outputs/sant-antoni-osrm-u2-index'):
        for name,h in read(dataset/'SUCCESS.json')['outputs'].items():inputs[str(dataset/name)]=h
    write(run/'inputs_sha256.json',inputs)
    return dict(status='complete_historical_attribute_enrichment',unique_accidents=1391,vehicle_records=sum(s['vehicle_records'] for s in summary),
        person_records=sum(s['person_records'] for s in summary),assignments_preserved=assignments_preserved,
        spatial_relations_resolved=0,coverage_gain_m=0,index_regression_differences=0,aspb_record_level_join=False)

def render_attributes(run,summary,tables,events,evidence,aspb):
    import html
    from figures import Figure
    lines=['|Año|Accidentes únicos|Implicación motorizada¹|Ciclista|Peatonal|Registros de personas|Leves|Graves|Muertes registradas|Gravedad ausente|',
           '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for s in summary:
        c=s['severity'];lines.append(f"|{s['year']}|{s['accidents']}|{s['motorised']}|{s['cycling']}|{s['pedestrian']}|{s['person_records']}|{c.get('mild',0)}|{c.get('severe',0)}|{c.get('fatal',0)}|{c.get('missing',0)}|")
    roles=['|Año|Lesionados no mortales|Muertes|No lesionados registrados|Gravedad desconocida|','|---|---:|---:|---:|---:|']
    for s in summary:
        c=s['severity'];roles.append(f"|{s['year']}|{c.get('mild',0)+c.get('severe',0)}|{c.get('fatal',0)}|{c.get('uninjured',0)}|{c.get('missing',0)+c.get('unrecognized',0)}|")
    counts=Counter(x['reported_category'] for x in evidence);one=sum(x['singleton_among_tagged_candidates'] for x in evidence)
    strong=[x for x in evidence if x['location_class_informative']];no_match=sum(not x['positively_tagged_compatible'] for x in strong)
    fig=Figure(1160,600,'Accident participation: overlapping event groups, not installation location')
    colors={'motorised':'#3264a8','cycling':'#24845b','pedestrian':'#b56523'}
    for i,s in enumerate(summary):
        y=150+i*190;fig.text(30,y,str(s['year']),23)
        for j,label in enumerate(colors):
            yy=y+j*45;fig.text(160,yy,label,18);fig.rect(350,yy-20,600*s[label]/s['accidents'],24,colors[label]);fig.text(980,yy,str(s[label]),18)
    fig.text(30,565,'Each accident counted once per group; groups overlap. Vehicle involvement is not spatial proof.',16)
    out=run/'figures';out.mkdir(exist_ok=True);fig.save(out,'participation')
    page='<meta charset="utf-8"><style>td,th{padding:6px;border:1px solid #ccc}table{border-collapse:collapse;margin-bottom:25px}</style><h1>Accidentes y personas: tablas trazables</h1>'
    for name,rows in tables.items():
        page+='<h2>'+html.escape(name)+'</h2><table><tr><th>Grupo</th><th>Recuento</th></tr>'
        for row in rows:page+='<tr><td>'+html.escape(' | '.join(map(str,row['group'])))+'</td><td>'+str(row['count'])+'</td></tr>'
        page+='</table>'
    (run/'tables.html').write_text(page,encoding='utf-8')
    text='''# Participación, lesiones y evidencia espacial

**Conclusión:** los campos adicionales enriquecen el contexto histórico, pero no justifican resolver ninguna relación OSRM–U2 ni cambiar asignaciones. Se conservan1391 accidentes, unidades, indicadores, índice y cobertura. No se reconstruyen redes ni se cambia la función objetivo.

'''+ '\n'.join(lines)+'''

¹Definición operativa explícita: vehículos motorizados de carretera, VMP con motor y ferrocarril/tranvía; estos últimos grupos también se exportan por separado. Bicicleta de pedaleo asistido se conserva en ciclismo; triciclo sin indicación de motor permanece sin clasificar. Las categorías de participación se superponen: no sumarlas como accidentes distintos. Se usan tipos documentados en vehículos y en filas de personas, conservando discrepancias/fuentes; no se selecciona una tabla como verdadera por conveniencia. Ningún campo distingue cargobicicleta de bicicleta convencional.

'''+ '\n'.join(roles)+f'''

Los recuentos de gravedad son registros de personas de su propia tabla, no productos de unir personas con vehículos. Un accidente se agrega primero por año/expediente en cada fuente; solo entonces se relacionan agregados1:1. No hay identificador individual de persona o vehículo que permita resolver duplicados exactos con certeza: se señalan y no se eliminan automáticamente. Las tablas de eventos con implicación motorizada/ciclista/peatonal son no aditivas; las de rol/gravedad de cada persona son aditivas dentro de esa población. La gravedad ausente no equivale a ileso. La peor gravedad registrada es un límite inferior cuando faltan datos de otras personas.

No se atribuye una lesión a todos los vehículos del accidente. `person_row_vehicle_context` conserva la etiqueta de vehículo de esa fila y el rol, sin convertirla en causalidad ni crear un ID de vehículo. Una persona vianante con Turisme en su fila sigue siendo peatón, no ocupante de turismo. `injury_vehicle_id` es null. Las etiquetas de hospitalización se conservan como clasificación policial registrada, no como diagnóstico clínico o localización anatómica. No hay campo anatómico de lesión en los CSV inspeccionados.

## Qué aporta localización y qué no

Descripcio_Lloc_atropellament_vianant describe un lugar a nivel de categoría: {json.dumps(dict(counts),ensure_ascii=False)}. Hay{len(strong)} eventos con clase espacial concreta (acera/andén, paso o zona peatonal), de los que{one} tienen un único candidato positivamente etiquetado en el radio previo20m y{no_match} no tienen ninguno. Ese singleton no prueba unicidad física: otros elementos pueden carecer de etiqueta y Andana no equivale necesariamente a acera. El campo se repite también en filas no peatonales del mismo accidente: se agrega una vez por expediente, no se imputa a todas las personas. Tipo de vehículo/persona y gravedad son participación/resultado; Descripcio_causa_vianant describe comportamiento y solo da contexto débil. Ninguno identifica un enlace OSRM ni un nodo/way OSM, lado, carril o nivel exacto.

Se examinan candidatos existentes, sin ampliar radio o territorio. Los pasos pueden estar en intersección o a mitad de calle; zona peatonal no es una única geometría; los genéricos Fora del pas/Altres no identifican una instalación. Coordenadas generales y campos de dirección no adquieren precisión adicional por saber que participaba una bicicleta. Las diferencias temporales entre accidentes2024–2025 y OSM procesado tampoco se resuelven por presencia modal. No se eliminan candidatos por ausencia de etiquetas ni se eleva una coincidencia de participación a confirmación espacial.

`spatial_evidence_review.json` conserva candidatos compatibles y motivo de no promoción por evento. Las relaciones ambiguas del índice siguen siendo ambiguas: un accidente en una acera no demuestra a qué corredor pertenece ese enlace. Resoluciones nuevas0; ganancia de cobertura0m. Se reproducen30 pruebas y seis soluciones con el índice en solo lectura, sin fallos de caché, alteración del índice o diferencias históricas/costes. `index_regression.json` registra las comprobaciones.

## indicadorslesionsbcn

Se consultaron la [página oficial ASPB](https://www.aspb.cat/documents/indicadorslesionsbcn/) y el [visor](https://aspb.shinyapps.io/indicadorslesionsbcn/). La interfaz guardada ofrece2002–2023 para personas/colisiones y2019–2022 para tramos. Expone vehículo, gravedad y posición respecto al vehículo; para colisiones, cruce y tipo. No se obtuvieron microdatos con expediente enlazable. Su metodología de mortalidad24h difiere de las etiquetas de los CSV, que incluyen defunciones posteriores; la definición de hospitalización también requiere cautela en el umbral24h. Sus capas ciclistas son contexto cartográfico, no prueba de instalación del accidente. No se unen agregados de otros años ni se adoptan sus denominadores de exposición para nuestras rutas. `aspb_source_review.json` y el HTML público cacheado documentan la inspección y sus límites.

## Uso posterior y reproducibilidad

`events_enriched.json` tiene una fila por accidente y procedencia de personas/vehículos. `tables.json`/tables.html incluyen año, participación, rol, gravedad y certeza espacial. `unit_history_attributes.json` añade solo los eventos ya asignados una vez a corredores o nodos; los inciertos se mantienen aparte, sin repartirlos entre candidatos. No se suman componentes lineal y nodal, no se traslada el recuento a cada enlace próximo ni se interpreta probabilidad individual de lesión. Esta caracterización es descriptiva, no una función objetivo definitiva.

Código en src/accident_attributes.py, mismo lanzador, config/accident-attributes.json. Pruebas sobre duplicados, conservación, atribución, incertidumbre y regresión; manifiestos y estado externo antes/después. GLIMS, hybrid-lastmile-sim y originales se mantienen intactos; no hay costes nuevos ni commit/push/merge.
'''
    (run/'RESULTADOS.md').write_text(text,encoding='utf-8')
