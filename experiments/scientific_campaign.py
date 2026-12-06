"""Frozen, checkpointed execution of the researcher-approved final ABC campaign.

No new heuristic. Each subprocess consumes canonical prepared inputs, never prior
optimization incumbents. Independently blocked domains do not stop other cells.
"""
import argparse,copy,csv,dataclasses,datetime,gc,json,os,shutil,subprocess,sys,time,traceback
from pathlib import Path
from bootstrap import PROJECT,CODE,activate
activate()
from src.arc_routing.common import read,save,sha,key,load_rules,peak_rss
from src.arc_routing.campaign_execution import Execution,execute_cell,economic,fronts
from src.arc_routing.certified_store import CertifiedStore
from src.arc_routing.combined_history import CombinedFixedPlanDP
from src.arc_routing.dp_search import DPOracle
from src.arc_routing.path_exact import held_karp
from src.arc_routing.path_dp import epsilon_guide
from src.arc_routing.certification import annotate,certify
from src.arc_routing.combined_pipeline import merge_rate_bundles,compile_catalogue
from src.arc_routing.intersection_visits import PathVisitIndex
from src.arc_routing.spatial import load_context
from experiments.official_routing import load_prepared,source_identity
from portable_runtime import file_lock,available_memory

AUDIT=PROJECT/os.environ.get('PARETO_CAMPAIGN_AUDIT','docs/others/scientific-campaign-final/unified-r3')
ROOT=PROJECT/'outputs/arc'/os.environ.get('PARETO_CAMPAIGN_ID','scientific-final-20261205-unified-r3')
PREVIOUS=PROJECT/os.environ.get('PARETO_PARENT_CAMPAIGN','outputs/arc/scientific-final-20261205-unified-r2')
MODES=('driving','cycling','walking');AREAS=('B10','B04','B08')

def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def name(n,a,m):return f'N{n}-{a}-{m}'
def table(path,rows):
 from src.arc_routing.atomic_io import atomic_write
 def write(stream):
  if not rows:stream.write('status\n');return
  w=csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
 atomic_write(path,write,encoding='utf-8-sig')


def hydrate(cat,bundle,endpoint,base):
 _,index,_,_=compile_catalogue(dict(cat,paths={},pairs=[]),base,bundle,endpoint_rule=endpoint)
 if endpoint!='canonical':
  old=index;index=PathVisitIndex(old.ev,visit_policy='circulation',endpoint_rule=endpoint);index.intersection_aliases=old.intersection_aliases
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
 return index

def bundle_for(cfg,mode):
 paths=cfg['rates'][mode]
 frozen=read(ROOT/'inputs/RATE_MANIFEST.json')
 for component in ('corridors','intersections'):
  if sha(PROJECT/paths[component])!=frozen[mode+'/'+component]['sha256']:raise ValueError('Frozen statistical delivery changed')
 if sha(PROJECT/cfg['intersection_groups'])!=frozen['physical_groups']['sha256']:raise ValueError('Frozen physical groups changed')
 return merge_rate_bundles(read(PROJECT/paths['corridors']),read(PROJECT/paths['intersections']),mode=mode,years=cfg['years'],intersection_groups=read(PROJECT/cfg['intersection_groups']))

def registry():
 return read(ROOT/'INPUT_REGISTRY.json')

def prepare_domain(cfg,cell):
 from experiments.unified_preparation import prepare
 return prepare(cfg,cell,ROOT,AUDIT,bundle_for(cfg,cell['mode']),hydrate)

