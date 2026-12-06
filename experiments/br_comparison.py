"""Frozen, sequential BR-v2 comparison on existing prepared domains; no acquisition."""
import argparse,copy,dataclasses,datetime,json,os,subprocess,sys,time,shutil
from pathlib import Path
from bootstrap import PROJECT,CODE,activate
activate()
from src.arc_routing.common import read,save,sha,key,load_rules,peak_rss
from src.arc_routing.result_stream import job_metadata,iter_rows
from experiments.combined_rates_pilot import preflight,compute,certify,annotate
from src.arc_routing.combined_history import CombinedFixedPlanDP
from src.arc_routing.combined_pipeline import compile_catalogue
from src.arc_routing.dp_search import DPOracle
from src.arc_routing.spatial import load_context
from portable_runtime import file_lock

REFERENCES={
 'A':'outputs/arc/controlled-br-v2/BR-G0/A/N20/B04/driving',
 'B':'outputs/arc/controlled-br-v2/BR-G0/B/N8/B10/driving',
 'C':'outputs/arc/controlled-cache-v1/C/N20/B10/walking'}

def load_case(name,base=None,config=None,endpoint_rule="canonical"):
    reference=PROJECT/REFERENCES[name];original=read(reference/'IDENTITY.json');domain=original['domain']
    source=Path(domain['source']);cfg=copy.deepcopy(config if config is not None else read(reference/'resolved-config.json'))
    for filename,field in [('catalogue.json','catalogue_sha256'),('instance.json','instance_sha256'),('partition.json','partition_sha256')]:
        if sha(source/filename)!=domain[field]:raise ValueError('Prepared input changed:'+filename)
    for component,digest in domain['rates'].items():
        if sha(PROJECT/cfg['rates'][source.name][component])!=digest:raise ValueError('Rate identity changed')
    if sha(PROJECT/cfg['intersection_groups'])!=domain['group_sha256']:raise ValueError('Physical groups changed')
    receipt,bundles=preflight(cfg)
    if not receipt['ready']:raise ValueError(receipt)
    bundle=bundles[source.name];cat=read(source/'catalogue.json');inst=read(source/'instance.json');part=read(source/'partition.json')
    _,index,_,_=compile_catalogue(dict(cat,paths={},pairs=[]),base or load_context(),bundle)
    if endpoint_rule!='canonical':
        from src.arc_routing.intersection_visits import PathVisitIndex
        previous=index;index=PathVisitIndex(previous.ev,visit_policy='circulation',endpoint_rule=endpoint_rule);index.intersection_aliases=previous.intersection_aliases
    aliases=bundle.payload.get('intersection_aliases',{});priority={'lineage':4,'context_accepted':3,'candidate':2,'rejected':0}
    for pid,path in cat['paths'].items():
        ledger=[]
        for piece in path['ledger']:
            evidence={}
            for e in piece['evidence']:
                uid=aliases.get(e['unit'],e['unit']);new=dict(e,unit=uid)
                if uid not in evidence or priority.get(e['status'],1)>priority.get(evidence[uid]['status'],1):evidence[uid]=new
            ledger.append(dict(piece,evidence=list(evidence.values())))
        index.add(pid,ledger)
    _,_,rules,costfn=load_rules();rule=rules[source.name]
    actual_index=key({pid:dataclasses.asdict(v) if dataclasses.is_dataclass(v) else repr(v) for pid,v in index.paths.items()})
    inputs=dict(domain,index_sha256=actual_index,endpoint_rule=endpoint_rule,source=str(source))
    # Freeze the original targets, not endpoints found by a new variant.
    if not cfg.get('fixed_epsilon_jobs'):
        cfg['fixed_epsilon_jobs']=sorted([[m['epsilon'],m['alpha']] for f in (reference/'jobs').glob('*.json') if (m:=job_metadata(f))['epsilon'] is not None])
    assert len(cfg['fixed_epsilon_jobs'])==3
    assert cfg['iterations']==100 and cfg['patience']==20 and cfg.get('candidate_limit',12)==12
    cfg.update(certified_search=True,certification_cache_entries=0,dp_adoption_cases=[])
    cfg.pop('maximum_job_seconds',None)
    return cfg,cat,inst,rule,costfn,index,part,bundle,inputs,reference

