"""Serialize pending-case recovery after r3 and the existing B04 supplement.

No active runtime edits, completed search replay, or statistical/spatial changes.
"""
import os,sys,time,json,sqlite3,shutil,subprocess,datetime
from pathlib import Path
from bootstrap import PROJECT,CODE,activate
activate()
from src.arc_routing.common import read,save,sha,key
from portable_runtime import file_lock
from experiments.scientific_campaign import process_token
ROOT=PROJECT/'outputs/arc/scientific-final-20261206-logical-od-recovery-r7'
DOC=PROJECT/'docs/others/scientific-campaign-final/logical-od-recovery-20261206'
PARENTS=[PROJECT/'outputs/arc/scientific-final-20261205-unified-r3',PROJECT/'outputs/arc/scientific-final-20261205-b04-recovery',PROJECT/'outputs/arc/scientific-final-20261205-pending-recovery-r4']
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def receipt(path,**extra):return dict(artifact=str(path.relative_to(PROJECT)),sha256=sha(path),**extra)
def valid_complete(folder):
 f=folder/'COMPLETE.json'
 if not f.exists():return False
 x=read(f)
 if not x.get('complete'):return False
 for rel,digest in x.get('artifact_sha256',{}).items():
  if sha(folder/rel)!=digest:raise ValueError('Historical sealed artifact changed: '+str(folder/rel))
 return True

def migrate_stages(source,destination,casecfg,seed,preliminary):
 """Resume only stages completed in this very execution; re-certify in new cache."""
 if not (source/'initialization.json').exists():return None
 from experiments.official_routing import load_prepared,source_identity
 from src.arc_routing.campaign_execution import Execution
 from src.arc_routing.certified_store import CertifiedStore
 ex=Execution(casecfg,load_prepared(casecfg),source_identity());identity=read(source/'IDENTITY.json')
 if identity['seed']!=seed or identity['preliminary']!=preliminary:raise ValueError('Cannot transfer between execution identities')
 old_domain=identity['domain']
 # All mathematical inputs must match; only runtime implementation/provenance may differ.
 for field in ('files','index','rules','endpoint_rule','mode','years','economic_source','glims_dependency'):
  if old_domain[field]!=ex.domain[field]:raise ValueError('Incomplete stage domain not equivalent: '+field)
 oldcache=PROJECT/'cache/arc/scientific-final/certificates'/(key(old_domain)+'.sqlite')
 old=sqlite3.connect('file:'+oldcache.as_posix()+'?mode=ro',uri=True);mapping={};started=time.perf_counter()
 destination.mkdir(parents=True,exist_ok=True)
 with file_lock(ex.cache.with_suffix('.lock'),blocking=True,native=True),CertifiedStore(ex.cache,ex.domain,origin={'seed':seed,'stage':'same-execution-stage-recertification'}) as store:
  def translate(x):
   if isinstance(x,list):return [translate(v) for v in x]
   if not isinstance(x,dict):return x
   if all(k in x for k in ('physical','id','objectives','feasible')):
    token=key(x)
    if token not in mapping:
     found=old.execute('SELECT row_json FROM solutions WHERE physical=?',(x['physical'],)).fetchone()
     if found is None:raise ValueError('Missing historical certified row')
     row=json.loads(found[0]);row.update(x.get('claims_variant',{}));mapping[token]=store.certify([row],ex.validator)[0]
    result=dict(x);result.pop('claims_variant',None);result.update(mapping[token]);return result
   return {k:translate(v) for k,v in x.items()}
  init=read(source/'initialization.json');save(destination/'initialization.json',translate(init));stages=[]
  for file in sorted((source/'jobs').glob('*.json')):
   x=read(file)
   if not x.get('complete'):continue
   save(destination/'jobs'/file.name,translate(x));stages.append(file.stem)
   journal=source/'plan-fronts'/(file.stem+'.jsonl.gz')
   if journal.exists():(destination/'plan-fronts').mkdir(exist_ok=True);shutil.copyfile(journal,destination/'plan-fronts'/journal.name)
  for name in ('A.json','B.json'):
   file=source/name
   if file.exists() and (name=='B.json' or 'A-cost' in stages):save(destination/name,translate(read(file)))
  for file in (source/'pool-journals').glob('*.gz'):
   (destination/'pool-journals').mkdir(exist_ok=True);shutil.copyfile(file,destination/'pool-journals'/file.name)
 old.close()
 report={'source':str(source),'source_identity_sha256':sha(source/'IDENTITY.json'),'seed':seed,'preliminary':preliminary,'completed_stages_not_searched_again':stages,'certified_refs_revalidated':len(mapping),'recertification_seconds':time.perf_counter()-started,'same_execution_only':True,'budgets_and_initialization_identities_unchanged':True}
 save(destination/'STAGE_RECOVERY.json',report);return report

