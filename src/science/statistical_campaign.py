"""Scientific stages for experiments.run; cached physical domain, no routing requests."""
import argparse,copy,csv,hashlib,json,math,os,sys,time,traceback
from portable_runtime import Path
from bootstrap import PROJECT
CODE_HERE=Path(__file__).resolve().parent
from collections import Counter
import numpy as np

from bootstrap import DATA
HERE=Path(DATA)/'biobjective'
ROOT=HERE.parent
sys.path.insert(0,os.environ.get('GLIMS_ROOT',json.loads((HERE/'config.json').read_text(encoding='utf-8'))['glims_root']))
from experiments.run import atomic,sealed,sha
from historical_models import fit_count,rate,axis_kde_rate,nkde_admission
from statistical_data import population,counts,event_points,load_physical_case,read,cached_case,GROUP
from statistical_validation import validation
from framework import dominates,partitions,exact_epsilon


def seal(folder):
    atomic(folder/'SUCCESS.json',dict(success=True,outputs_sha256={str(p.relative_to(folder)):sha(p) for p in folder.rglob('*') if p.is_file() and p.name!='SUCCESS.json' and not p.name.endswith('.tmp')}))


def csvout(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not rows:rows=[dict(status='No eligible observations')]
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)


def window_years(window):return [2024,2025] if window=='2024-2025' else ([2023,2024,2025] if window=='2023-2025' else [2021,2023,2024,2025])


def fitting(data,model,mode,years,cfg,out):
    if model=='nkde':atomic(out/'model.json',dict(model=model,**nkde_admission()));return
    checked=read(out/'validation.json') if (out/'validation.json').exists() else validation(data,model,mode,years,cfg['validation'])
    atomic(out/'validation.json',checked)
    if not checked['admissible']:atomic(out/'model.json',dict(model=model,admissible=False,reason=checked['reason']));return
    y=counts(data,mode,years);L=np.asarray(data['lengths'])
    if model=='kde':
        points,missing=event_points(data,mode,years)
        if missing or len(points)<2:atomic(out/'model.json',dict(model=model,admissible=False,reason='Confirmed training events lack reliable point coordinates',missing=missing));return
        h=checked['bandwidth_km'];rates=[];errors=[]
        progress=read(out/'quadrature.json') if (out/'quadrature.json').exists() else {}
        for j,u in enumerate(data['ids']):
            if u in progress:rates.append(progress[u][0]);errors.append(progress[u][1]);continue
            coarse=axis_kde_rate(data['axes'][u],points,h,len(years));fine=axis_kde_rate(data['axes'][u],points,h,len(years),h/8)
            rates.append(fine);errors.append(abs(fine-coarse))
            progress[u]=[fine,abs(fine-coarse)]
            if j%128==0:atomic(out/'quadrature.json',progress)
        atomic(out/'quadrature.json',progress)
        if max(errors)>cfg['quadrature_relative_tolerance']*max(1.,max(rates)):raise ValueError('KDE axis quadrature did not converge; no tolerance relaxation')
        fit=dict(model=model,admissible=True,bandwidth_km=h,units='estimated-assigned-events/km^2/year',
                 gaussian_mass_full_plane=1.,finite_window_boundary_corrected=False,maximum_quadrature_difference=max(errors),training_points=len(points))
    else:
        fit=fit_count(model,y,L,len(years))
        if not fit['admissible']:atomic(out/'model.json',fit);return
        rates=rate(fit,L,y,len(years)).tolist()
    atomic(out/'model.json',dict(fit,coefficient_units=fit['units'],route_units='estimated-assigned-events/km/year' if model=='kde' else ('observed-assigned-event-equivalents/year' if model=='observed' else 'estimated-assigned-event-equivalents/year'),unit_ids=data['ids'],rates=list(rates),years=years,observation_target=data['target'],unsupported_length_estimated_m=0.,observed_association_coverage_unchanged=True))


def hypervolume(rows,reference):
    """Minimization hypervolume in fixed raw within-model units; no cross-scale pooling."""
    points=sorted({tuple(r['objectives']) for r in rows});best=reference[1];area=0.
    for c,h in points:
        if c>reference[0] or h>=best:continue
        area+=(reference[0]-c)*(best-h);best=h
    return float(area)


def front(rows):
    # Reuse the validated scalar sweep, preserving all physical ties.
    if not rows:return []
    from statistical import pareto
    return [rows[i] for i in pareto(np.array([r['objectives'][0] for r in rows]),np.array([r['objectives'][1] for r in rows]))]


def case_domain(data,cfg,size,barrio,mode,window,model,fit_root):
    fit=read(fit_root/'model.json')
    if not fit['admissible']:return None,fit
    base,cs=load_physical_case(size,barrio,mode)
    from context_history import EventGroups
    from statistical_objective import ModelDomain
    events=[e for e in data['events'] if int(e['year']) in window_years(window)]
    d=ModelDomain(base,cs,EventGroups(events),len(window_years(window)),dict(zip(fit['unit_ids'],fit['rates'])),model,fit['route_units'])
    return d,fit


