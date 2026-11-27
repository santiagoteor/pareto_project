"""Controlled contribution experiments using the canonical evaluator/search.

Variant panels share domains, initial physical plans, seeds and budget caps.
All numerical reference information is evaluation-only, never a heuristic seed.
"""
import argparse,copy,csv,json,os,sys,time,zipfile
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from evaluator import ROOT,read,sha
from framework import load_domains,exact_dp,dominates,partitions,TOL
from expansion import expand,path_choices
from regression import HERE,protected_files

VARIANTS={
    'initial_only':dict(iterative=False),
    'deterministic_multistart':dict(sampling='deterministic',neighborhoods=False,reconstruction=False),
    'uniform_multistart':dict(sampling='uniform',neighborhoods=False,reconstruction=False),
    'biased_multistart':dict(neighborhoods=False,reconstruction=False),
    'neighborhood_only':dict(reconstruction=False),
    'uniform_ils':dict(sampling='uniform'),
    'brils':{},
    'cost_guided_filter':dict(epsilon_guidance=False),
}


def write(path,value):path.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')


def csvout(path,rows):
    if not rows:return
    with path.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def view(domain,limit):
    d=copy.copy(domain);d.tours=list(domain.tours[:limit]);d.full_cache={};d.evaluation_stats=Counter()
    return d


def hv(points,origin,scales):
    """2D dominated hypervolume, fixed common normalized reference(1.1,1.1)."""
    values=sorted(set(((p[0]-origin[0])/scales[0],(p[1]-origin[1])/scales[1]) for p in points))
    previous=1.1;area=0.
    for x,y in values:
        if x<1.1 and y<previous:
            area+=(1.1-x)*(previous-y);previous=y
    return area


