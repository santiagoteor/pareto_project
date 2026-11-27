"""Read-only historical/geometry evaluation; predictions never fill experiment gaps."""
import argparse,csv,hashlib,json,math,os,sys,unicodedata
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from pyproj import Transformer
from shapely.geometry import Point,shape,LineString,Polygon
from shapely.ops import transform,unary_union
from shapely.strtree import STRtree
from accident_attributes import vehicle_class,norm
from support import street,signature,allocation,read,write,M,ROAD
from observed_pareto import csv_write

ROOT=Path(__file__).resolve().parents[1]
GROUPS=('motorised','cycling','pedestrian')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def keyname(k):return ''.join(c for c in unicodedata.normalize('NFKD',k).lower() if not unicodedata.combining(c)).replace(' ','')
def number(v):
    try:
        x=float(v.replace(',','.'));return x if math.isfinite(x) else None
    except (ValueError,AttributeError):return None

def repair_2023(row):
    """Proven export pattern only; derive a corrected view, never source writes."""
    if len(row)==28 and number(row[23]) and number(row[24]):
        x,y,lon,lat,last=map(number,row[23:28])
        if x>100000 and y>4000000 and lon is not None and lat is not None and 1<lon<3 and 40<lat<43 and lat==last:
            return row[:22]+['']+row[22:27],True
    return row,False

def hexcell(x,y,size=150):
    q=(2*x/3)/size;r=(-x/3+math.sqrt(3)*y/3)/size
    cx,cz=q,r;cy=-cx-cz;rx,ry,rz=round(cx),round(cy),round(cz)
    dx,dy,dz=abs(rx-cx),abs(ry-cy),abs(rz-cz)
    if dx>dy and dx>dz:rx=-ry-rz
    elif dy>dz:ry=-rx-rz
    else:rz=-rx-ry
    return int(rx),int(rz)

def fold_id(x,y,size=300):
    cell=f'{math.floor(x/size)}|{math.floor(y/size)}'
    return int(hashlib.sha256(cell.encode()).hexdigest()[:8],16)%5

