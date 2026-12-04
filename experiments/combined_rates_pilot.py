"""Staged, resumable combined-indicator pilot. No fitting or benchmark generation.

Preflight never contacts OSRM. Run only after final statistical delivery; old
campaigns are read solely for frozen instance bytes, never old fronts or seeds.
"""
import argparse,contextlib,copy,datetime,json,time,shutil
from pathlib import Path
from bootstrap import PROJECT,CODE,activate
activate()
from src.arc_routing.common import read,save,sha,key,load_rules,peak_rss
from src.arc_routing.combined_pipeline import merge_rate_bundles,compile_catalogue,CombinedGuideOracle
from src.arc_routing.combined_history import CombinedFixedPlanDP,evaluate_combined
from src.arc_routing.dp_search import DPOracle
from src.arc_routing.path_exact import held_karp
from src.arc_routing.search import solve_native
from src.arc_routing.certified_search import solve_certified
from src.arc_routing.path_dp import epsilon_guide
from src.arc_routing.certification_cache import VisitReplayCache
from src.arc_routing.pareto_archive import ParetoArchive
from src.arc_routing.result_stream import iter_rows,job_metadata,consolidate_jobs,selected_rows,write_array
from src.arc_routing.spatial import load_context,transfer
from src.arc_routing.osrm import dataset
from src.arc_routing.catalogue import acquire
from experiments.path_dp_study import archive_add,validate_rows
from extension_projection import distinct_vectors
from framework import nondominated

def vector_recovery_count(exact,rows):
    return sum(any(max(abs(a-b) for a,b in zip(v,q['objectives']))<=1e-9 for q in rows) for v in distinct_vectors(nondominated(exact)))

def preflight(cfg):
    missing=[];bundles={};invalid=[];groups=None
    group_file=cfg.get("intersection_groups")
    if group_file:
        if (PROJECT/group_file).is_file():groups=read(PROJECT/group_file)
        else:missing.append(dict(mode="all",component="intersection_groups",path=group_file))
    for mode,components in cfg['rates'].items():
        for component,name in components.items():
            if not (PROJECT/name).is_file():missing.append(dict(mode=mode,component=component,path=name))
        if all((PROJECT/name).is_file() for name in components.values()):
            try:bundles[mode]=merge_rate_bundles(read(PROJECT/components['corridors']),read(PROJECT/components['intersections']),mode=mode,years=cfg['years'],intersection_groups=groups)
            except ValueError as e:invalid.append(dict(mode=mode,error=str(e)))
    reasons=[]
    if missing:reasons.append('Missing delivered rate artifacts')
    if invalid:reasons.append('Invalid delivered rate artifacts')
    if not cfg.get('statistical_delivery_confirmed'):reasons.append('Final statistical delivery/assignment compatibility not yet confirmed')
    return dict(ready=not reasons,reasons=reasons,missing=missing,available_modes=list(bundles),invalid=invalid,new_experiments=0),bundles

def frozen_instance(size,area,mode):
    root=PROJECT/'outputs/arc/definitive/20261128T125420Z'
    if size==20 and area=='B08' and mode=='driving':root=PROJECT/'outputs/arc/continuity-20261130/N20'
    file=root/f'N{size}/{area}/instance.json'
    return read(file),file

def prepared_catalogue(original,spec):
    """Import only hash-pinned acquired physical paths, never optimization results."""
    file=PROJECT/spec['path']
    if sha(file)!=spec['sha256']:raise ValueError('Prepared path archive changed')
    candidate=read(file)
    if candidate['snaps']!=original['snaps']:raise ValueError('Prepared path archive changed frozen service points')
    for pid,path in original['paths'].items():
        other=candidate['paths'].get(pid)
        if other is None or any(other.get(k)!=path.get(k) for k in ['body','distance_m','duration_s','travel_cost_eur','origin','destination']):
            raise ValueError('Prepared path archive changed an original physical path')
    return candidate