def run_panel(domains,references,config):
    from search import run,cws_construct,ranking
    output=[];cache_summary={}
    for key,d in sorted(domains.items()):
        group=key.rsplit('|',1)[0] if key.endswith(('|fixed','|multiple')) else key
        comparative=[r for k,ref in references.items() if k.rsplit('|',1)[0]==group for r in ref['front']]
        if not comparative:comparative=references[key]['front']
        origin=[min(r['objectives'][i] for r in comparative) for i in (0,1)]
        scales=[max(r['objectives'][i] for r in comparative)-origin[i] or 1. for i in (0,1)]
        front=references[key]['front'];hs=[r['objectives'][1] for r in comparative]
        epsilons=references[key].get('targets',sorted(set((min(hs),(min(hs)+max(hs))/2,max(hs)))))
        # Initial plans and source cache are fixed common input, not an exact
        # solution oracle. Compute cold construction on the fixed-path control.
        fixed=domains.get(group+'|fixed',d)
        cold=getattr(fixed,'common_cold_override',None)
        if cold is None:cold=cws_construct(fixed,range(1,len(d.clients)+1),'cost',None,(1,1),np.random.default_rng(0),sampling='deterministic')
        if cold is None:cold=tuple(fixed.source_plans[0])
        shared={}
        for p in list(d.source_plans)+[cold]:shared[tuple(sorted(p))]=d.evaluate(p)
        starts={}
        for epsilon in epsilons:
            warm=min(d.source_plans,key=lambda p:ranking((sum(d.tours[i].cost for i in p),sum(d.tours[i].history for i in p)),'epsilon',epsilon,(1,1)))
            starts[epsilon]={'cold':cold,'warm':warm}
        for epsilon in epsilons:
            feasible_reference=[r for r in front if r['objectives'][1]<=epsilon+TOL]
            best=min((r['objectives'][0] for r in feasible_reference),default=None)
            reference_hv=hv([r['objectives'] for r in feasible_reference],origin,scales)
            for panel in config['initializations']:
                initial=starts[epsilon][panel]
                expected_initial=shared[tuple(sorted(initial))]
                for seed in config['seeds']:
                    names=sorted(config['variants'],key=lambda n:__import__('hashlib').sha256(f'{group}|{epsilon}|{panel}|{seed}|{n}'.encode()).hexdigest())
                    for name in names:
                        d.full_cache=dict(shared);d.evaluation_stats=Counter()
                        result=run(d,'epsilon',epsilon,seed,config['proposal_budget'],initial_plan=initial,
                                   maximum_screenings=config['maximum_screenings'],**VARIANTS[name])
                        if result['initial_identity']!=expected_initial['historical']['physical_identity']:raise RuntimeError('Unmatched initialization')
                        winner=result['winner'];feasible=[r for r in result['archive'] if r['objectives'][1]<=epsilon+TOL]
                        if winner and winner['objectives'][1]>epsilon+TOL:raise RuntimeError('Epsilon violation certified')
                        if winner and best is None:raise RuntimeError('Heuristic found a solution for an exact-infeasible target')
                        if winner and best is not None and winner['objectives'][0]<best-1e-8:raise RuntimeError('Heuristic beats exact reference: correctness gate failed')
                        initial_feasible=expected_initial['linear_observed_index']<=epsilon+TOL
                        initial_hv=hv([[expected_initial['cost']['total_eur'],expected_initial['linear_observed_index']]],origin,scales) if initial_feasible else 0.
                        row=dict(group=group,domain=key.rsplit('|',1)[-1],initialization=panel,variant=name,epsilon=epsilon,seed=seed,
                                 reference_scope=references[key].get('reference_scope','full finite-domain Pareto front'),
                                 exact_feasible=best is not None,found=result['feasible_found'],
                                 exact_best_cost=best,cost=winner['objectives'][0] if winner else None,
                                 cost_gap_eur=winner['objectives'][0]-best if winner and best is not None else None,
                                 initial_cost=expected_initial['cost']['total_eur'],initial_history=expected_initial['linear_observed_index'],
                                 initial_feasible=initial_feasible,initial_identity=result['initial_identity'],
                                 cost_improvement=expected_initial['cost']['total_eur']-winner['objectives'][0] if winner and initial_feasible else None,
                                 repaired=not initial_feasible and winner is not None,
                                 hypervolume=hv([r['objectives'] for r in feasible],origin,scales),reference_hypervolume=reference_hv,
                                 hypervolume_gain=hv([r['objectives'] for r in feasible],origin,scales)-initial_hv,
                                 proposals=result['proposals'],score_screenings=result['score_screenings'],
                                 authoritative_evaluations=result['evaluation_counts'].get('authoritative_calls',0),
                                 oracle_requests=result['evaluation_counts'].get('requests',0),distinct_evaluated=result['distinct_evaluated'],
                                 elapsed_seconds=result['elapsed_seconds'],screening_budget_exhausted=result['screening_budget_exhausted'])
                        result.update(experiment=row);output.append(result)
        cache_summary[key]=dict(tours=len(d.tours),initial_source_plans=len(shared),tour_visit_memo='preprocessed immutable complete-tour episodes; same for all variants')
        print('controlled panel',key,'runs',sum(r['experiment']['group']==group and r['experiment']['domain']==key.rsplit('|',1)[-1] for r in output),flush=True)
    return output,cache_summary


def comparisons(runs):
    rows=[r['experiment'] for r in runs];paired={}
    lookup={(r['group'],r['domain'],r['initialization'],r['epsilon'],r['seed'],r['variant']):r for r in rows}
    for variant in sorted(VARIANTS):
        if variant=='brils':continue
        w=l=t=0;hv_w=hv_l=0;new_feasible=lost_feasible=0
        for r in rows:
            if r['variant']!='brils':continue
            other=lookup.get((r['group'],r['domain'],r['initialization'],r['epsilon'],r['seed'],variant))
            if other is None or not r['exact_feasible']:continue
            if r['found'] and not other['found']:w+=1;new_feasible+=1
            elif other['found'] and not r['found']:l+=1;lost_feasible+=1
            elif not r['found']:t+=1
            elif r['cost']<other['cost']-1e-8:w+=1
            elif r['cost']>other['cost']+1e-8:l+=1
            else:t+=1
            hv_w+=r['hypervolume']>other['hypervolume']+1e-10
            hv_l+=r['hypervolume']<other['hypervolume']-1e-10
        paired[variant]=dict(brils_cost_wins=w,brils_cost_losses=l,ties=t,brils_new_feasible=new_feasible,brils_lost_feasible=lost_feasible,
                             brils_hv_wins=hv_w,brils_hv_losses=hv_l)
    return paired


