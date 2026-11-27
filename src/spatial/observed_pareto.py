"""Finite-set scalarization of approved exploratory PARTIAL descriptors only.

Does not relax dominance.py's guards for complete scientific risk comparisons.
"""
import csv,hashlib,io,json,math
from pathlib import Path
from collections import Counter
from group_comparisons import MODE_GROUP
from support import read,write
from isolation import sha

LABEL='Frente exploratorio condicionado al soporte espacial observado'
SCENARIOS=('observed','exclude_new_unknown_levels','exclude_all_context_unknown_levels')


def dominates(a,b,tol=(1e-9,1e-9)):
    return all(x<=y+t for x,y,t in zip(a,b,tol)) and any(x<y-t for x,y,t in zip(a,b,tol))


def nondominated(points,tol=(1e-9,1e-9)):
    return {p['id'] for p in points if not any(dominates((q['cost'],q['proxy']),(p['cost'],p['proxy']),tol) for q in points)}


def normalize(values,tolerance):
    lo,hi=min(values),max(values)
    return ([0.]*len(values) if hi-lo<=tolerance else [(v-lo)/(hi-lo) for v in values]),dict(min=lo,max=hi,range=hi-lo,zero_range=hi-lo<=tolerance)


def weighted_winners(points,weight,score_tolerance=1e-12):
    if not 0<=weight<=1:raise ValueError('Weight outside [0,1]')
    scores={p['id']:weight*p['normalized_cost']+(1-weight)*p['normalized_proxy'] for p in points}
    best=min(scores.values())
    return {key for key,value in scores.items() if value<=best+score_tolerance}


def weight_intervals(points,score_tolerance=1e-12):
    """Feasible lambda intervals for every line on the lower envelope, with ties."""
    intervals={}
    for p in points:
        lo,hi=0.,1.;ok=True
        for q in points:
            a=(p['normalized_cost']-p['normalized_proxy'])-(q['normalized_cost']-q['normalized_proxy'])
            b=q['normalized_proxy']-p['normalized_proxy']+score_tolerance
            if a==0:
                if b<0:ok=False;break
            elif a>0:hi=min(hi,b/a)
            else:lo=max(lo,b/a)
        if ok and lo<=hi and hi>=0 and lo<=1:intervals[p['id']]=(max(0.,lo),min(1.,hi))
    return intervals


def epsilon_winners(points,epsilon,cost_tolerance=1e-9,proxy_tolerance=1e-9):
    feasible=[p for p in points if p['proxy']<=epsilon+proxy_tolerance]
    if not feasible:return set()
    best=min(p['cost'] for p in feasible)
    return {p['id'] for p in feasible if p['cost']<=best+cost_tolerance}


def analyze(points,options):
    if not points:raise ValueError('Empty finite set')
    if len({p['id'] for p in points})!=len(points):raise ValueError('Duplicate solution identity')
    points=[dict(p) for p in sorted(points,key=lambda p:p['id'])]
    for p in points:
        if not all(isinstance(p[k],(int,float)) and math.isfinite(p[k]) for k in ('cost','proxy')):raise ValueError('Missing/nonfinite objective')
    tol=(options['cost_tolerance_eur'],options['proxy_tolerance'])
    cost,cn=normalize([p['cost'] for p in points],tol[0]);proxy,pn=normalize([p['proxy'] for p in points],tol[1])
    for p,c,h in zip(points,cost,proxy):p.update(normalized_cost=c,normalized_proxy=h)
    front=nondominated(points,tol);st=options['score_tolerance'];intervals=weight_intervals(points,st)
    grid={i/options['weight_grid_steps'] for i in range(options['weight_grid_steps']+1)}
    weights=set(grid)
    for lo,hi in intervals.values():weights.update((lo,(lo+hi)/2,hi))
    selections=[];weighted=set();weighted_grid=set();eps_selected=set()
    for w in sorted(weights):
        winners=weighted_winners(points,w,st);weighted|=winners
        if w in grid:weighted_grid|=winners
        for sid in sorted(winners):selections.append(dict(method='weighted_sum',parameter=w,parameter_name='lambda_cost',parameter_source='grid_and_witness' if w in grid else 'analytic_witness',id=sid,is_observed_nondominated=sid in front))
    for epsilon in sorted({p['proxy'] for p in points}):
        winners=epsilon_winners(points,epsilon,*tol);eps_selected|=winners
        for sid in sorted(winners):selections.append(dict(method='epsilon_constraint',parameter=epsilon,parameter_name='epsilon_proxy_events_per_year',parameter_source='distinct_observed_proxy',id=sid,is_observed_nondominated=sid in front))
    return dict(points=points,front=sorted(front),weighted_recovered=sorted(front&weighted),weighted_grid_recovered=sorted(front&weighted_grid),
                epsilon_recovered=sorted(front&eps_selected),weighted_missing_front=sorted(front-weighted),
                weighted_grid_missing_front=sorted(front-weighted_grid),weak_or_tolerance_selected_outside_front=sorted((weighted|eps_selected)-front),
                weight_intervals={k:list(v) for k,v in intervals.items()},normalization=dict(cost=cn,proxy=pn),selections=selections)