def inspect_history(raw,core,domain,units,axes,segments,out):
    files=[];quality=[];records=[];tables=[];labels=Counter();repairs=[];residuals=[]
    crs_tests={crs:Transformer.from_crs(crs,25831,always_xy=True) for crs in (23031,25831)}
    ulist=list(units.values());utree=STRtree([u['g'] for u in ulist]);sl=list(segments.values());st=STRtree([s['g'] for s in sl])
    for year in range(2021,2026):
        events={};schema=[];bytable={}
        for table in ('vehicles','persones'):
            path=raw/f'{year}_accidents_{table}_gu_bcn.csv'
            if not path.exists():raise FileNotFoundError('Required original missing: '+str(path))
            files.append(path);seen=Counter();n=invalid=shifted=0;geo={};empty_key=0;months=Counter()
            with path.open(encoding='utf-8-sig',newline='') as stream:
                rr=csv.reader(stream);heads=next(rr);names=[keyname(k) for k in heads];schema.append(dict(table=table,columns=heads))
                for line,cells in enumerate(rr,2):
                    n+=1
                    fixed=False
                    if year==2023 and table=='persones':cells,fixed=repair_2023(cells)
                    if fixed:shifted+=1;repairs.append(dict(file=path.name,line=line,expediente=cells[0].strip()))
                    if len(cells)!=len(heads):raise ValueError(f'Unrecognized row structure {path}:{line}')
                    row={k:v.strip() for k,v in zip(names,cells)};key=row.get('numero_expedient','').strip()
                    if not key:empty_key+=1;continue
                    seen[tuple(cells)]+=1;months[row.get('mes_any','')]+=1
                    e=events.setdefault(key,dict(year=year,key=key,coords=set(),source_coords=defaultdict(set),classes=set(),pedestrian=False,streets=set(),tables=set(),unknown_types=set()))
                    e['tables'].add(table);e['streets'].add(row.get('nom_carrer',''))
                    kind=row.get('descripcio_tipus_vehicle' if table=='vehicles' else 'desc_tipus_vehicle_implicat','');cls=vehicle_class(kind)
                    e['classes'].add(cls);labels[(year,table,kind,cls)]+=1
                    if cls in ('missing','unclassified'):e['unknown_types'].add(kind)
                    role=next((v for k,v in row.items() if k.endswith('_tipus_persona')),'')
                    e['pedestrian']|=norm(role)=='vianant'
                    lon=number(row.get('longitud_wgs84',row.get('longitud','')));lat=number(row.get('latitud_wgs84',row.get('latitud','')))
                    if lon is not None and lat is not None and 1<lon<3 and 40<lat<43:
                        xy=(lon,lat);e['coords'].add(xy);e['source_coords'][table].add(xy);geo.setdefault(key,xy)
                    else:invalid+=1
                    x=number(row.get('coordenada_utm_x_ed50'));y=number(row.get('coordenada_utm_y_ed50'))
                    if year==2022 and x and y and lon and lat and len([a for a in residuals if a['table']==table])<200:
                        vals={}
                        for crs in (23031,25831):
                            projected=crs_tests[crs].transform(x,y)
                            vals[str(crs)]=Point(projected).distance(Point(M(lon,lat)))
                        residuals.append(dict(table=table,**vals))
            bytable[table]=geo
            quality.append(dict(year=year,table=table,rows=n,unique_keys=len(geo),unique_keys_any_coordinate=len({e['key'] for e in events.values() if table in e['tables']}),invalid_coordinate_rows=invalid,
                                exact_repeated_rows=sum(v-1 for v in seen.values()),derived_shift_corrections=shifted,empty_keys=empty_key,months=dict(months),sha256=digest(path)))
        write(out/f'schema_{year}.json',schema)
        distances=[]
        for key in sorted(set(bytable['vehicles'])&set(bytable['persones'])):
            distances.append(Point(M(*bytable['vehicles'][key])).distance(Point(M(*bytable['persones'][key]))))
        quality.append(dict(year=year,table='paired_events_first_coordinate_diagnostic',paired=len(distances),median_m=float(np.median(distances)) if distances else None,p95_m=float(np.percentile(distances,95)) if distances else None,max_m=max(distances,default=None)))
        for key,e in sorted(events.items()):
            pts=[Point(M(*xy)) for xy in sorted(e['coords'])]
            flags=dict(motorised=bool(e['classes']&{'road_motor','motor_vmp','motor_rail'}),cycling='cycling' in e['classes'],pedestrian=e['pedestrian'])
            for scope,polygon in [('core_sant_antoni',core),('territory_ecopol',domain)]:
                hit=[polygon.covers(p) for p in pts]
                tables.append(dict(year=year,scope=scope,event_id=f'{year}|{key}',any_reported_location_inside=any(hit),all_reported_locations_inside=bool(hit) and all(hit),unique_location=len(pts)==1,usable_unique_location=year!=2022 and len(pts)==1,**flags))
            if not pts or not any(domain.covers(p) for p in pts):continue
            p=next(p for p in pts if domain.covers(p));xy=next(xy for xy in sorted(e['coords']) if domain.covers(Point(M(*xy))))
            state='excluded_2022_crs';chosen=None;near=[];level=False
            if year!=2022:
                near=[ulist[int(i)]['id'] for i in utree.query(p.buffer(5)) if ulist[int(i)]['g'].distance(p)<=5]
                primary=[units[u] for u in near if units[u]['g'].covers(p)]
                candidates=[sl[int(i)] for i in st.query(p.buffer(20)) if sl[int(i)]['g'].distance(p)<=20]
                eligible=bool(candidates) and len(pts)==1
                if len(primary)==1:
                    u=primary[0];level=any(signature(s['tags'])!=tuple(u['signature']) for s in candidates)
                    if u['type']=='corridor':eligible &= any(street(s)==u['name_key'] or u['name_key'].endswith(street(s)) for s in e['streets'])
                boundary=any(p.distance(u['g'].boundary)<=5 for u in primary)
                state,chosen,near=allocation(primary,near,eligible,level,boundary)
            records.append(dict(event_id=f'{year}|{key}',year=year,expediente=key,lon=xy[0],lat=xy[1],coordinate_alternatives=len(pts),state=state,unit=chosen,candidates=near,level_conflict=level,classification_incomplete=bool(e['unknown_types']),**flags))
    write(out/'data_quality.json',quality);write(out/'derived_2023_repairs.json',repairs)
    write(out/'crs_2022_check.json',{table:{crs:float(np.median([r[crs] for r in residuals if r['table']==table])) for crs in ('23031','25831')} for table in ('vehicles','persones')})
    csv_write(out/'category_inventory.csv',[dict(year=y,table=t,original=v,classification=c,rows=n) for (y,t,v,c),n in sorted(labels.items())])
    counts=[]
    for year in range(2021,2026):
        for scope in ('core_sant_antoni','territory_ecopol'):
            rs=[r for r in tables if r['year']==year and r['scope']==scope]
            for g in ('all',*GROUPS,'unclassifiable'):
                selected=[r for r in rs if g=='all' or (not any(r[k] for k in GROUPS) if g=='unclassifiable' else r[g])]
                counts.append(dict(year=year,scope=scope,group=g,reported_candidate_lower=sum(r['all_reported_locations_inside'] for r in selected),reported_candidate_upper=sum(r['any_reported_location_inside'] for r in selected),
                                   trusted_unique_location=sum(r['usable_unique_location'] and r['any_reported_location_inside'] for r in selected) if year!=2022 else None,
                                   interpretation='reported coordinate envelope only; not reliable CRS location' if year==2022 else 'unique reported locations vs ambiguous membership envelope'))
    csv_write(out/'historical_counts.csv',counts);write(out/'diagnostic_event_view.json',records)
    return records,counts,quality,files


