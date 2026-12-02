"""Bounded paired pilots over sealed Barcelona paths; no OSRM or old-campaign resume."""
import argparse,contextlib,csv,datetime,hashlib,json,math,os,signal,subprocess,sys,time,zipfile,itertools
from pathlib import Path
from bootstrap import activate,PROJECT,CODE
activate()
from src.arc_routing.common import read,save,sha,load_rules,peak_rss
from src.arc_routing.search import solve_native
from src.arc_routing.dp_search import BudgetedBaseline,DPOracle,PlanBudgetExceeded
from src.arc_routing.path_dp import FixedPlanDP,DeadlineReached,LabelLimit,epsilon_guide
from framework import dominates
from statistical_campaign import hypervolume

BASE=PROJECT/'outputs/arc/definitive/20261128T125420Z'
OUT=PROJECT/'outputs/development/path-dp-20261201'
def archive_add(front,row):
    if not row['feasible'] or any(dominates(x['objectives'],row['objectives']) for x in front):return front
    return [x for x in front if x['id']!=row['id'] and not dominates(row['objectives'],x['objectives'])]+[row]

def economic_path_ids(cat,pair):
    # Merged catalogues can retain the original acquisition attempt while a
    # later identical-path payload carries only its last acquisition tag.
    # Exact archived PID provenance is stronger than an absent summary tag.
    ids={a['path_id'] for a in cat.get('attempts',[]) if a.get('preference')=='economic_priority' and a.get('origin')==pair['u'] and a.get('destination')==pair['v']}
    ids.update(pid for pid in pair['paths'] if 'economic_priority' in cat['paths'][pid].get('preferences',[]))
    if len(ids)!=1 or not ids.issubset(set(pair['paths'])):
        raise ValueError('Single-path ablation requires unique archived economic acquisition provenance; no substitute')
    pid=next(iter(ids));path=cat['paths'][pid]
    if path['origin']!=pair['u'] or path['destination']!=pair['v']:raise ValueError('Acquired economic path OD mismatch')
    return [pid]

def load_case(size,area,mode):
    root=BASE
    if size in (20,50) and area=='B08' and mode=='driving':root=PROJECT/f'outputs/arc/continuity-20261130/N{size}'
    folder=root/f'N{size}/{area}/{mode}';catfile=folder/'catalogue.json';cat=read(catfile)
    # Bodies only are required for original continuation signatures; no ledger
    # hydration, spatial classification, network call or repeated model fitting.
    for path in cat['paths'].values():path['body']=read(path['body_file'])
    instancefile=folder.parent/'instance.json';instance=read(instancefile)
    field='2024-2025-observed-'+mode;provenance=read(BASE/'fields_provenance.json')[field]
    assert sha(provenance['file'])==provenance['sha256'];fit=read(provenance['file']);rates=dict(zip(fit['unit_ids'],fit['rates']))
    _,_,rules,costfn=load_rules();rule=rules[mode]
    saved=read(folder/field/'front.json');hlo=min(r['objectives'][1] for r in saved);hhi=max(r['objectives'][1] for r in saved)
    curve=read(folder/field/'convergence.json');reference=curve['reference'];scales=[v/1.01 for v in reference]
    meta=dict(catalogue=str(catfile),catalogue_sha256=sha(catfile),instance=str(instancefile),instance_sha256=sha(instancefile),
      field=field,field_source=provenance,paths=len(cat['paths']),pairs=len(cat['pairs']),historical_reference=[hlo,hhi],
      reference=reference,reference_definition='Original prospective case bound; shared by every paired evaluator, not recomputed from attained fronts',
      historical_objective='Existing partial corridor index only; nodal and unknown contributions remain separate',
      old_optimization_used='Saved H endpoints determine common epsilon targets; old solutions are NOT injected into new search',
      path_count_distribution=dict(__import__('collections').Counter(len(p['paths']) for p in cat['pairs'])))
    return cat,instance,rule,rates,costfn,scales,meta