def setup():
 if (ROOT/'SETUP_COMPLETE.json').exists():return
 cfg=read(CODE/'configs/scientific-campaign-logical-od-recovery.json');allcells=read(ROOT/'ALL_INPUT_REGISTRY.json');selected=[];state={'completed':{},'blocked':{},'active':None};migrations=[]
 for cell in allcells:
  tag=cell['case']
  if cell['size']!=50:continue
  if all(any(valid_complete(parent/'cases'/tag/str(seed)) for parent in PARENTS) for seed in cfg['optimization_seeds']):continue
  selected.append(cell);domain=next((parent/'domains'/tag for parent in reversed(PARENTS) if (parent/'domains'/tag/'MANIFEST.json').exists()),None)
  if domain is None:continue # Existing bounded preparation recovery remains the gate.
  target=ROOT/'domains'/tag
  if not target.exists():shutil.copytree(domain,target)
  cc=read(target/'config.json')
  for file in cc['prepared']['files'].values():
   if sha(PROJECT/file['path'])!=file['sha256']:raise ValueError('Prepared input changed')
  # The compiled data and frozen settings are identical; no spatial reconstruction.
  save(target/'EQUIVALENCE.json',{'equivalent':True,'source':str(domain),'compiled_inputs_unchanged':True,'amendment':'Reboot-safe process/lock coordination and interpreter startup only; physical/statistical/search inputs unchanged'})
  state['completed']['prepare/'+tag]=receipt(target/'MANIFEST.json',reused_scientifically_equivalent=True)
  reference=next((parent/'references'/tag for parent in reversed(PARENTS) if valid_complete(parent/'references'/tag)),None)
  if reference:
   dest=ROOT/'references'/tag
   if not dest.exists():shutil.copytree(reference,dest)
   state['completed']['preliminary/'+tag+'/42']=receipt(dest/'COMPLETE.json',reused_scientifically_equivalent=True)
   source_eps=reference.parent.parent/'domains'/tag
   if (source_eps/'EPSILON.json').exists():
    shutil.copyfile(source_eps/'EPSILON.json',target/'EPSILON.json');shutil.copyfile(source_eps/'definitive-config.json',target/'definitive-config.json')
    state['completed']['epsilon/'+tag]=receipt(target/'EPSILON.json',reused_scientifically_equivalent=True)
  else:
   partial=next((parent/'references'/tag for parent in reversed(PARENTS) if (parent/'references'/tag/'initialization.json').exists()),None)
   if partial:migrations.append(migrate_stages(partial,ROOT/'references'/tag,cc,42,True))
  for seed in cfg['optimization_seeds']:
   complete=next((parent/'cases'/tag/str(seed) for parent in reversed(PARENTS) if valid_complete(parent/'cases'/tag/str(seed))),None)
   dst=ROOT/'cases'/tag/str(seed)
   if complete:
    if not dst.exists():shutil.copytree(complete,dst)
    state['completed'][f'execute/{tag}/{seed}']=receipt(dst/'COMPLETE.json',reused_scientifically_equivalent=True,source=str(complete))
   else:
    partial=next((parent/'cases'/tag/str(seed) for parent in reversed(PARENTS) if (parent/'cases'/tag/str(seed)/'initialization.json').exists()),None)
    if partial:
     jobcfg=read(target/'definitive-config.json');migrations.append(migrate_stages(partial,dst,jobcfg,seed,False))
 save(ROOT/'INPUT_REGISTRY.json',selected);save(DOC/'INVENTARIO_27_ESCENARIOS.json',selected);save(ROOT/'PROGRESS.json',state)
 save(ROOT/'SETUP_COMPLETE.json',{'complete':True,'selected':[x['case'] for x in selected],'reused_tasks':list(state['completed']),'migrations':migrations,'parent_progress_sha256':{str(parent):sha(parent/'PROGRESS.json') for parent in PARENTS if (parent/'PROGRESS.json').exists()},'time':now()})

