"""Canonical scientific execution: one run identity, reusable input caches, no old optimization import."""
import argparse,csv,copy,hashlib,importlib.metadata,json,os,re,shutil,sys,time,zipfile
from datetime import datetime,timezone
from pathlib import Path
from bootstrap import PROJECT,DATA,CODE
from experiments.configuration import resolve
from experiments.run import atomic,sealed,sha,worker_memory_bytes
from portable_runtime import file_lock,execution_authorized
from instances import save_instances

class Tee:
 def __init__(self,*files):self.files=files
 def write(self,text):
  for f in self.files:f.write(text);f.flush()
 def flush(self):
  for f in self.files:f.flush()

def sources():
 files=[CODE/'run.py',CODE/'bootstrap.py']+sorted((CODE/'src').rglob('*.py'))+sorted((CODE/'experiments').glob('*.py'))
 return {str(p.relative_to(CODE)).replace('\\','/'):sha(p) for p in files}

def index(out,cfg,status):
 path=PROJECT/'outputs/index.csv';fields=['run_id','size','neighborhoods','algorithms','status','output','updated_utc']
 with file_lock(PROJECT/'outputs/index.lock'):
  rows=list(csv.DictReader(path.open(encoding='utf-8'))) if path.exists() else []
  rows=[r for r in rows if r['run_id']!=out.name];rows.append(dict(run_id=out.name,size=cfg['size'],neighborhoods=','.join(cfg['neighborhoods']),algorithms='br-ils'+('-nsga2' if cfg['algorithms']['nsga2'] else ''),status=status,output=str(out),updated_utc=datetime.now(timezone.utc).isoformat()))
  temp=path.with_suffix('.csv.tmp')
  with temp.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
  os.replace(temp,path)

def signature(cfg):
 value={k:v for k,v in cfg.items() if k not in ('execution','notifications')}
 return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()

def select_output(a,cfg):
 root=PROJECT/'outputs'/f"N{cfg['size']}";sig=signature(cfg)
 if a.run_id:
  if not re.fullmatch(r'[A-Za-z0-9_.-]+',a.run_id) or a.run_id in ('.','..'):raise ValueError('Unsafe run identifier')
  out=root/a.run_id
  if a.command=='run' and out.exists():raise ValueError('Run already exists; use resume --run-id')
  if a.command!='run' and not out.exists():raise ValueError('Unknown run identifier')
  return out
 matches=[]
 if root.exists():
  for p in root.glob('*/metadata.json'):
   if json.loads(p.read_text(encoding='utf-8-sig')).get('configuration_signature')==sig:matches.append(p.parent)
 if a.command=='run':
  stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');return root/(stamp+'_'+'-'.join(cfg['neighborhoods'])+'_'+('br-ils-nsga2' if cfg['algorithms']['nsga2'] else 'br-ils'))
 if len(matches)>1:raise ValueError('Several matching runs; select --run-id explicitly: '+', '.join(x.name for x in matches))
 if matches:return matches[0]
 if a.command=='status':raise ValueError('No matching run yet')
 # resume is also a simple first invocation.
 stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');return root/(stamp+'_'+'-'.join(cfg['neighborhoods'])+'_br-ils'+('-nsga2' if cfg['algorithms']['nsga2'] else ''))

