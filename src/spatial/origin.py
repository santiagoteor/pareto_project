"""Documented-origin scenario; no assertion of actual facility availability."""
import contextlib,copy,csv,json,shutil,sys
from pathlib import Path

def original_record(glims,setting):
    path=Path(glims)/setting['source']
    with path.open(encoding='utf-8-sig',newline='') as f:
        found=[r for r in csv.DictReader(f) if r['ID']==str(setting['id'])]
    if len(found)!=1:raise ValueError('Origin must have exactly one original ID')
    row=found[0]
    if row['Type']!='Microhub':raise ValueError('Origin is not classified Microhub')
    return row

def replace_origin(instance,glims,setting):
    row=original_record(glims,setting);result=copy.deepcopy(instance)
    result['depot']=dict(lon=float(row['Longitude']),lat=float(row['Latitude']),id=row['ID'],name=row['Company']+' — '+row['Location'],
        status='documented_location_conditioned_simulation',source=setting['source'],
        operational_availability=None,facility_capacity_packages=None)
    assert result['clients']==instance['clients']
    return result

def execute_origin(root,cfg,run,external):
    from workflow import read,write,evaluate_saved,financial_boundary,compare
    from isolation import sha
    from logistics import main as logistics_main
    glims=external['GLIMS_ROOT'];sys.path.insert(0,str(glims))
    from glims.simulation.microhub_coverage import calculate_microhub_demand_coverage
    from glims.simulation.m3_eligibility import _distances
    from glims.common.cost_utils import calculate_additional_costs,load_cost_parameters
    import pandas as pd
    from figures import Figure
    import html
    reference=(root/cfg['comparison_baseline']).resolve()
    # Verify actual old artifacts, without rewriting their immutable manifests.
    for name,h in read(reference/'SUCCESS.json')['outputs'].items():assert sha(reference/name)==h
    base=run/'baseline';base.mkdir(exist_ok=True)
    write(base/'execution.json',dict(config=cfg,glims_root=str(glims)))
    with (run/'logistics.log').open('w',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):logistics_main(base)
    if read(base/'failures.json'):raise RuntimeError('Incomplete origin experiment; inspect failures.json')
    assert len(read(base/'solutions.json'))==6
    instance=read(base/'instance.json');old_instance=read(reference/'baseline/instance.json')
    assert instance['clients']==old_instance['clients'] and instance['total_packages']==old_instance['total_packages']==61
    # Fixed previously validated support, not a new extraction or expansion.
    support=run/'support';support.mkdir(exist_ok=True)
    for name in ('units.geojson','relations.json','indicators.json'):
        shutil.copy2(reference/'support'/name,support/name)
    solutions=evaluate_saved(run,support,Path(cfg['history_root']))
    row=original_record(glims,cfg['origin_record']);customers=pd.DataFrame(instance['clients'])
    facility=pd.DataFrame([dict(Latitude=float(row['Latitude']),Longitude=float(row['Longitude']))])
    radius=cfg['coverage_radius_m'];coverage=calculate_microhub_demand_coverage(customers,facility,radius)
    ds=_distances(customers,facility)[:,0]
    by_customer=[dict(customer_id=str(r.customer_id),packages=float(r.Demand),haversine_m=float(d),within_radius=bool(d<=radius)) for (_,r),d in zip(customers.iterrows(),ds)]
    radius_source=glims/'configs/experiments/barcelona_eixample_ils.json'
    assert read(radius_source)['microhub_coverage_radius_m']==radius
    verification=dict(original_record=row,coordinates_used=instance['depot'],rounded_user_coordinates_match=
        round(float(row['Latitude']),6)==41.387860 and round(float(row['Longitude']),6)==2.154321,
        coverage=coverage,customers=by_customer,radius_source=str(radius_source),
        radius_interpretation='3000m Haversine simulation parameter, not road length, route limit or documented Ecopol service guarantee; diagnostic helper reports enforced=False, while M3 eligibility can enforce it in the complete M3 chain',
        demand_unchanged=True,availability=None,facility_capacity=None,conditional_assumption='61 packages ready at this location, unknown actual availability/capacity; no claim of real operations')
    write(run/'origin_verification.json',verification)
    costs=load_cost_parameters(glims/'data/cost_parameters.csv');old={s['id']:s for s in read(reference/'solutions.json')};comparison=[]
    for s in solutions:
        additional=calculate_additional_costs(package_count=61,route_count=s['tours'],used_facility_count=1,
            co2_kg=0,customer_travel_min=0,facility_commission_per_package=costs['microhub_commission_per_package'])
        # Catalogue scenario sensitivity; not an Ecopol quoted price or mandatory fee.
        s['generic_microhub_fee_eur']=additional['facility_service_cost']
        s['cost_with_generic_microhub_fee_eur']=s['cost_eur']+additional['facility_service_cost']
        s['microhub_fee_status']='conditional generic GLIMS tariff, not documented Ecopol price; once per parcel across all tours'
        b=old[s['id']];comparison.append(dict(solution=s['id'],route_cost_delta_eur=s['cost_eur']-b['cost_eur'],
            distance_delta_km=s['distance_km']-b['distance_km'],duration_delta_min=s['total_duration_min']-b['total_duration_min'],
            baseline_coverage=b['spatial_coverage_fraction'],new_coverage=s['spatial_coverage_fraction']))
    write(run/'solutions.json',solutions);write(run/'comparison.json',comparison);financial_boundary(glims,run)
    boundary=read(run/'economic_boundary.json');boundary['origin_scenario_fee_sensitivity']=dict(function='calculate_additional_costs',
        parameter='microhub_commission_per_package',value_eur_per_package=costs['microhub_commission_per_package'],total_eur=61*costs['microhub_commission_per_package'],
        status='generic GLIMS assumption only; departure-only cost remains separately comparable',
        excluded=['PUDO fee: walking delivery is not customer collection','fixed microhub/capex: already excluded in catalogue','upstream replenishment unknown'])
    write(run/'economic_boundary.json',boundary)
    lines=['|Modalidad/algoritmo|Tours|km|min totales|EUR ruta|EUR con comisión genérica|Cobertura U2|',
           '|---|---:|---:|---:|---:|---:|---:|']
    fig=Figure(1280,690,'Ecopol location: conditioned common-demand simulation')
    fig.text(30,85,'Route costs use GLIMS; generic hub fee shown separately, not an Ecopol tariff',18)
    table='<tr><th>Solución</th><th>km</th><th>min totales</th><th>EUR ruta</th><th>EUR con fee genérico</th><th>Cobertura U2</th></tr>'
    for i,s in enumerate(solutions):
        y=145+78*i;fig.text(30,y,s['id'],20);fig.rect(235,y-21,500*s['cost_eur']/max(x['cost_eur'] for x in solutions),25,'#3264a8')
        fig.text(765,y,f"{s['cost_eur']:.3f} EUR; {s['spatial_coverage_fraction']:.1%} U2",18)
        lines.append(f"|{s['id']}|{s['tours']}|{s['distance_km']:.3f}|{s['total_duration_min']:.2f}|{s['cost_eur']:.3f}|{s['cost_with_generic_microhub_fee_eur']:.3f}|{s['spatial_coverage_fraction']:.1%}|")
        table+='<tr>'+''.join('<td>'+html.escape(str(s[k]))+'</td>' for k in ('id','distance_km','total_duration_min','cost_eur','cost_with_generic_microhub_fee_eur','spatial_coverage_fraction'))+'</tr>'
    figs=run/'figures';figs.mkdir(exist_ok=True);fig.save(figs,'ecopol_comparison')
    (run/'tables.html').write_text('<meta charset="utf-8"><h1>Ecopol: simulación condicionada</h1><table border="1">'+table+'</table>',encoding='utf-8')
    text=f'''# Sant Antoni desde Ecopol — simulación condicionada

El registro original ID2353 en records_classified.csv clasifica Ecopol / Mercat del Ninot como Microhub, Carrer de Mallorca133. Coordenadas exactas utilizadas: latitud{row['Latitude']}, longitud{row['Longitude']}; coinciden con las facilitadas al redondear a seis decimales. Import_Source=Manual validation; Import_Classification=Validated microhub. Son metadatos de clasificación local, no evidencia de capacidad o disponibilidad operativa. ID2352 Vanapedal no se utiliza como origen alternativo ni se realiza búsqueda general.

El radio3km procede del parámetro microhub_coverage_radius_m de la configuración barcelona_eixample_ils.json y del valor por defecto de experiment_config.py y microhub_coverage.py. Se calcula Haversine (radio terrestre6371008.8m): no es distancia OSRM ni máxima longitud del tour. La función diagnóstica declara enforced=False; la cadena M3 completa puede exigir elegibilidad radial. No se encontró aquí una fuente científica o compromiso comercial de Ecopol que justifique3km como cobertura real. Es un supuesto del simulador existente. Clientes dentro del radio: {coverage['microhub_customers_covered']}/8; paquetes{coverage['microhub_packages_covered']:g}/61; distancias individuales en origin_verification.json.

'''+ '\n'.join(lines)+'''

Se generaron CWS e ILS para las tres modalidades, sin modificar los ocho clientes,61 paquetes ni el baseline virtual. Entregas exactamente una vez; capacidad por tour300/60/20 paquetes; servicio5min/parada; preparación15/5/5min; duración480min/tour; tiempos de viaje de OSRM. Factibilidad únicamente bajo estas restricciones de GLIMS. No se inventa capacidad del microhub ni flota, horarios, permisos, masa/volumen o disponibilidad de personal/equipos. Se supone condicionalmente mercancía preparada en este origen. Los tours no implican que los cuatro repartidores u otros recursos existan realmente. El código genérico no reproduce toda la cadena M3/M4.

Coste de ruta: función calculate_direct_route_operating_cost y catálogo cost_parameters.csv, EUR/km0.25/0.42/0 y EUR/h12, viaje y servicio incluidos; preparación y suministro excluidos. La sensibilidad añade una vez61×0.28=17.08EUR mediante calculate_additional_costs para todas las modalidades bajo idéntica operación hipotética de microhub. No es una tarifa documentada de Ecopol ni se incorpora de forma oculta al coste comparable con baseline. No se añade fee PUDO0.35 a reparto a pie, ni costes fijos, depreciación o mantenimiento duplicados. economic_boundary.json registra inclusiones y exclusiones; validated no es validación científica externa.

La evaluación histórica conserva el mismo soporte40 corredores/37 intersecciones del baseline consolidado: no se amplía ni se descargan datos. Ecopol está fuera del núcleo y la ruta de acceso puede salir del dominio; esos tramos permanecen sin información. Las componentes lineal y nodal, visitas y estados inciertos se exportan por separado, con162 evaluaciones de sensibilidad y ledger por pasada. El score completo sigue null; menor cobertura no equivale a menor peligrosidad. No se compara probabilidad individual de lesión.

comparison.json muestra diferencias respecto al origen virtual: son efectos de cambiar origen, no fallos de reproducción con datos idénticos. El baseline y sus manifiestos se verifican en lectura. tests.log, validation.json, inputs_sha256.json, http_manifest en baseline y manifiestos de salida documentan ejecución. external_difference.json comprueba ambos proyectos externos antes/después; no se modifican.

Reproducción: run.py all --config config/ecopol.json desde experiment con las variables de entorno del README. Esta es una configuración del mismo código, no otra versión ni implementación. Las restricciones operativas desconocidas siguen pendientes antes de representar una operación real de Ecopol.
'''
    (run/'RESULTADOS.md').write_text(text,encoding='utf-8')
    inputs=read(base/'inputs_sha256.json')
    paths=[Path(cfg['instance_source']),glims/cfg['origin_record']['source'],radius_source,
        glims/'glims/simulation/microhub_coverage.py',glims/'glims/simulation/m3_eligibility.py',glims/'glims/simulation/experiment_config.py']
    for path in paths:inputs[str(path)]=sha(path)
    for name,h in read(reference/'SUCCESS.json')['outputs'].items():inputs[str(reference/name)]=h
    write(run/'inputs_sha256.json',inputs)
    return dict(status='complete_conditioned_simulation',solutions=6,sensitivity_rows=len(read(run/'sensitivity.json')),
        demand_unchanged=True,radial_coverage=coverage,actual_facility_capacity=None,actual_availability=None)
