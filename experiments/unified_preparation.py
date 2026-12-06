"""Uniform preparation amendment. Frozen original campaign is read-only evidence."""
import copy,dataclasses,shutil,time
from pathlib import Path
from bootstrap import PROJECT
from src.arc_routing.common import read,save,sha,key,load_rules,peak_rss
from src.arc_routing.spatial import load_context,evaluate_path
from src.arc_routing.distance_reconciliation import RouteDistanceMismatch
from src.arc_routing.access_approximation import AccessContext
from src.arc_routing.combined_pipeline import compile_catalogue
from src.arc_routing.combined_history import CombinedFixedPlanDP
from src.arc_routing.dp_search import DPOracle
from src.arc_routing.certification import certify,annotate
from src.arc_routing.numeric_policy import equivalent


def witness(cat,inst,rule,bundle,index,part,limits):
    e=CombinedFixedPlanDP(bundle,cat,inst,rule,visit_index=index,exclude_origin=False,partition=part,require_complete_visits=True,**limits)
    from src.arc_routing.feasible_start import service_plan
    groups=service_plan(e)
    plan=tuple(sorted(groups));tours=[e.materialize_tour(e.select(e.fixed_tour(g),0.)) for g in plan]
    o=DPOracle(cat,inst,rule,bundle.corridor_rates({u for p in cat['paths'].values() for u in p['unit_lengths_m']}),0.,engine=e)
    row=annotate(o.assemble(plan,tours));return certify([row],cat,inst,rule,bundle,load_rules()[3],index,part)


def subdivide(cat,maximum_m=None):
    # Existing geometry_ledger intervals already follow physical OSM node pairs
    # and U2 footprint boundaries. Do not cut uniformly to trigger short-access
    # exceptions: a shorter artificial piece does not create physical evidence.
    return 0