def prepare(cfg,out,size,area,mode,bundle,*,context_override=None):
    case=out/f'N{size}/{area}/{mode}';case.mkdir(parents=True,exist_ok=True)
    spec=cfg.get('versioned_instances',{}).get(f'N{size}/{area}')
    if spec:
        file=PROJECT/spec['path']
        if sha(file)!=spec['sha256']:raise ValueError('Versioned benchmark changed')
        instance=read(file)
    else:instance,file=frozen_instance(size,area,mode)
    manifest=case/'INSTANCE_PROVENANCE.json'
    if manifest.exists() and sha(file)!=read(manifest)['sha256']:raise ValueError('Frozen benchmark changed')
    save(manifest,dict(source=str(file),sha256=sha(file),generation_seed=('deterministic reserve order documented in '+str(file.parent/'SELECTION_RULE.json')+'; optimization seed is separate') if spec else 'preserved from original benchmark; optimization seed is separate'))
    local_instance=case/'instance.json'
    if local_instance.exists() and sha(local_instance)!=sha(file):raise ValueError('Local frozen benchmark bytes changed')
    if not local_instance.exists():shutil.copyfile(file,local_instance)
    context=context_override if context_override is not None else load_context();_,_,rules,costfn=load_rules();rule=rules[mode]
    cached=case/'catalogue-raw.json';start=time.perf_counter()
    if cached.exists():cat=read(cached)
    else:
        tr,trmeta=transfer(context,PROJECT/'cache/arc/combined-transfer',delivered_support=True)
        context._arc_transfer_identity=tr['identity']
        hosts={};datasets={}
        for preference in cfg['acquisition_preferences']:
            name=preference['name'];settings=dict(cfg,unknown_guard_seconds_per_km=preference['guard'])
            hosts[name],datasets[name]=dataset(mode,name,preference['alpha'],{},tr,settings,rule,rate_bundle=bundle,historical_objective='combined')
        fields={'combined_corridor_component':{u:r['mean'] for u,r in bundle.payload.get('corridors',{}).items() if r['mean'] is not None}}
        cat=acquire(instance,mode,hosts,context,fields,PROJECT/'cache/arc/combined-requests',rule,cfg['profiles'][mode],neighborhood=area,support_policy="final_rates")
        save(case/'datasets.json',datasets);save(case/'transfer.json',trmeta);save(cached,cat)
    override=cfg.get('prepared_catalogues',{}).get(f'N{size}/{area}/{mode}')
    if override:
        cat=prepared_catalogue(cat,override)
        save(case/'CATALOGUE_SOURCE.json',override)
    reference=cfg.get('continuation_reference_catalogues',{}).get(f'N{size}/{area}/{mode}')
    if reference and (PROJECT/reference).exists():
        old=read(PROJECT/reference);certs=dict(cat.get('path_transitions',{}));added=0
        signatures={};witnesses={}
        def signature(paths,pid,source):
            cache_key=(source,pid)
            if cache_key not in signatures:
                path=paths[pid];body=path.get('body') or read(Path(path['body_file']));leg=body['routes'][0]['legs'][0]
                signatures[cache_key]=key(dict(nodes=leg['annotation']['nodes'],distances=leg['annotation']['distance'],durations=leg['annotation']['duration'],distance=leg['distance'],duration=leg['duration'],step_geometry=[c for st in leg['steps'] for c in st['geometry']['coordinates']]))
            return signatures[cache_key]
        for k,r in old.get('path_transitions',{}).items():
            ids=[r.get('incoming'),r.get('outgoing')]
            if not r.get('valid') or r.get('kind')!='exact_full_path_pair' or any(pid not in cat['paths'] for pid in ids):continue
            if any(abs(cat['paths'][pid]['distance_m']-old['paths'][pid]['distance_m'])>.11 or abs(cat['paths'][pid]['duration_s']-old['paths'][pid]['duration_s'])>.11 for pid in ids):continue
            if cat['snaps'][r['stop']]['location']!=old['snaps'][r['stop']]['location']:continue
            witness=Path(r['witness'])
            if str(witness) not in witnesses:witnesses[str(witness)]=witness.is_file() and sha(witness)==r['witness_sha256']
            if not witnesses[str(witness)] or any(signature(cat['paths'],pid,'current')!=signature(old['paths'],pid,'original') for pid in ids):continue
            certs[k]=r;added+=1
        cat['path_transitions']=certs;save(case/'CONTINUATION_REUSE.json',dict(source=reference,sha256=sha(PROJECT/reference),compatible_pairs=added,no_paths_or_costs_changed=True))
    if hasattr(context,'bind'):context.bind(cat)
    cat,index,partition,report=compile_catalogue(cat,context,bundle)
    if context_override is not None:
        for pid,path in cat['paths'].items():
            path['approved_approximation_pieces']=[r for r in report['verified_lineage_recoveries'] if r['path_id']==pid and r['rule'].startswith('approved_')]
        save(case/'ACCESS_APPROXIMATION.json',dict(policy='researcher-approved bounded adjacent-street/physical-intersection approximation',maximum_snap_m=context.tolerance,short_fragment_m=context.short,physical_distance_added_m=0,physical_time_added_s=0,original_hub=instance['depot'],existing_service_snap=cat['snaps'][0],postal_snap_is_geocoding_displacement_not_a_new_physical_edge=True,proofs=list(context.approximations.values())))
    save(case/'SUPPORT.json',report);save(case/'partition.json',partition);save(case/'catalogue.json',cat)
    if report['missing_od_pairs'] and not cfg.get('allow_sparse_supported_domain'):raise ValueError('No fully supported candidate path for OD pairs '+str(report['missing_od_pairs']))
    if cfg.get('allow_sparse_supported_domain'):
        eligibility=CombinedFixedPlanDP(bundle,cat,instance,rule,visit_index=index,exclude_origin=False,partition=partition,require_complete_visits=True,**cfg['search_limits'])
        missing=[i for i in range(1,len(instance['clients'])+1) if not eligibility.fixed_tour((i,))]
        if missing:raise ValueError('No certified independent service tour for customers '+str(missing))
    save(case/'PREPARED.json',dict(complete=True,preprocessing_seconds=time.perf_counter()-start,paths=len(cat['paths']),distinct_paths_per_od={str((r['u'],r['v'])):len(r['paths']) for r in cat['pairs']},instance_sha256=sha(file),catalogue_sha256=sha(case/'catalogue.json')))
    return case,cat,instance,rule,costfn,index,partition