def reference(cfg,cell,exact=False):
 tag=cell['case'];casecfg=read(ROOT/'domains'/tag/'config.json');prepared=load_prepared(casecfg);sources=source_identity();out=ROOT/'references'/tag
 if (out/'COMPLETE.json').exists():return read(out/'COMPLETE.json')
 if not exact:return execute_cell(casecfg,out,42,prepared,sources,preliminary=True)
 out.mkdir(parents=True,exist_ok=True);ex=Execution(casecfg,prepared,sources);started=time.perf_counter()
 # Recompute on the frozen definitive domain; no unverifiable assumption that
 # older references used the same episode/endpoint rules.
 engine=CombinedFixedPlanDP(ex.bundle,ex.cat,ex.inst,ex.rule,visit_index=ex.index,exclude_origin=False,partition=ex.part,require_complete_visits=True,**cfg['exact_limits'])
 reuse=cell.get('compatible_exact_reference');rows=None
 if reuse:
  old=read(PROJECT/reuse['domain_file'])['domain'];spec=casecfg['prepared']
  compatible=all(old[k+'_sha256']==spec['files'][k]['sha256'] for k in ('catalogue','instance','partition')) and old['index_sha256']==spec['index_sha256'] and old.get('endpoint_rule')==spec['endpoint_rule'] and old['rules']==spec['rules']
  compatible=compatible and all(old['rates'][k]==spec['files'][k]['sha256'] for k in ('corridors','intersections')) and old['group_sha256']==spec['files']['groups']['sha256']
  compatible=compatible and sha(PROJECT/reuse['path'])==reuse['sha256'] and all(sha(CODE/k)==v for k,v in reuse['exact_evaluator_sources'].items())
  if compatible:rows=read(PROJECT/reuse['path'])['front']
 if rows is None:labels=held_karp(engine)
 assembly=DPOracle(ex.cat,ex.inst,ex.rule,ex.rates,0.,engine=engine)
 if rows is None:rows=[annotate(assembly.assemble(tuple(t.order for t in label.parts),[engine.materialize_tour(t) for t in label.parts])) for label in labels]
 if not rows:raise ValueError('Exact domain has no complete feasible solution')
 rows=[annotate(r) for r in rows]
 with file_lock(ex.cache.with_suffix('.lock'),blocking=True,native=True),CertifiedStore(ex.cache,ex.domain,origin={'seed':None,'stage':'exact-reference'}) as store:
  refs=store.certify(rows,ex.validator);cost=economic(refs);historical=min(refs,key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']))
  result={'complete':True,'exact':True,'reused_verified_previous_reference':bool(reuse and compatible),'solutions':refs,'economic':cost,'historical':historical,'domain':ex.domain,'cache':str(ex.cache),'scope':'Exact nondominated objective vectors only within the frozen acquired multigraph','seconds':time.perf_counter()-started,'stats':dict(engine.stats),'peak_rss_bytes':peak_rss()}
 save(out/'COMPLETE.json',result);return result

def freeze_epsilon(cfg,cell):
 tag=cell['case'];ref=read(ROOT/'references'/tag/'COMPLETE.json');hmin=ref['historical']['objectives'][1];hc=ref['economic']['objectives'][1]
 if hc<hmin-1e-9:raise ValueError('Reference historical extrema inconsistent')
 values=[hmin+q*(hc-hmin) for q in cfg['epsilon_fractions']]
 if hc-hmin>1e-9 and not all(hmin<e<hc for e in values):raise ValueError('Epsilon target is not interior')
 casecfg=read(ROOT/'domains'/tag/'config.json');casecfg['fixed_epsilon_jobs']=[[e,epsilon_guide(e,hmin,hc)] for e in values];casecfg['reference_sha256']=sha(ROOT/'references'/tag/'COMPLETE.json')
 ex=Execution(casecfg,load_prepared(casecfg),source_identity());nn=cell['size'];rule=ex.rule
 rc=1.05*(2*nn*max(p['travel_cost_eur'] for p in ex.cat['paths'].values())+nn*(rule.preparation_min+rule.service_min)/60*rule.labor_per_hour)+1
 frozen={'HV_reference':[rc,1.05*ex.hs+1],'HV_reference_definition':'Prospective complete-route physical coefficient bounds; common within scenario, frozen before evaluation seeds','complete':True,'H_min':hmin,'H_C':hc,'epsilon':values,'degenerate':hc-hmin<=1e-9,'reference_sha256':casecfg['reference_sha256'],'reference_seed':None if cell['size']==8 else 42}
 target=ROOT/'domains'/tag/'definitive-config.json'
 if target.exists() and read(target)!=casecfg:raise ValueError('Frozen targets/config changed')
 save(target,casecfg);save(ROOT/'domains'/tag/'EPSILON.json',frozen);return frozen

def resource_wait():
 while available_memory()<512*1024**2 or shutil.disk_usage(PROJECT).free<1024**3:time.sleep(10)

def cache_audit(cfg):
 import itertools
 cells=registry();audit={};rows=[]
 for cell in cells:
  tag=cell['case'];prepared=ROOT/'domains'/tag/'CACHE_PHYSICAL.json'
  if prepared.exists():data=read(prepared)
  else:
   inst=read(PROJECT/cell['instance_source']);data={'clients':[key({'address':c.get('address_id',c.get('postal_key')),'lon':c['Longitude'],'lat':c['Latitude']}) for c in inst['clients']],'physical_paths':{},'complete_instance_sha256':sha(PROJECT/cell['instance_source'])}
   # Raw geometry overlap is evidence only, not a certificate of rate/support compatibility.
   original=cell.get('source') or cell.get('raw_reusable_source')
   if original:
    data['physical_records_total']=0;data['physical_records_available']=0
    import ijson
    with (PROJECT/original/'catalogue.json').open('rb') as stream:
     for pid,path in ijson.kvitems(stream,'paths',use_float=True):
      data['physical_records_total']+=1;body=path.get('body')
      if body is None and path.get('body_file'):
       from portable_runtime import Path as DataPath
       bodyfile=DataPath(path['body_file'])
       if bodyfile.is_file():
        try:body=read(bodyfile)
        except (ValueError,OSError):body=None
      if body and body.get('routes'):
       data['physical_records_available']+=1;data['physical_paths'][pid]=key({'mode':cell['mode'],'geometry':body['routes'][0]['geometry'],'nodes':[l['annotation']['nodes'] for l in body['routes'][0]['legs']],'distance':path['distance_m'],'duration':path['duration_s']})
  audit[tag]=data
 for area in AREAS:
  for mode in MODES:
   for n,m in itertools.combinations((8,20,50),2):
    a,b=audit[name(n,area,mode)],audit[name(m,area,mode)];clients_a,clients_b=set(a['clients']),set(b['clients']);paths_a,paths_b=set(a['physical_paths'].values()),set(b['physical_paths'].values())
    rows.append({'area':area,'mode':mode,'N_a':n,'N_b':m,'shared_customer_identities_coordinates':len(clients_a&clients_b),'a_subset_of_b':clients_a<=clients_b,'confirmed_common_physical_geometry_nodes_duration':len(paths_a&paths_b),'physical_comparison_complete':all(d.get('physical_records_available',len(d['physical_paths']))==d.get('physical_records_total',len(d['physical_paths'])) for d in (a,b)),'full_instance_identical':a['complete_instance_sha256']==b['complete_instance_sha256'],'DP_or_certificate_reuse_across_sizes_enabled':False,'raw_overlap_not_automatic_rate_support_compatibility':True})
 table(AUDIT/'CACHE_COINCIDENCIAS_ENTRE_TAMANOS.csv',rows)
 save(AUDIT/'CACHE_AUDIT.json',{'complete':True,'pairs':rows,'level1':'Existing versioned path/request/spatial caches and frozen prepared inputs reused; raw overlap alone never authorizes coefficient reuse','level2':'Persistent complete-domain certificate store shared across strategies/scalarizations/seeds42/101/202/303/404/505. DP engines cold between searches; exact labels reused only inside approved common initialization','level3':'No incumbents, discoveries, random states or search trajectories transferred','budget':'Cache hits and misses invoke identical query accounting before DP evaluation','concurrency':'One controller and one worker; global/native task and complete-domain cache locks plus transactional SQLite FULL','time':'Per-job DP, cache retrieval, replay/storage, query/miss/hit counters persisted. New certificates are misses; reuse records are hits. Lookup/storage overhead is not mislabeled as pure calculation','order':'Preparation;exact/preliminary42;seeds101/202/303/404/505;common/A/B/Cweighted/Cepsilon','unsupported_reuse':'No cross-size DP/certificate reuse: full instance identity and stop indices differ. Persistent DP label expansion deliberately not introduced.'})

def process_token(pid):
 if os.name!='nt':
  try:return Path(f'/proc/{pid}/stat').read_text(encoding="utf-8").split()[21]
  except OSError:return None
 import ctypes
 from ctypes import wintypes
 api=ctypes.windll.kernel32;api.OpenProcess.restype=wintypes.HANDLE
 api.GetProcessTimes.argtypes=[wintypes.HANDLE,*([ctypes.POINTER(wintypes.FILETIME)]*4)];api.CloseHandle.argtypes=[wintypes.HANDLE]
 handle=api.OpenProcess(0x1000,False,pid)
 if not handle:return None
 try:
  times=[wintypes.FILETIME() for _ in range(4)]
  if not api.GetProcessTimes(handle,*(ctypes.byref(t) for t in times)):return None
  status=wintypes.DWORD();api.GetExitCodeProcess.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)];api.GetExitCodeProcess(handle,ctypes.byref(status))
  return str((times[0].dwHighDateTime<<32)+times[0].dwLowDateTime) if status.value==259 else None
 finally:api.CloseHandle(handle)

