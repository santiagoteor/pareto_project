"""Canonical scoped logistics and historical-support experiment."""
import argparse,contextlib,hashlib,json,os,shutil,subprocess,sys,traceback
from pathlib import Path
from isolation import install_guard,snapshot,differences,sha

def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,v):Path(p).write_text(json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')

def compare(a,b,path='root',tolerance=1e-8):
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):
        return [] if abs(a-b)<=tolerance else [dict(path=path,reference=a,actual=b)]
    if type(a)!=type(b):return [dict(path=path,reference=a,actual=b)]
    if isinstance(a,dict):
        result=[]
        for k in sorted(set(a)|set(b)):
            result+=compare(a.get(k),b.get(k),path+'.'+k,tolerance)
        return result
    if isinstance(a,list):
        if len(a)!=len(b):return [dict(path=path,reference_length=len(a),actual_length=len(b))]
        return sum((compare(x,y,path+f'[{i}]',tolerance) for i,(x,y) in enumerate(zip(a,b))),[])
    return [] if a==b else [dict(path=path,reference=a,actual=b)]

def evaluate_saved(run,support,history):
    from spatial import HistoricalEvaluator
    evaluator=HistoricalEvaluator(support,history);rows=[];summaries=[];route_ledgers={}
    for s in read(run/'baseline/solutions.json'):
        detail=read(run/'baseline'/(s['id']+'.json'));ledgers=[]
        for i,r in enumerate(detail['routes']):
            body=read(run/'baseline'/r['raw_file']);ledgers.append(evaluator.geometry_ledger(body,s['id']+':'+str(i+1)))
        route_ledgers[s['id']]=ledgers
        combos=sorted({(r['scenario'],r['period']) for r in evaluator.indicators})
        evaluations=[dict(solution=s['id'],**evaluator.evaluate_solution(ledgers,a,b)) for a,b in combos]
        for e in evaluations:assert abs(sum(e['lengths_m'].values())-sum(p['osrm_m'] for ll in ledgers for p in ll))<1e-5
        rows+=evaluations;h=next(e for e in evaluations if e['scenario']=='reference' and e['period']=='2024-2025')
        total=sum(h['lengths_m'].values());coverage=(h['lengths_m'].get('corridor',0)+h['lengths_m'].get('intersection',0))/total
        summaries.append(dict(**{k:v for k,v in s.items() if k not in ('historical','spatial_coverage_fraction')},
                              spatial_coverage_fraction=coverage,historical=h,
                              length_denominator='sum annotated traversal metres, retaining repeated traversals'))
    write(run/'solutions.json',summaries);write(run/'sensitivity.json',rows);write(run/'route_ledgers.json',route_ledgers)
    return summaries

def facilities(root,history,out):
    import csv
    from collections import Counter
    from shapely.geometry import Point,shape
    from shapely.ops import transform
    from spatial import M
    domain=read(history/'e0-run-v1/domain.geojson')['features'];core=shape(domain[0]['geometry']);buffer=shape(domain[1]['geometry'])
    data={};in_core=[]
    for name in ('centros_cc.csv','puntos_b2c.csv'):
        path=root/'data/barcelona'/name
        with path.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
        valid=[]
        for row in rows:
            try:p=Point(float(row['Longitude']),float(row['Latitude']))
            except (ValueError,KeyError):continue
            valid.append((row,p))
        core_rows=[r for r,p in valid if core.covers(p)];buffer_rows=[r for r,p in valid if buffer.covers(p)]
        data[name]=dict(sha256=sha(path),rows=len(rows),coordinate_rows=len(valid),inside_core=len(core_rows),inside_buffer=len(buffer_rows),
            catalog_types=dict(Counter(r.get('Type','distribution_centre') for r,p in valid)),inside_core_records=core_rows,
            capacity_columns=[k for k in rows[0] if any(s in k.lower() for s in ('capaci','hour','hora','mass','volume'))],
            minimum_distance_to_core_m=min((transform(M,p).distance(transform(M,core)) for _,p in valid),default=None))
        in_core+=core_rows
    result=dict(catalogues=data,decision='retain_virtual_common_origin',
        reason='Local facility catalogues do not establish a supplied, available microhub with shipment capacities and operating permissions; PUDO/locker coverage is not microhub capacity.',
        external_scenario_warning='hybrid-lastmile-sim radius and capacity values are simulation assumptions, not documented operating facilities')
    write(out/'facilities.json',result);return result

