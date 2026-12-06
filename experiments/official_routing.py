"""Official approved BR-G0/H1/common-pool execution on prepared acquired domains.

No routing acquisition, statistical fitting, legacy checkpoint import or snapshots.
Execution requires explicit config/run-id. Checkpoints contain references to a
transactional case-local physical solution/certificate store.
"""
import argparse,copy,dataclasses,json,time,os,subprocess,sys
from pathlib import Path
from bootstrap import PROJECT,CODE,activate
activate()
from src.arc_routing.common import read,save,sha,key,load_rules,peak_rss
from src.arc_routing.certified_search import solve_certified
from src.arc_routing.initialization import common_initialization
from src.arc_routing.certification import certify,annotate
from src.arc_routing.certified_store import CertifiedStore,certifier_identity
from src.arc_routing.combined_history import CombinedFixedPlanDP
from src.arc_routing.dp_search import DPOracle
from src.arc_routing.pareto_archive import ParetoArchive
from src.arc_routing.result_stream import write_array
from portable_runtime import file_lock



def source_identity():
    return {str(f.relative_to(CODE)):sha(f) for d in ('src','experiments') for f in sorted((CODE/d).rglob('*.py'))}


def load_prepared(cfg):
    from src.arc_routing.combined_pipeline import merge_rate_bundles,compile_catalogue
    from src.arc_routing.spatial import load_context
    from src.arc_routing.intersection_visits import PathVisitIndex
    spec=cfg['prepared'];files={name:PROJECT/v['path'] for name,v in spec['files'].items()}
    for name,file in files.items():
        if sha(file)!=spec['files'][name]['sha256']:raise ValueError('Prepared input identity changed: '+name)
    cat=read(files['catalogue']);inst=read(files['instance']);part=read(files['partition'])
    from src.arc_routing.logical_paths import validate_bindings
    validate_bindings(cat)
    bundle=merge_rate_bundles(read(files['corridors']),read(files['intersections']),mode=cfg['mode'],years=cfg['years'],intersection_groups=read(files['groups']))
    _,index,_,_=compile_catalogue(dict(cat,paths={},pairs=[]),load_context(),bundle,endpoint_rule=spec['endpoint_rule'])
    endpoint=spec['endpoint_rule']
    if endpoint!='canonical':
        previous=index;index=PathVisitIndex(previous.ev,visit_policy='circulation',endpoint_rule=endpoint);index.intersection_aliases=previous.intersection_aliases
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
    _,_,rules,costfn=load_rules();rule=rules[cfg['mode']]
    actual_index=key({pid:dataclasses.asdict(v) if dataclasses.is_dataclass(v) else repr(v) for pid,v in index.paths.items()})
    if actual_index!=spec['index_sha256']:raise ValueError('Prepared physical visit index changed')
    if dataclasses.asdict(rule)!=spec['rules']:raise ValueError('Operational/economic rules changed')
    return cat,inst,rule,costfn,index,part,bundle


def consolidate(out,store):
    """One small manifest read per completed job; no repeated physical JSON scans."""
    fronts={m:ParetoArchive() for m in ('weighted_sum','epsilon_constraint')};joint=ParetoArchive();jobs=[];targets=[]
    for f in sorted((out/'jobs').glob('*.json')):
        x=read(f)
        if not x['complete']:continue
        jobs.append(x['summary']);method=x['summary']['method'];epsilon=x['summary']['epsilon'];admissible=[]
        for ref in x['solutions']:
            if epsilon is not None and ref['objectives'][1]>epsilon+1e-8:continue
            fronts[method].add(ref);joint.add(ref);admissible.append(ref)
        if epsilon is not None:
            best=min(admissible,key=lambda r:(r['objectives'][0],r['objectives'][1]),default=None)
            targets.append({'epsilon':epsilon,'alpha':x['summary']['alpha'],'best':best})
    for method,archive in fronts.items():save(out/'method-fronts'/(method+'.json'),archive.values())
    save(out/'front.json',joint.values());save(out/'epsilon_best.json',targets)
    return {'jobs':len(jobs),'method_vectors':{m:[list(v) for v in sorted({tuple(r['objectives']) for r in a.values()})] for m,a in fronts.items()},
        'joint_vectors':[list(v) for v in sorted({tuple(r['objectives']) for r in joint.values()})],'certified_physical_rows':store.integrity()}