def import_equivalent(cfg,cell,state):
 tag=cell['case'];folder=ROOT/'domains'/tag;proof=read(folder/'EQUIVALENCE.json')
 if not proof['equivalent']:return
 old=PREVIOUS;source=old/'references'/tag/'COMPLETE.json'
 if not source.exists():return
 target=ROOT/'references'/tag
 if not target.exists():shutil.copytree(source.parent,target)
 phase='exact' if cell['size']==8 else 'preliminary';task=phase+'/'+tag+('' if phase=='exact' else'/42')
 receipt={'artifact':str((target/'COMPLETE.json').relative_to(PROJECT)),'sha256':sha(target/'COMPLETE.json'),'reused_scientifically_equivalent':True,'source':str(source),'proof':str(folder/'EQUIVALENCE.json')}
 state['completed'][task]=receipt
 if (old/'domains'/tag/'EPSILON.json').exists():
  shutil.copyfile(old/'domains'/tag/'EPSILON.json',folder/'EPSILON.json')
  oldcfg=read(old/'domains'/tag/'definitive-config.json');newcfg=read(folder/'config.json')
  newcfg.update(fixed_epsilon_jobs=oldcfg['fixed_epsilon_jobs'],reference_sha256=oldcfg['reference_sha256']);save(folder/'definitive-config.json',newcfg)
  state['completed']['epsilon/'+tag]={'artifact':str((folder/'EPSILON.json').relative_to(PROJECT)),'sha256':sha(folder/'EPSILON.json'),'reused_scientifically_equivalent':True}
 for seed in cfg['optimization_seeds']:
  src=old/'cases'/tag/str(seed);seal=src/'COMPLETE.json'
  if not seal.exists():continue
  previous=read(seal)
  for rel,h in previous['artifact_sha256'].items():
   if sha(src/rel)!=h:raise ValueError('Original completed artifact changed:'+str(src/rel))
  dst=ROOT/'cases'/tag/str(seed)
  if not dst.exists():shutil.copytree(src,dst)
  state['completed'][f'execute/{tag}/{seed}']={'artifact':str((dst/'COMPLETE.json').relative_to(PROJECT)),'sha256':sha(dst/'COMPLETE.json'),'reused_scientifically_equivalent':True,'original':str(seal),'no_search_repeated':True}
 save(AUDIT/'REUTILIZACION_UNIFICADA.json',{'cases':{c['case']:read(ROOT/'domains'/c['case']/'EQUIVALENCE.json') for c in registry() if (ROOT/'domains'/c['case']/'EQUIVALENCE.json').exists()},'reused_tasks':[k for k,v in state['completed'].items() if v.get('reused_scientifically_equivalent')]})