def financial_boundary(glims,out):
    import csv
    with (glims/'data/cost_parameters.csv').open(encoding='utf-8-sig',newline='') as f:catalog=list(csv.DictReader(f))
    lookup={r['parameter']:r for r in catalog};used=[]
    for prefix in ('conventional_van','cargo_bike','walking'):
        for tail,unit in (('_cost_per_km','EUR/km'),('_labor_cost_per_hour','EUR/hour')):
            row=lookup[prefix+tail];assert row['unit']==unit;used.append(row)
    result=dict(source='GLIMS/data/cost_parameters.csv',sha256=sha(glims/'data/cost_parameters.csv'),
        function='glims.common.cost_utils.calculate_direct_route_operating_cost',used=used,
        includes=['aggregate distance-related variable vehicle cost','travel and stop-service labour'],
        excludes=['preparation labour per GLIMS function','upstream replenishment','warehouse','fixed fleet/infrastructure','customer time','carbon monetisation'],
        commissions='microhub 0.28 EUR/package and PUDO 0.35 EUR/package exist but are not applied: neither operation is present in the common-ready-to-depart scenario',
        duplicate_costs_prevented=['no extra depreciation, maintenance, energy or vehicle CAPEX','no simultaneous per-package and fixed/capex microhub/PUDO charge'],
        scientific_validation='CSV status validated is an internal label, not independent scientific or current-market validation',catalogue=catalog)
    write(out/'economic_boundary.json',result)