def run_prepared(cfg,out,seed,prepared,*,sources=None,stop_after_jobs=None):
    """Shared runtime; tests may stop after an atomic job, then resume unchanged."""
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    cat,inst,rule,costfn,index,part,bundle=prepared
    sources=sources if sources is not None else source_identity()
    domain={'schema':'official-br-g0-v1','config':cfg,'sources':sources,'catalogue':key(cat),'instance':key(inst),
        'partition':key(part),'bundle':key(bundle.payload),'rules':dataclasses.asdict(rule) if dataclasses.is_dataclass(rule) else vars(rule),
        'visit_summaries':key({pid:dataclasses.asdict(v) if dataclasses.is_dataclass(v) else repr(v) for pid,v in index.paths.items()}),
        'endpoint_rule':index.endpoint_rule,'certifier':certifier_identity(),'seed':seed,
        'economic_function_source':sha(Path(costfn.__code__.co_filename)) if costfn is not None else 'synthetic-fixture',
        'glims_dependency_manifest':sha(CODE/'resources/glims-dependency.json')}
    with file_lock(out/'RUN.lock',native=True):
        if (out/'IDENTITY.json').exists() and read(out/'IDENTITY.json')!=domain:raise ValueError('Resume domain/source identity changed')
        save(out/'IDENTITY.json',domain);save(out/'resolved-config.json',cfg)
        if (out/'COMPLETE.json').exists():return read(out/'COMPLETE.json')
        rates=bundle.corridor_rates({u for p in cat['paths'].values() for u in p['unit_lengths_m']})
        n=len(inst['clients']);cs=max(1.,2*n*max(p['travel_cost_eur'] for p in cat['paths'].values())+n*rule.service_min/60*rule.labor_per_hour)
        def engine():return CombinedFixedPlanDP(bundle,cat,inst,rule,visit_index=index,exclude_origin=False,partition=part,require_complete_visits=True,**cfg['search_limits'])
        initial_engine=engine()
        bound=max(initial_engine.history[pid]+sum((len(s.interior)+(1 if s.whole is not None else 2))*initial_engine.visits.rates[u] for u,s in index.paths[pid][1].items()) for pid in cat['paths']);hs=max(1.,2*n*bound)
        def oracle(e,alpha,epsilon=None,limit=None,journal=None):
            e.begin_job(float('inf'));o=DPOracle(cat,inst,rule,rates,alpha,epsilon,cs,hs,engine=e,plan_limit=limit)
            if journal is not None:
                from src.arc_routing.path_dp import objective_front
                seen=set();journal.parent.mkdir(parents=True,exist_ok=True)
                if journal.exists():
                    # No complete job manifest exists when this factory is called.
                    # Preserve the partial attempt without mixing its F(S) rows
                    # into the deterministic restarted search's journal.
                    journal.rename(journal.with_name(journal.stem+f'.interrupted-{time.time_ns()}.jsonl'))
                def keep(plan,labels,reused):
                    if plan in seen:return
                    seen.add(plan);t=time.perf_counter()
                    with journal.open('a',encoding='utf-8') as stream:
                        stream.write(json.dumps({'plan':plan,'reused_scalarization_independent_DP':reused,'front':[{'cost':l.cost,'history':l.history,'duration':l.duration,'path_ids':l.paths} for l in objective_front(labels)]},separators=(',',':'),allow_nan=False)+'\n')
                    o.stats['plan_journal_seconds']+=time.perf_counter()-t
                o.plan_observer=keep
            return o
        validator=lambda rows:certify(rows,cat,inst,rule,bundle,costfn,index,part)
        with CertifiedStore(out/'solutions.sqlite',domain) as store:
            if (out/'initialization.json').exists():pooldata=read(out/'initialization.json')
            else:
                rows,pooldata=common_initialization(lambda a:oracle(initial_engine,a,journal=out/'pool-journals'/(str(a)+'.jsonl')),seed,cfg['iterations'],cfg['patience'],cfg['candidate_limit'],annotate)
                t=time.perf_counter();pooldata['solutions']=store.certify(rows,validator);pooldata['certification_storage_seconds']=time.perf_counter()-t
                save(out/'initialization.json',pooldata)
            pool=list(store.rows(pooldata['solutions']));del initial_engine
            queries=[('weighted_sum',a,None,cfg['weighted_plan_limit']) for a in cfg['weights']]+[('epsilon_constraint',a,eps,cfg['epsilon_plan_limit']) for eps,a in cfg['fixed_epsilon_jobs']]
            for position,(method,alpha,epsilon,limit) in enumerate(queries):
                file=out/'jobs'/(f'{position:03d}-'+key([method,alpha,epsilon,seed])[:12]+'.json')
                if file.exists() and read(file).get('complete'):continue
                # Fresh optimizer/DP caches; only certified initial rows are shared.
                o=oracle(engine(),alpha,epsilon,limit,out/'plan-fronts'/(file.stem+'.jsonl'));t=time.perf_counter()
                result=solve_certified(o,seed,cfg['iterations'],cfg['patience'],cfg['candidate_limit'],'BR-G0',preserve_local_diversity=True,initial_solutions=copy.deepcopy(pool))
                search=time.perf_counter()-t;before=dict(store.stats);t=time.perf_counter()
                refs=store.certify((annotate(r) for r in o.discovery_front),validator);certtime=time.perf_counter()-t
                summary={'method':method,'alpha':alpha,'epsilon':epsilon,'seed':seed,'search_seconds':search,'certification_storage_seconds':certtime,
                    'stats':dict(o.stats),'engine_stats':dict(o.engine.stats),'initial_incumbent':o.initial_incumbent,'final_incumbent':o.final_incumbent,
                    'certificate_stats':{k:v-before.get(k,0) for k,v in store.stats.items()},'cache_start_labels':o.engine.stats.get('cache_start_labels')}
                t=time.perf_counter();save(file,{'complete':True,'summary':summary,'solutions':refs,'history':o.profile_history});save(file.with_suffix('.timing'),{'write_seconds':time.perf_counter()-t})
                save(out/'PROGRESS.json',{'completed_jobs':position+1,'total_jobs':len(queries)})
                del o,result,refs
                if stop_after_jobs is not None and position+1>=stop_after_jobs:return {'complete':False,'completed_jobs':position+1}
            t=time.perf_counter();report=consolidate(out,store);report.update(complete=True,consolidation_seconds=time.perf_counter()-t,peak_rss_bytes=peak_rss(),initialization_seconds=pooldata['construction_seconds']+pooldata['certification_storage_seconds'])
            save(out/'COMPLETE.json',report);return report