def scientific_configuration(cfg,out,source):
 c=copy.deepcopy(cfg['scientific']);n=cfg['size'];c.update(campaign='root-scientific',sizes=[n],neighborhoods=cfg['neighborhoods'],modes=cfg['modes'],windows=cfg['historical_periods'],models=cfg['models'],_runtime={x:importlib.metadata.version(x) for x in ['numpy','scipy','shapely','pyproj','Pillow']},_sources=source,_output=str(out),_identity=signature(cfg),_execution_identity=signature(cfg),_exact_enabled=cfg['exact_enabled'],exact_threshold=cfg['algorithms']['exact_threshold'],_nsga2=cfg['nsga2'],_logging=cfg.get('logging',{}),_code_root=str(CODE),_cache_root=str(PROJECT/'cache/runs'/out.name))
 c['_inputs']={str(p.relative_to(PROJECT)).replace('\\','/'):sha(p) for p in [DATA/'biobjective/runs/extension-007/history/SUCCESS.json',DATA/'outputs/harmonized-history/support/units.geojson',DATA/'outputs/harmonized-history/support/axes.geojson',(PROJECT/'research/dependencies/SNAPSHOT.json' if (PROJECT/'research/dependencies/SNAPSHOT.json').exists() else PROJECT/'resources/glims-dependency.json')]}
 proof=dict(validation=c['validation'],quadrature=c['quadrature_relative_tolerance'],runtime=c['_runtime'],model_source=sha(CODE/'src/science/historical_models.py'),validation_source=sha(CODE/'src/science/statistical_validation.py'))
 fitkey=hashlib.sha256(json.dumps(proof,sort_keys=True).encode()).hexdigest()[:16];c['_fitting_root']=str(PROJECT/'cache/fitting'/fitkey)
 return c

def adopt_fitting(c):
 if not (DATA/'biobjective/runs/statistical-008/642d24fd5d19a24a/campaign.json').exists():return
 # Adopt only verified precomputed model fitting; never optimization jobs.
 origin=json.loads((DATA/'biobjective/runs/statistical-008/642d24fd5d19a24a/campaign.json').read_text(encoding='utf-8-sig'));default=json.loads((DATA/'experiments/configs/statistical-008.json').read_text(encoding='utf-8-sig'))
 if c['validation']!=default['validation'] or c['quadrature_relative_tolerance']!=default['quadrature_relative_tolerance'] or c['_runtime']!=origin['_runtime']:return
 for name in ('historical_models.py','statistical_validation.py'):
  if sha(PROJECT/'src/science'/name)!=sha(DATA/'biobjective'/name):return
 from portable_runtime import Path as RecordedPath
 old=RecordedPath(origin['_fitting_root']);target=Path(c['_fitting_root']);target.mkdir(parents=True,exist_ok=True)
 with file_lock(target/'adoption.lock'):
  records=[]
  for w in c['windows']:
   for model in c['models']:
    for mode in c['modes']:
     label=f'{w}-{model}-{mode}';src=old/label;dest=target/label
     if dest.exists():continue
     if sealed(src):shutil.copytree(src,dest);records.append(dict(label=label,source=str(src),seal_sha256=sha(src/'SUCCESS.json')))
  if records:atomic(target/'ADOPTION.json',dict(kind='Validated fitting/data cache only',optimization_imported=False,entries=records))

def plan(c,cfg,out):
 tasks=[];n=cfg['size'];config=out/'scientific.json'
 def add(stage,label,folder,**kw):
  argv=['nsga_worker.py' if stage=='nsga2' else 'statistical_campaign.py','--config',str(config),'--stage',stage,'--folder',str(folder)]
  for k,v in kw.items():argv.extend(['--'+k,str(v)])
  tasks.append((stage+'-'+label,folder,argv))
 add('population','summary',out/'analysis/population/summary')
 for w in c['windows']:
  for model in c['models']:
   for mode in c['modes']:add('fitting',f'{w}-{model}-{mode}',Path(c['_fitting_root'])/f'{w}-{model}-{mode}',window=w,model=model,mode=mode)
 for stage in ['optimization','nsga2','robustness']:
  if stage in ('optimization','robustness') and not cfg['algorithms']['br_ils']:continue
  if stage=='nsga2' and not cfg['algorithms']['nsga2']:continue
  for b in c['neighborhoods']:
   for mode in c['modes']:
    base=out/'neighborhoods'/b/'modes'/mode
    for w in c['windows']:
     for model in c['models']:
      if model=='nkde':continue
      label=f'{w}-{model}-N{n}-{b}-{mode}';add(stage,label,base/stage/label,size=n,neighborhood=b,mode=mode,window=w,model=model)
 if cfg['algorithms']['br_ils']:
  for b in c['neighborhoods']:
   for mode in c['modes']:
    base=out/'neighborhoods'/b/'modes'/mode
    for stage in ['catalogue-plan','reporting']:add(stage,f'{b}-{mode}',base/stage/'summary',neighborhood=b,mode=mode)
 return tasks