def report(root,run,solutions,comparison,facility):
    from figures import Figure
    import html
    figs=run/'figures';figs.mkdir(exist_ok=True)
    old={s['id']:s for s in read(run/'baseline/solutions.json')}
    f=Figure(1280,740,'Sant Antoni: same demand, costs and directed historical support')
    f.text(35,85,'Baseline coverage (grey) and directed U2 coverage (blue); neither is full-route safety',17)
    lines=['|SoluciÃ³n|Tours|km|Minutos totales|EUR|Cobertura antes â†’ ampliada|Lineal parcial inf/sup|Visitas J confirmadas/pendientes|',
           '|---|---:|---:|---:|---:|---:|---|---:|']
    fields=['id','mode','algorithm','tours','distance_km','total_duration_min','cost_eur','spatial_coverage_fraction','maximum_snap_m']
    table='<tr>'+''.join('<th>'+k+'</th>' for k in fields)+'</tr>'
    for i,s in enumerate(solutions):
        y=145+i*85;b=old[s['id']];f.text(30,y,s['id'],19)
        f.rect(235,y-24,600*b['spatial_coverage_fraction'],13,'#bbbbbb');f.rect(235,y-8,600*s['spatial_coverage_fraction'],13,'#3264a8')
        f.text(860,y,f"{b['spatial_coverage_fraction']:.1%} -> {s['spatial_coverage_fraction']:.1%}; {s['cost_eur']:.3f} EUR",17)
        h=s['historical'];bounds='NA' if h['historical_linear_partial_lower'] is None else f"{h['historical_linear_partial_lower']:.4f}/{h['historical_linear_partial_upper']:.4f}"
        lines.append(f"|{s['id']}|{s['tours']}|{s['distance_km']:.3f}|{s['total_duration_min']:.2f}|{s['cost_eur']:.3f}|{b['spatial_coverage_fraction']:.1%} â†’ {s['spatial_coverage_fraction']:.1%}|{bounds}|{h['accepted_visits']}/{h['pending_visits']}|")
        table+='<tr>'+''.join('<td>'+html.escape(str(s[k]))+'</td>' for k in fields)+'</tr>'
    f.text(35,710,'Costs: GLIMS departure-to-return boundary. Historical linear and nodal components remain separate.',17);f.save(figs,'coverage_cost')
    # Cost/time plot separate from historical units.
    g=Figure(1100,640,'Operational cost and total courier time: common 61 packages')
    maxc=max(s['cost_eur'] for s in solutions)
    for i,s in enumerate(solutions):
        y=130+75*i;g.text(30,y,s['id'],19);g.rect(230,y-20,500*s['cost_eur']/maxc,26,'#24845b');g.text(755,y,f"{s['cost_eur']:.3f} EUR / {s['total_duration_min']:.2f} min",17)
    g.save(figs,'cost_time')
    (run/'tables.html').write_text('<meta charset="utf-8"><style>td,th{padding:8px;border:1px solid #ccc}table{border-collapse:collapse}</style><h1>Sant Antoni: common demand</h1><table>'+table+'</table>',encoding='utf-8')
    validation=read(run/'support/validation.json')
    micro='; '.join(f"{k}: {v['inside_core']} en nÃºcleo, {v['inside_buffer']} en dominio" for k,v in facility['catalogues'].items())
    text=f'''# Experimento Sant Antoni consolidado

Se generaron seis soluciones CWS/ILS de GLIMS para la instancia original de ocho clientes y 61 paquetes. ComparaciÃ³n completa de los resÃºmenes y sensibilidad de baseline con common-002: **{len(comparison)} diferencias**, tolerancia absoluta1e-8. No se cambiaron demanda, costes, capacidades, servicio, perfiles ni presupuesto ILS. Las respuestas OSRM/matrices originales se reutilizan; cada pasada repetida sigue contÃ¡ndose como recorrido. No hay optimizaciÃ³n multiobjetivo definitiva.

'''+ '\n'.join(lines)+f'''

La ampliaciÃ³n dirigida aÃ±ade {validation['added_corridors']} corredores: soporte total {validation['corridors']} corredores y {validation['intersections']} intersecciones, dentro del dominio E0 existente. SelecciÃ³n por metros de rutas logÃ­sticas Ãºnicas y puertas de calles nombradas; mÃ¡ximo20 adiciones fijado en configuraciÃ³n antes de consultar accidentes. No depende de costes favorables ni de siniestralidad. No se extrae otro PBF. Los ejes omiten contornos de Ã¡reas; se conservan nodos OSM, firmas literales de nivel y relaciones pendientes. Se reajusta la parte lineal excluyendo nuevas intersecciones; no se conserva artificialmente el denominador anterior cuando cambia el soporte. La equivalencia se prueba en baseline antes de ampliar, no contra indicadores de soporte diferente.

La conservaciÃ³n se comprueba para los935 eventos Ãºnicos de 2024â€“2025 y cada escenario/periodo. Cada evento estÃ¡ en una unidad o en un estado incierto/exterior; los candidatos no son duplicaciones de eventos. La envolvente superior marginal no representa una asignaciÃ³n simultÃ¡nea. Hay nueve escenarios y tres periodos (162 evaluaciones de soluciones). El score completo sigue null: cobertura incompleta y pertenencias pendientes no son peligrosidad cero.

Lineal: densidad de accidentes registrados por km de referencia/aÃ±o integrada sobre longitud recorrida, eventos histÃ³ricos/aÃ±o como descriptor condicionado, no accidentes esperados del tour. Nodal: eventos por intersecciÃ³n y nÃºmero/tipo de visitas separados, sin multiplicarlos ni sumarlos al lineal. support/event_states.json, relations.json y ledgers permiten rastrear incertidumbre. La cobertura ampliada se normaliza por metros anotados OSRM; baseline usa la distancia redondeada de ruta para reproducir common-002. Esa diferencia de denominador se declara y no altera costes ni recorridos.

Costes: llamada directa a calculate_direct_route_operating_cost y catÃ¡logo GLIMS (economic_boundary.json), EUR/km0.25/0.42/0 y EUR/h12. Incluye viaje y servicio5min/parada, excluye preparaciÃ³n, suministro e instalaciones. Tiempo total suma tours, servicio y preparaciÃ³n15/5/5min; no es makespan. No se aÃ±ade depreciaciÃ³n/mantenimiento aparte ni comisiÃ³n de microhub/PUDO a un escenario que no utiliza esas operaciones. El estado validated del catÃ¡logo no acredita validaciÃ³n cientÃ­fica externa.

Factibilidad verificada en paquetes y duraciÃ³n480min/tour, entregas exactamente una vez, capacidades300/60/20. ContinÃºan desconocidos masa, volumen, equipamiento, ventanas y flota disponible. El snapping se conserva por soluciÃ³n; no representa un modelo de acceso al portal. No se afirma equivalencia fÃ­sica del servicio ni superioridad modal en lesiones.

Instalaciones locales: {micro}. Los catÃ¡logos no aportan capacidad operativa/horarios/acceso suficiente para un microhub verificable; no se identifica un punto de recogida como un microhub. Se conserva depÃ³sito virtual comÃºn, no instalaciÃ³n real. El radio simulado de hybrid-lastmile-sim tampoco demuestra capacidad logÃ­stica. No se inventa un escenario econÃ³mico adicional.

## Resumen para el supervisor

Una sola implementaciÃ³n activa con configuraciÃ³n, tests, cachÃ© propia y comando; histÃ³ricos quedan como fuentes congeladas. GLIMS se importa con guardia de escritura que bloquea escrituras fuera de Paper_Vehicles antes de importarlo, bytecode desactivado y temporales locales. Estado y metadatos de ambos repositorios externos antes/despuÃ©s: external_difference.json. Sus cambios preexistentes se conservan. No se copia cÃ³digo externo ni se interpreta una licencia no localizada como permiso de redistribuciÃ³n.

Las pruebas y equivalencia se registran en validation.json/tests.log/comparison.json. Las figuras muestran el aumento de soporte y los costes; no un ranking de seguridad. Fuente, entorno, cÃ³digo y salidas tienen hashes. Para reproducir: README Ãºnico operativo. Reejecutar una salida sellada solo verifica; cambiar parÃ¡metros requiere run_id descriptivo nuevo.

## Tres decisiones cientÃ­ficas pendientes

1. Validar frontera econÃ³mica y equivalencia fÃ­sica del origen comÃºn: paquetes, masa/volumen, equipos, servicio y flota.
2. Revisar el soporte ampliado y resolver pertenencias pendientes con evidencia antes de comparar rutas completas.
3. Determinar la relaciÃ³n cientÃ­fica entre siniestralidad histÃ³rica y lesiones del repartidor; mantener lineal/nodal separados sin coeficiente definitivo.
'''
    (run/'RESULTADOS.md').write_text(text,encoding='utf-8')