def csv_text(rows):
    if not rows:raise ValueError('Cannot export an empty table')
    fields=list(dict.fromkeys(k for row in rows for k in row));f=io.StringIO(newline='')
    w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
    return f.getvalue()


def csv_write(path,rows):path.write_text(csv_text(rows),encoding='utf-8-sig',newline='')


def load_inputs(root,options):
    """Read frozen metrics, then sum inherited contextual contributions for sensitivity."""
    source=root/options['source'];paths=root/options['path_source'];plans=root/options['plan_source'];attrs=root/options['attribute_source']
    inputs={}
    for folder in (source,paths,plans,attrs):
        for name,h in read(folder/'SUCCESS.json')['outputs'].items():
            p=folder/name
            if sha(p)!=h:raise ValueError('Frozen source changed: '+str(p))
            inputs[str(p)]=h
        inputs[str(folder/'SUCCESS.json')]=sha(folder/'SUCCESS.json')
    historical=read(source/'solutions.json');original=read(paths/'solutions.json');by={r['id']:r for r in original}
    if len(historical)!=153 or len(by)!=153 or {r['id'] for r in historical}!=set(by):raise ValueError('Expected the same 153 unique IDs')
    if Counter(r['mode'] for r in historical)!=Counter(dict(driving=34,cycling=47,walking=72)):raise ValueError('Unexpected modes/counts')
    support=root/options['support'];features=read(support/'units.geojson')['features'];units={f['properties']['id']:f['properties'] for f in features}
    segments={f['properties']['id']:f['properties'] for f in read(support/'segments.geojson')['features']}
    for n in ('units.geojson','segments.geojson'):inputs[str(support/n)]=sha(support/n)
    counts={r['unit']:r['overlapping_participation_counts'] for r in read(attrs/'unit_history_attributes.json')}
    assert sum(r['unique_events'] for r in read(attrs/'unit_history_attributes.json'))==669
    plan_ids={r['id'] for r in read(plans/'solutions.json')};rows=[]
    for h in historical:
        old=by[h['id']];mode=h['mode'];group=MODE_GROUP[mode]
        for key in ('cost_eur','distance_km','total_duration_min','physical_identity','delivery_order_identity','instance_sha256'):assert h[key]==old[key],key
        if h['packages']!=61:raise ValueError('Demand changed')
        p=h['corridor']['linear_observed_proxy_events_per_year'][group]
        if p is None or not math.isfinite(p) or not math.isfinite(h['cost_eur']):raise ValueError('Missing essential objective: '+h['id'])
        prior_unknown_m=0.;prior_unknown_proxy=0.
        folder=plans if h['id'] in plan_ids else paths
        detail=read(folder/(h['id']+'.json'));assert detail['summary']==old
        for route in detail['routes']:
            for piece in route['ledger']:
                if piece['state']!='accepted':continue
                status=next(e['status'] for e in piece['evidence'] if e['unit']==piece['unit'])
                if status!='context_accepted':continue
                tags=segments[piece['segment']]['tags']
                if any(tags.get(k) is not None for k in ('layer','level','bridge','tunnel')):continue
                prior_unknown_m+=piece['osrm_m'];unit=units[piece['unit']]
                if unit['type']=='corridor' and unit['denominator_valid']:
                    # No aggregate entry means no confirmed event assigned to that unit,
                    # not absence of real danger. Source aggregate exhausts all669 events.
                    n=counts.get(unit['id'],{}).get(group,0)
                    prior_unknown_proxy+=piece['osrm_m']/1000*n/unit['reference_km']/2
        total=h['annotated_distance_m'];new_unknown=h['additional_context_unspecified_level_m']
        excluded=h['sensitivity']['exclude_new_unspecified_levels']['linear_observed_proxy_events_per_year'][group]
        all_excluded=excluded-prior_unknown_proxy
        if all_excluded < -options['proxy_tolerance']:raise ValueError('Negative residual beyond numerical tolerance')
        if all_excluded<0:all_excluded=0. # floating-point subtraction only, never unknown-distance imputation
        cls=old['mapping_class_distance_m'];confirmed=cls.get('confirmed',0);prior_context=cls.get('contextual',0)
        assert abs(confirmed+prior_context+h['additional_context_corridor_m']+h['unassociated_context_m']-total)<1e-5
        rows.append(dict(id=h['id'],mode=mode,group=group,plan_parent=h.get('parent_logistic_solution',''),logistic_plan_identity=h['delivery_order_identity'],path_identity=h['physical_identity'],
                         cost_eur=h['cost_eur'],distance_km=h['distance_km'],duration_min=h['total_duration_min'],packages=h['packages'],
                         linear_observed_events_per_year=p,nodal_confirmed_unique_events=h['nodal']['confirmed_event_counts'][group],
                         nodal_candidate_unique_events=h['nodal']['candidate_only_event_counts'][group],confirmed_visits=h['nodal']['confirmed_visits'],pending_visits=h['nodal']['pending_visits'],
                         annotated_m=total,confirmed_association_m=confirmed,prior_contextual_m=prior_context,new_contextual_m=h['additional_context_corridor_m'],
                         supported_m=total-h['unassociated_context_m'],unknown_m=h['unassociated_context_m'],coverage=h['context_supported_fraction'],
                         linear_evaluable_m=h['corridor']['evaluable_traversal_m'],new_context_unknown_level_m=new_unknown,prior_context_unknown_level_m=prior_unknown_m,
                         all_context_unknown_level_m=new_unknown+prior_unknown_m,
                         new_context_unknown_level_linear_contribution=p-excluded,prior_context_unknown_level_linear_contribution=prior_unknown_proxy,
                         all_context_unknown_level_linear_contribution=p-all_excluded,
                         linear_exclude_new_unknown_levels=excluded,linear_exclude_all_context_unknown_levels=all_excluded,
                         coverage_exclude_new_unknown_levels=h['context_supported_fraction']-new_unknown/total,
                         coverage_exclude_all_context_unknown_levels=h['context_supported_fraction']-(new_unknown+prior_unknown_m)/total,
                         unknown_m_exclude_new_unknown_levels=h['unassociated_context_m']+new_unknown,
                         unknown_m_exclude_all_context_unknown_levels=h['unassociated_context_m']+new_unknown+prior_unknown_m,
                         full_route_proxy_available=False))
    return sorted(rows,key=lambda r:r['id']),inputs


