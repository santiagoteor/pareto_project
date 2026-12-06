"""Read-only final campaign analysis. No routing, fitting or optimization imports."""
import argparse, csv, hashlib, json, statistics, sqlite3, gzip
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / 'docs/scientific-final'
CLOSURE = Path('docs/others/scientific-campaign-final/logical-od-recovery-20261206')

def read(p):
    p=Path(p)
    if not p.exists() and p.suffix=='.json' and p.with_suffix('.json.gz').exists():
        return json.loads(gzip.decompress(p.with_suffix('.json.gz').read_bytes()))
    return json.loads(p.read_text(encoding='utf-8-sig'))

def digest(p):
    p=Path(p)
    if not p.exists() and p.suffix=='.json' and p.with_suffix('.json.gz').exists():return hashlib.sha256(gzip.decompress(p.with_suffix('.json.gz').read_bytes())).hexdigest()
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def save(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def table(p,rows):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def checked(p,h):
    if digest(p)!=h: raise ValueError(f'Sealed source changed: {p}')
    return read(p)

def freeze(root=ROOT,out=DEFAULT):
    root=Path(root);out=Path(out);sources=[]
    closure=read(root/CLOSURE/'CONSOLIDATED_COMPLETION.json')
    assert closure['complete'] and len(closure['domains'])==27 and len(closure['cases'])==135
    cells=[];domains=[]
    for item in closure['domains']:
        p=root/Path(item['artifact']);m=checked(p,item['sha256'])
        ref=p.parent.parent.parent/'references'/item['case']/'COMPLETE.json'
        eps=p.parent/'EPSILON.json'
        domains.append(dict(case=item['case'],manifest_sha256=item['sha256'],source=p.relative_to(root).as_posix(),reference=read(ref),epsilon=read(eps)))
        sources.extend([dict(path=q.relative_to(root).as_posix(),sha256=digest(q),bytes=q.stat().st_size) for q in (p,ref,eps)])
    for item in closure['cases']:
        p=root/Path(item['artifact']);complete=checked(p,item['sha256'])
        # Every sealed artifact is checked, including the complete F(S) journals;
        # this is byte integrity, NOT a new independent physical certification.
        for rel,h in complete['artifact_sha256'].items():
            q=p.parent/Path(rel)
            if digest(q)!=h: raise ValueError(f'Sealed artifact changed: {q}')
            sources.append(dict(path=q.relative_to(root).as_posix(),sha256=h,bytes=q.stat().st_size))
        reportfile=p.parent/'REPORT_INPUT.json'
        report=read(reportfile) if reportfile.exists() else derived_report(p,complete,next(d for d in domains if d['case']==item['case']))
        a=complete['A'];b=read(p.parent/'B.json')['solutions']
        fronts={'A':[a],'B':b,**{k:read(p.parent/'fronts'/v) for k,v in [('C','C.json'),('weighted_sum','weighted.json'),('epsilon_constraint','epsilon.json')]}}
        # Do not let an unsealed reporting cache redefine the sealed fronts.
        for k in ('B','C','weighted_sum','epsilon_constraint'):
            if report['fronts'][k]!=fronts[k]:raise ValueError(f'Report/front mismatch {p} {k}')
        report={k:v for k,v in report.items() if k not in ('fronts','budgets')}
        cells.append(dict(case=item['case'],seed=item['seed'],source=p.relative_to(root).as_posix(),source_sha256=item['sha256'],fronts=fronts,report=report,wall_seconds=complete['wall_seconds'],peak_rss_bytes=complete['peak_rss_bytes'],initialization_seconds=complete['initialization_seconds']))
        sources.extend(dict(path=q.relative_to(root).as_posix(),sha256=digest(q),bytes=q.stat().st_size) for q in (p,reportfile) if q.exists())
    package=dict(schema=1,definition='Delivered combined SPF-EB corridor and physical-intersection H',domains=domains,cells=cells,certificate_audit=read(root/CLOSURE/'FINAL_CERTIFICATE_AUDIT.json'),limitations=['Certificate appearances are not unique solutions or new geometric replay','N8 exactness is restricted to the acquired finite domain','Five seeds measure algorithmic variation, not independent urban observations'])
    save(out/'evidence.json',package)
    for name in ('FINAL_STATUS.json','FINAL_CERTIFICATE_AUDIT.json','CONSOLIDATED_COMPLETION.json'):
        q=root/CLOSURE/name;sources.append(dict(path=q.relative_to(root).as_posix(),sha256=digest(q),bytes=q.stat().st_size))
    save(out/'SOURCE_MANIFEST.json',dict(schema=1,sources=sources,evidence_sha256=digest(out/'evidence.json'),external_backup_created=False,scientific_optimization_executed=False))
    return package


def derived_report(completefile,complete,domain):
    """Rebuild missing reporting tables in memory; immutable SQLite read only."""
    folder=completefile.parent;case=domain['case'];size,area,mode=case.split('-');seed=complete['seed']
    fronts={'A':[complete['A']],'B':read(folder/'B.json')['solutions'],**{k:read(folder/'fronts'/v) for k,v in [('C','C.json'),('weighted_sum','weighted.json'),('epsilon_constraint','epsilon.json')]}}
    rc,rh=domain['epsilon']['HV_reference'];rows=[];performance=[];validation=[]
    dbpath=Path(complete['cache']).resolve()
    with sqlite3.connect(dbpath.as_uri()+'?mode=ro',uri=True) as db:
        for strategy,rr in fronts.items():
            if not rr:
                rows.append(dict(case=case,size=int(size[1:]),area=area,mode=mode,seed=seed,strategy=strategy,physical_solutions=0,objective_vectors_at_1e_minus_9=0,status='no admissible solution discovered',min_C=None,min_H=None));continue
            v=[]
            for r in rr:
                if not any(max(abs(a-b) for a,b in zip(r['objectives'],w))<=1e-9 for w in v):v.append(r['objectives'])
            cost=min(rr,key=lambda r:(r['objectives'][0],r['objectives'][1],r['id']));h=min(rr,key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']))
            found=db.execute('SELECT row_json FROM solutions WHERE physical=?',(cost['physical'],)).fetchone()
            if found is None:raise ValueError('Missing stored physical witness')
            physical=json.loads(found[0]);physical.update(cost.get('claims_variant',{}))
            # Same 2-D rectangle sweep as statistical_campaign.hypervolume,
            # avoiding import-time legacy data/GLIMS dependencies in that module.
            best=1.;hv=0.
            for c,hh in sorted({(x/rc,y/rh) for x,y in v}):
                if c>1 or hh>=best:continue
                hv+=(1-c)*(best-hh);best=hh
            rows.append(dict(case=case,size=int(size[1:]),area=area,mode=mode,seed=seed,strategy=strategy,physical_solutions=len(rr),objective_vectors_at_1e_minus_9=len(v),distance_at_min_C_m=physical['distance_m'],duration_at_min_C_min=physical['duration_min'],tours_at_min_C=len(physical['tours']),min_C=cost['objectives'][0],H_at_min_C=cost['objectives'][1],min_H=h['objectives'][1],C_at_min_H=h['objectives'][0],HV=hv,HV_reference_C=rc,HV_reference_H=rh))
    for file in sorted((folder/'jobs').glob('*.json')):
        x=read(file)
        performance.append(dict(case=case,seed=seed,job=x['tag'],requests=x['stats'].get('evaluation_requests',0),distinct_plans_queried=x['stats'].get('distinct_plans',0),new_budget_units=x['new_budget_units'],initialization_charged=x['charged_initialization_plans'],search_seconds=x['timing']['search_seconds_including_DP'],DP_seconds_nested=x['timing']['DP_seconds_nested'],pool_retrieval_seconds=x['timing']['pool_retrieval_seconds'],certification_storage_seconds=x['timing']['certification_storage_seconds'],**x['certificate_cache'],cumulative_process_peak_rss_bytes=x['cumulative_process_peak_rss_bytes'],certificate_storage_bytes=x['certificate_storage_bytes']))
    return dict(rows=rows,budgets=[],performance=performance,validation=validation,fronts={k:fronts[k] for k in ('B','C','weighted_sum','epsilon_constraint')},report_reconstructed_read_only=True)

def choose(rows,cap):
    return min((r for r in rows if r['objectives'][0]<=cap+1e-9),key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']),default=None)

def budget_rows(cell):
    a=cell['fronts']['A'][0];ca,ha=a['objectives'];rows=[]
    for premium in (0.,.01,.05,.10):
        selected={s:choose(cell['fronts'][s],ca*(1+premium)) for s in ('B','C')}
        benefit=selected['B']['objectives'][1]-selected['C']['objectives'][1] if all(selected.values()) else None
        for s,r in selected.items():
            c,h=r['objectives'] if r else (None,None)
            rows.append(dict(case=cell['case'],seed=cell['seed'],strategy=s,premium_budget=premium,C_cap=ca*(1+premium),available=r is not None,C=c,H=h,C_A=ca,H_A=ha,absolute_H_reduction=ha-h if r else None,relative_H_reduction=(ha-h)/ha if r and ha else None,absolute_cost_premium=c-ca if r else None,relative_cost_premium=c/ca-1 if r and ca else None,additional_integrated_H_benefit=benefit,id=r['id'] if r else None,physical=r['physical'] if r else None))
    return rows

def summarize(rows,groups,metrics):
    buckets={}
    for r in rows:buckets.setdefault(tuple(r.get(k) for k in groups),[]).append(r)
    out=[]
    for key,rr in sorted(buckets.items(),key=lambda x:str(x[0])):
        for metric in metrics:
            v=sorted(r[metric] for r in rr if r.get(metric) is not None)
            if not v:continue
            q=statistics.quantiles(v,n=4,method='inclusive') if len(v)>1 else [v[0]]*3
            out.append(dict(zip(groups,key),metric=metric,n=len(v),median=statistics.median(v),q1=q[0],q3=q[2],IQR=q[2]-q[0],mean=statistics.mean(v),minimum=min(v),maximum=max(v)))
    return out

def verify_evidence(evidence):
    evidence=Path(evidence);manifest=read(evidence.parent/'SOURCE_MANIFEST.json')
    if digest(evidence)!=manifest['evidence_sha256']:raise ValueError('Frozen analysis evidence changed')

def analyze(evidence=DEFAULT/'evidence.json',out=DEFAULT/'analysis'):
    evidence=Path(evidence);out=Path(out);verify_evidence(evidence);data=read(evidence)
    rows=[];budgets=[];validation=[];performance=[];inventory=[];paired=[];epsilon=[];frontrows=[]
    for d in data['domains']:
        size,area,mode=d['case'].split('-');inventory.append(dict(case=d['case'],size=int(size[1:]),area=area,mode=mode,parcels={8:60,20:150,50:375}[int(size[1:])],source=d['source'],source_sha256=d['manifest_sha256'],reference='exact acquired domain' if size=='N8' else 'preliminary seed 42'))
    for cell in data['cells']:
        size,area,mode=cell['case'].split('-');report=cell['report']
        rows+=report['rows'];budgets+=budget_rows(cell);validation+=report['validation'];performance+=report['performance']
        a=cell['fronts']['A'][0]
        for s,front in cell['fronts'].items():
            for r in front:frontrows.append(dict(case=cell['case'],seed=cell['seed'],strategy=s,id=r['id'],physical=r['physical'],C=r['objectives'][0],H=r['objectives'][1]))
        for s in ('B','C'):
            rr=cell['fronts'][s];h=min(rr,key=lambda r:(r['objectives'][1],r['objectives'][0]))
            paired.append(dict(case=cell['case'],seed=cell['seed'],strategy=s,C_A=a['objectives'][0],H_A=a['objectives'][1],C_at_min_H=h['objectives'][0],min_H=h['objectives'][1],absolute_H_reduction=a['objectives'][1]-h['objectives'][1],relative_H_reduction=(a['objectives'][1]-h['objectives'][1])/a['objectives'][1] if a['objectives'][1] else None,relative_cost_premium=h['objectives'][0]/a['objectives'][0]-1))
        for d in data['domains']:
            if d['case']!=cell['case']:continue
            for target in d['epsilon']['epsilon']:
                for method in ('weighted_sum','epsilon_constraint'):
                    r=min((r for r in cell['fronts'][method] if r['objectives'][1]<=target+1e-8),key=lambda r:(r['objectives'][0],r['objectives'][1],r['id']),default=None)
                    epsilon.append(dict(case=cell['case'],seed=cell['seed'],method=method,epsilon=target,admissible=r is not None,C=r['objectives'][0] if r else None,H=r['objectives'][1] if r else None,id=r['id'] if r else None,scope='offline selection from archived admissible method front; not independent subproblem attainment'))
    metricsfile=evidence.parent/'BUDGET_PHYSICAL_METRICS.json'
    if metricsfile.exists():
        metrics=read(metricsfile)
        for r in budgets:
            k='|'.join(str(r[x]) for x in ('case','seed','strategy','premium_budget'))
            if k in metrics:r.update(metrics[k])
    assert len(budgets)==1080 and len(inventory)==27 and len(data['cells'])==135
    products={'INVENTARIO_DEFINITIVO':inventory,'RESULTADOS_ABC':rows,'RESULTADOS_PRESUPUESTOS':budgets,'COMPARACIONES_EMPAREJADAS':paired,'VALIDACION_N8':validation,'RENDIMIENTO_COMPUTACIONAL':performance,'ADMISIBILIDAD_EPSILON':epsilon,'VECTORES_Y_TESTIGOS':frontrows,'RESUMEN_ESTADISTICO':summarize(rows,['case','strategy'],['min_C','min_H','HV']),'ROBUSTEZ_SEMILLAS':summarize(budgets,['case','strategy','premium_budget'],['relative_H_reduction','relative_cost_premium','additional_integrated_H_benefit'])}
    normalized=[]
    for r in budgets:
        size,area,mode=r['case'].split('-')
        normalized.append(dict(r,size=int(size[1:]),area=area,mode=mode,relative_integrated_benefit=r['additional_integrated_H_benefit']/r['H_A'] if r['additional_integrated_H_benefit'] is not None and r['H_A'] else None))
    for group,name in [('size','BY_SIZE'),('area','BY_NEIGHBORHOOD'),('mode','BY_MODE')]:
        products['TABLAS_ARTICULO/'+name]=summarize(normalized,[group,'strategy','premium_budget'],['relative_H_reduction','relative_cost_premium','relative_integrated_benefit'])
    if (evidence.parent/'EPSILON_JOB_EVIDENCE.json').exists():products['SUBPROBLEMAS_EPSILON']=read(evidence.parent/'EPSILON_JOB_EVIDENCE.json')
    for name,rr in products.items():table(out/(name+'.csv'),rr)
    summary=dict(domains=27,comparisons=135,budget_rows=len(budgets),budget_available=sum(r['available'] for r in budgets),exact_validation_rows=len(validation),exact_complete_recovery_rows=sum(r['exact_coverage']==1 for r in validation),source_evidence_sha256=digest(evidence),zero_H_A=sum(cell['fronts']['A'][0]['objectives'][1]==0 for cell in data['cells']),budget_C_worse_than_B=sum(r['additional_integrated_H_benefit'] is not None and r['additional_integrated_H_benefit'] < -1e-9 for r in budgets if r['strategy']=='C'),case_seed_search_seconds=sum(cell['wall_seconds'] for cell in data['cells']))
    summary.update(maximum_C_H_shortfall=max((max(0.,-r['additional_integrated_H_benefit']) for r in budgets if r['strategy']=='C' and r['additional_integrated_H_benefit'] is not None),default=0.),exact_recovery_by_method={m:{'complete':sum(r['exact_coverage']==1 for r in validation if r['method']==m),'total':sum(r['method']==m for r in validation)} for m in ('weighted_sum','epsilon_constraint','C')})
    save(out/'SUMMARY.json',summary)
    write_report(out,summary,budgets,validation)
    save(out/'MANIFEST.json',dict(input=dict(path=str(evidence),sha256=digest(evidence)),outputs={p.relative_to(out).as_posix():digest(p) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='MANIFEST.json'},official_results_modified=False,optimizations_executed=False))
    return products,summary

def write_report(out,s,budgets,validation):
    lines=['# Informe científico: campaña definitiva','',f"Se analizan {s['domains']} dominios y {s['comparisons']} comparaciones emparejadas, con cinco semillas por escenario. Se conservan todos los resultados originales.",'','## Formulación e interpretación','',r'H = sum(d_e * lambda_e) + sum(n_j * rho_j). Los coeficientes modales anuales SPF–EB se aplican a distancias de corredores y episodios de visita a intersecciones físicas. C se expresa en EUR. H es un índice aditivo de involucración histórica anual asociada al recorrido; no una probabilidad individual ni una predicción de accidentes evitados.','', 'A fija una planificación económica; B conserva exactamente sus agrupaciones y órdenes y selecciona caminos; C permite modificar planes y caminos. La inclusión matemática de dominios no garantiza que la búsqueda heurística C recupere todas las alternativas B. No se incorporan retrospectivamente alternativas B a C.','','## Resultados presupuestarios','',f"Se han producido {s['budget_rows']} filas: 135 casos × cuatro presupuestos × dos estrategias. Hay {s['budget_available']} selecciones admisibles. Los valores ausentes permanecen vacíos; no se interpolan soluciones."]
    for premium in (0.,.01,.05,.10):
        for strategy in ('B','C'):
            rr=[r for r in budgets if r['premium_budget']==premium and r['strategy']==strategy];v=[r['relative_H_reduction'] for r in rr if r['relative_H_reduction'] is not None]
            lines.append(f"- Presupuesto +{premium:.0%}, {strategy}: {sum(r['available'] for r in rr)}/135 admisibles; mediana descriptiva de reducción relativa H {statistics.median(v):.2%}. Mediana agregada de diferencias emparejadas normalizadas, no clasificación de modos o barrios.")
    lines+=['','## Referencias exactas y variabilidad','',f"Recuperación completa N8 por método (45 vistas caso–semilla cada uno): ponderada {s['exact_recovery_by_method']['weighted_sum']['complete']}/45; epsilon {s['exact_recovery_by_method']['epsilon_constraint']['complete']}/45; unión C {s['exact_recovery_by_method']['C']['complete']}/45. La unión no es un tercer optimizador independiente; los tres subproblemas epsilon no garantizan cubrir todo el frente global. Exactitud restringida al multigrafo adquirido. N20/N50 usan referencias preliminares, no óptimos.",'',f"El déficit bruto máximo de C frente a B es {s['maximum_C_H_shortfall']:.12g} unidades H (un caso supera 1e-9): diferencia numérica diminuta, no evidencia de una pérdida sustantiva. Se conserva sin modificar valores. Las cinco semillas miden variabilidad algorítmica, no cinco muestras urbanas independientes.",'','## Esfuerzo computacional','',f"Suma de wall_seconds sellados por caso/semilla: {s['case_seed_search_seconds']/3600:.2f} horas. No es tiempo calendario ni incluye necesariamente carga, adquisición y preparación. DP_seconds_nested está incluido en búsqueda: no debe sumarse dos veces. Picos RSS pueden ser acumulados por proceso.",'','## Procedencia y límites','', 'Las fuentes completas y SHA256 figuran en SOURCE_MANIFEST.json. El análisis carga exportaciones de reporte y verifica su concordancia con frentes sellados. La auditoría de 474.088 referencias de certificados no cuenta soluciones únicas ni equivale a repetir toda la certificación geométrica.', '', 'Pendiente para publicación: documentar parámetros SPF–EB completos desde la entrega estadística; revisión de unidades por coautores; derechos de redistribución; disponibilidad externa de datos pesados; figuras cartográficas completas y revisión del manuscrito. No se ha realizado validación Linux ni reproducción por un investigador independiente.']
    (out/'INFORME_CIENTIFICO.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (out/'ANOMALIAS_Y_LIMITACIONES.md').write_text('\n'.join(lines[-12:])+'\n',encoding='utf-8')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['freeze','analyze','figures']);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--out',type=Path,default=DEFAULT);a=p.parse_args()
    if a.action=='freeze':freeze(a.root,a.out)
    elif a.action=='analyze':analyze(a.out/'evidence.json',a.out/'analysis')
    else:
        from src.reporting.final_figures import figures
        figures(a.out/'evidence.json',a.out/'analysis/FIGURAS_ARTICULO')
    print(a.out.resolve())
if __name__=='__main__':main()