def run_controller(cfg):
 ROOT.mkdir(parents=True,exist_ok=True);AUDIT.mkdir(parents=True,exist_ok=True)
 identity={'config':cfg,'sources':source_identity(),'registry_sha256':sha(ROOT/'INPUT_REGISTRY.json'),'rates_manifest_sha256':sha(ROOT/'inputs/RATE_MANIFEST.json')}
 with file_lock(ROOT/'CONTROLLER.lock',native=True):
  if (ROOT/'CAMPAIGN.json').exists() and read(ROOT/'CAMPAIGN.json')!=identity:raise ValueError('Frozen campaign source/config changed')
  save(ROOT/'CAMPAIGN.json',identity)
  cells=registry();tasks=[]
  for c in cells:
   if c['size']==50 and c['area'] in cfg.get('reserve_cases',{}) and c['mode']=='driving':tasks.append(('reserve',c,None))
   tasks.append(('prepare',c,None))
  for c in cells:
   if c['size']==8:tasks.append(('exact',c,None))
  for c in cells:
   if c['size']!=8:tasks.append(('preliminary',c,42))
  for c in cells:tasks.append(('epsilon',c,None))
  for n in (8,20,50):
   for c in cells:
    if c['size']==n:
     for seed in cfg['optimization_seeds']:tasks.append(('execute',c,seed))
  state=read(ROOT/'PROGRESS.json') if (ROOT/'PROGRESS.json').exists() else {'completed':{},'blocked':{},'active':None}
  previous=state.get('active')
  if previous and previous.get('process_token'):
   while process_token(previous['pid'])==previous['process_token']:time.sleep(10)
  for phase,cell,seed in tasks:
   if phase=='exact' and '_cache_audit' not in state['completed']:
    cache_audit(cfg);state['completed']['_cache_audit']={'finished_utc':now()};save(ROOT/'PROGRESS.json',state)
   tag=cell['case'];task=f'{phase}/{tag}'+(f'/{seed}' if seed is not None else'')
   if task in state['completed']:
    receipt=state['completed'][task]
    if receipt.get('artifact') and sha(PROJECT/receipt['artifact'])!=receipt['sha256']:raise ValueError('Completed task receipt changed:'+task)
    continue
   if task in state['blocked']:continue
   dependency='reserve/N50-'+cell['area']+'-driving' if phase=='prepare' and cell['size']==50 and cell['area'] in cfg.get('reserve_cases',{}) else 'prepare/'+tag if phase in ('exact','preliminary') else ('exact/' if cell['size']==8 else'preliminary/')+tag+('' if cell['size']==8 else'/42') if phase=='epsilon' else 'epsilon/'+tag if phase=='execute' else None
   if dependency and dependency not in state['completed']:
    state['blocked'][task]={'error':'Uncompleted prerequisite','dependency':dependency};continue
   resource_wait();logs=ROOT/'logs';logs.mkdir(exist_ok=True);stem=task.replace('/','_');start=time.perf_counter()
   state['active']={'task':task,'controller_pid':os.getpid(),'started_utc':now()};save(ROOT/'PROGRESS.json',state);save(AUDIT/'PROGRESO_CAMPANA.json',state)
   command=[sys.executable,'-B','-m','experiments.scientific_campaign','worker','--phase',phase,'--case',tag]
   if seed is not None:command+=['--seed',str(seed)]
   with (logs/(stem+'.stdout.log')).open('a',encoding='utf-8') as stdout,(logs/(stem+'.stderr.log')).open('a',encoding='utf-8') as stderr:
    child=subprocess.Popen(command,cwd=CODE,env=dict(os.environ,PARETO_PROJECT_ROOT=str(PROJECT),PYTHONPATH=str(CODE),PYTHONHASHSEED='101'),stdout=stdout,stderr=stderr)
    state['active']['pid']=child.pid;state['active']['process_token']=process_token(child.pid);save(ROOT/'PROGRESS.json',state);save(AUDIT/'PROGRESO_CAMPANA.json',state);rc=child.wait()
   if rc==0:
    artifact=(ROOT/'instances'/f'N50-{cell["area"]}-READY.json') if phase=='reserve' else (ROOT/'domains'/tag/'MANIFEST.json') if phase=='prepare' else (ROOT/'domains'/tag/'EPSILON.json') if phase=='epsilon' else (ROOT/'cases'/tag/str(seed)/'COMPLETE.json') if phase=='execute' else (ROOT/'references'/tag/'COMPLETE.json')
    if not artifact.is_file() or not read(artifact).get('complete'):raise ValueError('Worker returned without complete artifact:'+task)
    state['completed'][task]={'seconds_including_load':time.perf_counter()-start,'finished_utc':now(),'artifact':str(artifact.relative_to(PROJECT)),'sha256':sha(artifact)}
   else:state['blocked'][task]={'exit_code':rc,'stderr':str(logs/(stem+'.stderr.log')),'seconds':time.perf_counter()-start}
   if rc==0 and phase=='prepare':import_equivalent(cfg,cell,state)
   state['active']=None;save(ROOT/'PROGRESS.json',state);save(AUDIT/'PROGRESO_CAMPANA.json',state)
   if phase=='execute' and seed==cfg['optimization_seeds'][-1]:
    try:
     from experiments.scientific_campaign_report import report
     report(ROOT,AUDIT,cfg)
    except Exception as error:save(ROOT/'REPORT_PENDING.json',{'error':repr(error),'time':now()})
  state['status']='finished_with_blocked' if state['blocked'] else'complete';state['finished_utc']=now();save(ROOT/'PROGRESS.json',state);save(AUDIT/'PROGRESO_CAMPANA.json',state)
  from experiments.scientific_campaign_report import report
  report(ROOT,AUDIT,cfg)
  return 0