def objective(row,scenario):
    if scenario=='observed':return row['linear_observed_events_per_year'],row['coverage'],row['unknown_m']
    return row['linear_'+scenario],row['coverage_'+scenario],row['unknown_m_'+scenario]


def build(rows,options):
    analyses={};front_rows=[];selections=[];summaries=[]
    for mode in MODE_GROUP:
        group=[r for r in rows if r['mode']==mode]
        for scenario in SCENARIOS:
            points=[dict(id=r['id'],cost=r['cost_eur'],proxy=objective(r,scenario)[0]) for r in group]
            analysis=analyze(points,options);analyses[(mode,scenario)]=analysis
            front=set(analysis['front']);wp=set(analysis['weighted_recovered']);ep=set(analysis['epsilon_recovered'])
            selected=[r for r in group if r['id'] in front]
            for r in selected:
                proxy,coverage,unknown=objective(r,scenario)
                front_rows.append(dict(scenario=scenario,label=LABEL,**r,scenario_linear_proxy=proxy,scenario_coverage=coverage,scenario_unknown_m=unknown,weighted_recovered=r['id'] in wp,epsilon_recovered=r['id'] in ep))
            by={r['id']:r for r in group}
            for s in analysis['selections']:
                r=by[s['id']];proxy,coverage,unknown=objective(r,scenario)
                selections.append(dict(mode=mode,group=MODE_GROUP[mode],scenario=scenario,**s,cost_eur=r['cost_eur'],linear_proxy=proxy,coverage=coverage,unknown_m=unknown))
            summaries.append(dict(mode=mode,group=MODE_GROUP[mode],scenario=scenario,solutions=len(group),front_count=len(front),weighted_front_recovered=len(wp),
                                  weighted_grid_front_recovered=len(analysis['weighted_grid_recovered']),epsilon_front_recovered=len(ep),
                                  missing_weighted_front=analysis['weighted_missing_front'],weak_or_tolerance_selected_outside_front=analysis['weak_or_tolerance_selected_outside_front'],
                                  front_ids=sorted(front),front_coverage_min=min(objective(r,scenario)[1] for r in selected),front_coverage_max=max(objective(r,scenario)[1] for r in selected),normalization=analysis['normalization']))
    return analyses,front_rows,selections,summaries