def optimize(d,cfg,out,size):
    from search import run as search
    budget_cfg=cfg['exploration'];records=[];archive={};all_seen={};provenance={};curves=[]
    # Strict, outcome-independent upper bounds: any exact cover has at most n tours.
    reference=[len(d.clients)*max(t.cost for t in d.tours)*1.01+1.,len(d.clients)*max(t.history for t in d.tours)*1.01+1.]
    cache_identity=hashlib.sha256(json.dumps(dict(tours=[(t.reference.path_id,t.mask,t.cost,t.history) for t in d.tours],model=d.model,years=d.observed.years,runtime=cfg.get('_runtime'),search_sha=sha(CODE_HERE/'search.py'),framework_sha=sha(CODE_HERE/'framework.py')),sort_keys=True).encode()).hexdigest()
    shared=Path(cfg['_cache_root'])/'search'/cache_identity
    from evaluation_logging import EvaluationLog
    observer=EvaluationLog(out,reference,cfg.get('_logging',{}),hypervolume) if cfg.get('_logging',{}).get('enabled',True) else None
    job_refs={}
    def job(method,parameter,seed,budget,screen,scales=None):
        spec=dict(method=method,parameter=parameter,seed=seed,budget=budget,screen=screen,normalization=scales)
        key=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()[:20];path=shared/(key+'.json')
        atomic(out/'CURRENT.json',dict(stage='optimization',status='Running',job=key,**spec))
        reused=path.exists();started=time.perf_counter()
        if path.exists():
            saved=read(path)
            if saved['input_identity']!=cache_identity or saved['spec']!=spec:raise ValueError('Search cache identity changed')
            result=saved['result']
            if saved.get('result_sha256')!=hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest():raise ValueError('Changed shared search cache payload')
        else:
            original_evaluate=d.evaluate
            if observer:observer.begin(key,spec)
            def logged_evaluate(plan):
                value=original_evaluate(plan)
                if observer:observer.record(plan,value)
                return value
            d.evaluate=logged_evaluate
            try:result=search(d,method,parameter,seed,budget,warm_start=False,maximum_screenings=screen,normalization_scales=scales)
            finally:
                d.evaluate=original_evaluate
                if observer:observer.flush()
            atomic(path,dict(input_identity=cache_identity,spec=spec,result=result,result_sha256=hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()))
        job_refs[key]=dict(path=str(path),sha256=sha(path));atomic(out/'JOB_REFERENCES.json',job_refs)
        if observer:observer.end(key,result,reused)
        winner=result.get('winner')
        records.append(dict(job=key,**spec,reused=reused,current_elapsed_seconds=time.perf_counter()-started,feasible_found=result['feasible_found'],proposals=result['proposals'],screenings=result['score_screenings'],screening_cap_reached=result['screening_budget_exhausted'],elapsed_seconds=result['elapsed_seconds'],selected_identity=winner['physical_identity'] if winner else None,selected_cost=winner['objectives'][0] if winner else None,selected_historical=winner['objectives'][1] if winner else None,failure_interpretation=None if result['feasible_found'] else 'Heuristic failure, not certified infeasibility'))
        for r in result['archive']:
            evaluated=d.evaluate(r['plan'])
            if max(abs(a-b) for a,b in zip(r['objectives'],[evaluated['cost']['total_eur'],evaluated['linear_observed_index']]))>1e-8 or r['physical_identity']!=evaluated['historical']['physical_identity']:raise ValueError('Cached heuristic archive failed current-domain evaluation')
            identity=r['physical_identity'];all_seen[identity]=r;provenance.setdefault(identity,[]).append(spec)
        archive.clear();archive.update({r['physical_identity']:r for r in front(list(all_seen.values()))})
        return result
    prior_hv=0.;stagnation=0;normalization=None;previous_ids=set()
    for round_index,setting in enumerate(budget_cfg['rounds']):
        limit=setting['proposals'][str(size)];screen=setting['screenings'];seeds=setting['seeds']
        endpoints=[]
        for method in ('cost','history'):
            for seed in seeds:
                result=job(method,None,seed,limit,screen)
                if result['winner']:endpoints.append(result['winner']['objectives'])
        if not endpoints:raise ValueError('Heuristic construction found no complete feasible solution')
        if normalization is None:
            low=np.min(endpoints,axis=0);high=np.max(endpoints,axis=0);span=high-low
            # Degenerate endpoint range uses a prospective domain bound, not the exact front.
            span=np.where(span>1e-9,span,np.maximum(np.asarray(reference)-low,1.))
            normalization=[float(span[0]),float(span[1]),float(low[0]),float(low[1])]
        round_weights=list(cfg['weights'])
        if round_index and cfg['adaptive_weights']:
            rows=list(archive.values());round_weights=[0.,1.]
            def pick(w):return min(rows,key=lambda r:w*(r['objectives'][0]-normalization[2])/normalization[0]+(1-w)*(r['objectives'][1]-normalization[3])/normalization[1])
            for a,b in zip(cfg['weights'],cfg['weights'][1:]):
                if pick(a)['physical_identity']!=pick(b)['physical_identity']:
                    round_weights.extend(round(float(v),8) for v in np.arange(a+.01,b-.001,.01))
            round_weights=sorted(set(round_weights))[:cfg['maximum_adaptive_weights']]+[1.]
        for w in sorted(set(round_weights)):
            for seed in seeds:job('weighted',w,seed,limit,screen,normalization)
        lo=min(r['objectives'][1] for r in archive.values());hi=max(r['objectives'][1] for r in archive.values())
        targets=list(np.linspace(lo,hi,cfg['epsilon_intervals']+1))
        if round_index:
            ordered=sorted({r['objectives'][1] for r in archive.values()});gaps=sorted(zip(ordered,ordered[1:]),key=lambda v:-(v[1]-v[0]))
            targets=[lo,hi]+[(a+b)/2 for a,b in gaps[:cfg['maximum_epsilon_targets']-2]]
            targets += [r['parameter'] for r in records if r['method']=='epsilon' and not r['feasible_found']]
            targets=sorted(set(targets))[:cfg['maximum_epsilon_targets']]
        for epsilon in sorted(set(targets)):
            for seed in seeds:job('epsilon',float(epsilon),seed,limit,screen,normalization)
        hv=hypervolume(archive.values(),reference);physical=len(archive);vectors=[]
        for r in archive.values():
            if not any(max(abs(a-b) for a,b in zip(r['objectives'],v))<=1e-9 for v in vectors):vectors.append(r['objectives'])
        improvement=(hv-prior_hv)/max(reference[0]*reference[1],1e-30)
        new_ids=len(set(archive)-previous_ids);previous_ids=set(archive)
        no_new_vectors=bool(curves and len(vectors)==curves[-1]['vectors'] and not new_ids)
        stagnation=stagnation+1 if improvement<=budget_cfg['minimum_relative_hv_improvement'] and no_new_vectors else 0
        curves.append(dict(round=round_index,hypervolume=hv,relative_hv_improvement=improvement,vectors=len(vectors),physical_solutions=physical,new_physical_archive_ids=new_ids,search_calls=len(records),proposal_effort=sum(r['proposals'] for r in records),screenings=sum(r['screenings'] for r in records)))
        atomic(out/'discovery.json',dict(reference=reference,curves=curves,normalization=normalization,exact_information_used_for_search=False))
        prior_hv=hv
        if stagnation>=budget_cfg['stagnant_rounds']:break
    for r in archive.values():
        validated=d.validate(r['plan']);r.update(model=d.model,historical_units=d.units,observed_linear_reference=validated['observed_linear_reference'],cost=validated['cost'],lengths=validated['lengths'],nodal=validated['nodal'],operational=validated.get('operational'),coverage=validated['lengths']['valid_linear_m']/validated['lengths']['annotated_m'],provenance=provenance[r['physical_identity']])
    atomic(out/'front.json',list(archive.values()));atomic(out/'portfolio.json',list(all_seen.values()));csvout(out/'searches.csv',records)
    if observer:observer.close()
    cert=[]
    # Independent references are deliberately run AFTER all heuristic jobs.
    if cfg.get('_exact_enabled',True) and size==8 and size<=cfg.get('exact_threshold',10):
        from framework import exact_dp
        path=out/'exact_finite.json'
        if not path.exists():atomic(path,dict(kind='exact_finite_domain',**exact_dp(d,cfg['exact_label_limit'])))
        cert.append(read(path))
    elif cfg.get('_exact_enabled',True) and size<=cfg.get('exact_threshold',10):
        targets=[None]+[float(v) for v in np.linspace(min(r['objectives'][1] for r in archive.values()),max(r['objectives'][1] for r in archive.values()),cfg['exact_epsilon_samples'])]
        for objective,target in [('cost',v) for v in targets]+[('history',None)]:
            path=out/'exact'/ (hashlib.sha256(str((objective,target)).encode()).hexdigest()[:16]+'.json')
            if not path.exists():atomic(path,dict(objective=objective,**exact_epsilon(d,target,objective,time_limit=cfg['solver_seconds'],threads=cfg['solver_threads'])))
            cert.append(read(path))
    atomic(out/'references.json',cert)
    cost=np.array([t.cost for t in d.tours]);history=np.array([t.history for t in d.tours])
    gaps=[]
    for reference_row in cert:
        if reference_row.get('kind')=='exact_finite_domain':
            for v in reference_row['front']:
                target=v['objectives'];eligible=[r for r in archive.values() if r['objectives'][1]<=target[1]+1e-9]
                gaps.append(dict(objective='cost',epsilon=target[1],certified=True,reference_value=target[0],heuristic_value=min((r['objectives'][0] for r in eligible),default=None),gap=min((r['objectives'][0]-target[0] for r in eligible),default=None)))
            continue
        objective=reference_row.get('objective','cost');eps=reference_row.get('epsilon');eligible=[r for r in archive.values() if eps is None or r['objectives'][1]<=eps+1e-9]
        if reference_row.get('objectives'):
            k=0 if objective=='cost' else 1
            gaps.append(dict(objective=objective,epsilon=eps,certified=reference_row.get('exact'),interpretation='Certified optimum difference' if reference_row.get('exact') else 'Time-limited incumbent difference, not proven optimality gap',heuristic_value=min((r['objectives'][k] for r in eligible),default=None),reference_value=reference_row['objectives'][k],gap=min((r['objectives'][k]-reference_row['objectives'][k] for r in eligible),default=None)))
    atomic(out/'gaps.json',gaps)
    atomic(out/'domain.json',dict(tours=len(d.tours),orders=len({t.reference.order for t in d.tours}),tour_partitions='registered complete tours only',physical_domain_sha256=hashlib.sha256(json.dumps([(t.reference.path_id,t.mask,t.cost) for t in d.tours]).encode()).hexdigest(),
                                 distinct_tour_histories=len(set(t.history for t in d.tours)),history_min=min(t.history for t in d.tours),history_max=max(t.history for t in d.tours),
                                 singleton_orders=sum(len(t.reference.order)==1 for t in d.tours),prefix_reachability_missing=sum(t.reference.order[:i] not in {s.reference.order for s in d.tours} for t in d.tours for i in range(1,len(t.reference.order))),
                                 tour_cost_history_correlation=float(np.corrcoef(cost,history)[0,1]) if cost.std()>0 and history.std()>0 else None,
                                 front_scope='Heuristic-observed; exact reference remains independent',normalization=normalization))