def certify(rows,cat,instance,rule,bundle,costfn,index,partition):
    rates=bundle.corridor_rates({u for p in cat['paths'].values() for u in p['unit_lengths_m']})
    def historical(row):
        used={pid for t in row['tours'] for pid in t['path_ids']}
        local_cat=dict(cat,paths={pid:cat['paths'][pid] for pid in used})
        local_partition=dict(partition,paths={pid:partition['paths'][pid] for pid in used})
        c=evaluate_combined(bundle,local_cat,[t['path_ids'] for t in row['tours']],visit_index=index,exclude_origin=False,partition=local_partition)
        if not c['historical_objective_complete']:raise ValueError('Incomplete historical objective cannot be certified')
        occurrences=[cat['paths'][pid] for tour in row['tours'] for pid in tour['path_ids']]
        approximate=[r for path in occurrences for r in path.get('approved_approximation_pieces',[])]
        if approximate:
            linear=[r for r in approximate if r['proof']['kind']=='corridor']
            node_units={u for r in approximate if r['proof']['kind']=='intersection' for u in (r['proof'].get('units') or [r['proof']['unit']])}
            row['spatial_approximation']=dict(approximated_corridor_m=sum(r['metres'] for r in linear),approximated_intersection_m=sum(r['metres'] for r in approximate if r['proof']['kind']=='intersection'),linear_approximate_H=sum(r['metres']/1000*bundle.payload['corridors'][r['unit']]['mean'] for r in linear),nodal_approximation_H_upper_bound=sum(n*bundle.payload['intersections'][u]['mean'] for u,n in c['accepted_visits'].items() if u in node_units),nodal_bound_definition='Visits to any physical unit touched by approximated membership; includes mixed direct/approximated episodes',physical_distance_added_m=0,physical_time_added_s=0,scope='Approved spatial approximation on actual archived modal paths; not direct geometric identity or door-to-door certification')
            row['historical_evaluation_scope']='Complete under explicitly approved bounded spatial approximation; direct and approximated contributions separate'
        row.update(historical_components=c,historical_evaluation_complete=True,
            historical_evaluation_scope=('Complete under approved spatial approximation; direct and approximated contributions separate' if approximate else 'Complete computation on delivered statistical support; not complete safety or individual probability'),
            historical_objective_is_partial=False,full_route_historical_index=c['combined_objective'],
            unknown_m=c['unsupported_m'],intersection_m=c['intersection_supported_m'],combined_spatial_coverage=c['combined_spatial_coverage'])
        return c['combined_objective']
    return validate_rows(rows,cat,instance,rule,rates,costfn,historical_evaluator=historical)

