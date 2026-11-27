"""Read immutable populations and complete-tour contracts, without new associations."""
import json,hashlib,sys,os
from portable_runtime import Path
import numpy as np
from pyproj import Transformer

from bootstrap import DATA
HERE=Path(DATA)/'biobjective'
ROOT=HERE.parent
OLD=HERE/'runs/extension-007'
GROUP={'driving':'motorised','cycling':'cycling','walking':'pedestrian'}
PROJECT=Transformer.from_crs(4326,25831,always_xy=True).transform


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def population():
    support=ROOT/'outputs/harmonized-history/support'
    props={f['properties']['id']:f['properties'] for f in read(support/'units.geojson')['features'] if f['properties']['type']=='corridor'}
    axes={f['properties']['unit']:f['geometry']['coordinates'] for f in read(support/'axes.geojson')['features'] if f['geometry']['type']=='LineString'}
    ids=sorted(u for u,v in props.items() if v['denominator_valid'] and v['reference_km']>0 and u in axes)
    if not ids:raise ValueError('Empty eligible reference network')
    xyaxes={u:(np.array([PROJECT(*point[:2]) for point in axes[u]])/1000).tolist() for u in ids}
    centers=np.array([np.mean(xyaxes[u],axis=0) for u in ids])
    # Existing original-source geometries already reconciled; no CSV joins or spatial rerun.
    source=read(support/'assignments.json');source=[r for rows in source.values() for r in rows] if isinstance(source,dict) else source
    points={f"{r['year']}|{str(r['expediente']).strip()}":r for r in source}
    for year in (2021,2023):
        source=read(OLD/f'history/source-geometry-{year}.json');source=[r for rows in source.values() for r in rows] if isinstance(source,dict) else source
        points.update({f"{r['year']}|{str(r['expediente']).strip()}":r for r in source})
    all_events=read(OLD/'history/2021+2023-2025.json')
    if len({e['event_id'] for e in all_events})!=len(all_events):raise ValueError('Duplicate event identity')
    return dict(ids=ids,lengths=[props[u]['reference_km'] for u in ids],properties={u:props[u] for u in ids},axes=xyaxes,centers=centers.tolist(),events=all_events,points=points,
                target='Confirmed assigned-event process, not all latent crashes; zero confirmed records is not proven absence of crashes',unsupported_estimated_length_m=0.)


def counts(data,mode,years,ids=None):
    selected=data['ids'] if ids is None else ids;ix={u:i for i,u in enumerate(selected)};y=np.zeros(len(selected))
    for e in data['events']:
        if int(e['year']) in years and e['participation'][GROUP[mode]] and e['spatial_assignment']['state']=='corridor':
            u=e['spatial_assignment']['unit']
            if u in ix:y[ix[u]]+=1
    return y


def event_points(data,mode,years,units=None):
    eligible=set(data['ids'] if units is None else units);out=[];missing=[]
    for e in data['events']:
        if int(e['year']) not in years or not e['participation'][GROUP[mode]] or e['spatial_assignment']['state']!='corridor' or e['spatial_assignment']['unit'] not in eligible:continue
        p=data['points'].get(e['event_id'])
        if not p or p.get('coordinate_conflict') or p.get('lon') is None or p.get('lat') is None:missing.append(e['event_id']);continue
        out.append(np.array(PROJECT(p['lon'],p['lat']))/1000)
    return np.asarray(out).reshape(-1,2),missing


def cached_case(size,barrio,mode):
    if size==8:
        key=f'BCN-H60-{barrio}-N8-20261118|{mode}|multiple'
        rows=read(HERE/'runs/statistical-006/tour_coefficients.json')[key]
        units=read(HERE/'runs/statistical-006/units.json')
        return [dict(row,unit_lengths_m={u:w*2*1000*units[u]['reference_km'] for u,w in row['weights'].items()},baseline_h=row['history'],baseline_cost=row['cost']) for row in rows]
    return read(OLD/f'N{size}-{barrio}-{mode}/tour_coefficients.json')


