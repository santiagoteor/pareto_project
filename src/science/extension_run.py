"""Resumable N20/N50 complete-tour domains and registered BR-CWS/ILS searches.

Run one independent case per process to release geometry/ledger memory. No
changes to the canonical evaluator, original cost model or prior campaigns.
"""
import argparse,copy,csv,json,math,os,random,sys,time,traceback
from collections import Counter
from pathlib import Path
import requests
from evaluator import ROOT,HistoricalOracle,PathCatalogue,read,sha,metres,fingerprint
from regression import HERE,setup
from framework import Domain,exact_epsilon,dominates,Tour
from extension_state import OUT,PROGRESS,atomic,checkpoint,seal,verified,lock


def orders(instance,table,capacity,options):
    clients=instance['clients'];n=len(clients);quantities=[int(c['Demand']) for c in clients]
    bases=[list(range(1,n+1)),list(range(n,0,-1))]
    depot=instance['depot']
    bearing=sorted(range(1,n+1),key=lambda i:math.atan2(clients[i-1]['Latitude']-depot['lat'],clients[i-1]['Longitude']-depot['lon']))
    bases.extend([bearing,bearing[::-1]])
    remaining=set(range(1,n+1));near=[];current=0
    while remaining:
        j=min(remaining,key=lambda k:(table['distances'][current][k],k));near.append(j);remaining.remove(j);current=j
    bases.extend([near,near[::-1]])
    rng=random.Random(20261124+n)
    for _ in range(2):
        base=list(range(1,n+1));rng.shuffle(base);bases.append(base)
    selected={tuple([i]) for i in range(1,n+1)};plans=[]
    for base in bases:
        block=[];load=0;blocks=[]
        for i in base:
            if load+quantities[i-1]>capacity:
                blocks.append(tuple(block));block=[];load=0
            block.append(i);load+=quantities[i-1];selected.add(tuple(block))
        if block:blocks.append(tuple(block))
        plans.append(blocks)
    for i in range(1,n+1):
        neighbors=sorted((j for j in range(1,n+1) if j!=i),key=lambda j:(table['distances'][i][j],j))[:options['nearest_neighbor_pairs']]
        for j in neighbors:
            if quantities[i-1]+quantities[j-1]<=capacity:selected.add((i,j))
    return sorted(selected,key=lambda o:(len(o),o)),plans


def cached_http(path,url,params):
    if path.exists():
        saved=read(path)
        if saved.get('url')!=url or saved.get('params')!=params:raise ValueError('Acquisition cache contract differs')
        return saved['payload'],0,0.
    start=time.perf_counter();r=requests.get(url,params=params,timeout=45);r.raise_for_status();body=r.json()
    atomic(path,dict(url=url,params=params,payload=body))
    if body.get('code')!='Ok':raise ValueError('OSRM '+str(body.get('code')))
    return body,1,time.perf_counter()-start


def register(d,order,body,raw,record,snaps):
    return d.catalogue.register(d.scenario,d.mode,order,body,raw,d.oracle.evaluators[d.mode].namespace,snaps,d.identity_namespace,(record,0))


def coefficient(d,i):
    t=d.tours[i];entry=d.catalogue.resolve(d.candidate((i,)),t.reference)
    # Read the canonical result once per tour; all historical windows reuse it.
    result=d.adapter.evaluate(d.candidate((i,)),required_customers=t.reference.order)
    lengths=result['association_detail']['corridor_traversal_m']
    return dict(unit_lengths_m=lengths,nodal=result['nodal'],historical_base_nodal=result['historical_base'].get('nodal_component'),
                baseline_h=t.history,baseline_cost=t.cost,reference=dict(path_id=t.reference.path_id,order=list(t.reference.order)),
                physical_identity=result['historical']['physical_identity'],result=t.result,mask=t.mask)


def reuse_sa(d,instance_hash):
    old=HERE/'runs/scalability-20-001'
    if instance_hash!=sha(old/'instance.json'):raise ValueError('Frozen SA20 hash changed')
    for record in sorted(old.glob(d.mode+'-*.tour.json'),key=lambda p:int(p.name.split('-')[1].split('.')[0])):
        data=read(record);row=data['routes'][0];raw=old/row['raw_file'];body=read(raw)['payload']
        snaps=[w['location'] for w in body['waypoints']]
        d.add(register(d,row['order'],body,raw,record,snaps))


