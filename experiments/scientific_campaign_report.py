"""Incremental scientific reporting from completed final-campaign artifacts only."""
import csv,json,math,sqlite3,statistics
from pathlib import Path
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save,sha
from src.arc_routing.campaign_execution import fronts,economic
from statistical_campaign import hypervolume
from evolution import igd_plus
from extension_projection import distinct_vectors
from experiments.scientific_campaign import table


def physical(db,ref):
 row=db.execute('SELECT row_json FROM solutions WHERE physical=?',(ref['physical'],)).fetchone()
 if row is None:raise ValueError('Missing certified reporting witness')
 value=json.loads(row[0])
 if ref.get('claims_variant'):value.update(ref['claims_variant'])
 return value


def plot(path,groups,title):
 import figure_canvas as fc
 allpoints=[v for rows in groups.values() for v in rows]
 if not allpoints:return
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);old=fc.ROOT;fc.ROOT=path.parent
 try:
  c=fc.Canvas(1000,700);lo=[min(v[k] for v in allpoints) for k in (0,1)];hi=[max(v[k] for v in allpoints) for k in (0,1)];span=[max(hi[k]-lo[k],abs(hi[k])*.02,1e-9) for k in (0,1)];lo=[lo[k]-.08*span[k] for k in (0,1)];hi=[hi[k]+.08*span[k] for k in (0,1)]
  xy=lambda v:(120+780*(v[0]-lo[0])/(hi[0]-lo[0]),550-420*(v[1]-lo[1])/(hi[1]-lo[1]))
  c.text(100,50,title,size=24);c.line(120,130,120,550,color='#333333');c.line(120,550,900,550,color='#333333')
  for i in range(6):
   t=i/5;x=lo[0]+t*(hi[0]-lo[0]);y=lo[1]+t*(hi[1]-lo[1]);px,py=xy((x,y));c.text(px,580,f'{x:.4g}',size=18,anchor='middle');c.text(105,py+5,f'{y:.4g}',size=18,anchor='end')
  palette=['#0072B2','#D55E00','#009E73','#666666']
  for j,(label,rows) in enumerate(groups.items()):
   c.point(130+j*210,95,palette[j%4],radius=4,diamond=bool(j%2));c.text(145+j*210,101,label,size=17)
   for v in sorted(set(tuple(v) for v in rows)):
    x,y=xy(v);c.point(x,y,palette[j%4],radius=3,diamond=bool(j%2))
  c.text(510,625,'Coste operativo modelizado (EUR)',size=23,anchor='middle');c.text(24,350,'H (equivalentes histÃ³ricos/aÃ±o)',size=21,anchor='middle',rotate=True)
  c.text(120,675,'Dominio adquirido; semillas completas agregadas. Puntos discretos, sin interpolaciÃ³n.',size=16)
  c.save(path.stem,{'groups':groups,'scope':'certified acquired-domain alternatives; no safety probability'})
  for suffix in ('.svg','.png'):
   generated=path.parent/'figures'/(path.stem+suffix)
   generated.replace(path.with_suffix(suffix))
 finally:fc.ROOT=old