def prepare(cfg,cell,root,audit,bundle,hydrate):
    tag=cell['case'];folder=root/'domains'/tag;folder.mkdir(parents=True,exist_ok=True);manifest=folder/'MANIFEST.json'
    if manifest.exists():
        x=read(manifest)
        for v in x['config']['prepared']['files'].values():
            if sha(PROJECT/v['path'])!=v['sha256']:raise ValueError('Prepared input changed')
        return x
    start=time.perf_counter();old=PROJECT/cfg.get('preservation_parent','outputs/arc/scientific-final-20261205')/'domains'/tag
    instfile=PROJECT/cell['instance_source'];inst=read(instfile)
    replacement=root/'instances'/f'N{cell["size"]}-{cell["area"]}.json'
    if replacement.exists():instfile=replacement;inst=read(instfile)
    base=load_context();context=AccessContext(base,bundle,cell['mode']);rejected=[]
    if old.joinpath('MANIFEST.json').exists() and not replacement.exists():
        cat=read(old/'catalogue.json');oldcat=copy.deepcopy(cat);oldpart=read(old/'partition.json');oldcfg=read(old/'config.json')
        # These paths already contain certified exclusive partitions and approved
        # contextual proofs. Do not feed grouped accepted union pieces back to
        # the legacy classifier; preserve the physical coefficients verbatim.
        part=oldpart;index=hydrate(cat,bundle,'adaptive',base)
        previous=hydrate(oldcat,bundle,oldcfg['prepared']['endpoint_rule'],base)
        changed_summaries=[pid for pid in index.paths if index.paths[pid]!=previous.paths[pid]]
        evidence={'equivalent':not changed_summaries and sha(instfile)==sha(old/'instance.json'),'path_set_equal':True,'physical_coefficients_equal':True,'changed_path_visit_summaries':changed_summaries,'instance_sha_equal':sha(instfile)==sha(old/'instance.json'),'reason':'Original certified paths, coefficients and partitions preserved verbatim; all path boundary summaries compared under common adaptive policy'}
        report={'raw_paths':len(cat['paths']),'usable_paths':len(cat['paths']),'rejected_paths':[],'missing_od_pairs':[],'verified_lineage_recoveries':[],'preserved_previously_validated_partitions':True}
    else:
        cached=root/'preparation'/tag/'catalogue-raw.json';cached.parent.mkdir(parents=True,exist_ok=True)
        if cached.exists():cat=read(cached)
        else:
            source=cell.get('raw_reusable_source') or cell.get('source')
            earlier=PROJECT/cfg.get('preservation_parent','outputs/arc/scientific-final-20261205')/'preparation'/tag/'catalogue-raw.json'
            if not earlier.exists():earlier=PROJECT/'outputs/arc/scientific-final-20261205/preparation'/f'N{cell["size"]}'/cell['area']/cell['mode']/'catalogue-raw.json'
            if earlier.exists():
                cat=read(earlier);save(cached,cat)
            elif source:
                from portable_runtime import Path as DataPath
                raw=read(PROJECT/source/'catalogue.json');paths={}
                fields={'combined_corridor_component':{u:r['mean'] for u,r in bundle.payload['corridors'].items() if r['mean'] is not None}}
                for pid,path in raw['paths'].items():
                    if 'body' not in path:path['body']=read(DataPath(path['body_file']))
                    try:path.update(evaluate_path(base,path['body'],cell['mode'],fields,delivered_support=True));paths[pid]=path
                    except RouteDistanceMismatch as e:rejected.append({'path_id':pid,'origin':path['origin'],'destination':path['destination'],'reason':str(e),'individual_rejection':True})
                cat=dict(raw,paths=paths,pairs=[dict(q,paths=[pid for pid in q['paths'] if pid in paths]) for q in raw['pairs']]);save(cached,cat)
            else:
                from experiments.unified_resources import acquire_full
                cat=acquire_full(cfg,cell,inst,base,bundle);save(cached,cat)
        if replacement.exists():
            from experiments.unified_resources import replace_incident_paths
            cat=replace_incident_paths(cfg,cell,inst,cat,base,bundle,root)
        from src.arc_routing.logical_paths import bind_logical_paths
        binding=bind_logical_paths(cat);save(folder/'LOGICAL_BINDING_RECOVERY.json',binding)
        pieces=subdivide(cat);context.bind(cat)
        cat,index,part,report=compile_catalogue(cat,context,bundle,endpoint_rule='adaptive')
        report['physical_interval_subdivisions']=pieces
        evidence={'equivalent':False,'reason':'New or recovered N50 domain; no completed original results imported'}
    save(folder/'EQUIVALENCE.json',evidence);save(folder/'SUPPORT.json',report);save(folder/'REJECTED_DISTANCE.json',rejected)
    save(folder/'ACCESS_APPROXIMATION.json',{'maximum_snap_m':50,'short_fragment_m':50,'mode':cell['mode'],'proofs':list(context.approximations.values()),'no_physical_distance_added':True})
    for pid,path in cat['paths'].items():
        oldproofs=path.get('approved_approximation_pieces',[])
        newproofs=[dict(z,proof=z['proof'] if 'proof' in z else z['provenance']) for z in report['verified_lineage_recoveries'] if z['path_id']==pid and z['rule'].startswith('approved_')]
        if newproofs:path['approved_approximation_pieces']=newproofs
    for name,value in [('catalogue',cat),('partition',part)]:save(folder/(name+'.json'),value)
    shutil.copyfile(instfile,folder/'instance.json')
    _,_,rules,costfn=load_rules();rule=rules[cell['mode']]
    # Connectivity is necessary, the certified complete witness is the actual gate.
    check=witness(cat,inst,rule,bundle,index,part,cfg['search_limits'])
    files={k:{'path':str((folder/(k+'.json')).relative_to(PROJECT)),'sha256':sha(folder/(k+'.json'))} for k in ('catalogue','instance','partition')}
    for k in ('corridors','intersections'):files[k]={'path':cfg['rates'][cell['mode']][k],'sha256':sha(PROJECT/cfg['rates'][cell['mode']][k])}
    files['groups']={'path':cfg['intersection_groups'],'sha256':sha(PROJECT/cfg['intersection_groups'])}
    cc=dict(cfg,case=tag,mode=cell['mode'],prepared={'files':files,'endpoint_rule':'adaptive','index_sha256':key({pid:dataclasses.asdict(v) if dataclasses.is_dataclass(v) else repr(v) for pid,v in index.paths.items()}),'rules':dataclasses.asdict(rule)})
    save(folder/'config.json',cc)
    physical={pid:key({'mode':cell['mode'],'geometry':v['body']['routes'][0]['geometry'],'nodes':[l['annotation']['nodes'] for l in v['body']['routes'][0]['legs']],'distance':v['distance_m'],'duration':v['duration_s']}) for pid,v in cat['paths'].items()}
    save(folder/'CACHE_PHYSICAL.json',{'clients':[key({'address':c.get('address_id',c.get('postal_key')),'lon':c['Longitude'],'lat':c['Latitude']}) for c in inst['clients']],'physical_paths':physical,'physical_records_available':len(physical),'physical_records_total':len(physical),'complete_instance_sha256':sha(instfile)})
    result={'complete':True,'config':cc,'preparation_seconds':time.perf_counter()-start,'paths':len(cat['paths']),'pairs':len(cat['pairs']),'endpoint_rule':'adaptive','validation':check,'preparation_witness_not_seeded':True,'equivalent_to_previous':evidence['equivalent'],'peak_rss_bytes':peak_rss()}
    save(manifest,result);return result