def reconcile(out,tasks,status):
 p=out/'execution/checkpoint.json';state=json.loads(p.read_text(encoding='utf-8-sig')) if p.exists() else {};done=[];pending=[]
 for name,folder,_ in tasks:(done if sealed(folder) else pending).append(name)
 state.update(status=status,completed=done,pending=pending,output=str(out));atomic(p,state)
 atomic(out/'progress.json',dict(status=status,completed=len(done),pending=len(pending),checkpoint=str(p)))
 return state

def main():
 p=argparse.ArgumentParser();p.add_argument('command',choices=['run','resume','status']);p.add_argument('--size',type=int);p.add_argument('--config',type=Path);p.add_argument('--run-id');p.add_argument('--nsga2',action='store_true');p.add_argument('--no-exact',action='store_true');p.add_argument('--workers',choices=['auto','1','2','3','4','6','8']);p.add_argument('--email',action='store_true');p.add_argument('--prompt-password',action='store_true');p.add_argument('--compare-run',type=Path);p.add_argument('--validate-consecutive',action='store_true',help=argparse.SUPPRESS);p.add_argument('--max-tasks',type=int,help=argparse.SUPPRESS);p.add_argument('--stop-file',type=Path,help=argparse.SUPPRESS);a=p.parse_args()
 cfg=resolve(a.config,a.size,a.nsga2,a.no_exact)
 if a.compare_run and a.nsga2:cfg['algorithms']['br_ils']=False
 if a.workers:cfg['execution']['workers']=a.workers
 if a.email:cfg['notifications']['enabled']=True
 if a.prompt_password:cfg['notifications']['prompt_password']=True
 if a.max_tasks is not None and a.max_tasks<1:p.error('Positive max-tasks required')
 out=select_output(a,cfg);print('Output directory:',out.resolve(),flush=True)
 if a.command=='status':
  cp=out/'execution/checkpoint.json';print(cp.read_text(encoding='utf-8-sig') if cp.exists() else 'Prepared; no tasks started');return 0
 if not execution_authorized():raise RuntimeError('This host is not the authorized project owner')
 source=sources();registry=json.loads((CODE/'configs/EXECUTION_INTEGRITY.json').read_text(encoding='utf-8-sig'))
 if source!=registry['sources']:raise RuntimeError('Canonical code differs from execution integrity manifest; review intentional changes before updating')
 with file_lock(PROJECT/'cache/controllers'/(out.name+'.lock')):
  if out.exists() and (out/'metadata.json').exists():
   metadata=json.loads((out/'metadata.json').read_text(encoding='utf-8-sig'))
   if metadata['configuration_signature']!=signature(cfg):raise RuntimeError('Configuration differs; use the original configuration or a new run')
   if metadata['sources']!=source:raise RuntimeError('Implementation changed; existing run remains frozen')
   cp=out/'execution/checkpoint.json'
   if cp.exists() and json.loads(cp.read_text(encoding='utf-8-sig')).get('status')=='Completed':print('Already completed; left unchanged:',out.resolve());return 0
  out.mkdir(parents=True,exist_ok=True);(out/'logs').mkdir(exist_ok=True);(out/'execution').mkdir(exist_ok=True)
  if not (out/'metadata.json').exists():
   atomic(out/'resolved.json',cfg);atomic(out/'metadata.json',dict(configuration_signature=signature(cfg),sources=source,created_utc=datetime.now(timezone.utc).isoformat(),input_data='Validated historical research evidence, read only',old_optimization_results_imported=False,old_checkpoints_imported=False))
   with zipfile.ZipFile(out/'SOURCE.zip','w',zipfile.ZIP_DEFLATED) as z:
    for rel in source:z.write(CODE/rel,rel)
    z.write(out/'resolved.json','resolved.json')
  instances=save_instances(cfg,out);c=scientific_configuration(cfg,out,source)
  physicalkey=hashlib.sha256(json.dumps({b:{k:v for k,v in r.items() if k not in ('file','source')} for b,r in instances.items()},sort_keys=True).encode()).hexdigest()[:16];c['_case_root']=str(PROJECT/'cache/physical'/physicalkey)
  frozen=out/'scientific.json'
  if frozen.exists() and json.loads(frozen.read_text(encoding='utf-8-sig'))!=c:raise RuntimeError('Frozen scientific run configuration changed')
  if not frozen.exists():atomic(frozen,c)
  adopt_fitting(c)
  from domain_preparation import prepare
  with file_lock(Path(c['_case_root']).parent/(physicalkey+'.lock')):prepare(cfg,instances,Path(c['_case_root']))
  tasks=plan(c,cfg,out);atomic(out/'tasks.json',[dict(id=i,folder=str(f),args=v) for i,f,v in tasks])
  chosen=tasks
  if a.validate_consecutive:
   chosen=[t for t in tasks if t[0].startswith('optimization-') and f"-observed-N{cfg['size']}-B10-driving" in t[0]]
   if len(chosen)!=2:raise RuntimeError('Validation requires default N8/B10/driving and both historical windows')
  elif a.max_tasks:chosen=[t for t in tasks if not sealed(t[1])][:a.max_tasks]
  a.config=out/'resolved.json'
  for k,v in cfg['execution'].items():setattr(a,k,v)
  for k in ['stage','size','neighborhood','mode','window','model']:setattr(a,k,None)
  if a.compare_run:
   if not cfg['algorithms']['nsga2']:raise ValueError('--compare-run requires --nsga2')
   other=json.loads((a.compare_run/'resolved.json').read_text(encoding='utf-8-sig'));x=copy.deepcopy(cfg);y=copy.deepcopy(other)
   for v in [x,y]:v['algorithms']['nsga2']=False;v['algorithms']['br_ils']=True
   if signature(x)!=signature(y):raise RuntimeError('Comparison run has incompatible instances/methodology/budgets')
   previous=json.loads((a.compare_run/'instances/manifest.json').read_text(encoding='utf-8-sig'))
   if {b:r['sha256'] for b,r in previous.items()}!={b:r['sha256'] for b,r in instances.items()}:raise RuntimeError('Comparison instance hashes differ')
   atomic(out/'comparison_input.json',dict(source=str(a.compare_run.resolve()),mode='Read-only comparison; no optimization/checkpoint import'))
  index(out,cfg,'Running');reconcile(out,tasks,'Running')
  from experiments.executor import run_pool
  from summaries import summarize
  from notification import FinalNotification
  import contextlib
  status='Interrupted';exitcode=0
  with (out/'logs/controller.log').open('a',encoding='utf-8') as log,contextlib.redirect_stdout(Tee(sys.stdout,log)):
   with FinalNotification(cfg['notifications']['enabled'],cfg['notifications']['prompt_password'],out) as mail:
    try:
     run_pool(c,a,chosen,out/'execution',CODE,atomic,sealed,worker_memory_bytes)
     check=reconcile(out,tasks,'Checking completion');status='Completed' if not check['pending'] else 'Paused at requested task boundary'
     if a.validate_consecutive:atomic(out/'CONSECUTIVE_VALIDATION.json',dict(tasks=[t[0] for t in chosen],passed=all(sealed(t[1]) for t in chosen),batches=check.get('batches',[])))
     mail.state=status
    except KeyboardInterrupt:status='Interrupted; resumable';mail.state='interrupted';exitcode=130
    finally:
     reconcile(out,tasks,status);summarize(out,cfg,tasks,status)
     if a.compare_run:
      from summaries import compare_saved
      compare_saved(out,a.compare_run)
     index(out,cfg,status);print('Output directory:',out.resolve(),flush=True)
  return exitcode
if __name__=='__main__':raise SystemExit(main())
