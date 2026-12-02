"""Read-only combined pilot export; actual provenance, geometry and coherent cohorts."""
import json,datetime,copy,gzip,base64
from pathlib import Path
from bootstrap import CODE,PROJECT,activate
activate()
from src.arc_routing.common import read,sha
from scripts.export_route_explorer import representatives
from framework import nondominated

def main():
 selection=read(PROJECT/'configs/research-explorer-cases.json');preferences=selection['preferred_runs'];payload=dict(fronts=[],paths={},instances={},cases=[],sources={},current_cases={},generated=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope='Validated combined-H pilots, not definitive production. Historical partial-index results remain a separate archive.')
 def tracked(f):payload['sources'][str(f.relative_to(PROJECT)).replace('\\','/')]=sha(f);return read(f)
 for run in sorted((PROJECT/'outputs/arc/combined-pilot').iterdir()):
  if run.name not in preferences:continue
  for prepared in sorted(run.glob('N*/*/*/PREPARED.json')):
   folder=prepared.parent;meta=tracked(prepared)
   if not meta.get('complete'):continue
   if sha(folder/'catalogue.json')!=meta['catalogue_sha256']:raise ValueError('Prepared catalogue changed: '+str(folder))
   size=int(folder.parts[-3][1:]);area=folder.parts[-2];mode=folder.parts[-1];ih=sha(folder/'instance.json');cat=tracked(folder/'catalogue.json');inst=tracked(folder/'instance.json');snaps=cat['snaps'];ik='combined|'+run.name+'|'+str(size)+'|'+area+'|'+mode
   payload['instances'][ik]=dict(depot=dict(location=snaps[0]['location'],postal=snaps[0]['postal'],name='Vanapedal — Estació de França' if area=='B04' else 'Ecopol — Mercat del Ninot'),clients=[dict(id=i,location=snaps[i]['location'],postal=snaps[i]['postal'],snap_m=snaps[i]['distance_m'],address=c.get('address'),demand=c['Demand']) for i,c in enumerate(inst['clients'],1)],instance_sha256=ih,packages=sum(c['Demand'] for c in inst['clients']))
   groups={};jobs=[]
   for f in sorted((folder/'jobs').glob('*.json')):
    r=tracked(f)
    if not r.get('complete') or not r.get('validation',{}).get('complete_deliveries') or not r['validation'].get('capacity_duration_continuity'):continue
    groups.setdefault(r['variant']+'/'+r['method'],[]).extend(r['front']);jobs.append({k:r.get(k) for k in ['variant','method','optimization_seed','iterations','patience','seconds']})
   partial=folder/'PARTIAL_CERTIFIED.json';partial_valid=False
   if partial.exists():
    p=tracked(partial);v=p.get('validation',{});partial_valid=p.get('certified') and v.get('complete_deliveries') and v.get('capacity_duration_continuity')
    if partial_valid:
     groups.setdefault(p['variant']+'/'+p['method'],[]).extend(p['front']);jobs.append(dict(variant=p['variant'],method=p['method'],optimization_seed=p['optimization_seed'],complete=False,scope=p['scope']))
   groups['dp/union']=[r for k,rs in list(groups.items()) if k in ('dp/weighted_sum','dp/epsilon_constraint') for r in rs]
   exact=folder/'exact.json';exact_valid=False
   if exact.exists():
    e=tracked(exact);exact_valid=e.get('complete') and e.get('validation',{}).get('complete_deliveries') and e['validation'].get('capacity_duration_continuity')
    if exact_valid:groups['exact']=e['front']
   complete=folder/'COMPLETE.json';done=complete.exists() and tracked(complete).get('complete');blocked=folder/'BLOCKED.json'
   case=dict(key=ik,run=run.name,size=size,area=area,mode=mode,instance_sha256=ih,complete=bool(done),exact_validated=bool(exact_valid),jobs=jobs,status='validated_pilot' if done else 'exact_validated_heuristics_incomplete' if exact_valid else 'validated_partial_budget' if partial_valid else 'blocked' if blocked.exists() else 'incomplete',summary=tracked(complete) if done else None,block_reason=tracked(blocked).get('error') if blocked.exists() else None)
   payload['cases'].append(case)
   for kind,rows in groups.items():
    points=[];unique={}
    for row in rows:
     if not row.get('feasible') or not row.get('historical_evaluation_complete'):continue
     if row['id'] in unique and max(abs(a-b) for a,b in zip(row['objectives'],unique[row['id']]['objectives']))>1e-8:raise ValueError('Same physical solution has incompatible objective values')
     unique.setdefault(row['id'],row)
    rows=nondominated(list(unique.values()))
    for row in rows:
     point={k:row.get(k) for k in ['id','objectives','distance_m','duration_min','coverage','unknown_m','valid_linear_m','intersection_m','confirmed_m','contextual_m','pushing_bike_m','historical_linear','historical_nodal','spatial_approximation','historical_evaluation_scope']};point.update(plan=row['plan'],tours=[],historical_combined=row['objectives'][1])
     for tour in row['tours']:
      keys=[]
      for pid in tour['path_ids']:
       pk='combined|'+run.name+'|'+mode+'|'+pid;path=cat['paths'][pid];body=path.get('body') or tracked(Path(path['body_file']));payload['paths'][pk]=dict(coordinates=body['routes'][0]['geometry']['coordinates'],distance_m=path['distance_m'],duration_s=path['duration_s']);keys.append(pk)
      point['tours'].append(dict(order=tour['order'],paths=keys,duration_min=tour['duration_min'],load=tour['load']))
     points.append(point)
    if not points:continue
    key=ik+'|'+kind
    payload['fronts'].append(dict(key=key,route_key=key,size=size,area=area,mode=mode,field='2024-2025-combined-'+mode,kind='combined/'+kind,label='Referencia exacta · multigrafo adquirido' if kind=='exact' else kind.replace('baseline','Guía').replace('dp','DP').replace('weighted_sum','suma ponderada').replace('epsilon_constraint','ε-restricción'),instance_key=ik,instance_sha256=ih,points=points,representatives=representatives(points),counts=dict(archived=len(points),nondominated=len(points),distinct_vectors=len({tuple(round(v,9) for v in x['objectives']) for x in points})),source=str(folder.relative_to(PROJECT)).replace('\\','/'),scientific_status=case['status'],validated=True,definitive=False,seeds=sorted({j['optimization_seed'] for j in jobs if j['optimization_seed'] is not None}),exact_scope='Exact objective vectors within the acquired multigraph and certified operational model; not global road-network optimality' if kind=='exact' else None))
 for run in sorted((PROJECT/'outputs/arc/combined-pilot').iterdir()):
  if run.name not in preferences:continue
  for file in run.glob('N*/*/*/BLOCKED.json'):
   folder=file.parent;size=int(folder.parts[-3][1:]);area=folder.parts[-2];mode=folder.parts[-1]
   if any(c['run']==run.name and (c['size'],c['area'],c['mode'])==(size,area,mode) for c in payload['cases']):continue
   instance=folder/'instance.json'
   if not instance.exists():continue
   payload['cases'].append(dict(key='combined|'+run.name+'|'+str(size)+'|'+area+'|'+mode,run=run.name,size=size,area=area,mode=mode,instance_sha256=sha(instance),complete=False,exact_validated=False,jobs=[],status='blocked',block_reason=tracked(file).get('error')))
 for size in [8,20,50]:
  for area in ['B10','B04','B08']:
   cohort=selection['cohorts'].get(str(size)+'/'+area)
   for mode in ['driving','cycling','walking']:
    key=f'{size}|{area}|{mode}';candidates=[c for c in payload['cases'] if (c['size'],c['area'],c['mode'])==(size,area,mode) and c['instance_sha256']==cohort];candidates.sort(key=lambda c:(preferences.index(c['run']),not c['complete'],not c['exact_validated']))
    chosen=next((c for c in candidates if c['complete'] or c['exact_validated'] or c['status']=='validated_partial_budget'),candidates[0] if candidates else None);payload['current_cases'][key]=chosen or dict(size=size,area=area,mode=mode,status='pending',instance_sha256=cohort)
 dest=CODE/'research-explorer/combined-data.js';temp=dest.with_suffix('.js.tmp');packed=base64.b64encode(gzip.compress(json.dumps(payload,ensure_ascii=False,separators=(',',':')).encode('utf-8'),mtime=0)).decode('ascii')
 source="window.combinedArchiveReady=(async()=>{const bytes=Uint8Array.from(atob('"+packed+"'),c=>c.charCodeAt(0));window.COMBINED_ARCHIVE=JSON.parse(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text());return window.COMBINED_ARCHIVE;})();\n"
 temp.write_text(source,encoding='utf-8');temp.replace(dest)
 (CODE/'research-explorer/COMBINED_SOURCE_MANIFEST.json').write_text(json.dumps(dict(generated=payload['generated'],sources=payload['sources'],cohorts=selection['cohorts'],new_experiments=0,selection='Explicit instance-coherent cohorts; validated exact references first, heuristic-only if exact absent'),indent=2),encoding='utf-8');print(json.dumps(dict(cases=len(payload['cases']),fronts=len(payload['fronts']),bytes=dest.stat().st_size,new_experiments=0)))
if __name__=='__main__':main()