def load_physical_case(size,barrio,mode):
    """Canonical base validates archived tours; no HTTP, geometry rebuilding or GLIMS writes."""
    cfg=read(HERE/'config.json');sys.path.insert(0,os.environ.get('GLIMS_ROOT',cfg['glims_root']))
    if size!=8:
        from experiments.run import sealed
        if not sealed(OLD/f'N{size}-{barrio}-{mode}'):raise ValueError('Unsealed physical source case')
        from extension_projection import load_case
        return load_case(OLD/f'N{size}-{barrio}-{mode}')
    from experiments.run import atomic,sealed,sha
    cfg0=read(HERE/'config.json');glims=Path(os.environ.get('GLIMS_ROOT',cfg0['glims_root']))
    signature=hashlib.sha256(json.dumps(dict(schema=1,case=[barrio,mode],inputs={str(p):sha(p) for p in [HERE/'extension_run.py',HERE/'framework.py',HERE/'evaluator.py',ROOT/'src/context_history.py',HERE/'runs/statistical-006/tour_coefficients.json',ROOT/'outputs/harmonized-history/SUCCESS.json',ROOT/'outputs/harmonized-history/support/units.geojson',ROOT/cfg0['profiles'],glims/'data/cost_parameters.csv',glims/'data/model_parameters.csv']}),sort_keys=True).encode()).hexdigest()[:20]
    cache=HERE/'runs/statistical-008/physical-cache'/signature
    from portable_runtime import imported_physical_cache
    imported=imported_physical_cache(barrio,mode)
    if imported is not None:cache=imported
    if sealed(cache):
        from framework import Domain,Tour
        from evaluator import HistoricalOracle,PathCatalogue
        from regression import setup
        cfg,methods,rules,cost=setup(HERE/'config.json');meta=read(cache/'domain.json');cs=read(cache/'coefficients.json')
        instance=read(ROOT.parent/'harmonized-instances/instances'/(meta['scenario']+'.json'));hist=ROOT/'outputs/harmonized-history'
        oracle=HistoricalOracle(hist/'support',ROOT/cfg['history_root'],hist/'events_enriched.json',methods['context_history'],hist/'osrm_u2.sqlite',read(ROOT/cfg['profiles']),memoize_visits=True)
        d=Domain(meta['scenario'],mode,PathCatalogue(),oracle,instance['clients'],meta['instance_hash'],rules[mode],cfg['tolerances'],cost,meta['identity_namespace'])
        try:
            for c in cs:
                row=meta['catalogue'][c['reference']['path_id']];raw=row['sources'][0];body=read(raw);body=body.get('payload',body);e=row['order_sources'][0]
                ref=d.catalogue.register(d.scenario,mode,c['reference']['order'],body,raw,row['profile'],row['expected_snaps'],row['routing_identity_namespace'],(e['path'],e['tour_index']))
                if ref.path_id!=c['reference']['path_id']:raise ValueError('N8 physical cache registration differs')
                i=len(d.tours);d.tours.append(Tour(ref,c['mask'],c['baseline_cost'],c['baseline_h'],c['result']));d.by_physical[c['physical_identity']]=i;d.reference_cache[ref.path_id]=i
            d.source_plans=[tuple(p) for p in meta['source_plans']];return d,cs
        except BaseException:oracle.close();raise
    from framework import load_domains
    from expansion import expand,path_choices
    key=f'BCN-H60-{barrio}-N8-20261118|{mode}'
    _,oracle,_,domains=load_domains(HERE/'config.json',group_filter={key},memoize_visits=True)
    try:
        source=HERE/'runs/contribution-004';closed=source/'closure'
        expansion=HERE/read(source/'CONFIG_FROZEN.json')['reuse_expansion']
        if not (expansion/'expansion.json').exists() or not (source/'paths/path_choices.json').exists():raise ValueError('Required sealed N8 acquisition manifests missing; no HTTP fallback')
        expand(domains,dict(maximum_requests=0),expansion)
        path_choices(domains,{},source/'paths')
        d=domains[key]
        for row in read(closed/'generation.json')['attempts']:
            if row['group']!=key or row['status']!='accepted':continue
            raw=closed/row['raw'];record=closed/row['record'];body=read(raw)['payload'];meta=read(record)
            ref=d.catalogue.register(d.scenario,mode,row['order'],body,raw,d.oracle.evaluators[mode].namespace,meta['expected_service_snaps'],d.identity_namespace,(record,0))
            if d.add(ref)!=row['tour_index']:raise ValueError('N8 closure index drift')
        expected=cached_case(8,barrio,mode)
        if len(d.tours)!=len(expected) or any(t.reference.path_id!=r['path_id'] for t,r in zip(d.tours,expected)):raise ValueError('N8 registered domain differs from immutable coefficients')
        from extension_run import coefficient
        cs=[coefficient(d,i) for i in range(len(d.tours))]
        if any(abs(c['baseline_h']-r['baseline_h'])>1e-8 or abs(c['baseline_cost']-r['baseline_cost'])>1e-8 for c,r in zip(cs,expected)):raise ValueError('N8 coefficients differ from immutable baseline')
        atomic(cache/'domain.json',dict(scenario=d.scenario,instance_hash=d.instance_hash,identity_namespace=d.identity_namespace,source_plans=d.source_plans,catalogue=d.catalogue.manifest()))
        atomic(cache/'coefficients.json',cs)
        atomic(cache/'SUCCESS.json',dict(success=True,outputs_sha256={name:sha(cache/name) for name in ('domain.json','coefficients.json')}))
        return d,cs
    except BaseException:oracle.close();raise


_population_source=population
_population_value=None
def population():
    global _population_value
    if _population_value is None:_population_value=_population_source()
    return _population_value
_physical_source=load_physical_case
_physical_value=None
_physical_key=None
def load_physical_case(size,barrio,mode):
    global _physical_value,_physical_key
    key=(size,barrio,mode,os.environ.get('PARETO_CASE_ROOT',''))
    if key!=_physical_key:
        if _physical_value is not None:_physical_value[0].oracle.close()
        if os.environ.get('PARETO_CASE_ROOT') and (Path(os.environ['PARETO_CASE_ROOT'])/f'N{size}-{barrio}-{mode}'/'SUCCESS.json').exists():
            from extension_projection import load_case
            _physical_value=load_case(Path(os.environ['PARETO_CASE_ROOT'])/f'N{size}-{barrio}-{mode}')
        elif (ROOT/'cases'/f'N{size}-{barrio}-{mode}'/'SUCCESS.json').exists():
            from extension_projection import load_case
            _physical_value=load_case(ROOT/'cases'/f'N{size}-{barrio}-{mode}')
        else:_physical_value=_physical_source(size,barrio,mode)
        _physical_key=key
    return _physical_value
