"""Fixed-domain historical sensitivity. No routing or primary-objective changes."""
import argparse,csv,json,math,os,sys,time,zipfile
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
from evaluator import ROOT,HistoricalOracle,read,sha,fingerprint
from regression import HERE,protected_files
from framework import partitions,TOL
from controlled import write,csvout

CONFIG=HERE/'statistical.json'

def extract():
    cfg=read(CONFIG);out=HERE/'runs'/cfg['run_id'];out.mkdir(exist_ok=True)
    if (out/'EXTRACTION_SUCCESS.json').exists():
        print('Sealed coefficient extraction reused; no ledger replay');return
    if (out/'tour_coefficients.json').exists():
        saved=read(out/'tour_coefficients.json');expected=read(HERE/cfg['closed_root']/'tour_domain.json')
        if set(saved)==set(expected) and all(len(saved[k])==len(expected[k]) for k in expected):
            stage=read(HERE/cfg['stage1_config']);history=ROOT/stage['harmonized']['observed']
            props=[f['properties'] for f in read(history/'support/units.geojson')['features']]
            units={v['id']:dict(reference_km=v['reference_km'],denominator_valid=v['denominator_valid'],signature=v.get('signature'),name=v.get('name')) for v in props if v['type']=='corridor'}
            events=[dict(event_id=e['event_id'],year=int(e['year']),groups=[g for g in ('motorised','cycling','pedestrian') if e['participation'][g]],unit=e['spatial_assignment']['unit'],state=e['spatial_assignment']['state']) for e in read(history/'events_enriched.json')]
            assert len({e['event_id'] for e in events})==len(events)
            for key,ts in saved.items():
                group={'driving':'motorised','cycling':'cycling','walking':'pedestrian'}[key.split('|')[-2]];counts=Counter(e['unit'] for e in events if group in e['groups'] and e['state']=='corridor')
                for a,b in zip(ts,expected[key]):
                    assert a['path_id']==b['path_id'] and a['order']==b['order']
                    assert abs(sum(w*counts[u] for u,w in a['weights'].items())-b['history'])<1e-8
            write(out/'units.json',units);write(out/'events.json',events)
            changed=[p for p,h in read(out/'preservation.json').items() if sha(p)!=h]
            write(out/'EXTRACTION_COMPLETION_SOURCE.json',dict(statistical_sha256=sha(Path(__file__)),resume='All1296 verified coefficients recovered; metadata-only type/key correction, no ledger replay'))
            write(out/'EXTRACTION_SUCCESS.json',dict(success=not changed,changed_protected_files=changed,tours=sum(map(len,saved.values())),baseline_history_reproduced=True,new_routing_requests=0,
                      outputs_sha256={p.name:sha(p) for p in out.iterdir() if p.is_file() and p.name!='EXTRACTION_SUCCESS.json'}))
            if changed:raise RuntimeError('Protected input changed')
            print('Completed saved1296-tour extraction without replay',flush=True);return
    write(out/'CONFIG_FROZEN.json',cfg)
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(out),TMP=str(out))
    from isolation import install_guard
    install_guard(HERE)
    def offline(event,args):
        if event in ('socket.connect','socket.connect_ex','socket.getaddrinfo'):raise RuntimeError('Offline statistical analysis')
    sys.addaudithook(offline)
    stage=read(HERE/cfg['stage1_config']);protected=protected_files(stage)
    for p in (HERE/'runs').rglob('*'):
        if p.is_file() and not p.is_relative_to(out):protected[str(p.resolve())]=sha(p)
    write(out/'preservation.json',protected)
    with zipfile.ZipFile(out/'EXTRACTION_SOURCE.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in [Path(__file__),CONFIG,HERE/'evaluator.py',ROOT/'src/context_history.py']:z.write(p,p.name)
    base=HERE/cfg['base_root'];closed=HERE/cfg['closed_root'];inventory=read(closed/'tour_domain.json');cat=read(base/'catalogue.json');generation=read(closed/'generation.json')
    fresh={(r['group'],r['tour_index']):r for r in generation['attempts'] if r['status']=='accepted'}
    history=ROOT/stage['harmonized']['observed'];options=read(ROOT/stage['method_options'])['context_history']
    oracle=HistoricalOracle(history/'support',ROOT/stage['history_root'],history/'events_enriched.json',options,history/'osrm_u2.sqlite',read(ROOT/stage['profiles']),memoize_visits=True)
    began=time.perf_counter();result={}
    try:
        for key,tours in sorted(inventory.items()):
            group=key[:-9];mode=group.split('|')[-1];collected=[]
            for i,t in enumerate(tours):
                if t['path_id'] in cat:
                    meta=cat[t['path_id']];raw=Path(meta['sources'][0]);body=read(raw);body=body.get('payload',body)
                    if fingerprint(body)!=meta['body_sha256']:raise RuntimeError('Changed old route body')
                    entry=dict(meta,body=body)
                else:
                    row=fresh[(group,i)];raw=closed/row['raw'];record=read(closed/row['record']);body=read(raw)['payload']
                    template=next(cat[x['path_id']] for x in tours if x['path_id'] in cat)
                    entry=dict(template,body=body,body_sha256=fingerprint(body))
                weights=defaultdict(float);strict=defaultdict(float);lengths=Counter();without=defaultdict(float)
                for piece in oracle.ledger(mode,entry):
                    d=piece['osrm_m'];lengths['annotated_m']+=d;assignment=oracle.context.classify(piece)
                    if assignment['kind']=='corridor':
                        u=assignment['unit'];unit=oracle.context.units[u]
                        if unit['denominator_valid'] and unit['reference_km']>0:
                            w=d/1000/unit['reference_km']/2;weights[u]+=w;lengths['valid_linear_m']+=d
                            if not (assignment.get('additional') and assignment.get('level_is_unspecified')):without[u]+=w
                        else:lengths['invalid_denominator_m']+=d
                    elif assignment['kind']=='intersection':lengths['intersection_m']+=d
                    else:lengths['unassociated_m']+=d
                modal={'driving':'motorised','cycling':'cycling','walking':'pedestrian'}[mode]
                h=sum(w*len(oracle.events.confirmed[u]&oracle.events.groups[modal]) for u,w in weights.items())
                if abs(h-t['history'])>1e-8:raise RuntimeError(f'Canonical event-weight replay mismatch {group} {i}: {h} vs {t["history"]}')
                if abs(lengths['annotated_m']-sum(lengths[x] for x in ('valid_linear_m','invalid_denominator_m','intersection_m','unassociated_m')))>1e-5:raise RuntimeError('Length conservation')
                collected.append(dict(t,weights=dict(weights),exclude_new_unknown_level_weights=dict(without),lengths=dict(lengths)))
                if (i+1)%50==0:print('event coefficients',group,i+1,'/',len(tours),flush=True)
            result[key]=collected;write(out/'tour_coefficients.json',result)
        units={u:dict(reference_km=v['reference_km'],denominator_valid=v['denominator_valid'],signature=v.get('signature'),name=v.get('name')) for u,v in oracle.context.units.items() if v['type']=='corridor'}
        write(out/'units.json',units)
        write(out/'events.json',[dict(event_id=k,year=int(e['year']),groups=[g for g in ('motorised','cycling','pedestrian') if k in oracle.events.groups[g]],unit=e['spatial_assignment']['unit'],state=e['spatial_assignment']['state']) for k,e in oracle.events.events.items()])
        changed=[p for p,h in protected.items() if sha(p)!=h]
        write(out/'EXTRACTION_SUCCESS.json',dict(success=not changed,changed_protected_files=changed,tours=sum(map(len,result.values())),
                   elapsed_seconds=time.perf_counter()-began,baseline_history_reproduced=True,new_routing_requests=0,
                   outputs_sha256={p.name:sha(p) for p in out.iterdir() if p.is_file() and p.name!='EXTRACTION_SUCCESS.json'}))
        if changed:raise RuntimeError('Protected input changed')
    finally:oracle.close()

def pareto(cost,h,eligible=None):
    """Exact scalar sweep on fixed costs, retaining physical ties at1e-9."""
    ids=np.flatnonzero(np.ones(len(cost),dtype=bool) if eligible is None else eligible)
    ids=ids[np.lexsort((h[ids],cost[ids]))];keep=[];best=float('inf');j=0
    while j<len(ids):
        stop=j+1
        while stop<len(ids) and cost[ids[stop]]<=cost[ids[j]]+TOL:stop+=1
        batch=ids[j:stop];minimum=float(h[batch].min())
        if minimum<best-TOL:keep.extend(int(i) for i in batch if h[i]<=minimum+TOL);best=minimum
        j=stop
    return keep

def metrics(cost,h,front,baseline):
    f=set(front);base=set(baseline)
    if not f:return dict(front_physical=0,front_vectors=0,baseline_retained=0,jaccard=0.,minimum_history=None,minimum_history_cost=None,cost_premium_eur=None)
    values={(round(float(cost[i]),8),round(float(h[i]),8)) for i in f};minimum=min(float(h[i]) for i in f)
    endpoint=min(float(cost[i]) for i in f if h[i]<=minimum+TOL)
    return dict(front_physical=len(f),front_vectors=len(values),baseline_retained=len(f&base),jaccard=len(f&base)/len(f|base),
                minimum_history=minimum,minimum_history_cost=endpoint,cost_premium_eur=endpoint-min(float(cost[i]) for i in f))

def concentration(delta):
    a=np.abs(delta);s=float(a.sum());nz=a[a>1e-12];rank=np.sort(nz)[::-1]
    return dict(influential_events=len(nz),net_delta=float(delta.sum()),positive=float(delta[delta>0].sum()),negative=float(delta[delta<0].sum()),
                absolute_sum=s,top1_absolute_share=float(rank[0]/s) if s else None,top2_absolute_share=float(rank[:2].sum()/s) if s else None,
                effective_events=float(s*s/(nz@nz)) if len(nz) else 0.,
                deletions_reverse=sum(float(delta.sum()-d)>TOL for d in delta),deletions_tie=sum(abs(float(delta.sum()-d))<=TOL for d in delta))

def gamma_fit(counts,exposure):
    from scipy.optimize import minimize
    from scipy.special import gammaln
    mean=float(counts.sum()/exposure.sum())
    if mean<=0:return dict(estimable=False,reason='No confirmed events in fitting support')
    def objective(z):
        a,b=np.exp(z)
        return -float(np.sum(gammaln(counts+a)-gammaln(a)-gammaln(counts+1)+a*np.log(b/(b+exposure))+counts*np.log(exposure/(b+exposure))))
    fits=[minimize(objective,np.log([a,a/mean]),bounds=[(-10,15),(-10,15)],method='L-BFGS-B') for a in (.1,1.,10.)]
    solved=min(fits,key=lambda x:x.fun);a,b=np.exp(solved.x)
    okay=bool(solved.success and all(-9.99<z<14.99 for z in solved.x))
    return dict(estimable=okay,alpha=float(a),beta_km_year=float(b),negative_loglikelihood=float(solved.fun),
                convergence=bool(solved.success),boundary=not all(-9.99<z<14.99 for z in solved.x),
                interpretation='Exploratory exchangeable rates per reference-km-year; not traffic exposure or validated prediction')

def analyze():
    from types import SimpleNamespace
    cfg=read(CONFIG);out=HERE/'runs'/cfg['run_id']
    if (out/'ANALYSIS_SUCCESS.json').exists():print('Sealed statistical sensitivity reused');return
    if not read(out/'EXTRACTION_SUCCESS.json')['success']:raise RuntimeError('Unverified coefficients')
    tours=read(out/'tour_coefficients.json');events=read(out/'events.json');units=read(out/'units.json');refs=read(HERE/cfg['closed_root']/'exact.json')
    rng=np.random.default_rng(cfg['bootstrap_seed']);boot=np.zeros((cfg['bootstrap_replicates'],len(events)),dtype=int)
    for year in cfg['years']:
        ids=[i for i,e in enumerate(events) if e['year']==year]
        boot[:,ids]=rng.multinomial(len(ids),np.full(len(ids),1/len(ids)),size=cfg['bootstrap_replicates'])
    summaries=[];decomposed=[];tie_rows=[];eventloo=[];scenario_rows=[];bootstrap_rows=[];boot_intervals=[];coverage_rows=[];models=[];vector_rows=[];plan_rows=[]
    for key,ts in sorted(tours.items()):
        group=key[:-9];mode=group.split('|')[-1];modal={'driving':'motorised','cycling':'cycling','walking':'pedestrian'}[mode]
        used=sorted({u for t in ts for u in t['weights']});uix={u:i for i,u in enumerate(used)}
        W=np.zeros((len(ts),len(used)));U=np.zeros_like(W)
        for i,t in enumerate(ts):
            for u,w in t['weights'].items():W[i,uix[u]]=w
            for u,w in t['exclude_new_unknown_level_weights'].items():U[i,uix[u]]=w
        plans=list(partitions([SimpleNamespace(mask=sum(1<<(i-1) for i in t['order'])) for t in ts],8,100000))
        P=np.zeros((len(plans),len(ts)))
        for i,p in enumerate(plans):P[i,list(p)]=1
        weights=P@W;cost=P@np.array([t['cost'] for t in ts]);h=P@np.array([t['history'] for t in ts])
        counts=np.zeros(len(used));annual={y:np.zeros(len(used)) for y in cfg['years']};eids=[];ecols=[]
        for j,e in enumerate(events):
            if e['unit'] in uix and modal in e['groups'] and e['state']=='corridor':
                col=uix[e['unit']];counts[col]+=1;annual[e['year']][col]+=1;eids.append(j);ecols.append(col)
        ecols=np.array(ecols,dtype=int)
        if np.max(np.abs(weights@counts-h))>1e-8:raise RuntimeError('Plan decomposition mismatch')
        baseline=pareto(cost,h);reference=refs[key]
        if len(plans)!=reference['complete_plans'] or len(baseline)!=reference['front_physical_multiplicity']:raise RuntimeError('Baseline finite-domain mismatch')
        if any(not any(max(abs(float(cost[i])-r['objectives'][0]),abs(float(h[i])-r['objectives'][1]))<1e-8 for r in reference['front']) for i in baseline):raise RuntimeError('Baseline vector mismatch')
        lengths={k:P@np.array([t['lengths'].get(k,0.) for t in ts]) for k in ('annotated_m','valid_linear_m','invalid_denominator_m','intersection_m','unassociated_m')}
        ix={tuple(p):i for i,p in enumerate(plans)}
        ordered=sorted(reference['front'],key=lambda r:r['objectives'])
        for rank,r in enumerate(ordered):
            matches=[i for i in baseline if max(abs(cost[i]-r['objectives'][0]),abs(h[i]-r['objectives'][1]))<1e-8]
            for i in matches:plan_rows.append(dict(group=group,vector_rank=rank+1,plan_index=i,plan=json.dumps(plans[i]),cost_eur=float(cost[i]),history=float(h[i]),**{k:float(v[i]) for k,v in lengths.items()}))
            q=boot[:,eids]@weights[ix[tuple(r['plan'])],ecols] if eids else np.zeros(cfg['bootstrap_replicates'])
            vector_rows.append(dict(group=group,vector_rank=rank+1,cost_eur=r['objectives'][0],history=r['objectives'][1],conditional_bootstrap_q025=float(np.quantile(q,.025)),conditional_bootstrap_q975=float(np.quantile(q,.975))))
        for rank,(a,b) in enumerate(zip(ordered,ordered[1:]),1):
            ia,ib=ix[tuple(a['plan'])],ix[tuple(b['plan'])];delta=weights[ib,ecols]-weights[ia,ecols];summary=concentration(delta)
            if abs(summary['net_delta']-(b['objectives'][1]-a['objectives'][1]))>1e-8:raise RuntimeError('Adjacent difference not conserved')
            summary.update(group=group,pair=rank,from_plan=ia,to_plan=ib,delta_cost_eur=float(cost[ib]-cost[ia]),influential_corridors=int(np.sum(np.abs(weights[ib]-weights[ia])*(counts>0)>1e-12)))
            shared=(weights[ib]>0)&(weights[ia]>0);summary['shared_corridor_delta']=float(((weights[ib]-weights[ia])*counts)[shared].sum());summaries.append(summary)
            for eid,col,d in zip(eids,ecols,delta):
                if abs(d)>1e-12:decomposed.append(dict(group=group,pair=rank,event_id=events[eid]['event_id'],year=events[eid]['year'],corridor=used[col],from_weight=float(weights[ia,col]),to_weight=float(weights[ib,col]),delta=float(d)))
            left=[i for i in baseline if max(abs(cost[i]-cost[ia]),abs(h[i]-h[ia]))<1e-8];right=[i for i in baseline if max(abs(cost[i]-cost[ib]),abs(h[i]-h[ib]))<1e-8]
            for i in left:
                for j in right:tie_rows.append(dict(group=group,pair=rank,from_plan=i,to_plan=j,**concentration(weights[j,ecols]-weights[i,ecols])))
            draws=boot[:,eids]@delta if eids else np.zeros(cfg['bootstrap_replicates'])
            boot_intervals.append(dict(group=group,pair=rank,replicates=cfg['bootstrap_replicates'],q025=float(np.quantile(draws,.025)),q975=float(np.quantile(draws,.975)),p_lower=float(np.mean(draws< -TOL)),p_tie=float(np.mean(np.abs(draws)<=TOL)),p_reverse=float(np.mean(draws>TOL))))
        for year in cfg['years']:
            value=weights@annual[year]*2;f=pareto(cost,value)
            scenario_rows.append(dict(group=group,scenario=str(year)+'_annualized',**metrics(cost,value,f,baseline)))
        nolevel=(P@U)@counts;scenario_rows.append(dict(group=group,scenario='exclude_new_unspecified_level_support',**metrics(cost,nolevel,pareto(cost,nolevel),baseline)))
        for eid,col in zip(eids,ecols):
            value=h-weights[:,col];f=pareto(cost,value)
            eventloo.append(dict(group=group,event_id=events[eid]['event_id'],corridor=used[col],**metrics(cost,value,f,baseline)))
        bc=boot[:,eids] if eids else np.zeros((cfg['bootstrap_replicates'],0))
        bh=weights[:,ecols]@bc.T if eids else np.zeros((len(plans),cfg['bootstrap_replicates']))
        for j in range(cfg['bootstrap_replicates']):bootstrap_rows.append(dict(group=group,replicate=j,**metrics(cost,bh[:,j],pareto(cost,bh[:,j]),baseline)))
        valid=lengths['valid_linear_m']/lengths['annotated_m'];unknown=lengths['unassociated_m']/lengths['annotated_m']
        for v in cfg['minimum_valid_fractions']:
            for u in cfg['maximum_unknown_fractions']:
                f=pareto(cost,h,(valid>=v-1e-12)&(unknown<=u+1e-12));coverage_rows.append(dict(group=group,restriction='fraction_grid',minimum_valid_fraction=v,maximum_unknown_fraction=u,maximum_unknown_m=None,eligible_plans=int(np.sum((valid>=v-1e-12)&(unknown<=u+1e-12))),**metrics(cost,h,f,baseline)))
        for u in cfg['maximum_unknown_metres']:
            mask=np.ones(len(plans),dtype=bool) if u is None else lengths['unassociated_m']<=u+1e-9
            coverage_rows.append(dict(group=group,restriction='absolute_unknown',minimum_valid_fraction=0,maximum_unknown_fraction=None,maximum_unknown_m=u,eligible_plans=int(mask.sum()),**metrics(cost,h,pareto(cost,h,mask),baseline)))
        allunits=sorted(u for u,v in units.items() if v['denominator_valid'] and v['reference_km']>0);ai={u:i for i,u in enumerate(allunits)}
        N=np.zeros(len(allunits));E=np.array([units[u]['reference_km']*2 for u in allunits])
        for e in events:
            if e['unit'] in ai and e['state']=='corridor' and modal in e['groups']:N[ai[e['unit']]]+=1
        fit=gamma_fit(N,E);fit.update(group=group,valid_corridors=len(N),confirmed_events=int(N.sum()),zero_count_corridors=int(np.sum(N==0)),count_mean=float(N.mean()),count_variance=float(N.var()),touched_confirmed_events=len(eids))
        models.append(fit)
        if fit['estimable']:
            rate=(N+fit['alpha'])/(E+fit['beta_km_year']);pseudo=np.array([rate[ai[u]]*E[ai[u]] for u in used]);smoothed=weights@pseudo
            scenario_rows.append(dict(group=group,scenario='exploratory_length_gamma_poisson',**metrics(cost,smoothed,pareto(cost,smoothed),baseline)))
        for name,data in [('EVENT_INFLUENCE',summaries),('EVENT_DECOMPOSITION',decomposed),('PHYSICAL_TIE_PAIRS',tie_rows),('LEAVE_ONE_EVENT',eventloo),('SCENARIOS',scenario_rows),('BOOTSTRAP_FRONTS',bootstrap_rows),('BOOTSTRAP_PAIRS',boot_intervals),('COVERAGE_SCENARIOS',coverage_rows),('REFERENCE_VECTOR_INTERVALS',vector_rows),('BASELINE_PHYSICAL_PLANS',plan_rows)]:csvout(out/(name+'.csv'),data)
        write(out/'COUNT_MODELS.json',models)
        print('statistical sensitivities',group,'plans',len(plans),'baseline physical',len(baseline),'touched events',len(eids),flush=True)
    write(out/'ANALYSIS_SUCCESS.json',dict(success=True,bootstrap_replicates=cfg['bootstrap_replicates'],adjacent_pairs=len(summaries),physical_tie_comparisons=len(tie_rows),baseline_physical=len(plan_rows),
              outputs_sha256={p.name:sha(p) for p in out.iterdir() if p.suffix in ('.csv','.json') and p.name not in ('ANALYSIS_SUCCESS.json',)}))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',choices=('extract','analyze','all'),default='all',nargs='?');args=parser.parse_args()
    if args.stage in ('extract','all'):extract()
    if args.stage in ('analyze','all'):analyze()