def robustness(d,data,cfg,out,optimization,mode,years):
    """Conditional fixed-solution parameter/event sensitivity; never mislabeled reoptimization."""
    rows=read(optimization/'portfolio.json');ids=data['ids'];L=np.array(data['lengths']);y=counts(data,mode,years)
    if cfg.get('_exact_enabled',True) and len(d.clients)<=8 and cfg.get('exact_n8_robustness',True):
        known={tuple(r['plan']):r['physical_identity'] for r in rows};expanded=[]
        for plan in partitions(d.tours,len(d.clients),cfg['maximum_exact_plans']):
            lengths={k:sum(d.base.tours[i].result['lengths'][k] for i in plan) for k in d.base.tours[0].result['lengths']}
            expanded.append(dict(plan=list(plan),physical_identity=known.get(tuple(plan)),physical_tour_ids=[d.tours[i].reference.path_id for i in plan],objectives=[sum(d.tours[i].cost for i in plan),sum(d.tours[i].history for i in plan)],lengths=lengths,nodal=None))
        rows=expanded
        atomic(out/'EXACT_PLAN_MAP.json',[dict(plan=r['plan'],physical_identity=r['physical_identity'],physical_tour_ids=r['physical_tour_ids']) for r in rows])
    details=[];n=len(rows);values=np.zeros((n,len(ids)));index={u:i for i,u in enumerate(ids)}
    for j,row in enumerate(rows):
        for i in row['plan']:
            for u,length in d.coefficients[i]['unit_lengths_m'].items():
                if u in index:values[j,index[u]]+=length/1000
    regional=[e for e in data['events'] if int(e['year']) in years]
    eligible=[e for e in regional if e['participation'][GROUP[mode]] and e['spatial_assignment']['state']=='corridor' and e['spatial_assignment']['unit'] in index]
    context=dict(model=d.model,mode=mode,years=years,seed=cfg['bootstrap_seed'],source=cfg.get('_scientific_sources',cfg['_sources']),runtime=cfg.get('_runtime'),bandwidth=getattr(d,'bandwidth',None))
    field_id=hashlib.sha256(json.dumps(context,sort_keys=True).encode()).hexdigest()[:20]
    cache=Path(cfg['_cache_root'])/'uncertainty'/field_id
    def field(name,events,bandwidth=None,period_years=None):
        p=cache/(name+'.json')
        from portable_runtime import file_lock
        with file_lock(str(p)+'.lock',blocking=True):
            if p.exists():
                saved=read(p);result=saved['result']
                if saved.get('sha256')!=hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest():raise ValueError('Changed uncertainty cache payload')
                return result
            selected=[e for e in events if e['participation'][GROUP[mode]] and e['spatial_assignment']['state']=='corridor' and e['spatial_assignment']['unit'] in index];Y=period_years or len(years)
            sample=np.zeros(len(ids))
            for e in selected:sample[index[e['spatial_assignment']['unit']]]+=1
            if d.model=='kde':
                points=[]
                for e in selected:
                    loc=data['points'][e['event_id']]
                    from statistical_data import PROJECT
                    points.append(np.array(PROJECT(loc['lon'],loc['lat']))/1000)
                result=dict(estimable=bool(points),rates=[axis_kde_rate(data['axes'][u],points,bandwidth or d.bandwidth,Y) for u in ids] if points else None)
            else:
                fitted=fit_count(d.model,sample,L,Y);result=dict(estimable=fitted['admissible'],fit=fitted,rates=rate(fitted,L,sample,Y).tolist() if fitted['admissible'] else None)
            atomic(p,dict(result=result,sha256=hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()));return result
    for b in range(cfg['bootstrap_replicates']):
        rng=np.random.default_rng(cfg['bootstrap_seed']+b);sampled=[]
        for year in years:
            block=[e for e in regional if int(e['year'])==year]
            if block:sampled.extend(block[i] for i in rng.integers(0,len(block),len(block)))
        result=field('B'+str(b),sampled)
        if not result['estimable']:details.append(dict(draw=b,estimable=False));continue
        h=values@np.asarray(result['rates'])
        from statistical import pareto
        selected=pareto(np.array([r['objectives'][0] for r in rows]),h)
        details.append(dict(draw=b,estimable=True,indices=h.tolist(),front=[rows[i]['physical_identity'] for i in selected if rows[i]['physical_identity'] is not None],efficient_plan_indices=selected,scope='Exact N8 finite domain' if len(d.clients)<=8 and cfg.get('exact_n8_robustness',True) else 'Fixed discovered heuristic portfolio',bandwidth_conditional=d.model=='kde'))
        if b%10==0:atomic(out/'bootstrap_partial.json',details)
    deletion=[]
    chosen=sorted(eligible,key=lambda e:hashlib.sha256(e['event_id'].encode()).hexdigest())[:cfg['maximum_event_deletions']]
    for e in chosen:
        result=field('LOO'+hashlib.sha256(e['event_id'].encode()).hexdigest()[:16],[v for v in regional if v['event_id']!=e['event_id']])
        deletion.append(dict(event_id=e['event_id'],unit=e['spatial_assignment']['unit'],estimable=result['estimable'],indices=(values@np.asarray(result['rates'])).tolist() if result['estimable'] else None))
        atomic(out/'single_event_deletions.json',dict(selection='Outcome-independent identity-hash cap; not exhaustive',tested=len(deletion),eligible=len(eligible),rows=deletion))
    atomic(out/'bootstrap.json',details)
    # Existing annual/2021 sensitivity remains explicit and uses the same units/associations.
    temporal=[]
    for period in ([y] for y in years):
        result=field('annual-'+str(period[0]),[e for e in regional if e['year'] in period],period_years=1)
        h=values@np.array(result['rates']) if result['estimable'] else None
        from statistical import pareto
        temporal.append(dict(year=period[0],estimable=result['estimable'],indices=h.tolist() if h is not None else None,efficient_plan_indices=pareto(np.array([r['objectives'][0] for r in rows]),h) if h is not None else None,scope='Fixed-solution retrospective annual field; KDE bandwidth held fixed. Forward validation is separate.'))
    atomic(out/'temporal.json',temporal)
    stress=counts(data,mode,[2021,2023,2024,2025]);fit=fit_count(d.model,stress,L,4) if d.model!='kde' else None
    atomic(out/'2021_stress.json',dict(years=[2021,2023,2024,2025],compatibility_unresolved=True,observed_years=4,indices=(values@rate(fit,L,stress,4)).tolist() if fit and fit['admissible'] else None,scope='Fixed-solution exploratory sensitivity, not validated historical rate; KDE2021 positional compatibility not certified and is excluded'))
    sensitivity=[]
    if d.model=='kde':
        for h in cfg['validation']['bandwidths_km']:
            result=field('bandwidth-'+str(h),regional,h);sensitivity.append(dict(bandwidth_km=h,indices=(values@np.asarray(result['rates'])).tolist(),selected_for_primary=h==d.bandwidth))
    atomic(out/'bandwidth_sensitivity.json',sensitivity)
    csvout(out/'coverage.csv',[dict(physical_identity=r['physical_identity'],valid_linear_m=r['lengths']['valid_linear_m'],invalid_denominator_m=r['lengths']['invalid_denominator_m'],intersection_m=r['lengths']['intersection_m'],unassociated_m=r['lengths']['unassociated_m'],observed_coverage=r.get('coverage'),estimated_additional_support_m=0.) for r in rows])
    grid=read(HERE/'statistical.json');diagnostics=[]
    for minimum in grid['minimum_valid_fractions']:
        for maximum in grid['maximum_unknown_fractions']:
            accepted=[r for r in rows if r['lengths']['valid_linear_m']/r['lengths']['annotated_m']>=minimum-1e-12 and r['lengths']['unassociated_m']/r['lengths']['annotated_m']<=maximum+1e-12]
            diagnostics.append(dict(kind='original_fraction_grid',minimum_valid_fraction=minimum,maximum_unknown_fraction=maximum,eligible=len(accepted),efficient_physical=len(front(accepted))))
    for maximum in grid['maximum_unknown_metres']:
        accepted=[r for r in rows if maximum is None or r['lengths']['unassociated_m']<=maximum+1e-9]
        diagnostics.append(dict(kind='original_absolute_grid',maximum_unknown_metres=maximum,eligible=len(accepted),efficient_physical=len(front(accepted))))
    csvout(out/'coverage_sensitivity.csv',diagnostics)