def annotate(row):
    row.update(historical_objective_kind='approved_combined_corridor_intersection',historical_units='assigned-event-equivalents/year',
        historical_linear=sum(t['historical_linear'] for t in row['tours']),historical_nodal=sum(t['historical_nodal'] for t in row['tours']))
    return row

def compute(cfg,prepared,bundle,*,smoke=False):
    case,cat,instance,rule,costfn,index,partition=prepared
    replay_index=VisitReplayCache(index, cfg.get("certification_cache_entries",0))
    from src.arc_routing.path_dp import DeadlineReached
    launch_limit=datetime.datetime.fromisoformat(cfg['execution_start_cutoff']).timestamp() if cfg.get('execution_start_cutoff') else float('inf')
    stop_limit=datetime.datetime.fromisoformat(cfg['execution_stop_deadline']).timestamp() if cfg.get('execution_stop_deadline') else float('inf')
    def start_gate():
        if time.time()>=launch_limit:raise DeadlineReached('No new experimental job after local06:00 deadline')
    def engine():return CombinedFixedPlanDP(bundle,cat,instance,rule,visit_index=index,exclude_origin=False,partition=partition,require_complete_visits=True,deadline=stop_limit,**cfg['search_limits'])
    rates=bundle.corridor_rates({u for p in cat['paths'].values() for u in p['unit_lengths_m']})
    # Shared prospective guide scales derived only from acquired coefficients,
    # never from old optimization results. They are not feasibility bounds.
    guide=engine();n=len(instance['clients']);cscale=max(1.,2*n*max(p['travel_cost_eur'] for p in cat['paths'].values())+n*rule.service_min/60*rule.labor_per_hour)
    path_bound=max(guide.history[pid]+sum((len(summary.interior)+(1 if summary.whole is not None else 2))*guide.visits.rates[uid] for uid,summary in index.paths[pid][1].items()) for pid in cat['paths'])
    hscale=max(1.,2*n*path_bound)
    def job(variant,alpha,epsilon=None):
        name=key(dict(variant=variant,alpha=alpha,epsilon=epsilon,seed=cfg['pilot_seed']))[:16];file=case/'jobs'/(name+'.json')
        if file.exists():
            previous=job_metadata(file)
            if previous.get('complete'):
                if previous.get('result_schema')!='admissible-exploration-v1':raise ValueError('Legacy job schema; use a new run directory')
                return dict(previous,_job_file=str(file))
        start_gate()
        start=time.perf_counter()
        deadline=min(stop_limit,time.time()+cfg['maximum_job_seconds']) if cfg.get('maximum_job_seconds') else stop_limit
        e=guide if variant=='dp' else engine()
        e.begin_job(deadline)
        cls=DPOracle if variant=='dp' else CombinedGuideOracle
        oracle=cls(cat,instance,rule,rates,alpha,epsilon,cscale,hscale,engine=e)
        attempt=case/'attempts'/(name+'-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%f')+'.json')
        observations=0;last_checkpoint=time.perf_counter()
        def partial(error=None):
            write_start=time.perf_counter()
            save(attempt,dict(complete=False,certified=False,variant=variant,alpha=alpha,epsilon=epsilon,optimization_seed=cfg['pilot_seed'],stats=dict(oracle.stats),front=oracle.discovery_front,history=oracle.profile_history,error=error))
            oracle.stats['checkpoint_seconds']+=time.perf_counter()-write_start
        def observe(row):
            e.check()
            nonlocal observations,last_checkpoint
            observations+=1
            if observations%50==0 and time.perf_counter()-last_checkpoint>=30:
                partial();last_checkpoint=time.perf_counter()
        oracle.observer=observe
        # Complete F(S), compact physical-path references, fresh file per job.
        from src.arc_routing.path_dp import objective_front
        journal=case/'plan-fronts'/(name+'.jsonl');journal.parent.mkdir(exist_ok=True)
        seen_plans=set()
        def keep_plan(plan,labels,reused):
            if plan in seen_plans:return
            seen_plans.add(plan);write_start=time.perf_counter()
            with journal.open('a',encoding='utf-8') as stream:
                stream.write(json.dumps(dict(plan=plan,reused_scalarization_independent_DP=reused,method='weighted_sum' if epsilon is None else 'epsilon_constraint',front=[dict(cost=l.cost,history=l.history,duration=l.duration,path_ids=l.paths) for l in objective_front(labels)]),allow_nan=False,separators=(',',':'))+'\n')
            oracle.stats['plan_journal_seconds']+=time.perf_counter()-write_start
        oracle.plan_observer=keep_plan
        if variant=='dp':
            initial_routes=[[i] for i in range(1,n+1)]
            initial=oracle.evaluate(initial_routes)
            save(case/'INITIAL_FEASIBILITY.json',dict(
                feasible=bool(initial.get('feasible')),
                routes=initial_routes,
                objectives=initial.get('objectives'),
                retained=len(oracle.discovery_front)))
        try:
            with (case/'native.log').open('a',encoding='utf-8') as log,contextlib.redirect_stdout(log):
                if variant=='dp' and cfg.get('certified_search',False):
                    solve_certified(oracle,cfg['pilot_seed'],cfg['iterations'],cfg['patience'],cfg.get('candidate_limit',12),cfg.get('guide_strategy','V0'))
                else:
                    solve_native(oracle,cfg['pilot_seed'],cfg['iterations'],cfg['patience'])
        except BaseException as error:
            partial(repr(error));raise
        search_seconds=time.perf_counter()-start
        archive_started=time.perf_counter()
        front=ParetoArchive(annotate(row) for row in oracle.discovery_front).values()
        archive_seconds=time.perf_counter()-archive_started
        if not front:raise ValueError('No complete feasible combined-indicator solution retained')
        cert_before=replay_index.stats.copy()
        cert_start=time.perf_counter();checked=certify(front,cat,instance,rule,bundle,costfn,replay_index,partition)
        for k,v in (replay_index.stats-cert_before).items():oracle.stats["certification_visit_cache_"+k]+=v
        oracle.stats['certification_seconds']+=time.perf_counter()-cert_start
        result=dict(complete=True,variant=variant,method='weighted_sum' if epsilon is None else 'epsilon_constraint',alpha=alpha,epsilon=epsilon,
            epsilon_target_met=None if epsilon is None else any(r['objectives'][1]<=epsilon+1e-8 for r in front),optimization_seed=cfg['pilot_seed'],iterations=cfg['iterations'],patience=cfg['patience'],seconds=time.perf_counter()-start,
            search_strategy='certified_dp_ils' if variant=='dp' and cfg.get('certified_search',False) else 'native',
            epsilon_admissible_vectors=None if epsilon is None else len(distinct_vectors([r for r in front if r['objectives'][1]<=epsilon+1e-8])),
            incumbent=getattr(oracle,'final_incumbent',None),initial_incumbent=getattr(oracle,'initial_incumbent',None),
            cache_provenance='New method-local archive; cached F(S) credited as reused DP, not independent DP computation',
            stats=dict(oracle.stats),engine_stats=dict(e.stats),history=oracle.profile_history,front=front,validation=checked,guide_strategy=cfg.get('guide_strategy','V0'),guide_scales=getattr(oracle,'guide_scales',None),scales=[cscale,hscale],peak_rss_bytes=peak_rss())
        # Keep exploration and admissible outputs separate, after physical replay.
        admissible=front if epsilon is None else [r for r in front if r['objectives'][1]<=epsilon+1e-8]
        result['exploration_front']=front
        result['front']=admissible
        result['epsilon_best']=None if epsilon is None or not admissible else min(admissible,key=lambda r:tuple(r['objectives']))
        result['epsilon_status']=None if epsilon is None else ('admissible_found' if admissible else 'no_admissible_found')
        result['minimum_explored_h']=min(r['objectives'][1] for r in front)
        result['result_schema']='admissible-exploration-v1'
        result['front_rows']=len(admissible)
        write_started=time.perf_counter()
        save(file,result)
        save(case/'timings'/(name+'.json'),dict(search_seconds_including_DP=search_seconds,DP_seconds=oracle.stats['dp_seconds'],materialization_seconds=oracle.stats['materialization_seconds'],archive_seconds=archive_seconds,certification_seconds=oracle.stats['certification_seconds'],job_write_seconds=time.perf_counter()-write_started,DP_is_subset_of_search=True))
        save(case/'PROGRESS.json',dict(last_job=name,completed_jobs=len(list((case/'jobs').glob('*.json')))))
        return dict({k:v for k,v in result.items() if k not in ('front','exploration_front','epsilon_best','history')},_job_file=str(file))
    first=job('dp',0.)
    if smoke:return dict(complete=True,smoke=True,seconds=first['seconds'],solutions=first['front_rows'])
    exact=[];exact_file=case/'exact.json'
    if n==8:
        if exact_file.exists():exact=read(exact_file)['front']
        else:
            start_gate()
            e=CombinedFixedPlanDP(bundle,cat,instance,rule,visit_index=index,exclude_origin=False,partition=partition,require_complete_visits=True,deadline=stop_limit,**cfg['exact_limits'])
            start=time.perf_counter()
            try:labels=held_karp(e)
            except BaseException as error:
                save(case/'EXACT_INCOMPLETE.json',dict(complete=False,error=repr(error),stats=dict(e.stats),seconds=time.perf_counter()-start,optimality_claim=False));raise
            assembly=DPOracle(cat,instance,rule,rates,.5,engine=e)
            exact=[annotate(assembly.assemble([t.order for t in label.parts],[e.tour_row(t) for t in label.parts])) for label in labels]
            if not exact:raise ValueError('No complete exact reference; no global infeasibility claim')
            checked=certify(exact,cat,instance,rule,bundle,costfn,replay_index,partition)
            save(exact_file,dict(complete=True,front=exact,seconds=time.perf_counter()-start,stats=dict(e.stats),validation=checked,
                scope='Exact objective vectors within acquired fully supported directed paths and operational continuations; not entire road network'))
    case_identity=dict(size=n,area=case.parent.name,mode=case.name)
    variants=['baseline','dp'] if case_identity in cfg.get('dp_adoption_cases',[]) else ['dp']
    records=[job(v,a) for v in variants for a in cfg['weights']]
    def references(rs, prefix='front.item'):
        return consolidate_jobs(rs,prefix=prefix)
    def numerical_front(rows):
        # Exhaustive canonical reporting on exact vector representatives, not
        # an alternative incremental archive or rounded acceleration.
        unique={tuple(r['objectives']):r for r in rows}
        return nondominated(list(unique.values()))
    def all_vectors(rs):
        return numerical_front(dict(objectives=r['objectives']) for record in rs for r in iter_rows(record['_job_file']))
    common=numerical_front(exact) if exact else all_vectors(records)
    lo=min(r['objectives'][1] for r in common);hi=max(r['objectives'][1] for r in common)
    targets=[lo] if hi-lo<=1e-9 else sorted({lo+q*(hi-lo) for q in cfg['epsilon_fractions']})
    for v in variants:
        for target,alpha in (cfg['fixed_epsilon_jobs'] if 'fixed_epsilon_jobs' in cfg else [(target,alpha) for target in targets for alpha in ([epsilon_guide(target,lo,hi)] if v=='dp' and cfg.get('certified_search',False) else cfg['epsilon_guides'])]):records.append(job(v,alpha,target))
    consolidation_started=time.perf_counter();export_seconds=0.
    def export(path,rows):
        nonlocal export_seconds
        started=time.perf_counter();write_array(path,rows);export_seconds+=time.perf_counter()-started
    front=references(records); exploration=references(records,'exploration_front.item')
    if exact and any(not any(all(a<=b+1e-9 for a,b in zip(q['objectives'],r['objectives'])) for q in exact) for record in records for r in iter_rows(record['_job_file'])):raise ValueError('Heuristic feasible vector contradicts exact acquired-domain reference')
    export(case/'front.json',selected_rows(records,front))
    export(case/'exploration_front.json',selected_rows(records,exploration,prefix='exploration_front.item'))
    epsilon_best=[]
    for record in records:
        if record['epsilon'] is None:continue
        best=min(iter_rows(record['_job_file']),key=lambda r:tuple(r['objectives']),default=None)
        epsilon_best.append(dict(variant=record['variant'],alpha=record['alpha'],epsilon=record['epsilon'],status=record['epsilon_status'],best=best,minimum_explored_h=record['minimum_explored_h']))
    save(case/'epsilon_best.json',epsilon_best)
    method_archives={}
    for v in variants:
        for method in ['weighted_sum','epsilon_constraint']:
            rs=[r for r in records if r['variant']==v and r['method']==method]
            mf=references(rs);method_archives[v,method]=mf
            export(case/'method-fronts'/(v+'-'+method+'.json'),selected_rows(rs,mf))
            if method=='epsilon_constraint':
                export(case/'method-fronts'/(v+'-epsilon_admissible_front.json'),selected_rows(rs,mf))
                explored=references(rs,'exploration_front.item')
                export(case/'method-fronts'/(v+'-epsilon_exploration_front.json'),selected_rows(rs,explored,prefix='exploration_front.item'))
    count=lambda rows:len(distinct_vectors(numerical_front(rows)))
    recover=lambda rows:vector_recovery_count(exact,rows)
    result=dict(complete=True,solutions=len(front),vectors=count(front.values()),exact_vectors=count(exact) if exact else None,
        methods={v:{m:dict(executed=v in variants,nondominated_vectors=count(all_vectors([r for r in records if r['variant']==v and r['method']==m])) if v in variants else None,exact_vectors_recovered=recover(all_vectors([r for r in records if r['variant']==v and r['method']==m])) if exact and v in variants else None) for m in ['weighted_sum','epsilon_constraint']} for v in ['baseline','dp']},
        exploration_vectors=count(exploration.values()),epsilon_reporting='job-specific admissibility; global front uses weighted and admissible epsilon only',optimization_seconds=sum(x['seconds'] for x in records),optimization_seed=cfg['pilot_seed'],peak_rss_bytes=peak_rss(),new_objective='combined',old_campaign_results_imported=False)
    result['consolidation_and_reporting_seconds']=time.perf_counter()-consolidation_started
    result['front_export_seconds']=export_seconds
    save(case/'COMPLETE.json',result);return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--config',type=Path,default=PROJECT/'configs/combined-rates-pilot.json');ap.add_argument('--stage',choices=['preflight','smoke','n8','n20'],default='preflight');ap.add_argument('--run-id');a=ap.parse_args();cfg=read(a.config)
    receipt,bundles=preflight(cfg)
    if a.stage=='preflight':print(json.dumps(receipt,indent=2));return 0 if receipt['ready'] else 2
    if not cfg.get('statistical_delivery_confirmed') or not bundles:print(json.dumps(receipt,indent=2));return 2
    run_id=a.run_id or datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    if not run_id or Path(run_id).name!=run_id or run_id in ('.','..'):raise ValueError('Run ID must be a single directory name')
    out=PROJECT/cfg['output_root']/run_id;out.mkdir(parents=True,exist_ok=True);print(str(out.resolve()),flush=True)
    from portable_runtime import file_lock
    with file_lock(out/'RUN.lock',native=True):return execute(cfg,a,out,bundles)

