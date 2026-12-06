"""Bounded reuse/acquisition and deterministic reserve, never optimizer selection."""
import copy,csv,hashlib
from pathlib import Path
from bootstrap import PROJECT
from src.arc_routing.common import read,save,sha,key,load_rules
from src.arc_routing.spatial import transfer
from src.arc_routing.osrm import dataset,request
from src.arc_routing.catalogue import acquire,continuations
from src.arc_routing.access_approximation import AccessContext
from src.arc_routing.combined_pipeline import compile_catalogue
from src.arc_routing.combined_history import CombinedFixedPlanDP


def resources(cfg,cell,base,bundle):
    tr,meta=transfer(base,PROJECT/'cache/arc/combined-transfer',delivered_support=True);base._arc_transfer_identity=tr['identity']
    from src.arc_routing.osrm import HOST_BINDINGS,docker,NAMES
    from src.runtime.host_paths import glims_root
    binding={'mode':cell['mode'],'image':docker(['inspect','osrm-barcelona-'+cell['mode'],'--format','{{.Image}}']),'profile':key(docker(['exec','osrm-barcelona-'+cell['mode'],'cat','/opt/'+NAMES[cell['mode']]+'.lua'])),'pbf':sha(glims_root(cfg)/'data/osrm/barcelona.osm.pbf')}
    HOST_BINDINGS[cfg['profiles'][cell['mode']]]=key(binding)
    rule=load_rules()[2][cell['mode']];hosts={};records={}
    for pref in cfg['acquisition_preferences']:
        settings=dict(cfg,unknown_guard_seconds_per_km=pref['guard'])
        hosts[pref['name']],records[pref['name']]=dataset(cell['mode'],pref['name'],pref['alpha'],{},tr,settings,rule,rate_bundle=bundle,historical_objective='combined')
    fields={'combined_corridor_component':{u:r['mean'] for u,r in bundle.payload['corridors'].items() if r['mean'] is not None}}
    return hosts,fields,rule,records


def acquire_full(cfg,cell,inst,base,bundle):
    hosts,fields,rule,records=resources(cfg,cell,base,bundle)
    cat=acquire(inst,cell['mode'],hosts,base,fields,PROJECT/'cache/arc/combined-requests',rule,cfg['profiles'][cell['mode']],neighborhood=cell['area'],support_policy='final_rates')
    cat['unified_acquisition_datasets']=records;return cat


def replace_incident_paths(cfg,cell,inst,cat,base,bundle,root):
    cached=root/'preparation'/cell['case']/'catalogue-replaced.json'
    if cached.exists():return read(cached)
    audit=read(root/'instances'/f'N{cell["size"]}-{cell["area"]}-REPLACEMENTS.json');slots=set(audit['slots']);mode=cell['mode']
    # All unaffected paths keep their exact physical data. No same-index cache inference.
    paths={pid:v for pid,v in cat['paths'].items() if v['origin'] not in slots and v['destination'] not in slots}
    hosts,fields,rule,records=resources(cfg,cell,base,bundle)
    pairs={(u,v) for u in range(len(inst['clients'])+1) for v in range(len(inst['clients'])+1) if u!=v and (u in slots or v in slots)}
    more=acquire(inst,mode,hosts,base,fields,PROJECT/'cache/arc/combined-requests',rule,cfg['profiles'][mode],neighborhood=cell['area'],support_policy='final_rates',pairs_filter=pairs)
    paths.update(more['paths']);groups={}
    for pid,v in paths.items():groups.setdefault((v['origin'],v['destination']),[]).append(pid)
    transitions,http,hits=continuations(paths,more['snaps'],mode,PROJECT/'cache/arc/combined-requests',cfg['profiles'][mode],existing=cat['transitions'])
    out=dict(cat,paths=paths,pairs=[dict(u=u,v=v,paths=ids) for (u,v),ids in groups.items()],snaps=more['snaps'],transitions=transitions,replacement_acquisition={'slots':sorted(slots),'datasets':records,'only_incident_OD':True})
    save(cached,out);return out