def geometry_check(units,axes,segments):
    def overlaps(items):
        ul=list(items.values());tree=STRtree([u['g'] for u in ul]);counts=Counter()
        for i,u in enumerate(ul):
            for j in tree.query(u['g']):
                j=int(j)
                if j<=i or tuple(u['signature'])!=tuple(ul[j]['signature']):continue
                if u['g'].intersection(ul[j]['g']).area>1e-6:counts['/'.join(sorted([u['type'],ul[j]['type']]))]+=1
        return dict(counts)
    current=overlaps(units);rect={}
    for uid,u in units.items():
        if u['type']!='intersection':rect[uid]=u;continue
        if u['g'].is_empty:rect[uid]=u;continue
        center=u['g'].centroid;node=u['nodes'][0];incident=[a for cid,a in axes.items() if node in units[cid]['nodes']]
        if not incident:rect[uid]=u;continue
        line=max(incident,key=lambda a:a.length);at=line.project(center);p,q=line.interpolate(max(0,at-1)),line.interpolate(min(line.length,at+1));angle=math.atan2(q.y-p.y,q.x-p.x)
        corners=[]
        for x,y in [(-10,-10),(10,-10),(10,10),(-10,10)]:corners.append((center.x+x*math.cos(angle)-y*math.sin(angle),center.y+x*math.sin(angle)+y*math.cos(angle)))
        rect[uid]=dict(u,g=Polygon(corners))
    # Compare J-J only for the rectangle probe: corridors are deliberately unchanged.
    rectangular={k:v for k,v in rect.items() if v['type']=='intersection'}
    groups=defaultdict(Counter);edge_sources=defaultdict(set);width=0;eligible=0
    for s in segments.values():
        t=s['tags'];name=street(t.get('name'))
        if t.get('area')=='yes' or t.get('highway') not in ROAD|{'pedestrian'} or not name:continue
        eligible+=1;width+=number(t.get('width','')) is not None
        for a,b in zip(s['nodes'],s['nodes'][1:]):
            key=(name,signature(t));pair=tuple(sorted((a,b)));groups[key][pair]+=1;edge_sources[(key,pair)].add(s['id'])
    multi=sum(sum(c.values()) for c in groups.values());simple=sum(len(c) for c in groups.values());dup=[(key,pair) for (key,pair),sources in edge_sources.items() if len(sources)>1]
    return dict(current_overlap_pairs=current,oriented_rectangle_J_overlap_pairs=overlaps(rectangular),empty_clipped_intersections=sum(u['type']=='intersection' and u['g'].is_empty for u in units.values()),
                rectangle_probe='10m half-side, oriented by longest incident axis, memory only; not calibrated junction design; no claim of assignment accuracy',
                full_B_not_validated='no unique junction-complex definition or complete physical widths; exclusive nearest-axis ownership would only force uniqueness',
                eligible_segments=eligible,numeric_width_segments=width,
                graph_edges_multiset=multi,graph_edges_simple=simple,parallel_references_collapsed=multi-simple,distinct_parallel_node_pairs=len(dup),
                parallel_examples=[dict(name=k[0],signature=list(k[1]),nodes=list(pair),segments=sorted(edge_sources[(k,pair)])) for k,pair in dup[:8]],
                hexagons='auxiliary centroid cells only; no assignment of street identity or levels from hex proximity')