def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--stage',required=True);p.add_argument('--folder',type=Path,required=True);p.add_argument('--model');p.add_argument('--mode');p.add_argument('--window');p.add_argument('--size',type=int);p.add_argument('--neighborhood');a=p.parse_args()
    cfg=read(a.config);out=a.folder.resolve()
    os.environ['PARETO_CASE_ROOT']=cfg['_case_root']
    if a.neighborhood and a.mode:
        cfg=dict(cfg,_output=str(Path(cfg['_output'])/'neighborhoods'/a.neighborhood/'modes'/a.mode),neighborhoods=[a.neighborhood],modes=[a.mode])
    for relative,expected in dict(cfg['_sources'],**cfg.get('_inputs',{})).items():
        if sha((Path(cfg['_code_root'])/relative) if relative in cfg['_sources'] else (PROJECT/relative))!=expected:raise RuntimeError('Campaign source/input changed during execution: '+relative)
    if sealed(out):print('Verified complete stage; reused',out);return
    allowed=Path(PROJECT)
    if not out.is_relative_to(Path(PROJECT)/'outputs') and not out.is_relative_to(Path(PROJECT)/'cache'):raise ValueError('Output must stay in root outputs/cache')
    out.mkdir(parents=True,exist_ok=True)
    from isolation import install_guard
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(out),TMP=str(out));install_guard(allowed)
    def offline(event,args):
        if event in ('socket.connect','socket.connect_ex','socket.getaddrinfo'):raise RuntimeError('Statistical campaign is offline; no new routing')
    sys.addaudithook(offline)
    from statistical_data import OLD
    if not sealed(OLD/'history'):raise ValueError('Historical source seal failed; no automatic reconstruction')
    data=population();years=window_years(a.window) if a.window else [2024,2025]
    root=Path(cfg['_output']);label=f'{a.window}-{a.model}-{a.mode}'
    if a.stage=='population':
        atomic(out/'population.json',dict(unit_ids=data['ids'],reference_lengths_km=data['lengths'],target=data['target'],years=[2021,2023,2024,2025],source_events='biobjective/runs/extension-007/history/2021+2023-2025.json',source_support='outputs/harmonized-history/support',raw_event_records_duplicated=False))
        csvout(out/'summary.csv',[dict(mode=m,years=w,eligible_units=len(data['ids']),zero_confirmed_units=int((counts(data,m,window_years(w))==0).sum()),confirmed_events=int(counts(data,m,window_years(w)).sum()),zero_interpretation=data['target']) for m in cfg['modes'] for w in cfg['windows']])
        atomic(out/'covariates.json',dict(used=['reference_length_km'],available=['axis coordinates for blocked validation','literal layer/level/bridge/tunnel signature','OSM lineage and named streets'],missing=['comparable modal traffic intensity','professional courier exposure','validated historical network topology'],nkde=nkde_admission()))
    elif a.stage=='fitting':
        try:fitting(data,a.model,a.mode,years,cfg,out)
        except (np.linalg.LinAlgError,FloatingPointError,OverflowError) as error:
            atomic(out/'model.json',dict(model=a.model,admissible=False,reason='Numerical estimation failure: '+repr(error),traceback=traceback.format_exc()))
    elif a.stage in ('optimization','robustness'):
        fitroot=Path(cfg['_fitting_root'])/label
        if not sealed(fitroot):raise ValueError('Fitting/validation prerequisite incomplete: '+str(fitroot))
        d,fit=case_domain(data,cfg,a.size,a.neighborhood,a.mode,a.window,a.model,fitroot)
        if d is None:atomic(out/'EXCLUDED.json',dict(model=a.model,reason=fit.get('reason','inadmissible')))
        else:
            try:
                if a.stage=='optimization':optimize(d,cfg,out,a.size)
                else:
                    d.bandwidth=fit.get('bandwidth_km');optimization=root/'optimization'/f'{a.window}-{a.model}-N{a.size}-{a.neighborhood}-{a.mode}'
                    if not sealed(optimization):raise ValueError('Optimization prerequisite incomplete')
                    robustness(d,data,cfg,out,optimization,a.mode,years)
            finally:d.base.oracle.close()
    elif a.stage=='reporting':report(cfg,out)
    elif a.stage=='catalogue-plan':
        evidence=[]
        for folder in (root/'optimization').glob('*') if (root/'optimization').exists() else []:
            if not (folder/'domain.json').exists():continue
            meta=read(folder/'domain.json');gaps=read(folder/'gaps.json');curve=read(folder/'discovery.json')['curves']
            evidence.append(dict(case=folder.name,**meta,positive_certified_gaps=sum(r.get('certified') and r.get('gap') is not None and r['gap']>1e-8 for r in gaps),discovery=curve,recommendation='Resolve heuristic/reference gaps before attributing sparsity solely to physical catalogue; any future requests remain separate'))
        atomic(out/'PLAN.json',dict(executable_routing=False,requests=0,evidence=evidence,reason='No physical domain expansion during common-domain statistical comparison',future_selection='If stabilized: examine missing prefixes/partitions and same-order physical alternatives, select by geometry/topology/hash not historical outcomes; keep new domain separate',maximum_future_requests=cfg['future_catalogue_request_cap'],requires_separate_registration=True))
    atomic(out/'CURRENT.json',dict(stage=a.stage,status='Completed'))
    seal(out)