def report(root,audit,cfg):
 root=Path(root);audit=Path(audit);audit.mkdir(parents=True,exist_ok=True);rows=[];budgets=[];validation=[];performance=[];reference_rows=[];epsilon_rows=[];allfronts={};explorer=[];inventory=read(audit/'INVENTARIO_27_ESCENARIOS.json')
 for cell in inventory:
  tag=cell['case'];manifest=root/'domains'/tag/'MANIFEST.json';ref_file=root/'references'/tag/'COMPLETE.json';targets=root/'domains'/tag/'EPSILON.json'
  if manifest.exists():cell['definitive_manifest']=str(manifest);cell['domain_status']='frozen'
  else:cell['domain_status']='pending_or_blocked'
  if not ref_file.exists():continue
  ref=read(ref_file);reference_rows.append({'case':tag,'kind':'exact' if cell['size']==8 else'preliminary','seed':ref.get('seed'),'C_reference':ref['economic']['objectives'][0],'H_at_C_reference':ref['economic']['objectives'][1],'H_min':ref['historical']['objectives'][1],'C_at_H_min':ref['historical']['objectives'][0],'file':str(ref_file),'source_sha256':sha(ref_file),'seconds':ref.get('seconds',ref.get('wall_seconds'))})
  if targets.exists():
   t=read(targets)
   for q,e in zip(cfg['epsilon_fractions'],t['epsilon']):epsilon_rows.append({'case':tag,'q':q,'epsilon':e,'H_min':t['H_min'],'H_C':t['H_C'],'degenerate':t['degenerate'],'reference_sha256':t['reference_sha256']})
  for seed in cfg['optimization_seeds']:
   folder=root/'cases'/tag/str(seed);complete=folder/'COMPLETE.json'
   if not complete.exists():continue
   done=read(complete);cachefile=folder/'REPORT_INPUT.json'
   if cachefile.exists():data=read(cachefile)
   else:
    A=done['A'];B=read(folder/'B.json')['solutions'];C=read(folder/'fronts/C.json');w=read(folder/'fronts/weighted.json');ep=read(folder/'fronts/epsilon.json');points={'A':[A],'B':B,'C':C,'weighted_sum':w,'epsilon_constraint':ep}
    db=sqlite3.connect('file:'+Path(done['cache']).as_posix()+'?mode=ro',uri=True);localrows=[];localbudgets=[];perf=[]
    for strategy,rr in points.items():
     
     if not rr:
      localrows.append({'case':tag,'size':cell['size'],'area':cell['area'],'mode':cell['mode'],'seed':seed,'strategy':strategy,'physical_solutions':0,'objective_vectors_at_1e_minus_9':0,'status':'no admissible solution discovered','min_C':None,'min_H':None})
      continue
     vectors=distinct_vectors(rr);cost=economic(rr);h=min(rr,key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']))
     localrows.append({'case':tag,'size':cell['size'],'area':cell['area'],'mode':cell['mode'],'seed':seed,'strategy':strategy,'physical_solutions':len(rr),'objective_vectors_at_1e_minus_9':len(vectors),'distance_at_min_C_m':physical(db,cost)['distance_m'],'duration_at_min_C_min':physical(db,cost)['duration_min'],'tours_at_min_C':len(physical(db,cost)['tours']),'min_C':cost['objectives'][0],'H_at_min_C':cost['objectives'][1],'min_H':h['objectives'][1],'C_at_min_H':h['objectives'][0]})
    for premium in (0.,.01,.05,.10):
     cap=A['objectives'][0]*(1+premium);best={}
     for strategy,rr in [('B',B),('C',C)]:
      feasible=[r for r in rr if r['objectives'][0]<=cap+1e-9];chosen=min(feasible,key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']),default=None);best[strategy]=chosen
      x=physical(db,chosen) if chosen else None
      localbudgets.append({'case':tag,'seed':seed,'strategy':strategy,'premium_budget':premium,'C_cap':cap,'available':chosen is not None,'C':chosen['objectives'][0] if chosen else None,'H':chosen['objectives'][1] if chosen else None,'C_A':A['objectives'][0],'H_A':A['objectives'][1],
       'absolute_H_reduction':A['objectives'][1]-chosen['objectives'][1] if chosen else None,'relative_H_reduction':(A['objectives'][1]-chosen['objectives'][1])/A['objectives'][1] if chosen and A['objectives'][1] else None,
       'absolute_cost_premium':chosen['objectives'][0]-A['objectives'][0] if chosen else None,'relative_cost_premium':chosen['objectives'][0]/A['objectives'][0]-1 if chosen and A['objectives'][0] else None,
       'distance_m':x['distance_m'] if x else None,'duration_min':x['duration_min'] if x else None,'tours':len(x['tours']) if x else None,'corridor_H':x['historical_linear'] if x else None,'intersection_H':x['historical_nodal'] if x else None,'id':chosen['id'] if chosen else None})
     benefit=best['B']['objectives'][1]-best['C']['objectives'][1] if best['B'] and best['C'] else None
     for row in localbudgets[-2:]:row['additional_integrated_H_benefit']=benefit
    for file in sorted((folder/'jobs').glob('*.json')):
     x=read(file);perf.append({'case':tag,'seed':seed,'job':x['tag'],'requests':x['stats'].get('evaluation_requests',0),'distinct_plans_queried':x['stats'].get('distinct_plans',0),'new_budget_units':x['new_budget_units'],'initialization_charged':x['charged_initialization_plans'],'search_seconds':x['timing']['search_seconds_including_DP'],'DP_seconds_nested':x['timing']['DP_seconds_nested'],'pool_retrieval_seconds':x['timing']['pool_retrieval_seconds'],'certification_storage_seconds':x['timing']['certification_storage_seconds'],**x['certificate_cache'],'DP_requests':x['stats'].get('requests',0),'DP_new_evaluations':x['stats'].get('distinct_plans',0),'DP_oracle_cache_hits':x['stats'].get('solution_cache_hits',0),'certificate_requests':x['certificate_cache'].get('new_certifications',0)+x['certificate_cache'].get('certificate_hits',0),'cache_hits':x['certificate_cache'].get('certificate_hits',0),'cache_misses':x['certificate_cache'].get('new_certifications',0),'cumulative_process_peak_rss_bytes':x['cumulative_process_peak_rss_bytes'],'certificate_storage_bytes':x['certificate_storage_bytes'],'DP_cache_policy':'cold between searches','certificate_cache_order':x['certificate_cache_order']})
    # Prospective reference bound uses only frozen physical path coefficients,
    # never the five attained portfolios.
    ex_domain=done['cache_domain'];manifest_data=read(manifest);n=cell['size'];rule=manifest_data['config']['prepared']['rules']
    rc=read(targets)['HV_reference'][0]
    # H upper bound saved before evaluation when freezing epsilon.
    rh=read(targets)['HV_reference'][1]
    for row in localrows:
     rr=points[row['strategy']];vs=distinct_vectors(rr);row['HV']=hypervolume([{'objectives':[v[0]/rc,v[1]/rh]} for v in vs],[1.,1.]);row['HV_reference_C']=rc;row['HV_reference_H']=rh
    localvalidation=[]
    if cell['size']==8:
     exact=distinct_vectors(ref['solutions'])
     for method in ('weighted_sum','epsilon_constraint','C'):
      vs=distinct_vectors(points[method]);recover=sum(any(max(abs(a-b) for a,b in zip(v,q))<=1e-9 for q in vs) for v in exact)
      localvalidation.append({'case':tag,'seed':seed,'method':method,'exact_vectors':len(exact),'recovered_vectors':recover,'exact_coverage':recover/len(exact),'IGD_plus':igd_plus(vs,exact,[rc,rh]) if vs else None,'min_C_gap':min(v[0] for v in vs)-ref['economic']['objectives'][0] if vs else None,'min_H_gap':min(v[1] for v in vs)-ref['historical']['objectives'][1] if vs else None,'finite_acquired_domain_only':True})
    data={'rows':localrows,'budgets':localbudgets,'performance':perf,'validation':localvalidation,'fronts':{k:points[k] for k in ('B','C','weighted_sum','epsilon_constraint')}}
    save(cachefile,data);db.close()
   rows+=data['rows'];budgets+=data['budgets'];performance+=data['performance'];validation+=data['validation']
   for method,rr in data['fronts'].items():
    allfronts.setdefault((tag,method),[]).extend(rr)
    save(audit/'FRENTES_PARETO'/tag/f'{seed}-{method}.json',{'solutions':rr,'source':str(folder),'cache':done['cache'],'seed':seed,'method':method,'combined_history':True})
   # Small actual witness references for future Explorer import; no live website edit.
   explorer.append({'case':tag,'seed':seed,'front_source':str(folder/'fronts/C.json'),'catalogue':str(root/'domains'/tag/'catalogue.json'),'instance':str(root/'domains'/tag/'instance.json'),'certified_store':done['cache'],'A':done['A'],'definition':'combined delivered SPF-EB annual corridor/intersection H','status':'completed final-campaign cell'})
 for (tag,method),rr in allfronts.items():
  union=fronts(rr);save(audit/'FRENTES_PARETO'/tag/('aggregate-seeds-'+method+'.json'),{'solutions':union,'seeds_present':sorted({x['seed'] for x in rows if x['case']==tag}),'not_single_run':True})
 for cell in inventory:
  tag=cell['case'];groups={}
  for method in ('weighted_sum','epsilon_constraint'):
   if (tag,method) in allfronts:groups[method]=distinct_vectors(fronts(allfronts[tag,method]))
  if groups:
   ref_file=root/'references'/tag/'COMPLETE.json'
   if cell['size']==8:groups['Exacto']=distinct_vectors(read(ref_file)['solutions'])
   plot(audit/'FIGURAS_ARTICULO'/tag,groups,tag+' Â· frentes agregados certificados')
 robust=[]
 for tag in {r['case'] for r in rows}:
  for strategy in ('A','B','C','weighted_sum','epsilon_constraint'):
   rr=[r for r in rows if r['case']==tag and r['strategy']==strategy]
   for metric in ('min_C','min_H','HV'):
    vals=sorted(r[metric] for r in rr if r.get(metric) is not None)
    if vals:
     q=statistics.quantiles(vals,n=4,method='inclusive') if len(vals)>1 else[vals[0]]*3
     robust.append({'case':tag,'strategy':strategy,'metric':metric,'seeds_present':len(vals),'median':statistics.median(vals),'IQR':q[2]-q[0] if len(vals)>1 else None,'min':min(vals),'max':max(vals),'seeds_are_algorithmic_not_demand_samples':True})
 table(audit/'INVENTARIO_27_ESCENARIOS.csv',inventory);table(audit/'REFERENCIAS_EXACTAS.csv',[r for r in reference_rows if r['kind']=='exact']);table(audit/'REFERENCIAS_PRELIMINARES.csv',[r for r in reference_rows if r['kind']=='preliminary']);table(audit/'UMBRALES_EPSILON.csv',epsilon_rows)
 table(audit/'RESULTADOS_ABC.csv',rows);table(audit/'RESULTADOS_PRESUPUESTOS.csv',budgets);table(audit/'VALIDACION_N8.csv',validation);table(audit/'ROBUSTEZ_SEMILLAS.csv',robust);table(audit/'RENDIMIENTO_COMPUTACIONAL.csv',performance);table(audit/'TABLAS_ARTICULO/ABC.csv',rows)
 save(audit/'DATOS_EXPLORADOR/index.json',{'cases':explorer,'historical_archives_replaced':False,'definition':'combined-history final campaign; no mixing with old partial indicator'})
 for cell in inventory:
  tag=cell['case'];folder=root/'cases'/tag/'101';complete=folder/'COMPLETE.json';mapfile=audit/'DATOS_EXPLORADOR'/(tag+'-routes.json')
  if not complete.exists() or mapfile.exists():continue
  done=read(complete);A=done['A'];C=read(folder/'fronts/C.json');eligible=[r for r in C if r['objectives'][0]<=A['objectives'][0]*1.05+1e-9];chosen=min(eligible,key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']),default=None)
  db=sqlite3.connect('file:'+Path(done['cache']).as_posix()+'?mode=ro',uri=True);cat=read(root/'domains'/tag/'catalogue.json');representatives=[]
  for label,ref in [('A',A),('C_cap_5percent',chosen)]:
   if ref is None:continue
   row=physical(db,ref);paths={pid:cat['paths'][pid]['body']['routes'][0]['geometry'] for t in row['tours'] for pid in t['path_ids']};representatives.append({'label':label,'solution':row,'path_geometries':paths})
  save(mapfile,{'case':tag,'seed':101,'selection':'Predeclared seed101: A and lowest H C under C_A+5%; no substitute when absent','representatives':representatives,'service_points':cat['snaps']})
  import figure_canvas as fc
  previous=fc.ROOT;fc.ROOT=audit/'FIGURAS_ARTICULO';fc.ROOT.mkdir(exist_ok=True,parents=True)
  try:
   canvas=fc.Canvas(1000,700);coords=[q for r in representatives for g in r['path_geometries'].values() for q in g['coordinates']];lo=[min(q[k] for q in coords) for k in (0,1)];hi=[max(q[k] for q in coords) for k in (0,1)];span=[max(hi[k]-lo[k],1e-5) for k in (0,1)]
   xy=lambda q:(100+800*(q[0]-lo[0])/(span[0]*1.12)+40,560-420*(q[1]-lo[1])/(span[1]*1.12))
   canvas.text(100,50,tag+' Â· rutas representativas, semilla101',size=24)
   for i,r in enumerate(representatives):
    color=['#777777','#0072B2'][i];canvas.text(120+i*420,95,r['label'],size=22,color=color)
    for tour in r['solution']['tours']:
     for pid in tour['path_ids']:
      coordinates=r['path_geometries'][pid]['coordinates']
      for a,b in zip(coordinates,coordinates[1:]):canvas.line(*xy(a),*xy(b),color=color,width=1.5)
   for k,snap in enumerate(cat['snaps']):
    x,y=xy(snap['location']);canvas.point(x,y,'#D55E00' if k==0 else'#222222',radius=4,diamond=k==0)
   canvas.text(100,640,'GeometrÃ­a OSRM archivada; puntos de servicio ajustados. Sin fondo cartogrÃ¡fico.',size=18)
   canvas.save(tag+'-routes',{'selection':'seed101, A and C minimum H at+5%cost','source':str(mapfile)})
   for suffix in ('.svg','.png'):(fc.ROOT/'figures'/(tag+'-routes'+suffix)).replace(fc.ROOT/(tag+'-routes'+suffix))
  finally:fc.ROOT=previous;db.close()
 state=read(root/'PROGRESS.json');(audit/'INFORME_FINAL.md').write_text('# CampaÃ±a cientÃ­fica Vehicles\n\nEstado:'+state.get('status','running')+'. Celdas/semilla completas:'+str(len(explorer))+'/'+str(len(inventory)*len(cfg['optimization_seeds']))+'. No confundir resultados pendientes/bloqueados con escenarios infactibles.\n\nH es involucraciÃ³n histÃ³rica anual asociada a recorridos, no probabilidad ni reducciÃ³n causal de accidentes. Los frentes son finitos en el dominio adquirido; solo N8 tiene referencia exacta verificada. Las cinco semillas son variabilidad de bÃºsqueda, no muestras independientes de demanda.\n\nFuentes: PROGRESO_CAMPANA.json,manifiestos,tablas CSV y logs canÃ³nicos. El protocolo y cachÃ©s estÃ¡n en PROTOCOLO_EXPERIMENTAL.md y PRESUPUESTO_COMPUTACIONAL.md. Los registros de cachÃ© no conceden presupuesto adicional ni comparten estados de bÃºsqueda.\n',encoding='utf-8')
 return 0