def execute(root,cfg,run,external):
    if cfg.get('archived_path_pilot'):
        from archived_path_pilot import execute_pilot
        return execute_pilot(root,cfg,run,external)
    if cfg.get('observed_pareto'):
        from observed_pareto import execute_observed_pareto
        return execute_observed_pareto(root,cfg,run,external)
    if cfg.get('compare_modality_groups'):
        from group_comparisons import execute_groups
        return execute_groups(root,cfg,run,external)
    if cfg.get('context_history'):
        from context_history import execute_context
        return execute_context(root,cfg,run,external)
    if cfg.get('path_diversity'):
        from path_diversity import execute_paths
        return execute_paths(root,cfg,run,external)
    if cfg.get('solution_collection'):
        from solution_collection import execute_collection
        return execute_collection(root,cfg,run,external)
    if cfg.get('enrich_accident_attributes'):
        from accident_attributes import execute_attributes
        return execute_attributes(root,cfg,run,external)
    if cfg.get('validate_indexed_glims'):
        from index_experiment import execute_adapter_validation
        return execute_adapter_validation(root,cfg,run,external)
    if cfg.get('build_osrm_index'):
        from index_experiment import execute_index
        return execute_index(root,cfg,run,external)
    if cfg.get('refine_correspondence'):
        from correspondence import execute_correspondence
        return execute_correspondence(root,cfg,run,external)
    if cfg.get('territorial_network'):
        from territory import execute_territory
        return execute_territory(root,cfg,run,external)
    if cfg.get('origin_record'):
        from origin import execute_origin
        return execute_origin(root,cfg,run,external)
    from logistics import main as logistics_main
    from support import extend_support
    history=Path(cfg['history_root']);reference=Path(cfg['reference_run']);spatial=Path(cfg['spatial_run'])
    base=run/'baseline';base.mkdir(exist_ok=True)
    for folder in ('cache','raw'):
        (base/folder).mkdir(exist_ok=True)
        for p in (reference/folder).iterdir():
            if p.is_file() and not (base/folder/p.name).exists():shutil.copy2(p,base/folder/p.name)
    write(base/'execution.json',dict(config=cfg,glims_root=str(external['GLIMS_ROOT'])))
    with (run/'logistics.log').open('w',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):logistics_main(base)
    assert not read(base/'failures.json'),'Some logistics solutions failed'
    assert len(read(base/'solutions.json'))==6
    baseline_diffs=compare(read(reference/'solutions.json'),read(base/'solutions.json'))
    sensitivity_diffs=compare(read(reference/'sensitivity.json'),read(base/'sensitivity.json'))
    comparison=baseline_diffs+sensitivity_diffs;write(run/'comparison.json',dict(tolerance=1e-8,differences=comparison))
    if comparison:raise AssertionError('Regression differs from common-002; inspect comparison.json before support expansion')
    print('common-002 equivalence passed; extending support',flush=True)
    extend_support(spatial,history,base,run/'support',cfg['extend_max_corridors'])
    solutions=evaluate_saved(run,run/'support',history)
    f=facilities(external['GLIMS_ROOT'],history,run);financial_boundary(external['GLIMS_ROOT'],run)
    report(root,run,solutions,comparison,f)
    inputs=dict(read(base/'inputs_sha256.json'))
    for p in [Path(cfg['instance_source']),history/'e0-run-v1/assignments.json',history/'reproducible-pilot-v1/config.json',
              external['GLIMS_ROOT']/'data/barcelona/centros_cc.csv',external['GLIMS_ROOT']/'data/barcelona/puntos_b2c.csv']:
        inputs[str(p)]=sha(p)
    for name,h in read(spatial/'SUCCESS.json')['outputs'].items():inputs[str(spatial/name)]=h
    for name,h in read(reference/'SUCCESS.json')['outputs'].items():inputs[str(reference/name)]=h
    write(run/'inputs_sha256.json',inputs)
    return dict(status='complete',solutions=6,sensitivity_rows=len(read(run/'sensitivity.json')),regression_differences=len(comparison))