def start(config_path):
    config=read(config_path);out=HERE/'runs'/config['run_id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'SMALL_SUCCESS.json').exists():raise RuntimeError('Sealed controlled campaign; preserve outputs')
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(out),TMP=str(out))
    from isolation import install_guard
    install_guard(HERE)
    def local(event,args):
        if event in ('socket.connect','socket.connect_ex','socket.getaddrinfo'):
            a=args[1] if event!='socket.getaddrinfo' else (args[0],args[1])
            if a[0] not in ('localhost','127.0.0.1','::1') or a[1] not in (5010,5011,5012):raise RuntimeError('Existing local OSRM only')
    sys.addaudithook(local)
    frozen_config=out/'CONFIG_FROZEN.json'
    if frozen_config.exists() and read(frozen_config)!=config:raise RuntimeError('Prespecified protocol changed')
    write(frozen_config,config)
    with zipfile.ZipFile(out/'EXECUTION_SOURCE.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in HERE.glob('*.py'):z.write(p,p.name)
    cfg=read(HERE/config['stage1_config']);protected=protected_files(cfg)
    for p in (HERE/'runs').rglob('*'):
        if p.is_file() and not p.is_relative_to(out):protected[str(p.resolve())]=sha(p)
    write(out/'preservation.json',protected);began=time.perf_counter()
    cfg,oracle,catalogue,original=load_domains(HERE/config['stage1_config'],memoize_visits=True)
    try:
        expand(original,dict(maximum_requests=0),HERE/config['reuse_expansion'])
        fixed_counts={k:len(d.tours) for k,d in original.items()}
        paths=path_choices(original,config['profiles'],out/'paths',config['path_generation'])
        domains={}
        for key,d in original.items():
            domains[key+'|fixed']=view(d,fixed_counts[key]);domains[key+'|multiple']=view(d,len(d.tours))
        refs={};tourdata={}
        for key,d in sorted(domains.items()):
            refs[key]=exact_dp(d,config['maximum_exact_labels'])
            # Independent exhaustive label check is cheap at eight customers.
            plans=list(partitions(d.tours,8,100000));vectors=[(sum(d.tours[i].cost for i in p),sum(d.tours[i].history for i in p)) for p in plans]
            front=[v for v in vectors if not any(dominates(w,v) for w in vectors)]
            count=Counter(tuple(round(x,8) for x in v) for v in front)
            expected={tuple(round(x,8) for x in r['objectives']):r['physical_multiplicity'] for r in refs[key]['front']}
            if count!=expected or len(plans)!=refs[key]['complete_plans']:raise RuntimeError('Exact DP/enumeration mismatch')
            tourdata[key]=[dict(index=i,mask=t.mask,order=list(t.reference.order),path_id=t.reference.path_id,cost=t.cost,history=t.history) for i,t in enumerate(d.tours)]
            print('reference',key,refs[key]['complete_plans'],'plans',len(count),'vectors',flush=True)
        write(out/'exact.json',refs);write(out/'tour_domain.json',tourdata)
        results,cache=run_panel(domains,refs,config)
        write(out/'runs.json',results);write(out/'paired.json',comparisons(results));write(out/'cache.json',cache)
        csvout(out/'CONTROLLED_RUNS.csv',[r['experiment'] for r in results])
        effects=[]
        for row in paths['attempts']:
            if row['status']!='accepted':continue
            d=original[row['group']];a=d.tours[row['parent_tour']];b=d.tours[row['tour_index']]
            lengths=lambda t:t.result['lengths']
            effect=dict(group=row['group'],parent_tour=row['parent_tour'],alternative_tour=row['tour_index'],
                        delta_cost=b.cost-a.cost,delta_history=b.history-a.history,
                        tradeoff=(b.cost-a.cost)*(b.history-a.history)<-1e-12,
                        same_order=b.reference.order==a.reference.order,
                        delta_valid_m=lengths(b)['valid_linear_m']-lengths(a)['valid_linear_m'],
                        delta_unknown_m=lengths(b)['unassociated_m']-lengths(a)['unassociated_m'],
                        delta_intersection_m=lengths(b)['intersection_m']-lengths(a)['intersection_m'])
            effects.append(effect)
        csvout(out/'PATH_EFFECTS.csv',effects)
        write(out/'catalogue.json',catalogue.manifest())
        changed=[p for p,h in protected.items() if sha(p)!=h]
        write(out/'SMALL_SUCCESS.json',dict(success=not changed,changed_protected_files=changed,runs=len(results),
                                            requests=paths['requests'],elapsed_seconds=time.perf_counter()-began,
                                            implementation_sha256={p.name:sha(p) for p in HERE.glob('*.py')},
                                            oracle=dict(oracle.calls),outputs_sha256={str(p.relative_to(out)):sha(p) for p in out.rglob('*') if p.is_file() and p.name not in ('SMALL_SUCCESS.json','SOURCE_BASELINE.zip')}))
        if changed:raise RuntimeError('Protected evidence changed')
    finally:oracle.close()


def start_n20(config_path):
    """Richer orders on the SAME frozen N20 instance; binding MILP targets."""
    import requests
    from evaluator import PathCatalogue
    from evaluator import HistoricalOracle,metres,fingerprint
    from framework import Domain,exact_epsilon
    from regression import setup
    config=read(config_path);parent=HERE/'runs'/config['run_id'];out=parent/'n20'
    if not (parent/'SMALL_SUCCESS.json').exists():raise RuntimeError('Small-case controls must finish first')
    if (out/'N20_SUCCESS.json').exists():raise RuntimeError('Sealed N20 contribution experiment')
    out.mkdir(exist_ok=True)
    write(out/'CONFIG_FROZEN.json',config)
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(out),TMP=str(out))
    from isolation import install_guard
    install_guard(HERE)
    def local(event,args):
        if event in ('socket.connect','socket.connect_ex','socket.getaddrinfo'):
            a=args[1] if event!='socket.getaddrinfo' else (args[0],args[1])
            if a[0] not in ('localhost','127.0.0.1','::1') or a[1] not in (5010,5011,5012):raise RuntimeError('Local services only')
    sys.addaudithook(local)
    with zipfile.ZipFile(out/'EXECUTION_SOURCE.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in HERE.glob('*.py'):z.write(p,p.name)
    cfg,methods,rules,cost_function=setup(HERE/config['stage1_config']);protected=protected_files(cfg)
    for p in (HERE/'runs').rglob('*'):
        if p.is_file() and not p.is_relative_to(out):protected[str(p.resolve())]=sha(p)
    write(out/'preservation.json',protected)
    source=HERE/'runs/scalability-20-001';instance=read(source/'instance.json');ih=sha(source/'instance.json');old=read(source/'results.json')
    history=ROOT/'outputs/harmonized-history';oracle=HistoricalOracle(history/'support',ROOT/cfg['history_root'],history/'events_enriched.json',
                methods['context_history'],history/'osrm_u2.sqlite',read(ROOT/cfg['profiles']),memoize_visits=True)
    catalogue=PathCatalogue();domains={};attempts=[];used=0;references={}
    try:
        for mode in ('driving','cycling','walking'):
            prior=old['results'][mode];namespace=prior['baseline']['provenance']['routing_identity_namespace']
            d=Domain(instance['scenario_id'],mode,catalogue,oracle,instance['clients'],ih,rules[mode],cfg['tolerances'],cost_function,namespace)
            files=sorted(source.glob(mode+'-*.tour.json'),key=lambda p:int(p.name.split('-')[1].split('.')[0]))
            for record in files:
                r=read(record);order=r['routes'][0]['order'];raw=source/r['routes'][0]['raw_file'];body=read(raw)['payload']
                ref=catalogue.register(d.scenario,mode,order,body,raw,oracle.evaluators[mode].namespace,None,namespace,(record,0));d.add(ref)
            singles=tuple(i for i,t in enumerate(d.tours) if len(t.reference.order)==1)
            d.source_plans=sorted(set([singles]+[tuple(r['plan']) for s in prior['searches'] for r in s['archive']]))
            for s in prior['searches']:
                for r in s['archive']:
                    actual=d.evaluate(r['plan'])
                    if actual['historical']['physical_identity']!=r['physical_identity'] or max(abs(a-b) for a,b in zip((actual['cost']['total_eur'],actual['linear_observed_index']),r['objectives']))>1e-8:raise RuntimeError('N20 archived replay mismatch')
                    if actual['nodal']!=r['nodal']:raise RuntimeError('N20 nodal replay mismatch')
            before=len(d.tours);existing={t.reference.order for t in d.tours};priority=[];prefix=[]
            n=len(d.clients)
            for offset in (0,5,10,15):
                for reverse in (False,True):
                    order=list(range(1,n+1));order=order[offset:]+order[:offset]
                    if reverse:order.reverse()
                    block=[];load=0.
                    for i in order:
                        q=d.clients[i-1]['Demand']
                        if block and load+q>rules[mode].capacity:
                            priority.append(tuple(block));block=[];load=0.
                        block.append(i);load+=q
                        if len(block)>1:prefix.append(tuple(block))
                    if block:priority.append(tuple(block))
            from solution_collection import stable
            choices=[]
            for order in priority+sorted(set(prefix),key=lambda x:stable(['n20-rich-orders-004',mode,list(x)])):
                if order not in existing and order not in choices:choices.append(order)
            table=read(source/(mode+'.table.json'));snaps=[w['location'] for w in table['sources']]
            for serial,order in enumerate(choices[:config['n20']['new_orders_per_mode']]):
                if used>=config['n20']['maximum_requests']:raise RuntimeError('N20 request budget exceeded')
                coords=[snaps[i] for i in [0]+list(order)+[0]];url=config['profiles'][mode]+'/route/v1/'+mode+'/'+';'.join(f'{x:.6f},{y:.6f}' for x,y in coords)
                params=dict(overview='full',geometries='geojson',annotations='nodes,distance,duration',steps='true',alternatives='false',continue_straight='false')
                used+=1;response=requests.get(url,params=params,timeout=30);response.raise_for_status();body=response.json()
                raw=out/f'{mode}-{serial}.raw.json';record=out/f'{mode}-{serial}.tour.json'
                write(raw,dict(url=url,params=params,payload=body));row=dict(mode=mode,order=list(order),raw=str(raw))
                if body.get('code')!='Ok' or len(body.get('waypoints',[]))!=len(coords) or any(metres(w['location'],xy)>.2 for w,xy in zip(body['waypoints'],coords)):
                    row.update(status='rejected_route_or_snap');attempts.append(row);continue
                write(record,dict(summary=dict(mode=mode,scenario_id=d.scenario,instance_sha256=ih),routes=[dict(order=list(order),raw_file=raw.name)]))
                ref=catalogue.register(d.scenario,mode,order,body,raw,oracle.evaluators[mode].namespace,coords,namespace,(record,0))
                try:d.add(ref);row.update(status='accepted')
                except ValueError as error:row.update(status='rejected',reason=str(error))
                attempts.append(row)
            key=d.scenario+'|'+mode;domains[key+'|fixed']=view(d,before);domains[key+'|multiple']=view(d,len(d.tours))
            rich=domains[key+'|multiple'];cmin=exact_epsilon(rich,objective='cost');hmin=exact_epsilon(rich,objective='history')
            if not cmin['exact'] or not hmin['exact']:raise RuntimeError('N20 endpoint exact solve exceeded5s; no exactness claim')
            targets=sorted(set([hmin['objectives'][1],(hmin['objectives'][1]+cmin['objectives'][1])/2,cmin['objectives'][1]]))
            for name in ('fixed','multiple'):
                domain=domains[key+'|'+name];answers=[exact_epsilon(domain,e) for e in targets]
                if any(not a['exact'] for a in answers):raise RuntimeError('N20 target solve not certified within budget')
                front=[r for r in answers if not r.get('infeasible')]
                references[key+'|'+name]=dict(front=front,targets=targets,answers=answers,
                    reference_scope='solver-certified epsilon optima at sampled targets; NOT a full Pareto reference',full_pareto_reference=False,
                    prefix_or_rich=name,tours=len(domain.tours))
            print('N20 richer domain',mode,before,'to',len(d.tours),'binding targets',targets,flush=True)
        write(out/'exact_targets.json',references);write(out/'generation.json',dict(requests=used,attempts=attempts,instance_sha256=ih))
        reduced=dict(config,proposal_budget=config['n20']['proposal_budget'],seeds=config['n20']['seeds'])
        results,cache=run_panel(domains,references,reduced)
        write(out/'runs.json',results);write(out/'paired.json',comparisons(results));write(out/'cache.json',cache)
        csvout(out/'CONTROLLED_RUNS.csv',[r['experiment'] for r in results]);write(out/'catalogue.json',catalogue.manifest())
        changed=[p for p,h in protected.items() if sha(p)!=h]
        write(out/'N20_SUCCESS.json',dict(success=not changed,changed_protected_files=changed,runs=len(results),requests=used,
                implementation_sha256={p.name:sha(p) for p in HERE.glob('*.py')},oracle=dict(oracle.calls),
                outputs_sha256={str(p.relative_to(out)):sha(p) for p in out.rglob('*') if p.is_file() and p.name!='N20_SUCCESS.json'}))
        if changed:raise RuntimeError('Protected results changed')
    finally:oracle.close()


def prefix_orders(orders):
    """Outcome-independent closure sufficient for singleton-prefix merges."""
    existing=set(map(tuple,orders))
    return sorted({o[:j] for o in existing for j in range(1,len(o))}-existing,key=lambda o:(len(o),o))


def start_closure(config_path):
    """Construction sensitivity: all proper prefixes, SAME original cold starts."""
    import requests
    from evaluator import metres
    from framework import exact_epsilon
    config=read(config_path);parent=HERE/'runs'/config['run_id'];out=parent/'closure'
    if (out/'CLOSURE_SUCCESS.json').exists():raise RuntimeError('Sealed prefix-closure campaign')
    out.mkdir(exist_ok=True);write(out/'CONFIG_FROZEN.json',config)
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(out),TMP=str(out))
    from isolation import install_guard
    install_guard(HERE)
    def local(event,args):
        if event in ('socket.connect','socket.connect_ex','socket.getaddrinfo'):
            a=args[1] if event!='socket.getaddrinfo' else (args[0],args[1])
            if a[0] not in ('localhost','127.0.0.1','::1') or a[1] not in (5010,5011,5012):raise RuntimeError('Existing local OSRM only')
    sys.addaudithook(local)
    with zipfile.ZipFile(out/'EXECUTION_SOURCE.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in HERE.glob('*.py'):z.write(p,p.name)
    cfg=read(HERE/config['stage1_config']);protected=protected_files(cfg)
    for p in (HERE/'runs').rglob('*'):
        if p.is_file() and not p.is_relative_to(out):protected[str(p.resolve())]=sha(p)
    write(out/'preservation.json',protected)
    cfg,oracle,catalogue,domains=load_domains(HERE/config['stage1_config'],memoize_visits=True)
    began=time.perf_counter()
    try:
        expand(domains,dict(maximum_requests=0),HERE/config['reuse_expansion'])
        path_choices(domains,config['profiles'],parent/'paths',config['path_generation'])
        old=read(parent/'tour_domain.json');oldrefs=read(parent/'exact.json');oldruns=read(parent/'runs.json')
        pending={k:prefix_orders(t.reference.order for t in d.tours) for k,d in domains.items()}
        if sum(map(len,pending.values()))>config['closure']['maximum_requests'] or max(map(len,pending.values()))>config['closure']['maximum_missing_per_group']:raise RuntimeError('Prefix closure exceeds prespecified budget')
        attempts=[];references={};newdomains={};checks={};used=0
        for key,d in sorted(domains.items()):
            before=len(d.tours);prior=old[key+'|multiple']
            if len(prior)!=before or any(tuple(r['order'])!=t.reference.order or r['path_id']!=t.reference.path_id or abs(r['cost']-t.cost)>1e-8 or abs(r['history']-t.history)>1e-8 for r,t in zip(prior,d.tours)):raise RuntimeError('Original domain replay mismatch')
            initial=next(r['archive'][0]['plan'] for r in oldruns if r['experiment']['group']==key and r['experiment']['domain']=='multiple' and r['experiment']['initialization']=='cold' and r['experiment']['variant']=='initial_only')
            d.common_cold_override=tuple(initial)
            snaps={}
            for t in d.tours:
                e=d.catalogue._entries[t.reference.path_id]
                for idx,point in zip([0]+list(t.reference.order)+[0],e['service_snaps']):
                    if idx in snaps and metres(snaps[idx],point)>.2:raise RuntimeError('Inconsistent frozen service snaps')
                    snaps[idx]=point
            for serial,order in enumerate(pending[key]):
                coords=[snaps[i] for i in [0]+list(order)+[0]]
                url=config['profiles'][d.mode]+'/route/v1/'+d.mode+'/'+';'.join(f'{x:.6f},{y:.6f}' for x,y in coords)
                params=dict(overview='full',geometries='geojson',annotations='nodes,distance,duration',steps='true',alternatives='false',continue_straight='false')
                raw=out/(key.replace('|','-')+f'-{serial}.raw.json');record=raw.with_name(raw.name.replace('.raw.','.tour.'))
                used+=1;response=requests.get(url,params=params,timeout=30);response.raise_for_status();body=response.json()
                write(raw,dict(url=url,params=params,payload=body));row=dict(group=key,order=list(order),raw=raw.name,record=record.name)
                try:
                    if body.get('code')!='Ok' or len(body.get('routes',[]))!=1 or len(body['waypoints'])!=len(coords) or any(metres(w['location'],xy)>.2 for w,xy in zip(body['waypoints'],coords)):raise ValueError('Complete-route or frozen-snap validation failed')
                    write(record,dict(summary=dict(mode=d.mode,scenario_id=d.scenario,instance_sha256=d.instance_hash),routes=[dict(order=list(order),raw_file=raw.name)],expected_service_snaps=coords))
                    ref=d.catalogue.register(d.scenario,d.mode,order,body,raw,oracle.evaluators[d.mode].namespace,coords,d.identity_namespace,(record,0))
                    idx=d.add(ref);row.update(status='accepted',tour_index=idx)
                except ValueError as error:row.update(status='rejected',reason=str(error))
                attempts.append(row);write(out/'generation.json',dict(requests=used,attempts=attempts,complete=False))
            missing=prefix_orders(t.reference.order for t in d.tours)
            h=[r['objectives'][1] for r in oldrefs[key+'|multiple']['front']];target=(min(h)+max(h))/2
            ref=exact_dp(d,config['maximum_exact_labels']);independent=exact_epsilon(d,target)
            feasible=[r for r in ref['front'] if r['objectives'][1]<=target+TOL]
            if not independent['exact'] or (bool(feasible)==bool(independent.get('infeasible'))) or (feasible and abs(min(r['objectives'][0] for r in feasible)-independent['objectives'][0])>1e-7):raise RuntimeError('Closure independent exact check failed')
            ref['targets']=[target];references[key+'|multiple']=ref;newdomains[key+'|multiple']=d
            checks[key]=dict(before=before,after=len(d.tours),missing_prefixes_before=len(pending[key]),missing_prefixes_after=[list(o) for o in missing],initial_plan=initial,target=target,independent=independent)
            print('prefix closure',key,before,'to',len(d.tours),'unresolved',len(missing),flush=True)
        write(out/'generation.json',dict(requests=used,attempts=attempts,complete=True));write(out/'checks.json',checks);write(out/'exact.json',references)
        write(out/'tour_domain.json',{k:[dict(order=list(t.reference.order),path_id=t.reference.path_id,cost=t.cost,history=t.history) for t in d.tours] for k,d in newdomains.items()})
        results,cache=run_panel(newdomains,references,config)
        write(out/'runs.json',results);write(out/'paired.json',comparisons(results));write(out/'cache.json',cache)
        csvout(out/'CONTROLLED_RUNS.csv',[r['experiment'] for r in results])
        changed=[p for p,h in protected.items() if sha(p)!=h]
        write(out/'CLOSURE_SUCCESS.json',dict(success=not changed,changed_protected_files=changed,runs=len(results),requests=used,elapsed_seconds=time.perf_counter()-began,outputs_sha256={str(p.relative_to(out)):sha(p) for p in out.rglob('*') if p.is_file() and p.name!='CLOSURE_SUCCESS.json'}))
        if changed:raise RuntimeError('Protected evidence changed')
    finally:oracle.close()


def start_front_refinement(config_path):
    """Only the saved-reference gaps declared in pareto-focus.json, offline."""
    config=read(config_path);parent=HERE/'runs'/config['run_id'];out=parent/'refinement'
    if (out/'SUCCESS.json').exists():raise RuntimeError('Sealed targeted front refinement')
    out.mkdir(parents=True,exist_ok=True);write(out/'CONFIG_FROZEN.json',config)
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(out),TMP=str(out))
    from isolation import install_guard
    install_guard(HERE)
    def offline(event,args):
        if event in ('socket.connect','socket.connect_ex','socket.getaddrinfo'):raise RuntimeError('Front refinement uses archived tours only')
    sys.addaudithook(offline)
    with zipfile.ZipFile(out/'EXECUTION_SOURCE.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in HERE.glob('*.py'):z.write(p,p.name)
    cfg=read(HERE/config['stage1_config']);protected=protected_files(cfg)
    for p in (HERE/'runs').rglob('*'):
        if p.is_file() and not p.is_relative_to(parent):protected[str(p.resolve())]=sha(p)
    write(out/'preservation.json',protected)
    groups={t['group'] for t in config['targets']}
    cfg,oracle,catalogue,domains=load_domains(HERE/config['stage1_config'],group_filter=groups,memoize_visits=True)
    from search import run
    base=HERE/config['base_root'];closed=HERE/config['reference_root'];began=time.perf_counter()
    try:
        expand(domains,dict(maximum_requests=0),HERE/config['reuse_expansion'])
        # Existing complete manifest is compulsory, so this cannot make HTTP.
        if not (base/'paths/path_choices.json').exists():raise RuntimeError('Archived physical paths missing')
        path_choices(domains,{},base/'paths')
        generation=read(closed/'generation.json');seal=read(closed/'CLOSURE_SUCCESS.json')
        if not generation['complete'] or not seal['success']:raise RuntimeError('Incomplete closed-domain source')
        for row in generation['attempts']:
            if row['group'] not in groups or row['status']!='accepted':continue
            d=domains[row['group']];raw=closed/row['raw'];record=closed/row['record']
            if sha(raw)!=seal['outputs_sha256'][raw.name] or sha(record)!=seal['outputs_sha256'][record.name]:raise RuntimeError('Changed closed-tour source')
            r=read(record);body=read(raw)['payload']
            ref=catalogue.register(d.scenario,d.mode,row['order'],body,raw,oracle.evaluators[d.mode].namespace,r['expected_service_snaps'],d.identity_namespace,(record,0))
            if d.add(ref)!=row['tour_index']:raise RuntimeError('Closed-domain tour index drift')
        expected=read(closed/'tour_domain.json');refs=read(closed/'exact.json');results=[];domain_checks={}
        for key,d in domains.items():
            prior=expected[key+'|multiple']
            if len(prior)!=len(d.tours) or any(r['path_id']!=t.reference.path_id or abs(r['cost']-t.cost)>1e-8 or abs(r['history']-t.history)>1e-8 for r,t in zip(prior,d.tours)):raise RuntimeError('Closed-domain replay mismatch')
            domain_checks[key]=dict(tours=len(d.tours),reference_sha256=sha(closed/'exact.json'),original_source_plans=[list(p) for p in d.source_plans])
            shared={tuple(sorted(p)):d.evaluate(p) for p in d.source_plans}
            for target in config['targets']:
                if target['group']!=key:continue
                epsilon=target['epsilon'];feasible=[r for r in refs[key+'|multiple']['front'] if r['objectives'][1]<=epsilon+TOL]
                best=min((r['objectives'][0] for r in feasible),default=None)
                for seed in config['seeds']:
                    d.full_cache=dict(shared);d.evaluation_stats=Counter()
                    result=run(d,'epsilon',epsilon,seed,config['proposal_budget'],warm_start=True,maximum_screenings=config['maximum_screenings'])
                    result.update(group=key,domain='multiple',exact_best_cost=best,
                                  cost_gap_eur=result['winner']['objectives'][0]-best if result['winner'] and best is not None else None)
                    if result['winner'] and (best is None or result['cost_gap_eur']< -1e-8 or result['winner']['objectives'][1]>epsilon+TOL):raise RuntimeError('Refinement reference/certificate mismatch')
                    results.append(result);write(out/'runs.json',results)
                    print('targeted Pareto endpoint',key,seed,'found',result['feasible_found'],'gap',result['cost_gap_eur'],flush=True)
        write(out/'domain_checks.json',domain_checks)
        changed=[p for p,h in protected.items() if sha(p)!=h]
        write(out/'SUCCESS.json',dict(success=not changed,runs=len(results),new_routing_queries=0,changed_protected_files=changed,
                elapsed_seconds=time.perf_counter()-began,outputs_sha256={str(p.relative_to(out)):sha(p) for p in out.rglob('*') if p.is_file() and p.name!='SUCCESS.json'}))
        if changed:raise RuntimeError('Protected evidence changed')
    finally:oracle.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',choices=['small','n20','closure','front','all'],nargs='?',default='all');parser.add_argument('--config',type=Path,default=HERE/'controlled.json')
    args=parser.parse_args();parent=HERE/'runs'/read(args.config)['run_id']
    if args.stage in ('small','all') and not (parent/'SMALL_SUCCESS.json').exists():start(args.config)
    n20_config=HERE/'controlled-n20.json' if args.config.resolve()==(HERE/'controlled.json').resolve() and (HERE/'controlled-n20.json').exists() else args.config
    if args.stage in ('n20','all'):start_n20(n20_config)
    if args.stage=='closure':start_closure(args.config)
    if args.stage=='front':start_front_refinement(args.config)