def execute(cfg,a,out,bundles):
    sources={str(f.relative_to(CODE)):sha(f) for f in [Path(__file__),*sorted((CODE/'src/arc_routing').glob('*.py'))]}
    identity=key(dict(config=cfg,sources=sources,rates={m:{k:sha(PROJECT/n) for k,n in components.items()} for m,components in cfg['rates'].items()},intersection_groups=sha(PROJECT/cfg['intersection_groups']) if cfg.get('intersection_groups') else None))
    if (out/'RUN.json').exists() and read(out/'RUN.json')['identity']!=identity:raise ValueError('Resume configuration/source/rate identity changed; preserve old run')
    save(out/'RUN.json',dict(identity=identity,config=cfg,sources=sources,seed_policy='frozen instance generation separate from optimization'))
    tasks=[(8,'B10',next(mode for mode in cfg['modes'] if mode in bundles))] if a.stage=='smoke' else [(8 if a.stage=='n8' else 20,area,mode) for area in cfg['neighborhoods'] for mode in cfg['modes']]
    if a.stage!='smoke' and not (out/'SMOKE.json').exists():raise ValueError('Successful initial smoke stage required before N8/N20')
    errors=[]
    for size,area,mode in tasks:
        case=out/f'N{size}/{area}/{mode}'
        if a.stage!='smoke' and (case/'COMPLETE.json').exists():continue
        try:
            if mode not in bundles:raise ValueError('Final statistical delivery unavailable for '+mode)
            if size==20 and not (out/f'N8/{area}/{mode}/COMPLETE.json').exists():raise ValueError('Matching N8 validation must succeed before this N20 pilot')
            prepared=prepare(cfg,out,size,area,mode,bundles[mode]);result=compute(cfg,prepared,bundles[mode],smoke=a.stage=='smoke')
            if a.stage=='smoke':save(out/'SMOKE.json',result)
        except Exception as e:
            save(case/'BLOCKED.json',dict(error=str(e),complete=False));errors.append(dict(size=size,area=area,mode=mode,error=str(e)))
        save(out/'PROGRESS.json',dict(stage=a.stage,blocked=errors,completed_cases=[str(f.relative_to(out)) for f in out.glob('N*/*/*/COMPLETE.json')]))
    print(json.dumps(dict(output=str(out),blocked=errors)));return 2 if errors else 0
if __name__=='__main__':raise SystemExit(main())
