"""Export only completed new-indicator archives; never evaluate or optimize."""
import json
from pathlib import Path
from bootstrap import CODE,PROJECT,activate
activate()
from src.arc_routing.common import read,sha
from scripts.export_route_explorer import representatives
from framework import nondominated

def main():
    payload=dict(fronts=[],paths={},instances={},cases=[],sources={},scope='Approved combined-indicator pilots, separate from preserved partial-index campaigns')
    def tracked(file):payload['sources'][str(file.relative_to(PROJECT))]=sha(file);return read(file)
    for run in sorted((PROJECT/'outputs/arc/combined-pilot').glob('*')):
        if not (run/'RUN.json').exists():continue
        manifest=tracked(run/'RUN.json')
        for prepared in sorted(run.glob('N*/*/*/PREPARED.json')):
            folder=prepared.parent;meta=tracked(prepared)
            if not meta.get('complete'):continue
            size=int(folder.parts[-3][1:]);area=folder.parts[-2];mode=folder.parts[-1]
            if sha(folder/'catalogue.json')!=meta['catalogue_sha256']:raise ValueError('Prepared catalogue changed')
            cat=tracked(folder/'catalogue.json');inst=tracked(folder/'instance.json');snaps=cat['snaps']
            instance_key='combined|'+run.name+'|'+str(size)+'|'+area+'|'+mode
            payload['instances'][instance_key]=dict(depot=dict(location=snaps[0]['location'],postal=snaps[0]['postal'],name='Vanapedal — Estació de França' if area=='B04' else 'Ecopol — Mercat del Ninot'),clients=[dict(id=i,location=snaps[i]['location'],postal=snaps[i]['postal'],snap_m=snaps[i]['distance_m'],address=c.get('address'),demand=c['Demand']) for i,c in enumerate(inst['clients'],1)])
            groups={};jobs=[]
            for f in sorted((folder/'jobs').glob('*.json')):
                r=tracked(f)
                if not r.get('complete'):continue
                groups.setdefault(r['variant']+'/'+r['method'],[]).extend(r['front']);jobs.append({k:r.get(k) for k in ['variant','method','optimization_seed','iterations','patience','seconds']})
            groups['dp/union']=[r for k,rs in list(groups.items()) if k in ('dp/weighted_sum','dp/epsilon_constraint') for r in rs]
            exact=folder/'exact.json'
            if exact.exists():
                e=tracked(exact)
                if e.get('complete'):groups['exact']=e['front']
            complete=folder/'COMPLETE.json'
            payload['cases'].append(dict(run=run.name,size=size,area=area,mode=mode,complete=complete.exists(),jobs=jobs,summary=tracked(complete) if complete.exists() else None))
            for kind,rows in groups.items():
                points=[];rows=nondominated(rows)
                for row in rows:
                    point={k:row.get(k) for k in ['id','objectives','distance_m','duration_min','coverage','unknown_m','valid_linear_m','intersection_m','confirmed_m','contextual_m','pushing_bike_m','historical_linear','historical_nodal']}
                    point.update(plan=row['plan'],tours=[],historical_combined=row['objectives'][1])
                    for tour in row['tours']:
                        keys=[]
                        for pid in tour['path_ids']:
                            key='combined|'+run.name+'|'+mode+'|'+pid;path=cat['paths'][pid];body=path.get('body')
                            if body is None:body=tracked(Path(path['body_file']))
                            payload['paths'][key]=dict(coordinates=body['routes'][0]['geometry']['coordinates'],distance_m=path['distance_m'],duration_s=path['duration_s']);keys.append(key)
                        point['tours'].append(dict(order=tour['order'],paths=keys,duration_min=tour['duration_min'],load=tour['load']))
                    points.append(point)
                if not points:continue
                key=instance_key+'|'+kind
                payload['fronts'].append(dict(key=key,route_key=key,size=size,area=area,mode=mode,field='2024-2025-combined-'+mode,kind='combined/'+kind,
                    label='Referencia exacta · multigrafo adquirido' if kind=='exact' else kind.replace('baseline','Guía').replace('dp','DP').replace('weighted_sum','suma ponderada').replace('epsilon_constraint','ε-restricción'),
                    instance_key=instance_key,points=points,representatives=representatives(points),counts=dict(archived=len(points),nondominated=len(points),distinct_vectors=len(points)),source=str(folder.relative_to(PROJECT)),
                    scientific_status='preliminary pilot; not definitive campaign',exact_scope='Acquired multigraph and certified operational continuations only' if kind=='exact' else None))
    (CODE/'research-explorer/combined-data.js').write_text('window.COMBINED_ARCHIVE='+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    print(json.dumps(dict(cases=len(payload['cases']),fronts=len(payload['fronts']),new_experiments=0)))
if __name__=='__main__':main()