def run_case(n,barrio,mode):
    batch=f'N{n}-{barrio}-{mode}';out=OUT/batch
    if verified(out):print('sealed skip',batch,flush=True);return
    checkpoint(batch,'Running','Acquiring/reusing complete tours; unchanged canonical authority.',instance_size=n,neighborhood=barrio,mode=mode,phase='domain acquisition',seed=None,epsilon=None)
    options=read(HERE/'extension.json');out.mkdir(parents=True,exist_ok=True)
    prior_acquisition=read(out/'acquisition.json') if (out/'acquisition.json').exists() else None
    if prior_acquisition and not (out/'acquisition_before_resume.json').exists():atomic(out/'acquisition_before_resume.json',prior_acquisition)
    atomic(PROGRESS/f'processes/{batch}.json',dict(pid=os.getpid(),batch=batch,args=sys.argv,status='Use SUCCESS/FAILURE and current log activity to reconcile; PID reuse is possible'))
    if not (out/'EXECUTION_SOURCE.json').exists():atomic(out/'EXECUTION_SOURCE.json',{p.name:sha(p) for p in HERE.glob('extension*.py')})
    cfg,methods,rules,cost_function=setup(HERE/'config.json')
    from isolation import install_guard
    install_guard(HERE);os.environ.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(out),TMP=str(out))
    def local_only(event,args):
        if event in ('socket.connect','socket.connect_ex','socket.getaddrinfo'):
            a=args[1] if event!='socket.getaddrinfo' else (args[0],args[1])
            if a[0] not in ('localhost','127.0.0.1','::1') or a[1] not in (5010,5011,5012):raise RuntimeError('Local OSRM only')
    sys.addaudithook(local_only)
    ip=OUT/f'instances/N{n}-{barrio}.json';instance=read(ip);ih=sha(ip);clients=instance['clients']
    if max(int(c['Demand']) for c in clients)>rules[mode].capacity:
        atomic(out/'BLOCKER.json',dict(reason='Indivisible customer demand exceeds original capacity',maximum=max(int(c['Demand']) for c in clients)));checkpoint(batch,'Blocked','Indivisible demand exceeds unchanged capacity');return
    profiles=read(ROOT/cfg['profiles']);historical=ROOT/'outputs/harmonized-history';start=time.perf_counter()
    oracle=HistoricalOracle(historical/'support',ROOT/cfg['history_root'],historical/'events_enriched.json',methods['context_history'],historical/'osrm_u2.sqlite',profiles,memoize_visits=True)
    try:
        ns=fingerprint(dict(mode=mode,profile=profiles[mode],instance=ih))
        d=Domain(instance['scenario_id'],mode,PathCatalogue(),oracle,clients,ih,rules[mode],cfg['tolerances'],cost_function,ns)
        host=options['profiles'][mode];coords=[(instance['depot']['lon'],instance['depot']['lat'])]+[(c['Longitude'],c['Latitude']) for c in clients]
        url=host+'/table/v1/'+mode+'/'+';'.join(f'{x:.6f},{y:.6f}' for x,y in coords)
        table_file=out/'table.http.json'
        if n==20 and barrio=='B10' and not table_file.exists():
            atomic(table_file,dict(url=url,params=dict(annotations='distance,duration'),payload=read(HERE/f'runs/scalability-20-001/{mode}.table.json')))
        table,http,routing_time=cached_http(table_file,url,dict(annotations='distance,duration'))
        if prior_acquisition:
            http+=prior_acquisition['http_requests'];routing_time+=prior_acquisition['routing_seconds']
        if any(v is None for row in table['durations'] for v in row):raise ValueError('Routing table is not fully connected')
        snaps=[s['location'] for s in table['sources']]
        selected,source_orders=orders(instance,table,rules[mode].capacity,options)
        atomic(out/'prospective_orders.json',dict(orders=selected,source_plans=source_orders,selection=options['selection'],config_sha256=sha(HERE/'extension.json')))
        if n==20 and barrio=='B10':reuse_sa(d,ih)
        by_order={t.reference.order:i for i,t in enumerate(d.tours)};attempts=[]
        for serial,order in enumerate(selected):
            if order in by_order:continue
            stem=fingerprint(list(order))[:18];raw=out/f'{stem}.raw.json';record=out/f'{stem}.tour.json';saved=out/f'{stem}.validated.json'
            xy=[snaps[i] for i in [0]+list(order)+[0]]
            url=host+'/route/v1/'+mode+'/'+';'.join(f'{x:.6f},{y:.6f}' for x,y in xy)
            params=dict(overview='full',geometries='geojson',annotations='nodes,distance,duration',steps='true',alternatives='false',continue_straight='false')
            try:
                body,requests_used,elapsed=cached_http(raw,url,params);http+=requests_used;routing_time+=elapsed
                if not record.exists():atomic(record,dict(summary=dict(mode=mode,scenario_id=d.scenario,instance_sha256=ih),routes=[dict(order=list(order),raw_file=raw.name)]))
                ref=register(d,order,body,raw,record,xy)
                if saved.exists():
                    row=read(saved)
                    if row['raw_sha256']!=sha(raw) or row['reference']['path_id']!=ref.path_id:raise RuntimeError('Validated tour cache changed')
                    idx=len(d.tours);d.tours.append(Tour(ref,row['mask'],row['baseline_cost'],row['baseline_h'],row['result']));d.by_physical[row['physical_identity']]=idx;d.reference_cache[ref.path_id]=idx
                else:
                    idx=d.add(ref);row=coefficient(d,idx);row.update(raw_sha256=sha(raw));atomic(saved,row)
                by_order[order]=idx;attempts.append(dict(order=order,status='accepted',index=idx))
            except ValueError as error:attempts.append(dict(order=order,status='rejected',reason=str(error)))
            if serial%20==0:
                atomic(out/'acquisition.json',dict(attempts=attempts,http_requests=http,routing_seconds=routing_time,complete=False))
                checkpoint(batch,'Running',f'Acquisition {serial+1}/{len(selected)} orders; {len(d.tours)} accepted tour contexts.',next_action='Resume same case; persisted HTTP and validated tour caches prevent repeat work.')
                print(batch,'acquire',serial+1,len(selected),'tours',len(d.tours),flush=True)
        singles=tuple(by_order[(i,)] for i in range(1,n+1))
        d.source_plans=[singles]
        for plan in source_orders:
            if all(tuple(o) in by_order for o in plan):d.source_plans.append(tuple(by_order[tuple(o)] for o in plan))
        # Add archived SA20 richer registered tours rather than regenerate them.
        from expansion import path_choices
        paths=path_choices({batch:d},options['profiles'],out/'paths',options['path_options'])
        atomic(out/'acquisition.json',dict(attempts=attempts,http_requests=http,routing_seconds=routing_time,complete=True,paths=paths))
        coefficients=[]
        saved_coefficients={read(p)['reference']['path_id']:read(p) for p in out.glob('*.validated.json')}
        for i,t in enumerate(d.tours):
            row=saved_coefficients.get(t.reference.path_id) or coefficient(d,i)
            coefficients.append(row)
        atomic(out/'tour_coefficients.json',coefficients)
        atomic(out/'domain.json',dict(instance_sha256=ih,tours=len(d.tours),source_plans=d.source_plans,catalogue=d.catalogue.manifest(),config_sha256=sha(HERE/'extension.json')))
        spatial_seconds=time.perf_counter()-start-routing_time+(prior_acquisition['routing_seconds'] if prior_acquisition else 0.)
        from extension_projection import ProjectedDomain,distinct_vectors
        d=ProjectedDomain(d,coefficients,oracle.events,2)
        d.validate(d.source_plans[0])
        checkpoint(batch,'Running',f'Domain ready: {len(d.tours)} tours and {len(d.source_plans)} source covers.',phase='BR-CWS/ILS and epsilon',next_action='Resume per-seed search files; never replace sealed outputs.')
        from search import run
        searches=[];portfolio={};optimization_start=time.perf_counter()
        def execute(method,param,seed):
            p=out/'searches'/(fingerprint([method,param,seed])[:20]+'.json')
            if p.exists():r=read(p)
            else:
                r=run(d,method,param,seed,options['proposal_budgets'][str(n)],warm_start=True,maximum_screenings=options['screening_budgets'][str(n)])
                atomic(p,r)
            searches.append(r)
            for row in r['archive']:portfolio[row['physical_identity']]=row
            checkpoint(batch,'Running',f'Search {method}, seed {seed}, epsilon {param}; {r["proposals"]} proposals.',seed=seed,epsilon=param)
            return r
        for method in ('cost','history'):
            for seed in options['seeds']:execute(method,None,seed)
        cost_best=min(portfolio.values(),key=lambda r:(r['objectives'][0],r['objectives'][1]));history_best=min(portfolio.values(),key=lambda r:(r['objectives'][1],r['objectives'][0]))
        lo,hi=history_best['objectives'][1],cost_best['objectives'][1]
        targets=sorted({lo+(hi-lo)*i/options['epsilon_initial_intervals'] for i in range(options['epsilon_initial_intervals']+1)})
        atomic(out/'epsilon_schedule.json',dict(endpoints='Independent cost/history heuristic searches; no exact-front input',lo=lo,hi=hi,initial=targets,refinement='Midpoints of initial intervals whose selected cost values differ'))
        for eps in targets:
            for seed in options['seeds']:execute('epsilon',eps,seed)
        refine=[]
        for a,b in zip(targets,targets[1:]):
            left=[r['winner']['objectives'][0] for r in searches if r['method']=='epsilon' and r['parameter']==a and r['winner']]
            right=[r['winner']['objectives'][0] for r in searches if r['method']=='epsilon' and r['parameter']==b and r['winner']]
            if left and right and abs(min(left)-min(right))>1e-9:refine.append((a+b)/2)
        for eps in refine:
            for seed in options['seeds']:execute('epsilon',eps,seed)
        atomic(out/'portfolio.json',list(portfolio.values()))
        front=[r for r in portfolio.values() if not any(dominates(v['objectives'],r['objectives']) for v in portfolio.values())]
        atomic(out/'front.json',front)
        exact=[]
        for objective,eps in [('cost',None),('history',None)]+[('cost',v) for v in targets]:
            p=out/'exact'/(fingerprint([objective,eps])[:18]+'.json')
            if p.exists():r=read(p)
            else:r=exact_epsilon(d,eps,objective,options['exact_time_limit_seconds']);atomic(p,r)
            exact.append(dict(objective=objective,**r))
        # Validate the complete canonical solution, not a concatenation of OD legs.
        for r in front:d.validate(r['plan'])
        for r in exact:
            if 'plan' in r:d.validate(r['plan'])
        result=dict(batch=batch,instance_sha256=ih,customers=n,packages=instance['total_packages'],mode=mode,neighborhood=barrio,
                    routing_seconds=routing_time,http_requests=http+paths['requests'],tour_contexts=len(d.tours),source_plans=len(d.source_plans),
                    searches=len(searches),search_proposals=sum(r['proposals'] for r in searches),score_screenings=sum(r['score_screenings'] for r in searches),
                    search_elapsed_seconds_sum=sum(r['elapsed_seconds'] for r in searches),recovered_acquisition=prior_acquisition is not None,
                    timing_scope='Current process wall times; retained acquisition HTTP time and cached-seed search times are separately accumulated',
                    optimization_seconds=time.perf_counter()-optimization_start,spatial_and_registration_seconds=spatial_seconds,elapsed_seconds=time.perf_counter()-start,
                    peak_working_set_bytes=peak_memory(),
                    authority_counts=dict(d.base.evaluation_stats),composition_counts=dict(d.evaluation_stats),oracle_counts=dict(oracle.calls),portfolio=len(portfolio),front_physical=len(front),
                    front_vectors=len(distinct_vectors(front)),exact=exact,
                    maximum_postal_snap_m=max(s['distance'] for s in table['sources']),snaps=snaps,
                    status='Completed bounded-catalogue study; unrestricted routing optimality not claimed',physical_access_legal_or_loaded_cargo_certified=False)
        atomic(out/'results.json',result);seal(out)
        checkpoint(batch,'Completed',f'{len(d.tours)} tours, {len(portfolio)} portfolio solutions, {result["front_vectors"]} observed-front vectors.',next_action='Continue next unsealed N20 case, then required N50 matrix.')
        print(batch,'COMPLETE',len(d.tours),result['front_vectors'],flush=True)
    finally:oracle.close()