def report(cfg,out):
    root=Path(cfg['_output']);rows=[];fits=[];schedules=[];discoveries=[];gaps=[];diversity=[];uncertainty=[]
    # A partial targeted run must not seal an apparently complete campaign report.
    expected={f'{w}-{m}-{mode}' for w in cfg['windows'] for m in cfg['models'] for mode in cfg['modes']}
    for label in expected:
        if not sealed(Path(cfg['_fitting_root'])/label):raise ValueError('Reporting prerequisite missing: fitting '+label)
    for w in cfg['windows']:
        for m in cfg['models']:
            if m=='nkde':continue
            for n in cfg['sizes']:
                for b in cfg['neighborhoods']:
                    for mode in cfg['modes']:
                        label=f'{w}-{m}-N{n}-{b}-{mode}'
                        for stage in ('optimization','robustness'):
                            if not sealed(root/stage/label):raise ValueError('Reporting prerequisite missing: '+stage+' '+label)
    for folder in sorted(Path(cfg['_fitting_root']).glob('*')) if Path(cfg['_fitting_root']).exists() else []:
        if folder.name in expected and sealed(folder):fits.append(dict(case=folder.name,parameter_record=str(folder/'model.json'),**{k:v for k,v in read(folder/'model.json').items() if k not in ('unit_ids','rates')}))
    for folder in sorted((root/'optimization').glob('*')) if (root/'optimization').exists() else []:
        if not sealed(folder) or (folder/'EXCLUDED.json').exists():continue
        meta=read(folder/'domain.json');records=read(folder/'front.json');discovery=read(folder/'discovery.json')
        diversity.append(dict(case=folder.name,**meta))
        discoveries.extend(dict(case=folder.name,**r) for r in discovery['curves'])
        gaps.extend(dict(case=folder.name,**r) for r in read(folder/'gaps.json'))
        with (folder/'searches.csv').open(encoding='utf-8',newline='') as f:schedules.extend(dict(case=folder.name,**r) for r in csv.DictReader(f))
        for r in records:
            op=r.get('operational') or {}
            rows.append(dict(case=folder.name,physical_identity=r['physical_identity'],cost_eur=r['objectives'][0],historical=r['objectives'][1],historical_units=r['historical_units'],observed_reference=r['observed_linear_reference'],distance_m=op.get('total_distance_m'),summed_tour_minutes=op.get('summed_tour_duration_min'),tours=op.get('tour_count'),pushing_bike_m=op.get('pushing_bike_m'),valid_m=r['lengths']['valid_linear_m'],invalid_denominator_m=r['lengths']['invalid_denominator_m'],intersection_m=r['lengths']['intersection_m'],unassociated_m=r['lengths']['unassociated_m'],coverage=r['coverage'],nodal=json.dumps(r['nodal']),physical_domain_sha256=meta['physical_domain_sha256']))
        figure(folder,records,discovery,out)
    domains={}
    for r in rows:domains.setdefault('-'.join(r['case'].split('-')[-3:]),set()).add(r['physical_domain_sha256'])
    if any(len(v)>1 for v in domains.values()):raise ValueError('Incompatible physical domains across model/window comparisons')
    csvout(out/'solutions.csv',rows)
    csvout(out/'scalarizations.csv',schedules);csvout(out/'discovery.csv',discoveries);csvout(out/'exact_gaps.csv',gaps);csvout(out/'physical_domain.csv',diversity)
    for folder in (root/'robustness').glob('*') if (root/'robustness').exists() else []:
        if sealed(folder) and not (folder/'EXCLUDED.json').exists():
            draws=read(folder/'bootstrap.json');valid=[r for r in draws if r['estimable']]
            uncertainty.append(dict(case=folder.name,draws=len(draws),estimable=len(valid),scope=valid[0]['scope'] if valid else 'No estimable draws',kde_bandwidth_conditional=folder.name.split('-')[2]=='kde'))
            if valid:
                array=np.array([r['indices'] for r in valid]);intervals=np.quantile(array,[.025,.5,.975],axis=0)
                atomic(out/(folder.name+'-stress-intervals.json'),dict(lower=intervals[0].tolist(),median=intervals[1].tolist(),upper=intervals[2].tolist(),interpretation='Conditional event-resampling stress bands, not post-selection predictive confidence guarantees',source=str(folder)))
    csvout(out/'robustness.csv',uncertainty)
    atomic(out/'model_suitability.json',fits)
    (out/'SUMMARY.md').write_text('# Statistical biobjective campaign\n\nAll fronts are separate by model, historical window, neighborhood and modality. Historical scales are not pooled. Partial observed support is unchanged; model-based values are estimates, not observed crashes or individual probabilities.\n\nEvaluated efficient physical solutions: '+str(len(rows))+'\n\nModel fitting/exclusions: model_suitability.json. Search schedules, independent references, cumulative discovery and physical-domain diagnostics remain in per-case folders. Uncertainty uses the full finite N8 plan domain where enumerable; larger cases condition on the discovered portfolio, not unrestricted search. Model selection never uses front cardinality.\n',encoding='utf-8')