def execute_observed_pareto(root,cfg,run,external):
    options=cfg['observed_pareto'];rows,inputs=load_inputs(root,options)
    analyses,front_rows,selections,summaries=build(rows,options)
    csv_write(run/'solutions_153.csv',rows);csv_write(run/'observed_front.csv',front_rows);csv_write(run/'method_selections.csv',selections)
    front_changes=[]
    for mode in MODE_GROUP:
        base=set(analyses[(mode,'observed')]['front'])
        for scenario in SCENARIOS[1:]:
            now=set(analyses[(mode,scenario)]['front'])
            front_changes.append(dict(mode=mode,scenario=scenario,retained=sorted(base&now),entered=sorted(now-base),left=sorted(base-now),
                                     causality='membership changes under support exclusion, not proof that coverage alone causes changes'))
    by={r['id']:r for r in rows};pair_changes=[]
    for r in rows:
        if not r['plan_parent']:continue
        b=by[r['plan_parent']];assert r['logistic_plan_identity']==b['logistic_plan_identity']
        pair_changes.append(dict(parent=b['id'],variant=r['id'],mode=r['mode'],delta_cost_eur=r['cost_eur']-b['cost_eur'],
                                 scenarios={s:dict(delta_proxy=objective(r,s)[0]-objective(b,s)[0],delta_coverage=objective(r,s)[1]-objective(b,s)[1],delta_unknown_m=objective(r,s)[2]-objective(b,s)[2],
                                                      parent_nondominated=b['id'] in analyses[(r['mode'],s)]['front'],variant_nondominated=r['id'] in analyses[(r['mode'],s)]['front']) for s in SCENARIOS},
                                 full_route_ordering_identifiable=False))
    assert len(pair_changes)==95
    write(run/'summary.json',dict(label=LABEL,options=options,by_mode_scenario=summaries,front_changes=front_changes,parent_variant_pairs=pair_changes,
                                 weight_intervals={mode+' / '+scenario:a['weight_intervals'] for (mode,scenario),a in analyses.items()},scientific_frontier_claimed=False))
    plot(run,rows,analyses);readme(run,summaries,front_changes,options)
    for path,h in inputs.items():assert sha(Path(path))==h,'Frozen source changed during analysis'
    write(run/'inputs_sha256.json',inputs)
    write(run/'regression.json',dict(source_ids=153,mode_counts=dict(Counter(r['mode'] for r in rows)),changed_costs=0,changed_distance_duration_identity=0,new_routes=0,http_requests=0,imputations=0,complete_risk_guard_modified=False))
    return dict(status='complete_exploratory_observed_pareto_selection',source_solutions=153,parent_variant_pairs=95,new_routes=0,http_requests=0,scientific_frontier_claimed=False,summary=summaries)