def validate_rows(rows,cat,instance,rule,rates,costfn,*,historical_evaluator=None):
    from collections import Counter
    from src.arc_routing.catalogue import continuation_valid
    max_cost=max_h=0.
    for row in rows:
        assert Counter(i for r in row['plan'] for i in r)==Counter(range(1,len(instance['clients'])+1))
        c=h=duration_total=distance=0.
        for tour in row['tours']:
            chain=[0,*tour['order'],0];paths=[cat['paths'][pid] for pid in tour['path_ids']]
            assert len(paths)==len(chain)-1
            assert all(p['origin']==u and p['destination']==v for p,u,v in zip(paths,chain,chain[1:]))
            assert all(continuation_valid(cat,s,a,b) for s,a,b in zip(tour['order'],tour['path_ids'],tour['path_ids'][1:]))
            load=sum(float(instance['clients'][i-1]['Demand']) for i in tour['order']);assert load<=rule.capacity
            dur=rule.preparation_min+rule.service_min*len(tour['order'])+sum(p['duration_s'] for p in paths)/60
            assert dur<=rule.maximum_duration_min+1e-8
            km=sum(p['distance_m'] for p in paths)/1000
            _,_,money=costfn(distance_km=km,total_duration_min=dur,route_count=1,route_start_time_per_route_min=rule.preparation_min,cost_per_km=rule.cost_per_km,labor_cost_per_hour=rule.labor_per_hour)
            c+=money;h+=sum(l/1000*rates[u] for p in paths for u,l in p['unit_lengths_m'].items());duration_total+=dur;distance+=km*1000
        if historical_evaluator is not None:h=historical_evaluator(row)
        max_cost=max(max_cost,abs(c-row['objectives'][0]));max_h=max(max_h,abs(h-row['objectives'][1]))
        assert abs(duration_total-row['duration_min'])<1e-7 and abs(distance-row['distance_m'])<1e-6
    assert max_cost<1e-8 and max_h<1e-8
    return dict(validated_solutions=len(rows),cost_error=max_cost,historical_error=max_h,complete_deliveries=True,capacity_duration_continuity=True,physical_paths_preserved=True)