def prepare_reserve(cfg,root,registry,bundle_for,area='B08',slot=30):
    """Known failed N50/B08 slot30: first jointly supported official reserve.

    This is performed before any new domain/reference freeze. Original datasets
    established the 50m rule cannot certify its direct sidewalk service. No rate
    magnitude, economic score or Pareto result participates in reserve ordering.
    """
    size=50;dest=root/'instances'/f'N50-{area}.json'
    if dest.exists():return
    from src.arc_routing.spatial import load_context
    from experiments.unified_preparation import witness
    cell=next(c for c in registry if c['size']==size and c['area']==area)
    original=read(PROJECT/cell['instance_source']);base=load_context();used={c['address_id'] for c in original['clients']}
    pool=PROJECT/'research/harmonized-instances/inventory'/f'eligible_{area}.csv'
    candidates=sorted((r for r in csv.DictReader(pool.open(encoding='utf-8-sig')) if r['address_id'] not in used),key=lambda r:(hashlib.sha256(('N8-eligibility-20261202|'+area+'|'+r['address_id']).encode()).hexdigest(),r['address_id']))[:64]
    folder=root/'audit'/f'reserve-N50-{area}';folder.mkdir(parents=True,exist_ok=True)
    save(folder/'SELECTION_RULE.json',{'pool':str(pool),'pool_sha256':sha(pool),'ordering':'SHA256(N8-eligibility-20261202|'+area+'|address_id), address_id; exclude existing customers','maximum_candidates':64,'slot':slot,'shared_N20_clients_preserved':True,'criterion':'joint modal complete physical/statistical service eligibility; no cost/H magnitude selection'})
    modes=cfg['modes'];res={};snaps={}
    for mode in modes:
        c=next(c for c in registry if c['size']==size and c['area']==area and c['mode']==mode)
        import ijson
        with (PROJECT/c['raw_reusable_source']/'catalogue.json').open('rb') as f:snaps[mode]=next(ijson.items(f,'snaps',use_float=True))
        bundle=bundle_for(cfg,mode);res[mode]=(bundle,resources(cfg,c,base,bundle))
    for number,candidate in enumerate(candidates,1):
        address=candidate['address_id'];attempt=folder/f'{number:02d}-{address}';attempt.mkdir(parents=True,exist_ok=True);accepted=True;reasons=[];newpoints={}
        replacement=dict(candidate,Longitude=float(candidate['lon']),Latitude=float(candidate['lat']),Demand=original['clients'][slot-1]['Demand'],customer_id=original['clients'][slot-1]['customer_id'])
        for mode in modes:
            bundle,(hosts,fields,rule,records)=res[mode];point=[replacement['Longitude'],replacement['Latitude']]
            try:
                b,_=request(PROJECT/'cache/arc/combined-requests',cfg['profiles'][mode],'nearest',mode,[point],{'number':1});w=b['waypoints'][0]
                if any(w['location']==s['location'] for s in snaps[mode]):raise ValueError('Reserve service location duplicates an existing stop')
                newpoints[mode]={'postal':point,'location':w['location'],'distance_m':w['distance'],'source':'deterministic official reserve, existing modal OSRM nearest'}
                mini=dict(original,clients=[replacement],service_points={mode:[snaps[mode][0],newpoints[mode]]})
                rawfile=attempt/(mode+'-raw.json')
                if rawfile.exists():raw=read(rawfile)
                else:
                    raw=acquire(mini,mode,hosts,base,fields,PROJECT/'cache/arc/combined-requests',rule,cfg['profiles'][mode],support_policy='final_rates');save(rawfile,raw)
                context=AccessContext(base,bundle,mode);context.bind(raw);cat,index,part,report=compile_catalogue(raw,context,bundle,endpoint_rule='adaptive');save(attempt/(mode+'-SUPPORT.json'),report)
                witness(cat,mini,rule,bundle,index,part,cfg['search_limits'])
            except (ValueError,KeyError,AssertionError) as e:accepted=False;reasons.append({'mode':mode,'error':str(e)});break
        save(attempt/'RESULT.json',{'accepted':accepted,'address_id':address,'reasons':reasons});print('RESERVE',number,address,accepted,reasons,flush=True)
        if not accepted:continue
        result=copy.deepcopy(original);result['clients'][slot-1]=replacement;result['service_points']={m:copy.deepcopy(snaps[m]) for m in modes}
        for mode in modes:result['service_points'][mode][slot]=newpoints[mode]
        result['scenario_id']=original['scenario_id']+'-unified-r2';result['eligibility_audit']=str(folder)
        if len(result['clients'])!=50 or sum(int(c['Demand']) for c in result['clients'])!=375:raise ValueError('Reserve demand conservation failed')
        save(dest,result);save(root/'instances'/f'N50-{area}-REPLACEMENTS.json',{'slots':[slot],'original_instance':cell['instance_source'],'original_sha256':sha(PROJECT/cell['instance_source']),'previous_customer':original['clients'][slot-1],'new_customer':replacement,'ordering_source':str(folder/'SELECTION_RULE.json'),'joint_modes':modes,'all_demands_preserved':True,'reason':'Known isolated slot after full50m contextual preparation/grouped witness; replacement frozen before any new reference'})
        return
    raise ValueError('Bounded deterministic joint-modal reserve exhausted; original evidence preserved')