def plot(run,rows,analyses):
    from figures import Figure
    out=run/'figures';out.mkdir(exist_ok=True)
    for mode,group in MODE_GROUP.items():
        rs=[r for r in rows if r['mode']==mode];costs=[r['cost_eur'] for r in rs];ys=[objective(r,s)[0] for r in rs for s in SCENARIOS]
        xmin,xmax=min(costs),max(costs);ymin,ymax=min(ys),max(ys)
        dx=max(xmax-xmin,1e-6);dy=max(ymax-ymin,1e-6);xmin-=.07*dx;xmax+=.07*dx;ymin-=.08*dy;ymax+=.08*dy
        fig=Figure(1800,790,f'Exploratory finite-set front: {mode} / {group}')
        titles=['Observed contextual support','Exclude NEW unknown-level context','Exclude ALL unknown-level context']
        for panel,(scenario,title) in enumerate(zip(SCENARIOS,titles)):
            a=analyses[(mode,scenario)];front=set(a['front']);weighted={s['id'] for s in a['selections'] if s['method']=='weighted_sum'};eps={s['id'] for s in a['selections'] if s['method']=='epsilon_constraint'}
            left=65+panel*600;right=left+490;top=155;bottom=635
            project=lambda c,p:(left+(c-xmin)/(xmax-xmin)*(right-left),bottom-(p-ymin)/(ymax-ymin)*(bottom-top))
            fig.text(left,90,title,19);fig.text(left,120,'Partial linear proxy (historical events/year)',15)
            fig.line([(left,top),(left,bottom),(right,bottom)],'#45515c',1)
            for i in range(5):
                x=xmin+(xmax-xmin)*i/4;y=ymin+(ymax-ymin)*i/4
                px,_=project(x,ymin);_,py=project(xmin,y)
                fig.line([(left,py),(right,py)],'#e5e8eb',1);fig.text(left-45,py+5,f'{y:.2f}',13);fig.text(px-18,bottom+25,f'{x:.2f}',13)
            for r in sorted(rs,key=lambda r:(r['id'] in front,r['id'])):
                x,y=project(r['cost_eur'],objective(r,scenario)[0]);color='#2764ad' if r['id'] in front else '#aeb5bd'
                if r['id'] in eps:fig.circle(x,y,9,'#20834c')
                fig.circle(x,y,6,color)
                if r['id'] in weighted:fig.circle(x,y,3,'#d85132')
            cov=[objective(r,scenario)[1] for r in rs if r['id'] in front]
            fig.text(left,bottom+58,'Operating cost (EUR)',17)
            fig.text(left,bottom+87,f'ND {len(front)}; WS {len(set(a["weighted_recovered"]))}; epsilon {len(set(a["epsilon_recovered"]))}',16)
            fig.text(left,bottom+114,f'ND association coverage {min(cov):.1%} - {max(cov):.1%}',15)
        fig.text(35,773,'Gray: dominated; blue: observed ND; green ring: epsilon selection; red center: weighted selection. Unknown support is NOT zero.',16)
        fig.save(out,mode+'_cost_history')