def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--config',required=True);a.add_argument('--run-id',required=True);a.add_argument('--seed',type=int,required=True);a.add_argument('--validate-only',action='store_true');a.add_argument('--export',action='store_true');args=a.parse_args()
    if Path(args.run_id).name!=args.run_id or args.run_id in ('.','..'):raise ValueError('Simple explicit run-id required')
    cfg=read(args.config)
    # The validated legacy index fingerprint contains repr(dict) and therefore
    # requires the same Python hash seed as the frozen controlled runs.
    hash_seed=str(cfg.get('python_hash_seed',101))
    if os.environ.get('PYTHONHASHSEED')!=hash_seed:
        raise SystemExit(subprocess.call([sys.executable,'-B','-m','experiments.official_routing',*sys.argv[1:]],cwd=CODE,env=dict(os.environ,PYTHONHASHSEED=hash_seed,PYTHONPATH=str(CODE))))
    if args.seed not in cfg['optimization_seeds']:raise ValueError('Unapproved optimization seed')
    prepared=load_prepared(cfg);out=PROJECT/'outputs/arc/official'/args.run_id/cfg['case']/str(args.seed);print(str(out.resolve()),flush=True)
    if args.validate_only:print('Prepared identity valid; no optimization launched');return
    if cfg.get('schema')=='scientific-final-v1':
        from src.arc_routing.campaign_execution import execute_cell
        if args.export:raise ValueError('Final campaign: use the read-only final analysis/export tools, not legacy --export')
        result=execute_cell(cfg,out,args.seed,prepared,source_identity())
    else:
        # Explicit historical configuration compatibility, not a second final method.
        result=run_prepared(cfg,out,args.seed,prepared)
    if args.export and cfg.get('schema')!='scientific-final-v1':
        with CertifiedStore(out/'solutions.sqlite',read(out/'IDENTITY.json')) as store:write_array(out/'front-expanded.json',store.rows(read(out/'front.json')))
    print(json.dumps(result,allow_nan=False),flush=True)


if __name__=='__main__':main()