def main():
    p=argparse.ArgumentParser();p.add_argument('stage');p.add_argument('--root',type=Path,required=True);p.add_argument('--config',type=Path,required=True);p.add_argument('--orchestrator');a=p.parse_args()
    root=a.root.resolve();install_guard(root.parents[2]);cfg=read(a.config);run=root/'outputs'/cfg['run_id']
    external={k:Path(os.environ[k]).resolve() for k in cfg['external_roots']}
    for key in ('history_root','spatial_run','reference_run','instance_source'):cfg[key]=str((root/cfg[key]).resolve())
    files=[*sorted((root/'src').glob('*.py')),*sorted((root/'tests').glob('*.py')),root/'run.py',a.config]
    code={str(p.relative_to(root)):sha(p) for p in files}
    fingerprint=hashlib.sha256(json.dumps(code,sort_keys=True).encode()).hexdigest()
    done=run/'SUCCESS.json'
    if done.exists():
        result=read(done)
        if a.stage!='verify':assert result['fingerprint']==fingerprint,'Use a new descriptive run_id for changed source/config'
        for path,h in result['outputs'].items():assert sha(run/path)==h,'Changed output: '+path
        for path,h in read(run/'inputs_sha256.json').items():assert sha(path)==h,'Changed input: '+path
        print('Completed canonical experiment verified; no HTTP/planning repeated:',run);return
    if a.stage=='verify':raise RuntimeError('No completed run to verify')
    before={k:snapshot(v) for k,v in external.items()};write(run/'external_before.json',before)
    result=None
    try:
        env={**os.environ,'PYTHONPATH':str(root/'src')}
        with (run/'tests.log').open('w',encoding='utf-8') as log:
            subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(root/'tests'),'-p',cfg.get('test_pattern','test*.py'),'-v'],env=env,cwd=root,stdout=log,stderr=subprocess.STDOUT,check=True)
        if a.stage=='test':print('Canonical tests passed');return
        write(run/'execution.json',dict(config=cfg,code=code,worker=sys.executable,orchestrator=a.orchestrator))
        result=execute(root,cfg,run,external)
    finally:
        after={k:snapshot(v) for k,v in external.items()};write(run/'external_after.json',after)
        delta={k:differences(before[k],after[k]) for k in external};write(run/'external_difference.json',delta)
        if any(delta.values()):raise RuntimeError('External repository differences detected; not reverted: external_difference.json')
    if result:
        write(run/'validation.json',dict(**result,external_differences=delta,write_guard='all writes outside Paper_Vehicles blocked; bytecode disabled; project-local temp/cache'))
        outputs={str(p.relative_to(run)):sha(p) for p in sorted(run.rglob('*')) if p.is_file() and p!=done}
        write(done,dict(fingerprint=fingerprint,status=result['status'],outputs=outputs));print('COMPLETE',run)

if __name__=='__main__':main()