def prepare(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    base=load_context();gates=read(root/'PREPARATION.json') if (root/'PREPARATION.json').exists() else {}
    for name in ['A','B','C']:
        if (root/(name+'-GATE.json')).exists() and read(root/(name+'-GATE.json'))['passed']:continue
        started=time.perf_counter()
        try:
            cfg,cat,inst,rule,costfn,index,part,bundle,domain,reference=load_case(name,base)
            engine=CombinedFixedPlanDP(bundle,cat,inst,rule,visit_index=index,exclude_origin=False,partition=part,require_complete_visits=True,**cfg['search_limits'])
            plan=tuple((i,) for i in range(1,len(inst['clients'])+1))
            missing=[i for (i,) in plan if not engine.fixed_tour((i,))]
            if missing:
                save(root/(name+'-CANONICAL.json'),dict(passed=False,missing_singleton_customers=missing,rule='canonical0.2m',selection_not_based_on_cost_or_H=True))
                if name!='A':raise ValueError('Canonical0.2 cannot certify singleton customers:'+str(missing))
                cfg,cat,inst,rule,costfn,index,part,bundle,domain,reference=load_case(name,base,endpoint_rule='adaptive')
                engine=CombinedFixedPlanDP(bundle,cat,inst,rule,visit_index=index,exclude_origin=False,partition=part,require_complete_visits=True,**cfg['search_limits'])
                if any(not engine.fixed_tour((i,)) for (i,) in plan):raise ValueError('Adaptive authorized fallback also blocked')
            labels=engine.plan_front(plan);chosen=engine.select(labels,.5)
            if chosen is None:raise ValueError('No complete feasible singleton plan')
            assembly=DPOracle(cat,inst,rule,bundle.corridor_rates({u for p in cat['paths'].values() for u in p['unit_lengths_m']}),.5,engine=engine)
            row=annotate(assembly.assemble(plan,[engine.materialize_tour(t) for t in chosen.parts]))
            validation=certify([row],cat,inst,rule,bundle,costfn,index,part)
            gates[name]=dict(passed=True,domain=domain,config=cfg,threshold_source=str(reference/'resolved-config.json'),fixed_epsilon_jobs=cfg['fixed_epsilon_jobs'],preparation_seconds=time.perf_counter()-started,validation=validation,initial_objectives=row['objectives'],not_transferred_to_search=True)
            if name=='B':
                # Explicit prior exact-domain equivalence plus identical current index.
                old=read(reference/'IDENTITY.json')['domain']
                if domain['index_sha256']!=old['index_sha256']:raise ValueError('B exact domain index differs')
                exact=read(reference/'exact.json');assert exact['complete']
                gates[name]['exact_reference']=dict(file=str(reference/'exact.json'),sha256=sha(reference/'exact.json'),scope=exact['scope'])
            save(root/(name+'-GATE.json'),gates[name]);print('PREPARED',name,flush=True)
        except Exception as error:
            gates[name]=dict(passed=False,error=repr(error),preparation_seconds=time.perf_counter()-started)
            save(root/(name+'-GATE.json'),gates[name]);print('BLOCKED',name,repr(error),flush=True)
        save(root/'PREPARATION.json',gates)
    return gates

def worker(root,name,strategy,seed,deadline):
    root=Path(root);gate=read(root/(name+'-GATE.json'))
    if not gate['passed']:raise ValueError('Prepared gate failed')
    started=time.perf_counter();cfg,cat,inst,rule,costfn,index,part,bundle,domain,reference=load_case(name,config=gate['config'],endpoint_rule=gate['domain']['endpoint_rule'])
    if domain!=gate['domain']:raise ValueError('Frozen prepared domain changed')
    cfg.update(pilot_seed=seed,guide_strategy=strategy,execution_start_cutoff=deadline,execution_stop_deadline=deadline)
    case=root/name/strategy/str(seed)/('N'+str(len(inst['clients'])))/domain['source'].split('\\')[-2]/reference.name
    case.mkdir(parents=True,exist_ok=True)
    sources={str(f.relative_to(CODE)):sha(f) for folder in ['src','experiments'] for f in sorted((CODE/folder).rglob('*.py'))}
    identity=dict(domain=domain,config=cfg,sources=sources)
    with file_lock(case/'RUN.lock',native=True):
        if (case/'IDENTITY.json').exists() and read(case/'IDENTITY.json')!=identity:raise ValueError('Resume identity changed')
        save(case/'IDENTITY.json',identity);save(case/'resolved-config.json',cfg)
        save(case/'PREPARED.json',dict(preparation_seconds=time.perf_counter()-started,domain=domain,no_new_acquisition=True))
        if name=='B' and not (case/'exact.json').exists():
            exact=gate['exact_reference'];assert sha(exact['file'])==exact['sha256'];shutil.copyfile(exact['file'],case/'exact.json');save(case/'EXACT_REFERENCE_PROVENANCE.json',exact)
        if (case/'COMPLETE.json').exists():return read(case/'COMPLETE.json')
        result=compute(cfg,(case,cat,inst,rule,costfn,index,part),bundle)
        save(case/'TIMING.json',dict(wall_seconds=time.perf_counter()-started,preparation_seconds=read(case/'PREPARED.json')['preparation_seconds'],peak_rss_bytes=peak_rss()))
        return result

# Reporting uses only retained certified output, never guides/acquisition weights.
def report(root,destination=None):
    import csv,statistics,math
    from framework import nondominated
    from statistical_campaign import hypervolume
    from evolution import igd_plus
    root=Path(root);destination=Path(destination) if destination else root;destination.mkdir(parents=True,exist_ok=True);datasets=[];pooled={};exact={};bounds={}
    for complete in sorted(root.glob('*/*/*/N*/*/*/COMPLETE.json')):
        folder=complete.parent;name=folder.parents[4].name;strategy=folder.parents[3].name;seed=int(folder.parents[2].name)
        cached=folder/'REPORT_INPUT.json'
        if destination!=root and not cached.exists():continue
        if cached.exists():cells=read(cached)
        else:
            cells=[];jobcache=[(f,job_metadata(f)) for f in (folder/'jobs').glob('*.json')]
            best_targets=read(folder/'epsilon_best.json')
            for method in ['weighted_sum','epsilon_constraint']:
                path=folder/'method-fronts'/('dp-'+method+'.json');physical=0;values=set()
                for r in iter_rows(path,'item'):physical+=1;values.add(tuple(r['objectives']))
                vectors=[r['objectives'] for r in nondominated([dict(objectives=list(v)) for v in values])]
                jobs=[(f,m) for f,m in jobcache if m['method']==method];plans=set()
                for file,m in jobs:
                    with (folder/'plan-fronts'/(file.stem+'.jsonl')).open(encoding='utf-8') as stream:
                        for line in stream:
                            header=line.split(',"reused_scalarization_independent_DP"',1)[0]+'}'
                            plans.add(tuple(tuple(t) for t in json.loads(header)['plan']))
                cells.append(dict(case=name,strategy=strategy,seed=seed,method=method,folder=str(folder),vectors=vectors,jobs=[(str(f),m) for f,m in jobs],physical=physical,unique_plans=len(plans),timing=[read(folder/'timings'/f.name) for f,m in jobs],best_targets=best_targets if method=='epsilon_constraint' else []))
            save(cached,cells)
        for cell in cells:
            cell=dict(cell,folder=folder,jobs=[(Path(f),m) for f,m in cell['jobs']]);datasets.append(cell)
            pooled.setdefault(name,[]).extend(dict(objectives=v) for v in cell['vectors'])
        if (folder/'exact.json').exists():exact[name]=[r['objectives'] for r in read(folder/'exact.json')['front']]
    rows=[];epsilon=[];reference_cache={}
    for data in datasets:
        name=data['case'];vs=data['vectors']
        if name not in reference_cache:
            pool=nondominated([dict(objectives=list(v)) for v in sorted({tuple(r['objectives']) for r in pooled[name]})])
            reference=exact.get(name,[r['objectives'] for r in pool])
            all_values=[r['objectives'] for r in pooled[name]]+reference
            low=[min(v[k] for v in all_values) for k in (0,1)];scale=[max(1e-12,max(v[k] for v in all_values)-low[k]) for k in (0,1)]
            bounds[name]=dict(lower=low,range=scale,reference=[1.05,1.05],reference_kind='exact' if name in exact else 'empirical pooled completed controls',reference_vectors=len(reference),reference_is_distinct_exact_objective_set=True)
            reference_cache[name]=(reference,low,scale)
        reference,low,scale=reference_cache[name]
        normalized=[dict(objectives=[(v[k]-low[k])/scale[k] for k in (0,1)]) for v in vs]
        jobmeta=[m for f,m in data['jobs']];timing=data['timing']
        physical=data['physical']
        row={k:data[k] for k in ['case','strategy','seed','method']}
        canonical_result=read(data['folder']/'COMPLETE.json')['methods']['dp'][data['method']]
        row.update(vectors=canonical_result['nondominated_vectors'],exact_numerical_vectors=len(vs),physical=physical,hypervolume=hypervolume(normalized,[1.05,1.05]),igd_plus=igd_plus(vs,reference,scale),reference='exact acquired-domain' if name in exact else 'empirical pooled completed controls',minimum_cost=min((v[0] for v in vs),default=None),minimum_H=min((v[1] for v in vs),default=None),exact_recovered=canonical_result['exact_vectors_recovered'] if name in exact else None,epsilon_targets_met=sum(m['epsilon_target_met'] is True for m in jobmeta),job_seconds=sum(m['seconds'] for m in jobmeta),iterations=sum(m['stats'].get('search_iterations',0) for m in jobmeta),sum_job_distinct_plans=sum(m['stats'].get('distinct_plans',0) for m in jobmeta),peak_rss_bytes=max((m.get('peak_rss_bytes',0) for m in jobmeta),default=0),preparation_seconds=read(data['folder']/'PREPARED.json')['preparation_seconds'])
        for field in ['search_seconds_including_DP','DP_seconds','materialization_seconds','archive_seconds','certification_seconds','job_write_seconds']:row[field]=sum(t[field] for t in timing)
        complete=read(data['folder']/'COMPLETE.json');row['consolidation_and_reporting_case_seconds']=complete['consolidation_and_reporting_seconds'];row['front_export_case_seconds']=complete['front_export_seconds']
        for target in data['best_targets']:
            best=target['best']['objectives'] if target['best'] is not None else None
            bound=target['epsilon'];optimum=min((v[0] for v in exact.get(name,[]) if v[1]<=bound+1e-8),default=None)
            epsilon.append(dict(case=name,strategy=data['strategy'],seed=data['seed'],epsilon=bound,found=best is not None,best_cost=best[0] if best else None,H=best[1] if best else None,exact_optimal_cost=optimum,absolute_gap=best[0]-optimum if best and optimum is not None else None,relative_gap=(best[0]-optimum)/optimum if best and optimum else None))
        row['unique_plans']=data['unique_plans']
        row['plan_evaluation_requests']=sum(m['stats'].get('requests',0) for m in jobmeta)
        row['jobs_terminated_patience']=sum(m['stats'].get('termination_patience',0) for m in jobmeta)
        row['jobs_terminated_iteration_limit']=sum(m['stats'].get('search_iterations',0)>=m['iterations'] and not m['stats'].get('termination_patience',0) for m in jobmeta)
        rows.append(row)
    def csvwrite(file,values):
        if not values:return
        import io
        stream=io.StringIO(newline='');w=csv.DictWriter(stream,fieldnames=list(values[0]));w.writeheader();w.writerows(values)
        path=destination/file;tmp=path.with_suffix('.tmp')
        with tmp.open('w',encoding='utf-8',newline='') as output:output.write(stream.getvalue())
        tmp.replace(path)
    csvwrite('RESULTS.csv',rows);csvwrite('EPSILON.csv',epsilon)
    aggregates=[];paired=[]
    for name in sorted(pooled):
        for method in ['weighted_sum','epsilon_constraint']:
            for strategy in ['BR-G0','BR-T0']:
                group=[r for r in rows if (r['case'],r['method'],r['strategy'])==(name,method,strategy)]
                for metric in ['hypervolume','igd_plus','vectors','exact_numerical_vectors','physical','minimum_cost','minimum_H','exact_recovered','epsilon_targets_met','job_seconds','unique_plans','sum_job_distinct_plans','plan_evaluation_requests','iterations','jobs_terminated_patience','jobs_terminated_iteration_limit','peak_rss_bytes','preparation_seconds','search_seconds_including_DP','DP_seconds','materialization_seconds','archive_seconds','certification_seconds','job_write_seconds','consolidation_and_reporting_case_seconds','front_export_case_seconds']:
                    values=[r[metric] for r in group if r[metric] is not None]
                    if values:aggregates.append(dict(case=name,method=method,strategy=strategy,metric=metric,n=len(values),mean=statistics.mean(values),median=statistics.median(values),std=statistics.stdev(values) if len(values)>1 else None,minimum=min(values),maximum=max(values)))
            for seed in [101,202,303,404,505]:
                group={r['strategy']:r for r in rows if (r['case'],r['method'],r['seed'])==(name,method,seed)}
                if len(group)==2:
                    for metric in ['hypervolume','igd_plus','job_seconds','unique_plans','vectors','exact_recovered','epsilon_targets_met','plan_evaluation_requests']:
                        if all(group[v][metric] is not None for v in group):paired.append(dict(case=name,method=method,seed=seed,metric=metric,geometric=group['BR-G0'][metric],triangular=group['BR-T0'][metric],geometric_minus_triangular=group['BR-G0'][metric]-group['BR-T0'][metric]))
    csvwrite('AGGREGATES.csv',aggregates);csvwrite('PAIRED.csv',paired)
    epsilon_aggregates=[]
    for name in sorted(pooled):
        for strategy in ['BR-G0','BR-T0']:
            targets=sorted({r['epsilon'] for r in epsilon if r['case']==name and r['strategy']==strategy})
            for target in targets:
                group=[r for r in epsilon if (r['case'],r['strategy'],r['epsilon'])==(name,strategy,target)]
                for metric in ['best_cost','H','absolute_gap','relative_gap']:
                    values=[r[metric] for r in group if r[metric] is not None]
                    epsilon_aggregates.append(dict(case=name,strategy=strategy,epsilon=target,metric=metric,total_seeds=len(group),admissible_found=sum(r['found'] for r in group),n=len(values),mean=statistics.mean(values) if values else None,median=statistics.median(values) if values else None,std=statistics.stdev(values) if len(values)>1 else None,minimum=min(values) if values else None,maximum=max(values) if values else None))
    csvwrite('EPSILON_AGGREGATES.csv',epsilon_aggregates)

    pair_integrity=[]
    cases={(d['case'],d['strategy'],d['seed']):d['folder'] for d in datasets}
    for name in sorted(pooled):
        for seed in [101,202,303,404,505]:
            keys=[(name,v,seed) for v in ['BR-G0','BR-T0']]
            if not all(k in cases for k in keys):continue
            left,right=[read(cases[k]/'IDENTITY.json') for k in keys]
            config=lambda identity:{k:v for k,v in identity['config'].items() if k!='guide_strategy'}
            def scientific(identity):
                return {k.replace('\\','/'):v for k,v in identity['sources'].items() if k.replace('\\','/').startswith(('src/arc_routing/','src/optimization/')) or k.replace('\\','/') in ('src/science/framework.py','experiments/combined_rates_pilot.py')}
            entry=dict(case=name,seed=seed,identical_domain=left['domain']==right['domain'],identical_configuration_except_distribution=config(left)==config(right),identical_scientific_sources=scientific(left)==scientific(right))
            entry['passed']=all(entry[k] for k in ['identical_domain','identical_configuration_except_distribution','identical_scientific_sources']);pair_integrity.append(entry)
    save(destination/'PAIR_INTEGRITY.json',pair_integrity)

    save(destination/'REPORT.json',dict(normalization_bounds=bounds,case_cohorts={n:dict(completed=len({(x['strategy'],x['seed']) for x in datasets if x['case']==n}),expected=10,complete=len({(x['strategy'],x['seed']) for x in datasets if x['case']==n})==10) for n in pooled},vector_count_convention='vectors: certified COMPLETE canonical greedy max-norm1e-9 distinct_vectors count; exact_numerical_vectors: unrounded diagnostic count; empirical IGD+ reference is a distinct objective set, not discovery-frequency weighted',completed_method_cells=len(rows),completed_cases=len(datasets)//2,normalization='Shared case-wise min/range over all completed methods/variants/seeds and exact reference where available; provisional until cohort closed',hypervolume_reference=[1.05,1.05],rows=rows,epsilon=epsilon,provisional=True))
    (destination/'summary.md').write_text('# Comparaci?n BR-v2 (provisional)\n\n'+str(len(datasets)//2)+' combinaciones completas. Ver RESULTS.csv,EPSILON.csv,AGGREGATES.csv y PAIRED.csv. Referencia IGD+ exacta solo B; A/C usan el frente emp?rico com?n de las ejecuciones completadas. Normalizaci?n com?n por escenario; DP es parte del tiempo de b?squeda. Preparaci?n y consolidaci?n de caso repetidas en filas de m?todo: no sumar dos veces. Sin superioridad general ni optimalidad global.\n',encoding='utf-8')

def coordinate(root):
    root=Path(root);deadline='2026-12-04T05:45:00+00:00';hard=datetime.datetime.fromisoformat(deadline).timestamp();launch=datetime.datetime(2026,12,4,5,0,tzinfo=datetime.timezone.utc).timestamp()
    plan=[(name,seed,strategy) for name in ['A','B'] for seed in [101,202,303,404,505] for strategy in ['BR-G0','BR-T0']]+[('C',seed,strategy) for seed in [101,202,303,404,505] for strategy in ['BR-G0','BR-T0']]
    save(root/'PLAN.json',dict(tasks=plan,deadline=deadline,no_new_after='2026-12-04T05:00:00+00:00',seed101_rerun_reason='New official code, cache off and frozen explicit endpoint rules; legacy jobs preserved',controller_pid=os.getpid()))
    with file_lock(root/'CONTROLLER.lock',native=True):
        for name,seed,strategy in plan:
            if time.time()>=launch:break
            if not read(root/(name+'-GATE.json'))['passed']:continue
            complete=list((root/name/strategy/str(seed)).glob('N*/*/*/COMPLETE.json'))
            if complete:continue
            stamp=name+'-'+strategy+'-'+str(seed);log=root/'logs';log.mkdir(exist_ok=True)
            with (log/(stamp+'.log')).open('a') as stdout,(log/(stamp+'.err')).open('a') as stderr:
                cmd=[sys.executable,'-B','-m','experiments.br_comparison','--stage','worker','--root',str(root),'--case',name,'--strategy',strategy,'--seed',str(seed),'--deadline',deadline]
                child=subprocess.Popen(cmd,cwd=CODE,stdout=stdout,stderr=stderr,env=dict(os.environ,PARETO_PROJECT_ROOT=str(PROJECT),PYTHONHASHSEED='101',PYTHONPATH=str(CODE)))
                save(root/'ACTIVE.json',dict(controller_pid=os.getpid(),worker_pid=child.pid,command=cmd,case=name,strategy=strategy,seed=seed,started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
                while child.poll() is None:
                    if time.time()>=hard+300:child.terminate();break
                    time.sleep(3)
                code=child.wait()
                save(root/'STATUS.json',dict(last=[name,strategy,seed],returncode=code,updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
                try:report(root)
                except Exception as error:save(root/'REPORT_ERROR.json',dict(error=repr(error),case=stamp))
                # Preserve independent scenarios after a failed case; never loop-retry.
                if code:print('PENDING',stamp,code,flush=True)
                else:print('COMPLETE',stamp,flush=True)
                state=PROJECT/'docs/others/OVERNIGHT_STATE.json'
                if state.exists():
                    current=read(state);current.update(updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),phase='BR comparison running',last_completed=[name,strategy,seed] if not code else None,active_processes=[dict(pid=os.getpid(),task='BR controller')],next_step='Monitor outputs/arc/br-comparison-20261204/STATUS.json; resume same controller only if not alive');save(state,current)
        report(root);save(root/'CONTROLLER_DONE.json',dict(finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),deadline=deadline))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',required=True,type=Path);ap.add_argument('--report-output',type=Path);ap.add_argument('--stage',choices=['prepare','worker','coordinate','report'],required=True);ap.add_argument('--case',choices=['A','B','C']);ap.add_argument('--strategy',choices=['BR-G0','BR-T0']);ap.add_argument('--seed',type=int,choices=[101,202,303,404,505]);ap.add_argument('--deadline',default='2026-12-04T05:45:00+00:00');a=ap.parse_args()
    if a.stage=='prepare':prepare(a.root)
    elif a.stage=='coordinate':coordinate(a.root)
    elif a.stage=='report':report(a.root,a.report_output)
    else:worker(a.root,a.case,a.strategy,a.seed,a.deadline)
if __name__=='__main__':main()