def consolidate():
 roots=PARENTS+[ROOT];cfg=read(CODE/'configs/scientific-campaign-logical-od-recovery.json');cases=[];domains=[];missing=[]
 for cell in read(ROOT/'ALL_INPUT_REGISTRY.json'):
  tag=cell['case'];domain=next((parent/'domains'/tag/'MANIFEST.json' for parent in reversed(roots) if (parent/'domains'/tag/'MANIFEST.json').exists()),None)
  if domain:domains.append(receipt(domain,case=tag))
  for seed in cfg['optimization_seeds']:
   folder=next((parent/'cases'/tag/str(seed) for parent in reversed(roots) if valid_complete(parent/'cases'/tag/str(seed))),None)
   if folder:cases.append(receipt(folder/'COMPLETE.json',case=tag,seed=seed))
   else:missing.append({'case':tag,'seed':seed})
 save(DOC/'CONSOLIDATED_COMPLETION.json',{'complete':len(cases)==135 and len(domains)==27,'prepared_domains':len(domains),'completed_ABC_comparisons':len(cases),'expected_comparisons':135,'domains':domains,'cases':cases,'pending':missing,'time':now(),'archives_preserved':True})

def verify_final():
 combined=read(DOC/'CONSOLIDATED_COMPLETION.json')
 if not combined['complete']:
  save(DOC/'COORDINATOR_STATUS.json',{'phase':'finished_with_blocked','pending':combined['pending'],'time':now()})
  raise RuntimeError('Remaining tasks blocked; preserved for focused recovery')
 from experiments.final_certificate_audit import verify
 verify(PROJECT,DOC,PARENTS,ROOT)

def main():
 expected=read(DOC/'VALIDATION.json')
 if os.environ.get('PARETO_CAMPAIGN_ID')!=ROOT.name or os.environ.get('PARETO_CAMPAIGN_CONFIG')!='configs/scientific-campaign-logical-od-recovery.json':raise ValueError('Use the safe reboot-recovery launcher')
 if os.environ.get('PYTHONHASHSEED')!='101' or hash('Vehicles immutable startup identity')!=expected['startup_hash_101']:raise ValueError('Interpreter was not STARTED with the frozen PYTHONHASHSEED=101')
 ROOT.mkdir(exist_ok=True,parents=True)
 with file_lock(ROOT/'COORDINATOR.lock',native=True):
  frozen=read(ROOT/'FREEZE.json')
  for rel,digest in frozen['files'].items():
   if sha(CODE/rel)!=digest:raise ValueError('Frozen recovery source changed: '+rel)
  assert read(DOC/'VALIDATION.json')['complete'],'Atomic IO regression gate pending'
  # Fresh discovery, terminal checkpoints and exclusive native leases replace historical-PID admission.
  from campaign_guard import try_parent_lease
  lease=None
  while lease is None:
   try:lease,state=try_parent_lease(PARENTS)
   except Exception as error:state={'phase':'blocked_discovery','error':repr(error)}
   save(DOC/'COORDINATOR_STATUS.json',dict(state,pid=os.getpid(),time=now()))
   if lease is None:time.sleep(30)
  try:
   setup()
   if not read(ROOT/'INPUT_REGISTRY.json'):
    consolidate();verify_final();save(DOC/'COORDINATOR_STATUS.json',{'phase':'complete_without_new_work','pid':os.getpid(),'time':now()});return 0
   logs=ROOT/'logs';logs.mkdir(exist_ok=True)
   with (logs/'controller.stdout.log').open('a',encoding='utf-8') as stdout,(logs/'controller.stderr.log').open('a',encoding='utf-8') as stderr:
    child=subprocess.Popen([sys.executable,'-B','-u','-m','experiments.scientific_campaign','run'],cwd=CODE,env=os.environ.copy(),stdout=stdout,stderr=stderr)
    save(DOC/'COORDINATOR_STATUS.json',{'phase':'running_pending_only','pid':os.getpid(),'controller_pid':child.pid,'time':now()});rc=child.wait()
   consolidate();verify_final();save(DOC/'COORDINATOR_STATUS.json',{'phase':'finished','pid':os.getpid(),'controller_exit_code':rc,'time':now()});return rc
  finally:lease.close()
if __name__=='__main__':raise SystemExit(main())