def worker(specfile):
    spec=read(specfile);out=Path(spec['out']);out.mkdir(parents=True,exist_ok=True)
    if spec.get('kind')=='exact':
        from experiments.path_exact_study import run_exact
        return run_exact(spec)
    if spec.get('kind')=='diagnostics':
        from experiments.path_dp_diagnostics import run_diagnostics
        return run_diagnostics(spec)
    def interrupt(*_):raise KeyboardInterrupt('Session watchdog interruption')
    if hasattr(signal,'SIGBREAK'):signal.signal(signal.SIGBREAK,interrupt)
    start=time.perf_counter();cat,instance,rule,rates,costfn,scales,meta=load_case(spec['size'],spec['area'],spec['mode']);loading=time.perf_counter()-start
    if spec['variant']=='dp_single':
        selected=[];pairs=[]
        for pair in cat['pairs']:
            preferred=economic_path_ids(cat,pair)
            selected.extend(preferred);pairs.append(dict(pair,paths=preferred))
        cat=dict(cat,paths={pid:cat['paths'][pid] for pid in selected},pairs=pairs)
        meta['active_paths']=len(selected);meta['single_path_rule']='Unique archived economic_priority acquisition PID per directed OD, corroborated by original attempt or preserved preference tag; no new query or arbitrary substitute'
    is_baseline=spec['variant'].startswith('baseline')
    save(out/'INPUTS.json',meta);save(out/'SPEC.json',spec)
    source_files=[Path(__file__),CODE/'src/arc_routing/path_dp.py',CODE/'src/arc_routing/dp_search.py',CODE/'src/arc_routing/search.py',CODE/'src/arc_routing/catalogue.py']
    sources={str(p.relative_to(CODE)):sha(p) for p in source_files};save(out/'SOURCES.json',sources)
    with zipfile.ZipFile(out/'sources.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name in sources:z.write(CODE/name,name)
    engine=FixedPlanDP(cat,instance,rule,rates,deadline=spec['deadline_epoch'],max_generated=10000000,max_labels=200000) if not is_baseline else None
    jobs=[dict(alpha=a,epsilon=None) for a in spec['weights']]
    hlo,hhi=meta['historical_reference']
    if hhi-hlo>1e-10:
        for q in spec['epsilon_fractions']:
            eps=hlo+q*(hhi-hlo)
            guides=[epsilon_guide(eps,hlo,hhi)] if spec['variant'].endswith('_adaptive') else spec['epsilon_guides']
            jobs.extend(dict(alpha=a,epsilon=eps) for a in guides)
    allfront=[];records=[]
    for index,job in enumerate(jobs):
      for seed in spec['seeds']:
        key=f'job-{index:02d}-seed-{seed}';file=out/(key+'.json')
        if file.exists():
            old=read(file)
            if old.get('complete'):
                records.append(old)
                for row in old['front']:allfront=archive_add(allfront,row)
                continue
        if time.time()>=spec['deadline_epoch']:raise DeadlineReached('No new job after deadline')
        cls=BudgetedBaseline if is_baseline else DPOracle
        extra=dict(engine=engine) if engine else {}
        oracle=cls(cat,instance,rule,rates,job['alpha'],job['epsilon'],*scales,plan_limit=spec['plan_limit'],**extra)
        front=[];curves=[];observations=0;t=time.perf_counter()
        def observer(row):
            nonlocal front,observations
            observations+=1;front=archive_add(front,row)
            if observations%50==0:curves.append(dict(seconds=time.perf_counter()-t,plan_requests=oracle.stats['complete_plan_requests'],distinct_plans=len(oracle.budget_plans),hypervolume=hypervolume(front,meta['reference'])))
        oracle.observer=observer;stop='native termination';before=dict(engine.stats) if engine else {}
        try:
            with (out/'native_glims.log').open('a',encoding='utf-8') as log,contextlib.redirect_stdout(log):
                returned=solve_native(oracle,seed,spec['iterations'],spec['patience'])
        except PlanBudgetExceeded:stop='distinct complete-plan budget'
        except BaseException as e:
            save(out/(key+'-PARTIAL.json'),dict(complete=False,error=repr(e),stats=dict(oracle.stats),front=front,history=oracle.profile_history))
            raise
        for row in oracle.discovery_front:front=archive_add(front,row)
        checked=validate_rows(front,cat,instance,rule,rates,costfn)
        result=dict(complete=True,job=job,seed=seed,stop=stop,seconds=time.perf_counter()-t,stats=dict(oracle.stats),
          engine_stats_delta={k:v-before.get(k,0) for k,v in engine.stats.items()} if engine else {},
          unique_plans=[list(map(list,p)) for p in sorted(oracle.budget_plans)],
          front=front,validation=checked,history=oracle.profile_history,curves=curves)
        save(file,result);records.append(result)
        for row in front:allfront=archive_add(allfront,row)
        save(out/'PROGRESS.json',dict(completed_jobs=len(records),expected_jobs=len(jobs)*len(spec['seeds']),last=key,front_vectors=len({tuple(r['objectives']) for r in allfront})))
        print(key,stop,len(front),round(result['seconds'],3),flush=True)
    assert all(sha(CODE/name)==digest for name,digest in sources.items()),'Running implementation changed; retain evidence but do not seal'
    save(out/'front.json',allfront)
    from experiments.arc_pilot import plot
    plot(out/'pareto.svg',allfront,allfront,f"N{spec['size']} {spec['area']} {spec['mode']} {spec['variant']}; observed partial H")
    result=dict(complete=True,size=spec['size'],area=spec['area'],mode=spec['mode'],variant=spec['variant'],
      jobs=len(records),vectors=len({tuple(r['objectives']) for r in allfront}),solutions=len(allfront),
      normalized_hypervolume=hypervolume(allfront,meta['reference'])/(meta['reference'][0]*meta['reference'][1]),
      optimization_seconds=sum(r['seconds'] for r in records),loading_seconds=loading,wall_seconds=time.perf_counter()-start,
      peak_rss_bytes=peak_rss(),distinct_plans=sum(r['stats'].get('budget_distinct_complete_plans',0) for r in records),
      evaluation_requests=sum(r['stats'].get('complete_plan_requests',0) for r in records),
      dp_stats=dict(engine.stats) if engine else {},budget_note='Same distinct-full-plan ceiling, seeds, iterations and patience; actual consumption can differ after native early stopping. Internal label/path evaluations counted separately.',
      validation=validate_rows(allfront,cat,instance,rule,rates,costfn),input_identity=meta)
    save(out/'COMPLETE.json',result);print('COMPLETE',result['vectors'],result['wall_seconds'],flush=True)

class OwnedJob:
    """Windows kernel-owned worker tree: closing coordinator kills descendants."""
    def __init__(self,process):
        self.handle=None
        if os.name!='nt':return
        import ctypes as c
        from ctypes import wintypes as w
        class Basic(c.Structure):_fields_=[('a',c.c_longlong),('b',c.c_longlong),('flags',w.DWORD),('min',c.c_size_t),('max',c.c_size_t),('active',w.DWORD),('affinity',c.c_size_t),('priority',w.DWORD),('scheduling',w.DWORD)]
        class IO(c.Structure):_fields_=[(x,c.c_ulonglong) for x in ['a','b','c','d','e','f']]
        class Extended(c.Structure):_fields_=[('basic',Basic),('io',IO),('process',c.c_size_t),('job',c.c_size_t),('peakprocess',c.c_size_t),('peakjob',c.c_size_t)]
        k=c.WinDLL('kernel32',use_last_error=True);k.CreateJobObjectW.restype=w.HANDLE;k.CreateJobObjectW.argtypes=[c.c_void_p,w.LPCWSTR]
        k.SetInformationJobObject.argtypes=[w.HANDLE,c.c_int,c.c_void_p,w.DWORD];k.AssignProcessToJobObject.argtypes=[w.HANDLE,w.HANDLE];k.CloseHandle.argtypes=[w.HANDLE]
        self.k=k;self.handle=k.CreateJobObjectW(None,None);limits=Extended();limits.basic.flags=0x2000
        if not self.handle or not k.SetInformationJobObject(self.handle,9,c.byref(limits),c.sizeof(limits)) or not k.AssignProcessToJobObject(self.handle,w.HANDLE(int(process._handle))):
            process.kill();self.close();raise OSError(c.get_last_error(),'Cannot establish owned worker watchdog; no unbounded launch allowed')
    def close(self):
        if self.handle:self.k.CloseHandle(self.handle);self.handle=None

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--worker',type=Path);ap.add_argument('--clock',type=Path);ap.add_argument('--size',type=int,default=8);ap.add_argument('--cases',nargs='*');ap.add_argument('--variants',nargs='+',default=['baseline','dp']);ap.add_argument('--iterations',type=int,default=40);ap.add_argument('--plan-limit',type=int,default=400);ap.add_argument('--seeds',type=int,nargs='+',default=[42]);ap.add_argument('--case-seconds',type=int,default=300);ap.add_argument('--exact',action='store_true');ap.add_argument('--diagnostics',action='store_true');a=ap.parse_args()
    if a.worker:return worker(a.worker)
    if not a.clock:ap.error('--clock is required')
    clock=read(a.clock);cutoff=datetime.datetime.fromisoformat(clock['experiment_stop']).timestamp();OUT.mkdir(parents=True,exist_ok=True)
    cases=a.cases or [b+':'+m for b in ['B08','B04','B10'] for m in ['cycling','driving','walking']]
    for case in cases:
      area,mode=case.split(':')
      for variant,seed in itertools.product((['exact'] if a.exact else ['diagnostics'] if a.diagnostics else a.variants),a.seeds):
        out=OUT/f"N{a.size}-{area}-{mode}-{variant}-i{a.iterations}-b{a.plan_limit}-s{seed}"
        if (out/'COMPLETE.json').exists():print('SEALED - skip',out,flush=True);continue
        remaining=cutoff-time.time()
        if remaining<30:print('Experiment cutoff; no new worker',flush=True);return
        out.mkdir(parents=True,exist_ok=True)
        spec=dict(size=a.size,area=area,mode=mode,variant=variant,iterations=a.iterations,patience=20,plan_limit=a.plan_limit,seeds=[seed],
          weights=[0.,.5,1.],epsilon_fractions=[.25,.5,.75],epsilon_guides=[.25,.75],deadline_epoch=min(cutoff,time.time()+a.case_seconds),out=str(out),kind='exact' if a.exact else 'diagnostics' if a.diagnostics else 'search')
        save(out/'TASK.json',spec)
        env=dict(os.environ,PARETO_PROJECT_ROOT=str(PROJECT),PYTHONPATH=str(CODE),PYTHONDONTWRITEBYTECODE='1')
        with (out/'stdout.log').open('a',encoding='utf-8') as stdout,(out/'stderr.log').open('a',encoding='utf-8') as stderr:
            process=subprocess.Popen([sys.executable,'-B','-m','experiments.path_dp_study','--worker',str(out/'TASK.json')],cwd=CODE,env=env,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name=='nt' else 0)
            owner=OwnedJob(process)
            save(OUT/'ACTIVE.json',dict(pid=process.pid,task=str(out),deadline_epoch=spec['deadline_epoch'],owned_process_tree=True))
            try:
                try:code=process.wait(timeout=max(1,spec['deadline_epoch']-time.time()+5))
                except subprocess.TimeoutExpired:
                    if os.name=='nt':process.send_signal(signal.CTRL_BREAK_EVENT)
                    else:process.terminate()
                    try:code=process.wait(timeout=5)
                    except subprocess.TimeoutExpired:code=-999
            finally:owner.close()
        save(out/'EXIT.json',dict(code=code,complete=(out/'COMPLETE.json').exists(),deadline_enforced=True,worker_tree_closed=True))
        save(OUT/'ACTIVE.json',dict(status='idle',last=str(out),owned_worker_closed=True))
        print(case,variant,'exit',code,'complete',(out/'COMPLETE.json').exists(),flush=True)
    save(OUT/'COORDINATOR_FINISHED.json',dict(time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),all_owned_workers_closed=True))

if __name__=='__main__':main()