def readme(run,summaries,changes,options):
    table=['|Modalidad|Soporte|ND|Suma ponderada (todos los pesos testigo)|Cuadrícula λ|ε-restricción|Cobertura de ND|','|---|---|---:|---:|---:|---:|---|']
    for s in summaries:table.append(f"|{s['mode']}|{s['scenario']}|{s['front_count']}|{s['weighted_front_recovered']}|{s['weighted_grid_front_recovered']}|{s['epsilon_front_recovered']}|{s['front_coverage_min']:.2%}–{s['front_coverage_max']:.2%}|")
    text='''# Frente exploratorio condicionado al soporte espacial observado

Selección reproducible entre las153 soluciones existentes, no optimización nueva de rutas ni frontera óptima del problema completo. driving→motorised, cycling→cycling, walking→pedestrian, sin comparar valores absolutos entre grupos. Costes, identidades, recorridos y evaluación contextual se leen de fuentes congeladas.

'''+ '\n'.join(table)+f'''

**Objetivos separados:** minimizar coste EUR y proxy lineal parcial del grupo (eventos históricos/año), ya ponderado por longitud recorrida. Nodal = accidentes confirmados únicos del grupo en intersecciones con visitas confirmadas, sin sumarlo al lineal ni ponderar gravedad. Sin exposición modal ni probabilidad individual.

**Dominancia observada:** a no es peor si a[j]≤b[j]+t[j] y mejora estrictamente algún objetivo si a[j]<b[j]−t[j]. Tolerancias absolutas: coste {options['cost_tolerance_eur']} EUR, proxy {options['proxy_tolerance']}; preservan empates y solo controlan coma flotante, no diferencias científicamente relevantes. No se modifica dominance.py ni se usa esta selección para certificar dominancia de riesgo completo.

**Normalización por modalidad y escenario:** z=(x−mín)/(máx−mín); si el rango≤la tolerancia del objetivo, todos los z son0. No se normaliza conjuntamente entre modalidades. Suma ponderada: λ·z_coste+(1−λ)·z_lineal. Se ensayan λ=0,1 y la cuadrícula con paso1/{options['weight_grid_steps']}; además se resuelven las desigualdades lineales de cada candidato frente a todos para obtener intervalos de λ que lo seleccionan. Se verifican extremos y puntos medios de esos intervalos con tolerancia de empate de puntuación {options['score_tolerance']}. Esto identifica recuperación más allá de la cuadrícula y puntos no soportados por escalarización lineal; no son preferencias validadas. Todos los empates se conservan, incluidos mínimos débiles dominados que pueden seleccionarse en los pesos extremos. La recuperación del frente cuenta solo la intersección con ND; los seleccionados externos se identifican en CSV/summary.

**ε-restricción:** minimizar coste entre P≤ε+tol_P, usando cada valor distinto de P presente, sin cuadrícula gruesa; conservar todos los costes≤mín+tol_coste. method_selections.csv contiene cada solución y parámetro, no solo una opción arbitraria entre empates. summary.json lista explícitamente ND no recuperadas por suma ponderada y cambios de pertenencia por sensibilidad.

**Soporte:** confirmed_association_m es linaje confirmado de la capa anterior, no nivel físico necesariamente conocido; prior_contextual_m son sus correspondencias context_accepted y new_contextual_m las adicionales. supported_m suma esas tres clases, unknown_m queda aparte. La longitud lineal con denominador válido se informa como linear_evaluable_m: no confundir cobertura de asociación con cobertura del descriptor lineal. annotated_m es la suma de pasadas OSRM anotadas, distinta por redondeo de distance_km original.

**Sensibilidad:** observed conserva el proxy existente; exclude_new_unknown_levels reutiliza la sensibilidad archivada. exclude_all_context_unknown_levels resta además la contribución de las piezas heredadas context_accepted con los cuatro campos de firma vacíos, calculada con metros ya archivados y recuentos confirmados agregados por unidad/grupo de2024–2025. No elimina linajes confirmados con metadatos ausentes ni todas las incertidumbres de nivel. La contribución retirada y sus metros están en solutions_153.csv; al retirarlos aumenta la parte sin descriptor, no se le imputa cero. No se recalculan costes ni asignaciones de accidentes. Los candidatos inciertos no se incorporan a P. Un agregado ausente de una unidad significa cero eventos CONFIRMADOS registrados en esa unidad en esta fuente exhaustiva, no cero peligrosidad real.

**Limitación principal:** cambiar soporte puede cambiar pertenencia al frente y valores parciales; no demuestra causalidad de cobertura por sí sola. Las95 parejas conservan el mismo plan, pero cambian su soporte desconocido. summary.json incluye coste, proxy, cobertura y desconocidos por pareja/escenario. Ninguna fila describe seguridad completa: full_route_proxy_available=False. No hay imputación, índice combinado lineal/nodal ni validación de un segundo objetivo científico definitivo. DEC-005/006/007/010 mantienen sus estados anteriores.

## Archivos y reproducción

- solutions_153.csv: una fila por solución, métricas originales, descriptores separados y sensibilidades.
- observed_front.csv: ND por modalidad/escenario con sus coberturas y recuperación por método.
- method_selections.csv: cada selección y λ/ε, incluidos empates, con flag ND.
- figures/: un gráfico por modalidad en PNG/SVG, tres soportes en paneles con escala común dentro de la modalidad.
- summary.json: comparación de métodos, intervalos de λ, cambios de frente y95 parejas; regression.json y manifiestos prueban conservación. No se generan informes adicionales.

Desde Scientific-Papers, con GLIMS_ROOT e HYBRID_ROOT ya definidos:

```powershell
& Paper_Vehicles/03_methodology/chatgpt/e0-runtime/.venv/Scripts/python.exe -B Paper_Vehicles/03_methodology/chatgpt/experiment/run.py all --config Paper_Vehicles/03_methodology/chatgpt/experiment/config/observed-pareto.json
```

`test --config ...` ejecuta únicamente test_observed_pareto.py; `all` sobre una salida sellada verifica hashes sin repetir cálculos. CSV UTF-8 con BOM, separador coma, punto decimal y precisión numérica original; faltantes vacíos, sin valores inventados. No rutas nuevas, cambios de originales, costes o repositorios externos; sin commit/push/merge.
'''
    (run/'README.md').write_text(text,encoding='utf-8')