def main():
 a=argparse.ArgumentParser();a.add_argument('action',choices=['run','worker','report']);a.add_argument('--phase',choices=['reserve','prepare','exact','preliminary','epsilon','execute']);a.add_argument('--case');a.add_argument('--seed',type=int);args=a.parse_args();cfg=read(CODE/os.environ.get('PARETO_CAMPAIGN_CONFIG','configs/scientific-campaign-unified.json'))
 if os.environ.get('PYTHONHASHSEED')!='101':raise ValueError('Launch frozen runtime with PYTHONHASHSEED=101')
 if args.action=='run':return run_controller(cfg)
 if args.action=='report':
  from experiments.scientific_campaign_report import report
  return report(ROOT,AUDIT,cfg)
 cell=next(r for r in registry() if r['case']==args.case)
 try:
  if args.phase=='reserve':
   from experiments.unified_resources import prepare_reserve
   prepare_reserve(cfg,ROOT,registry(),bundle_for,area=cell['area'],slot=cfg['reserve_cases'][cell['area']]);save(ROOT/'instances'/f'N50-{cell["area"]}-READY.json',{'complete':True,'instance_sha256':sha(ROOT/'instances'/f'N50-{cell["area"]}.json')})
  elif args.phase=='prepare':prepare_domain(cfg,cell)
  elif args.phase in ('exact','preliminary'):reference(cfg,cell,exact=args.phase=='exact')
  elif args.phase=='epsilon':freeze_epsilon(cfg,cell)
  else:
   c=read(ROOT/'domains'/cell['case']/'definitive-config.json');prepared=load_prepared(c);execute_cell(c,ROOT/'cases'/cell['case']/str(args.seed),args.seed,prepared,source_identity())
  return 0
 except Exception as e:
  save(ROOT/'failures'/f'{args.phase}-{args.case}-{args.seed}.json',{'error':repr(e),'traceback':traceback.format_exc(),'time':now(),'dp_diagnostics':getattr(e,'dp_diagnostics',None)});traceback.print_exc();return 1
if __name__=='__main__':raise SystemExit(main())