def peak_memory():
    try:
        import ctypes
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD)]+[(k,ctypes.c_size_t) for k in ('PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage')]
        row=Counters();row.cb=ctypes.sizeof(row)
        kernel=ctypes.WinDLL('kernel32');kernel.GetCurrentProcess.restype=wintypes.HANDLE
        operation=ctypes.WinDLL('psapi').GetProcessMemoryInfo
        operation.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD];operation.restype=wintypes.BOOL
        if operation(kernel.GetCurrentProcess(),ctypes.byref(row),row.cb):return int(row.PeakWorkingSetSize)
    except Exception:pass
    return None


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--n',type=int,choices=[20,50],required=True);p.add_argument('--barrio',choices=['B10','B04','B08'],required=True);p.add_argument('--mode',choices=['driving','cycling','walking'],required=True);a=p.parse_args()
    try:
        with lock(PROGRESS/f'locks/N{a.n}-{a.barrio}-{a.mode}.lock'):run_case(a.n,a.barrio,a.mode)
    except Exception as error:
        batch=f'N{a.n}-{a.barrio}-{a.mode}';atomic(OUT/batch/'FAILURE.json',dict(error=repr(error),traceback=traceback.format_exc()))
        checkpoint(batch,'Failed',str(error),next_action='Inspect FAILURE.json; preserve successful acquisition/search caches before resuming.');raise