def feature(u,axes,segments):
    refs=[segments[s]['tags'] for s in u['reference_segments']];roads=sorted(t.get('highway','') for t in refs);h=Counter(roads).most_common(1)[0][0] if roads else ''
    line=axes[u['id']];a,b=line.coords[0],line.coords[-1];angle=math.atan2(b[1]-a[1],b[0]-a[0])
    return [math.log1p(1000*u['reference_km']),len(u['end_intersections']),math.cos(2*angle),math.sin(2*angle),float(any(t.get('oneway') in ('yes','-1') for t in refs)),float(h in ('primary','secondary')),float(h in ('pedestrian','living_street'))]

def validate_estimators(units,axes,segments,events,periods):
    ids=sorted(k for k,u in units.items() if u['type']=='corridor' and u['denominator_valid'] and u['reference_km']>0)
    centers={k:axes[k].interpolate(.5,normalized=True) for k in ids};folds={k:fold_id(centers[k].x,centers[k].y) for k in ids};features={k:feature(units[k],axes,segments) for k in ids}
    labels=Counter((e['year'],e['unit'],g) for e in events if e['state']=='corridor' for g in GROUPS if e[g])
    predictions=[];split_rows=[]
    for fold in range(5):
        test=[k for k in ids if folds[k]==fold];testgeom=unary_union([axes[k] for k in test])
        train=[k for k in ids if folds[k]!=fold and axes[k].distance(testgeom)>=100]
        assert not set(train)&set(test)
        assert all(axes[k].distance(testgeom)>=100 for k in train)
        split_rows.extend(dict(fold=fold,unit=k,role='test' if k in test else 'train' if k in train else 'purged',reference_km=units[k]['reference_km'],centroid_x=centers[k].x,centroid_y=centers[k].y) for k in ids)
        if not train:continue
        x=np.array([features[k] for k in train]);mean=x.mean(axis=0);scale=x.std(axis=0);scale[scale<1e-9]=1
        z=(x-mean)/scale
        for uid in test:
            distances=np.linalg.norm(z-(np.array(features[uid])-mean)/scale,axis=1);neighbors=[train[int(i)] for i in np.argsort(distances,kind='stable')[:5]]
            cell=hexcell(centers[uid].x,centers[uid].y);local=[]
            for k in train:
                c=hexcell(centers[k].x,centers[k].y);dq,dr=c[0]-cell[0],c[1]-cell[1]
                if max(abs(dq),abs(dr),abs(-dq-dr))<=1:local.append(k)
            for period,years in periods.items():
                for group in GROUPS:
                    actual=sum(labels[y,uid,group] for y in years);length=units[uid]['reference_km']
                    for method,known in [('zone',train),('comparable_osm',neighbors),('hex_local',local)]:
                        estimate=None
                        if known:
                            rate=sum(labels[y,k,group] for k in known for y in years)/sum(units[k]['reference_km'] for k in known)/len(years)
                            estimate=rate*length*len(years)
                        predictions.append(dict(period=period,group=group,method=method,fold=fold,unit=uid,actual_confirmed_count=actual,predicted_confirmed_count=estimate,reference_km=length,years=len(years),training_corridors=len(known)))
    scores=[]
    for period in periods:
        for group in GROUPS:
            rows=[p for p in predictions if p['period']==period and p['group']==group]
            common={p['unit'] for p in rows if p['method']=='hex_local' and p['predicted_confirmed_count'] is not None}
            for scope in ('available','common_to_all_methods'):
                for method in ('zone','comparable_osm','hex_local'):
                    allrows=[p for p in rows if p['method']==method];valid=[p for p in allrows if p['predicted_confirmed_count'] is not None and (scope=='available' or p['unit'] in common)]
                    err=[abs(p['predicted_confirmed_count']-p['actual_confirmed_count']) for p in valid]
                    scores.append(dict(period=period,group=group,method=method,comparison_scope=scope,test_corridors=len(allrows),scored_corridors=len(valid),prediction_coverage=len(valid)/(len(allrows) or 1),
                                       mae_confirmed_count=float(np.mean(err)) if err else None,
                                       length_weighted_mae_rate=sum(err)/sum(p['reference_km']*p['years'] for p in valid) if err else None,
                                       observed_confirmed_events=sum(p['actual_confirmed_count'] for p in valid)))
    return predictions,scores,split_rows


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--raw-data',type=Path,default=os.environ.get('BCN_RAW_DATA'));ap.add_argument('--output',type=Path,default=ROOT/'outputs/historical-spatial-evaluation');args=ap.parse_args()
    if args.raw_data is None:ap.error('--raw-data or BCN_RAW_DATA required')
    out=args.output.resolve()
    if not out.is_relative_to(ROOT):raise ValueError('Output must remain within experiment')
    if (out/'SUCCESS.json').exists():
        meta=read(out/'SUCCESS.json')
        if meta['script_sha256']!=digest(__file__):raise ValueError('Sealed output has different diagnostic code')
        for p,h in meta['inputs'].items():assert digest(p)==h,p
        for p,h in meta['outputs'].items():assert digest(out/p)==h,p
        print('Verified sealed diagnostic; no recalculation');return
    out.mkdir(parents=True,exist_ok=True);base=ROOT/'outputs/sant-antoni-installation-correspondence/support'
    protected=[*ROOT.joinpath('outputs/sant-antoni-observed-pareto').rglob('*')];protected=[p for p in protected if p.is_file()]
    originals=[p for p in args.raw_data.glob('*accidents*.csv')];files=originals+protected+[base/n for n in ('units.geojson','axes.geojson','segments.geojson','relations.json','indicators.json')]
    before={str(p):digest(p) for p in files}
    units={f['properties']['id']:dict(f['properties'],g=transform(M,shape(f['geometry']))) for f in read(base/'units.geojson')['features']}
    axes={f['properties']['unit']:transform(M,shape(f['geometry'])) for f in read(base/'axes.geojson')['features']};segments={f['properties']['id']:dict(f['properties'],g=transform(M,shape(f['geometry']))) for f in read(base/'segments.geojson')['features']}
    ds=read(ROOT/'outputs/sant-antoni-territorial-network/support/domain.geojson')['features'];core=transform(M,shape(next(f['geometry'] for f in ds if f['properties']['kind']=='neighborhood')));domain=transform(M,shape(next(f['geometry'] for f in ds if f['properties']['kind']=='territory_with_margin')))
    if (out/'diagnostic_event_view.json').exists() and (out/'historical_counts.csv').exists():
        quality=read(out/'data_quality.json')
        for q in quality:
            if 'sha256' in q:assert digest(args.raw_data/f"{q['year']}_accidents_{q['table']}_gu_bcn.csv")==q['sha256'],'Cannot resume changed originals'
        records=read(out/'diagnostic_event_view.json')
        with (out/'historical_counts.csv').open(encoding='utf-8-sig',newline='') as f:counts=list(csv.DictReader(f))
        for c in counts:
            for key in ('year','reported_candidate_lower','reported_candidate_upper','trusted_unique_location'):c[key]=int(c[key]) if c[key]!='' else None
    else:records,counts,quality,inputs=inspect_history(args.raw_data,core,domain,units,axes,segments,out)
    existing=read(ROOT/'outputs/sant-antoni-accident-participation/events_enriched.json');official={e['event_id']:e for e in existing}
    current=[e for e in records if e['year'] in (2024,2025)];assert {e['event_id'] for e in current}==set(official)
    differences=[e['event_id'] for e in current if any(e[g]!=official[e['event_id']]['participation'][g] for g in GROUPS) or e['unit']!=official[e['event_id']]['spatial_assignment']['unit'] or e['state']!=official[e['event_id']]['spatial_assignment']['state']]
    if differences:raise ValueError('Current reference mismatch; investigate before validation: '+str(differences[:5]))
    uncertain=[e for e in existing if e['spatial_assignment']['state']=='uncertain'];only_j=[e for e in uncertain if len(e['spatial_assignment']['candidates'])>1 and all(units[u]['type']=='intersection' for u in e['spatial_assignment']['candidates'])]
    geometry=geometry_check(units,axes,segments);geometry.update(intersection_category_only_resolvable=len(only_j),unique_intersection_identity_resolved=0,current_reference_regression_differences=len(differences))
    write(out/'geometry_diagnostic.json',geometry)
    periods={'usable_four_years':[2021,2023,2024,2025],'reference_two_years':[2024,2025],**{str(y):[y] for y in (2021,2023,2024,2025)}}
    predictions,scores,splits=validate_estimators(units,axes,segments,records,periods);csv_write(out/'validation_predictions.csv',predictions);csv_write(out/'validation_scores.csv',scores);csv_write(out/'spatial_folds.csv',splits)
    summary=dict(geometry=geometry,event_state_counts={str(y):dict(Counter(e['state'] for e in records if e['year']==y)) for y in range(2021,2026)},validation=scores,reference_unchanged=True)
    write(out/'summary.json',summary);report(out,counts,geometry,scores,summary)
    for p,h in before.items():assert digest(p)==h,'Protected input changed: '+p
    inputs={**before,**{str(p):digest(p) for p in [ROOT/'outputs/sant-antoni-territorial-network/support/domain.geojson',ROOT/'outputs/sant-antoni-accident-participation/events_enriched.json']}}
    write(out/'SUCCESS.json',dict(script_sha256=digest(__file__),inputs=inputs,outputs={str(p.relative_to(out)):digest(p) for p in out.iterdir() if p.is_file()}))
    print('COMPLETE',out)

