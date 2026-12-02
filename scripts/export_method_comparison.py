"""Read retained job archives; never route, optimize, refit or recompute H."""
import base64,gzip,hashlib,json,re
from collections import Counter
from pathlib import Path
from bootstrap import CODE,PROJECT,activate
activate()
from framework import nondominated
from scripts.export_route_explorer import representatives

def main():
    site=CODE/'research-explorer';text=(site/'route-data.js').read_text(encoding='utf-8')
    archive=json.loads(gzip.decompress(base64.b64decode(re.search("const encoded='([^']+)'",text)[1])))
    files={};cats={};known={};extra_paths={};fronts={};route_fronts=[];missing_geometry=[]
    def read(path):
        path=Path(path);raw=path.read_bytes();files[str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else str(path)]=hashlib.sha256(raw).hexdigest();return json.loads(raw)
    for front in archive['fronts']:
        for point in front['points']:known.setdefault((front['size'],front['area'],front['mode'],point['id']),point)
    cases=[f for f in archive['fronts'] if f['kind'].startswith('development/') and f['kind']!='development/exact']
    for index,f in enumerate(cases):
        folder=(PROJECT/f['source']).parent;spec=read(folder/'TASK.json');meta=read(folder/'INPUTS.json')
        rows={};membership={'weighted_sum':set(),'epsilon_constraint':set()};jobs=[]
        for path in sorted(folder.glob('job-*.json')):
            job=read(path)
            if not job.get('complete'):continue
            if 'epsilon' not in job['job']:raise ValueError('Missing actual search-method provenance: '+str(path))
            method='weighted_sum' if job['job']['epsilon'] is None else 'epsilon_constraint'
            jobs.append(dict(method=method,alpha=job['job']['alpha'],epsilon=job['job']['epsilon'],seed=job['seed'],source=str(path.relative_to(PROJECT))))
            for row in job['front']:
                if not row['feasible']:raise ValueError('Infeasible retained witness')
                old=rows.get(row['id'])
                if old and max(abs(a-b) for a,b in zip(old['objectives'],row['objectives']))>1e-8:raise ValueError('Conflicting archived objectives')
                rows[row['id']]=row;membership[method].add(row['id'])
        if not jobs:continue
        points=[];case=(f['size'],f['area'],f['mode'])
        for row in rows.values():
            p={k:row.get(k) for k in ['id','objectives','distance_m','duration_min','coverage','unknown_m','valid_linear_m','intersection_m','confirmed_m','contextual_m','pushing_bike_m','plan']}
            old=known.get((*case,row['id']))
            if old and old.get('tours'):
                p['tours']=old['tours']
            else:
                catfile=Path(meta['catalogue'])
                if str(catfile) not in cats:cats[str(catfile)]=read(catfile)
                cat=cats[str(catfile)];p['tours']=[]
                for tour in row['tours']:
                    keys=[];chain=[0,*tour['order'],0]
                    if len(tour['path_ids'])!=len(chain)-1:raise ValueError('Missing archived tour legs')
                    for u,v,pid in zip(chain,chain[1:],tour['path_ids']):
                        path=cat['paths'][pid];assert (path['origin'],path['destination'])==(u,v)
                        key=f['mode']+'|'+pid
                        if key not in archive['paths'] and key not in extra_paths:
                            body=Path(path['body_file'])
                            if not body.is_file():p['route_unavailable']='La geometría archivada no está disponible localmente.';missing_geometry.append([f['key'],row['id'],pid]);continue
                            route=read(body)['routes'][0]
                            assert route['geometry']['type']=='LineString'
                            extra_paths[key]=dict(coordinates=route['geometry']['coordinates'],distance_m=path['distance_m'],duration_s=path['duration_s'])
                        keys.append(key)
                    p['tours'].append(dict(order=tour['order'],paths=keys,duration_min=tour.get('duration_min'),load=tour.get('load')))
                if p.get('route_unavailable'):p['tours']=[]
            points.append(p)
        byid={p['id']:p for p in points}
        groups={m:[byid[uid] for uid in sorted(ids)] for m,ids in membership.items()}
        union=nondominated(points)
        for original in f['points']:
            assert any(max(abs(a-b) for a,b in zip(original['objectives'],p['objectives']))<=1e-8 for p in union),'Original front vector lost'
        for p in union:
            assert any(max(abs(a-b) for a,b in zip(original['objectives'],p['objectives']))<=1e-8 for original in f['points']),'New global vector not in sealed archive'
        key='methods|'+f['key']
        fronts[f['key']]=dict(key=key,size=f['size'],area=f['area'],mode=f['mode'],field=f['field'],variant=f['kind'].split('/')[-1],iterations=spec['iterations'],seeds=spec['seeds'],groups={m:[p['id'] for p in rows] for m,rows in groups.items()},jobs=jobs,scope='Feasible witnesses retained in complete search-job fronts; epsilon jobs retain discoveries even when their target was missed',source=f['source'])
        route_fronts.append(dict(key=key,size=f['size'],area=f['area'],mode=f['mode'],field=f['field'],kind='method_comparison',points=points,representatives=representatives(points),counts=dict(archived=len(points),nondominated=len(union),distinct_vectors=len({tuple(p['objectives']) for p in union})),source=f['source']))
        if index%15==0:print('Archived method export',index+1,'/',len(cases),flush=True)
    payload=dict(schema='vehicles-method-comparison-1',fronts=fronts,route_fronts=route_fronts,paths=extra_paths,scope='Existing fixed-budget archived searches only; no new experiments',legacy_status='Method attribution for the complete cross-representation common portfolio was not retained; individual returned IDs do not identify all discovered witnesses',sources=files)
    raw=json.dumps(payload,ensure_ascii=False,separators=(',',':')).encode();encoded=base64.b64encode(gzip.compress(raw,mtime=0)).decode()
    loader="const methodEncoded='"+encoded+"';\nwindow.methodArchiveReady=(async()=>{const bytes=Uint8Array.from(atob(methodEncoded),c=>c.charCodeAt(0));window.METHOD_ARCHIVE=JSON.parse(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text());return window.METHOD_ARCHIVE;})();\n"
    (site/'method-data.js').write_text(loader,encoding='utf-8')
    summary=dict(generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),baseline_archive_sha256=hashlib.sha256((site/'route-data.js').read_bytes()).hexdigest(),fronts=len(fronts),retained_appearances=sum(len(f['points']) for f in route_fronts),extra_paths=len(extra_paths),missing_geometry=len(missing_geometry),asset_bytes=len(loader),original_global_fronts_preserved=True,sources=files)
    (site/'METHOD_SOURCE_MANIFEST.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k!='sources'}),flush=True)
if __name__=='__main__':main()