def figure(folder,rows,discovery,out):
    from extension_figures import canvas_module
    module,_=canvas_module();c=module.Canvas(1200,850);points=read(folder/'portfolio.json')
    population_scope='Retained per-job archives only; not all evaluated solutions'
    if (folder/'evaluated_solutions.sqlite').exists():
        import sqlite3
        with sqlite3.connect('file:'+(folder/'evaluated_solutions.sqlite').as_posix()+'?mode=ro',uri=True) as db:points=[dict(objectives=[a,b]) for a,b in db.execute('SELECT c,h FROM solutions')]
        state=read(folder/'evaluation_log.json');population_scope='Logged full evaluated population' if state['population_complete_for_finished_logged_jobs'] else 'Logged population; interrupted/unlogged work may be missing'
    xs=[r['objectives'][0] for r in points];ys=[r['objectives'][1] for r in points]
    lo=[min(xs),min(ys)];hi=[max(xs),max(ys)]
    for i in (0,1):
        span=hi[i]-lo[i] if hi[i]-lo[i]>1e-12 else max(abs(lo[i])*.05,1.)
        lo[i]=max(0.,lo[i]-.15*span);hi[i]+=.15*span
    def xy(v):return (130+(v[0]-lo[0])/(hi[0]-lo[0])*980,650-(v[1]-lo[1])/(hi[1]-lo[1])*500)
    for i in range(6):
        x=130+980*i/5;y=650-500*i/5
        c.line(x,150,x,650);c.line(130,y,1110,y)
        c.text(x,690,f'{lo[0]+(hi[0]-lo[0])*i/5:.3g}',22,'middle')
        c.text(110,y+6,f'{lo[1]+(hi[1]-lo[1])*i/5:.3g}',22,'end')
    for r in points:
        x,y=xy(r['objectives']);c.point(x,y,'#999999',4)
    grouped=[]
    for row in sorted(rows,key=lambda r:r['objectives']):
        match=next((g for g in grouped if max(abs(a-b) for a,b in zip(g[0],row['objectives']))<=1e-9),None)
        if match:match[1].add(row['physical_identity'])
        else:grouped.append([row['objectives'],{row['physical_identity']}])
    if (folder/'exact_finite.json').exists():
        for reference in read(folder/'exact_finite.json')['distinct_front_vectors']:
            x,y=xy(reference['objectives']);c.point(x,y,'#25313b',13,diamond=True);c.point(x,y,'#ffffff',9,diamond=True)
    coords=[xy(v) for v,ids in grouped]
    for a,b in zip(coords,coords[1:]):c.line(*a,*b,'#c62828',1.)
    for (v,ids),(x,y) in zip(grouped,coords):
        c.point(x,y,'#c62828',7)
        if len(ids)>1:c.text(x+12,y-12,'x'+str(len(ids)),22)
    c.text(130,45,folder.name,24)
    c.text(130,80,'Grey: evaluated records; red: nondominated; hollow black: exact',23)
    c.text(130,115,'Historical units: '+rows[0]['historical_units'],19)
    c.text(620,735,'Operating cost (EUR)',27,'middle')
    c.text(130,790,'Partial historical/model score; nodal component separate.',20)
    c.text(130,825,population_scope+'; lines are visual guides only.',20)
    target=out/'figures';target.mkdir(exist_ok=True)
    (target/(folder.name+'.svg')).write_text('\n'.join(c.svg+['</svg>']),encoding='utf-8')
    c.image.save(target/(folder.name+'.png'),dpi=(400,400))
    atomic(target/(folder.name+'.json'),dict(distinct_vectors=len(grouped),represented_vectors=len(coords),physical_solutions=len(rows),reference=discovery['reference'],interpolation=False))
    curves=discovery['curves']
    dense=(folder/'convergence.jsonl').exists()
    if dense:curves=[json.loads(line) for line in (folder/'convergence.jsonl').read_text().splitlines() if line]
    if dense:curves=[dict(v,proposal_effort=v['evaluation_calls'],vectors=v['archived_solutions']) for v in curves]
    if curves:
        chart=module.Canvas(1200,700)
        xmax=max(1,max(r['proposal_effort'] for r in curves))
        low_hv=min(r['hypervolume'] for r in curves);high_hv=max(r['hypervolume'] for r in curves)
        hv_span=max(high_hv-low_hv,abs(high_hv)*.01,1.);ymin=low_hv-.1*hv_span;ymax=high_hv+.1*hv_span
        xmax*=1.10
        chart.text(100,45,folder.name+' - cumulative discovery',25)
        chart.line(120,100,120,540);chart.line(120,540,1100,540)
        locations=[(120+980*r['proposal_effort']/xmax,540-420*(r['hypervolume']-ymin)/(ymax-ymin)) for r in curves]
        for a,b in zip(locations,locations[1:]):chart.line(*a,*b,'#c62828',1.)
        for r,(x,y) in zip(curves,locations):
            chart.point(x,y,'#c62828',6)
            if len(curves)<=8:chart.text(x,y-15,str(r['vectors'])+' vectors',18,'middle')
        for i in range(6):
            chart.text(120+980*i/5,575,f'{xmax*i/5:.3g}',20,'middle')
            chart.text(105,545-420*i/5,f'{ymin+(ymax-ymin)*i/5:.6g}',20,'end')
        chart.text(600,625,'Full evaluation calls (including repeats)' if dense else 'Completed-job proposal attempts; round-end logs only',23,'middle')
        chart.text(120,675,'Y: unchanged fixed-reference HV; logged samples and visual guides only.',20)
        (target/(folder.name+'-discovery.svg')).write_text('\n'.join(chart.svg+['</svg>']),encoding='utf-8')
        chart.image.save(target/(folder.name+'-discovery.png'),dpi=(400,400))




_original_optimize=optimize
def optimize(d,cfg,out,size):
    from portable_runtime import file_lock
    key=hashlib.sha256(json.dumps([d.model,d.mode,d.observed.years,[t.reference.path_id for t in d.tours]]).encode()).hexdigest()
    with file_lock(Path(cfg['_cache_root'])/'locks'/(key+'.lock'),blocking=True):return _original_optimize(d,cfg,out,size)

if __name__=='__main__':main()