def report(out,counts,geom,scores,summary):
    lines=['|Año|Total núcleo (localización única)|Motorizado|Ciclista|Peatonal|Total territorial (localización única)|','|---|---:|---:|---:|---:|---:|']
    by={(r['year'],r['scope'],r['group']):r for r in counts}
    def val(y,s,g):
        r=by[y,s,g]
        return str(r['trusted_unique_location']) if y!=2022 else f"{r['reported_candidate_lower']}–{r['reported_candidate_upper']}*"
    for y in range(2021,2026):lines.append('|'+str(y)+'|'+ '|'.join([val(y,'core_sant_antoni',g) for g in ('all',*GROUPS)]+[val(y,'territory_ecopol','all')])+'|')
    table=['|Periodo|Grupo|Método|Corredores evaluados (soporte común)|MAE recuento confirmado|Error absoluto ponderado por longitud (eventos/km/año)|','|---|---|---|---:|---:|---:|']
    for r in scores:
        if r['period']=='usable_four_years' and r['comparison_scope']=='common_to_all_methods':table.append(f"|{r['period']}|{r['group']}|{r['method']}|{r['scored_corridors']}|{r['mae_confirmed_count']:.4f}|{r['length_weighted_mae_rate']:.4f}|")
    text='''# Evaluación histórica y espacial, sin adopción de alternativas

'''+ '\n'.join(lines)+'''

*2022: envolvente de pertenencia bajo las coordenadas publicadas contradictorias; NO intervalo estadístico ni recuento geográfico verdadero. No utilizable en validación espacial. Grupos superpuestos; no sumar. Ámbito territorial incluye núcleo, origen Ecopol y margen existente; no equivale al barrio.

**Recomendación:** evaluar la ampliación2021/2023 como vista derivada provisional, manteniendo2024–2025 y el Pareto intactos. Excluir2022 de análisis espacial hasta resolver CRS y desacuerdos de origen. Las27 filas2023 se corrigen solo en memoria por el patrón de exportación previamente documentado; fuentes y líneas en derived_2023_repairs.json. Categorías anteriores/posteriores2024 se armonizan para participación, no para víctimas/severidad/profesión. Inventario de desconocidos, meses, duplicados y columnas en data_quality.json/category_inventory.csv/schema_*.json; no se prueba estabilidad del registro ni del subregistro con estos descriptivos.

## Geometría y multigrafo

'''+json.dumps(geom,ensure_ascii=False,indent=2)+'''

La prueba de rectángulos solo sustituye EN MEMORIA la forma J (semilado10m, orientación del eje incidente más largo); corredores originales quedan intactos para esa prueba J-J. No es la propuesta B completa ni una calibración de superficies físicas. B necesita identidad de complejos, anchuras y estratos: no basta cambiar círculos por cuadrados. Una regla exclusiva de vecino al eje impondría unicidad por construcción sin validar ubicación real. No se adopta.

La inspección multigrafo compara multiplicidad de referencias físicas por arista dentro del mismo nombre/firma con su proyección simple. No reconstruye OSRM ni prueba que cada referencia repetida sea una alternativa operativa. Preservar paralelas puede ser útil; no resuelve por sí solo identidad de calle ni permisos.

U2 ya separa corredor/intersección/incierto/no asignable. Los40 inciertos con candidatos soloJ permiten conocer categoría, no cuál cruce: cero identidades concretas nuevas confirmadas y cero eventos nuevos atribuibles a rutas por esa sola separación.

## Validación espacial de estimadores

'''+ '\n'.join(table)+'''

Objetivo de validación: recuentos de accidentes CONFIRMADOS por corredor y grupo, no la totalidad real ni riesgo individual. Se incluyen corredores válidos con cero eventos confirmados, que no significa ausencia de peligro. 2022 excluido; cuatro años utilizables provisionalmente2021/2023/2024/2025, con controles separados por año y referencia2024–25. No se adopta la ampliación como nueva base oficial.

Cinco folds por bloques cuadrados de300m en EPSG25831 con hash fijo de celda; cada corredor y TODOS sus años pertenecen al mismo fold. Se purgan del entrenamiento ejes a menos de100m de cualquier eje test; split completo en spatial_folds.csv, sin aleatoriedad ni ajuste por resultados. Estas distancias son parámetros de evaluación, NO ventanas de intersección. Variables y normalización de comparables solo OSM/train: log longitud, número de extremos J, orientación, sentido único y clase de vía. k=5 fijado sin tuning. Baseline zonal=sum N_train/(años·sum km_train); comparables usan igual cociente en5 vecinos normalizados con media/desviación TRAIN. Hex auxiliar de lado150m, celda por centroide y vecindad de un anillo; promedia solo corredores train. No asigna eventos a una calle por pertenecer al hexágono. Longitudes/cuentas del corredor completo se asocian a su celda de centroide, no se interpretan como recuentos geográficos exactos del hexágono.

validation_scores.csv distingue soporte disponible y soporte común a los tres métodos, coverage explícita y errores por año/grupo. No declarar un método mejor comparando subconjuntos diferentes; sensibilidad de tamaños/buffer y validación externa siguen pendientes. Usar el mismo periodo para etiquetas agregadas no filtra datos test al train: la separación es de corredores completos con purga. La transferencia temporal de la red OSM actual a2021 es una limitación: no hay red histórica por año. La validación contra asignaciones confirmadas y selección de corredores válidos no acredita representatividad de tramos desconocidos ni exactitud de las propias asignaciones.

Predicciones solo para corredores ocultados conocidos; no se rellena ningún tramo desconocido ni se modifica un indicador de las153 soluciones. Ninguna alternativa geométrica o imputación se adopta automáticamente. Costes, rutas, asignaciones oficiales y Pareto conservan sus archivos y hashes.

## Reproducción

Desde experiment/, con el intérprete base existente y dependencias locales:
`python -B src/historical_geometry_diagnostic.py --raw-data <directorio-originales> --output outputs/historical-spatial-evaluation`

También admite BCN_RAW_DATA. SUCCESS.json registra hashes originales, resultados Pareto y soporte; una salida sellada se verifica sin recalcular. No usar este script para sustituir U2 o ejecutar un nuevo Pareto.
'''
    (out/'README.md').write_text(text,encoding='utf-8')

if __name__=='__main__':main()
