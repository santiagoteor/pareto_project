"""Read archived fronts and physical payloads into an offline route explorer."""
import json,math,datetime,argparse,gzip,base64,re,hashlib,csv
from collections import defaultdict
from pathlib import Path
from bootstrap import activate,PROJECT,CODE,DATA
activate()
from src.arc_routing.common import read,save,sha
from framework import nondominated

def distinct(rows):
    out=[]
    for r in sorted(rows,key=lambda x:(*x['objectives'],x['id'])):
        if not any(max(abs(a-b) for a,b in zip(r['objectives'],s['objectives']))<=1e-9 for s in out):out.append(r)
    return out

def representatives(rows):
    rows=distinct(nondominated(rows))
    if not rows:return []
    a=min(rows,key=lambda r:(*r['objectives'],r['id']));b=min(rows,key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']))
    result=[dict(role='minimum_cost',id=a['id'])]
    if a['id']==b['id']:return result
    rest=[r for r in rows if r['id'] not in (a['id'],b['id'])]
    if rest:
        lows=[min(r['objectives'][k] for r in rows) for k in (0,1)];spans=[max(r['objectives'][k] for r in rows)-lows[k] for k in (0,1)]
        m=min(rest,key=lambda r:(sum(((r['objectives'][k]-lows[k])/spans[k])**2 if spans[k] else 0 for k in (0,1)),r['id']))
        result.append(dict(role='intermediate',id=m['id']))
    result.append(dict(role='minimum_index',id=b['id']));return result

def common_portfolio_counts(folder,field):
    result={}
    common=folder/'COMMON.csv';jobs=folder/'SEARCH_JOBS.csv'
    if common.exists():
        with common.open(encoding='utf-8-sig') as stream:rows=[r for r in csv.DictReader(stream) if r['field']==field]
        if len(rows)==1:result['retained_common_pool']=int(rows[0]['pool'])
    if jobs.exists():
        with jobs.open(encoding='utf-8-sig') as stream:rows=[r for r in csv.DictReader(stream) if r['field']==field]
        if rows:
            values=[int(r['proposals']) for r in rows if r.get('proposals')];result['recorded_search_proposals']=sum(values) if values else None
            values=[int(r['distinct_plans']) for r in rows if r.get('distinct_plans')];result['distinct_plans_job_sum']=sum(values) if values else None
    return result

def write_payload(payload,site):
    payload['sources'][str(site/'data.json')]=sha(site/'data.json')
    for front in payload['fronts']:
        if front['kind']=='previous_common_portfolio':
            folder=PROJECT/front['source'];folder=folder.parent
            front['counts'].update(common_portfolio_counts(folder,front['field']))
            for name in ['COMMON.csv','SEARCH_JOBS.csv']:
                f=folder/name
                if f.exists() and str(f) not in payload['sources']:payload['sources'][str(f)]=sha(f)
    payload['documents']={}
    for key,name in [('decisions','docs/DECISIONS.md'),('handover','docs/ARC_HANDOVER.md'),('point-status','docs/development-20261201/MARIO_POINT_STATUS.md'),('visit-followup','docs/development-20261201/INTERSECTION_VISITS.md'),('parallel-work','docs/parallel-work/INTEGRATION.md')]:
        p=CODE/name;payload['documents'][key]=p.read_text(encoding='utf-8-sig');payload['sources'][str(p)]=sha(p)
    raw=json.dumps(payload,ensure_ascii=False,separators=(',',':')).encode();encoded=base64.b64encode(gzip.compress(raw,compresslevel=6,mtime=0)).decode()
    loader="const encoded='"+encoded+"';\nwindow.routeArchiveReady=(async()=>{if(!window.DecompressionStream)throw Error('Este navegador necesita DecompressionStream para el catálogo local comprimido.');const bytes=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));const text=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text();window.VEHICLES_ARCHIVE=JSON.parse(text);return window.VEHICLES_ARCHIVE;})();\n"
    (site/'route-data.js').write_text(loader,encoding='utf-8')
    save(site/'ROUTE_SOURCE_MANIFEST.json',dict(generated=payload['generated'],files=payload['sources'],fronts=len(payload['fronts']),paths=len(payload['paths']),
      missing_payloads=sum('route_unavailable' in p for f in payload['fronts'] for p in f['points']),representative_rule=payload['representative_rule'],uncompressed_sha256=hashlib.sha256(raw).hexdigest(),compressed_asset_bytes=len(loader),codec='gzip + native browser DecompressionStream; no external dependency'))
    print('Route asset:',len(payload['fronts']),'fronts;',len(payload['paths']),'paths;',len(loader),'bytes compressed')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--reuse-routes',action='store_true');args=ap.parse_args()
    site=CODE/'research-explorer'
    if args.reuse_routes:
        text=(site/'route-data.js').read_text(encoding='utf-8');match=re.search("const encoded='([^']+)'",text)
        payload=json.loads(gzip.decompress(base64.b64decode(match[1]))) if match else json.loads(text.removeprefix('window.VEHICLES_ARCHIVE=').strip().removesuffix(';'))
        return write_payload(payload,site)
    frozen=read(site/'data.json');base=PROJECT/'outputs/arc/definitive/20261128T125420Z';dev=PROJECT/'outputs/development/path-dp-20261201'
    sources={};fronts=[];catalogues={};instances={};paths={};needed=defaultdict(set)
    def tracked(p):sources[str(p)]=sha(p);return read(p)
    def folder(size,area,mode):
        root=PROJECT/f'outputs/arc/continuity-20261130/N{size}' if size==20 and area=='B08' and mode=='driving' else base
        return root/f'N{size}/{area}/{mode}'
    def add_front(key,size,area,mode,field,kind,rows,source,counters=None):
        projected=nondominated(rows);points=[]
        for r in projected:
            points.append(dict(id=r['id'],objectives=r['objectives'],payload=r if 'path_ids' in r else None))
            if 'path_ids' not in r:needed[size,area,mode].add(r['id'])
        fronts.append(dict(key=key,size=size,area=area,mode=mode,field=field,kind=kind,points=points,representatives=representatives(projected),source=source,
          counts=dict(archived=len(rows),nondominated=len(projected),distinct_vectors=len(distinct(projected)),**(counters or {}))))
    for f in frozen['fronts']:
        add_front('|'.join(['legacy',str(f['size']),f['area'],f['mode'],f['field']]),f['size'],f['area'],f['mode'],f['field'],'previous_common_portfolio',f['points'],f['source'])
    for receipt in sorted(dev.glob('N*/COMPLETE.json')):
        r=tracked(receipt)
        if r.get('kind')=='diagnostics':continue
        rows=tracked(receipt.parent/'front.json');spec=read(receipt.parent/'TASK.json')
        key='|'.join(['development',str(r['size']),r['area'],r['mode'],str(spec['iterations']),str(spec['seeds'][0]),r['variant']])
        plans=set();retained=set();calls=feasible_calls=0
        if r['variant']!='exact':
            for f in receipt.parent.glob('job-*.json'):
                j=read(f)
                if not j.get('complete'):continue
                plans.update(tuple(sorted(tuple(t) for t in p)) for p in j.get('unique_plans',[]));retained.update(p['id'] for p in j['front'])
                calls+=j['stats'].get('complete_plan_requests',0);feasible_calls+=j['stats'].get('operationally_feasible_path_evaluations',0)
        add_front(key,r['size'],r['area'],r['mode'],'2024-2025-observed-'+r['mode'],'development/'+r['variant'],rows,str(receipt.relative_to(PROJECT)),
          dict(complete_plan_requests=calls if r['variant']!='exact' else None,unique_complete_plans=len(plans) if plans else None,feasible_solution_calls=feasible_calls if calls else None,retained_across_jobs=len(retained) if retained else None,unique_evaluated_physical_solutions=None))
    # Resolve archived common-portfolio payloads, never reevaluate their H.
    physical={}
    for case,ids in needed.items():
        size,area,mode=case;root=folder(*case);found={}
        for file in sorted(root.glob('*/evaluated.json')):
            for row in read(file):
                if row['id'] in ids and row['feasible']:found[row['id']]=row
            if ids<=found.keys():break
        physical[case]=found
    for front in fronts:
        case=front['size'],front['area'],front['mode'];root=folder(*case)
        if case not in catalogues:
            catalogues[case]=tracked(root/'catalogue.json');inst=tracked(root.parent/'instance.json');snaps=catalogues[case]['snaps']
            instances['|'.join(map(str,case))]=dict(depot=dict(location=snaps[0]['location'],postal=snaps[0]['postal'],name='Vanapedal — Estació de França' if front['area']=='B04' else 'Ecopol — Mercat del Ninot'),
                clients=[dict(id=i,location=snaps[i]['location'],postal=snaps[i]['postal'],snap_m=snaps[i]['distance_m'],address=c.get('address'),demand=c['Demand']) for i,c in enumerate(inst['clients'],1)])
        cat=catalogues[case]
        for point in front['points']:
            row=point.pop('payload') or physical.get(case,{}).get(point['id'])
            if not row:
                point['route_unavailable']='No se recuperó un payload físico archivado para este identificador.';continue
            assert abs(row['objectives'][0]-point['objectives'][0])<1e-7,'Archived physical payload cost mismatch'
            point.update({k:row.get(k) for k in ['distance_m','duration_min','coverage','unknown_m','valid_linear_m','intersection_m','confirmed_m','contextual_m','pushing_bike_m']})
            point['plan']=row['plan'];point['tours']=[]
            for tour in row['tours']:
                pkeys=[];chain=[0,*tour['order'],0]
                if len(tour['path_ids'])!=len(chain)-1:raise ValueError('Missing archived tour legs')
                for u,v,pid in zip(chain,chain[1:],tour['path_ids']):
                    p=cat['paths'][pid];assert p['origin']==u and p['destination']==v
                    pkey='|'.join([front['mode'],pid])
                    if pkey not in paths:
                        body=tracked(Path(p['body_file']));route=body['routes'][0]
                        if route['geometry']['type']!='LineString':raise ValueError('No archived LineString geometry')
                        paths[pkey]=dict(coordinates=route['geometry']['coordinates'],distance_m=p['distance_m'],duration_s=p['duration_s'])
                    pkeys.append(pkey)
                point['tours'].append(dict(order=tour['order'],paths=pkeys,duration_min=tour.get('duration_min'),load=tour.get('load')))
    # Local OSM context only; never used to infer a missing route or road access.
    roads=[];segfile=DATA/'outputs/harmonized-history/support/segments.geojson'
    for feature in tracked(segfile)['features']:
        tags=feature['properties'].get('tags',{});coords=feature['geometry']['coordinates']
        if feature['geometry']['type']!='LineString' or tags.get('area')=='yes':continue
        if not any(2.12<x<2.21 and 41.36<y<41.42 for x,y,*_ in coords):continue
        roads.append(dict(coordinates=coords,name=tags.get('name'),highway=tags.get('highway')))
    visitfile=PROJECT/'outputs/development/intersection-visits-v1/VALIDATION.json'
    visit=tracked(visitfile)
    progress=dict(previous_campaign='stopped',effective_completed=238,total_planned=252,pending=14,source='outputs/arc/shutdown-20261130/SHUTDOWN_STATUS.json',
                  development_search_portfolios=193,exact_N8=9,visits={k:visit[k] for k in ['tours','counts_match','event_classification_match','recovered_discrepancies']},
                  statistics_owner='Mario y Claude',statistics_status='SPF/EB, imputación y agregación nodal pendientes; no duplicar ese trabajo')
    tracked(PROJECT/progress['source'])
    payload=dict(generated=datetime.datetime.now(datetime.timezone.utc).isoformat(),fronts=fronts,instances=instances,paths=paths,roads=roads,boundaries=frozen['boundaries'],progress=progress,
      representative_rule='Extremos por coste e índice. Entre vectores interiores, mínima distancia euclídea al ideal normalizada por el rango de cada objetivo; desempate por ID. Tolerancia existente1e-9. Sin intermedio con menos de3vectores.',sources=sources)
    write_payload(payload,site)
if __name__=='__main__':main()
