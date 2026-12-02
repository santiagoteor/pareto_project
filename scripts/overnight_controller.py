"""Bounded overnight queue; immutable worker snapshots, independent deadlines."""
import ctypes,datetime,json,os,subprocess,sys,time,traceback
from pathlib import Path
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save,sha
from portable_runtime import process_descendants
PLAN=read(PROJECT/'configs/overnight-plan.json');OUT=PROJECT/'outputs/overnight-20261202';PY=PROJECT/'.venv/Scripts/python.exe';RUNTIME=PROJECT/PLAN['runtime']
CUTOFF=datetime.datetime.fromisoformat(PLAN['deadline_start']).timestamp();STOP=datetime.datetime.fromisoformat(PLAN['deadline_stop']).timestamp()
def available_mb():
 class M(ctypes.Structure):
  _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(s,ctypes.c_ulonglong) for s in ['total','available','page_total','page_available','virtual_total','virtual_available','extended']]
 m=M();m.length=ctypes.sizeof(m);ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m));return m.available/1048576

def refresh():
 for args in [['-m','scripts.overnight_report'],['-m','scripts.export_combined_explorer'],['research-explorer/build.py','--reuse-data']]:
  with (OUT/'logs/refresh.log').open('a',encoding='utf-8') as log:
   r=subprocess.run([str(PY),'-B',*args],cwd=PROJECT,env=os.environ,stdout=log,stderr=subprocess.STDOUT,timeout=240)
   if r.returncode:save(OUT/'REFRESH_ERROR.json',dict(command=args,code=r.returncode))

def main():
 OUT.mkdir(parents=True,exist_ok=True);(OUT/'logs').mkdir(exist_ok=True)
 if not read(OUT/'N8_GATE.json')['ready']:raise ValueError('N8 gate not sealed')
 manifest=read(RUNTIME/'SOURCES.json');sources=manifest.get('files',manifest.get('sources',manifest))
 if isinstance(sources,dict):
  for name,value in sources.items():
   if isinstance(value,str) and len(value)==64 and (RUNTIME/name).exists():assert sha(RUNTIME/name)==value, name
 statefile=OUT/'CONTROLLER.json'
 # A native file lock prevents duplicate supervisors across detached sessions.
 from portable_runtime import file_lock
 with file_lock(OUT/'CONTROLLER.lock',native=True):
  state=read(statefile) if statefile.exists() else dict(completed=[],failed=[],active=[])
  from scripts.overnight_deadline_guard import handle
  for prior in state.get('active',[]):
   h,_=handle(prior['launcher_pid'])
   if h:
    live=ctypes.windll.kernel32.WaitForSingleObject(h,0)==258;ctypes.windll.kernel32.CloseHandle(h)
    if live:raise RuntimeError('Existing worker still alive; do not duplicate it: '+str(prior))
  active=[];registered=set();queue=list(PLAN['queue'])
  for item in queue[:]:
   folder=PROJECT/'outputs/arc/combined-pilot'/PLAN['n20_run']/f"N20/{item['area']}/{item['mode']}"
   if (folder/'COMPLETE.json').exists() or (folder/'PARTIAL_CERTIFIED.json').exists() or any(x.get('case')==item for x in state['failed']):queue.remove(item)
  refresh()
  while queue or active:
   now=time.time();memory=available_mb()
   for job in active[:]:
    p=job['process'];desc=process_descendants(p.pid)
    for pid in [p.pid,*desc]:
     if pid in registered:continue
     result=subprocess.run([str(PY),'-B',str(PROJECT/'scripts/overnight_deadline_guard.py'),'--register',str(pid),'--name',job['name'],'--status-file',str(job['folder']/'WORKER.json')],cwd=PROJECT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
     if result.returncode==0:registered.add(pid)
    if p.poll() is not None:
     code=p.returncode;job['log'].close();active.remove(job);record=dict(case=job['case'],exit_code=code,output=str(job['folder']),finished=datetime.datetime.now().astimezone().isoformat())
     state['completed' if (job['folder']/'COMPLETE.json').exists() else 'failed'].append(record);refresh()
   if now>=STOP:break
   limit=PLAN['workers_max'] if memory>4000 else 1
   if queue and now<CUTOFF and len(active)<limit and memory>256:
    item=queue.pop(0);name=f"N20-{item['area']}-{item['mode']}";folder=PROJECT/'outputs/arc/combined-pilot'/PLAN['n20_run']/f"N20/{item['area']}/{item['mode']}"
    env=os.environ.copy();env.update(PARETO_PROJECT_ROOT=str(PROJECT),PYTHONPATH=str(RUNTIME),PYTHONIOENCODING='utf-8',TEMP=str(OUT/'tmp'),TMP=str(OUT/'tmp'));(OUT/'tmp').mkdir(exist_ok=True)
    log=(OUT/'logs'/f'{name}.log').open('a',encoding='utf-8')
    args=[str(PY),'-B','-u','-m','experiments.overnight_case','--size','20','--area',item['area'],'--mode',item['mode'],'--run-id',PLAN['n20_run'],'--instance',str(PROJECT/PLAN['n20_instances'][item['area']])]
    proc=subprocess.Popen(args,cwd=RUNTIME,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));active.append(dict(case=item,name=name,folder=folder,process=proc,log=log));print('Launched',name,proc.pid,flush=True)
   state.update(pid=os.getpid(),status='running' if active or (queue and now<CUTOFF) else 'finished',active=[dict(case=j['case'],launcher_pid=j['process'].pid,output=str(j['folder'])) for j in active],pending=queue,available_mb=round(memory),updated=datetime.datetime.now().astimezone().isoformat())
   save(statefile,state)
   if not active and now>=CUTOFF:break
   if not queue and not active:break
   time.sleep(10)
  state.update(status='deadline_reached' if time.time()>=CUTOFF else 'finished',active=[],pending=queue,finished=datetime.datetime.now().astimezone().isoformat());save(statefile,state);refresh()
  print('Overnight controller finalized; results preserved',flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  save(OUT/'CONTROLLER_ERROR.json',dict(error=traceback.format_exc()));raise
