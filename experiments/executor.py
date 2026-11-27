"""Resource-aware concurrency helper for experiments.run; no scientific planning."""
import concurrent.futures,json,os,subprocess,sys,time,uuid
from pathlib import Path

def admit_resources(a,c):
 # Reservations control parallelism only; run_pool waits under critical pressure.
 return

def run_pool(c,a,tasks,state_dir,root,atomic,sealed,memory_fn):
 from portable_runtime import worker_count,available_memory,terminate_owned_worker
 n_request=0 if a.workers=='auto' else int(a.workers)
 memory_mb=a.memory_mb or c['maximum_worker_memory_mb']
 state=dict(campaign=c['_identity'],execution_identity=c.get('_execution_identity'),selection={k:getattr(a,k) for k in ('stage','size','neighborhood','mode','window','model')},status='Running',completed=[],pending=[i for i,_,_ in tasks],failed=[],batches=[],resources=dict(requested=a.workers,per_worker_mb=memory_mb,headroom_mb=a.headroom_mb))
 # Retain this run's performance journal when reconstructing work from seals.
 previous=state_dir/'checkpoint.json'
 if previous.exists():
  old=json.loads(previous.read_text(encoding='utf-8-sig'))
  if old.get('campaign')==c['_identity']:state['batches']=old.get('batches',[])
 # Preserve original configuration metadata used by the established resume path.
 import hashlib
 state['configuration_sha256']=hashlib.sha256(Path(a.config).read_bytes()).hexdigest()
 state_dir.mkdir(exist_ok=True);atomic(state_dir/'checkpoint.json',state)
 stages={}
 for task in tasks:
  args=task[2];stage=args[args.index('--stage')+1];stages.setdefault(stage,[]).append(task)
 try:
  for stage,items in stages.items():
   ready=[]
   for i,out,args in items:
    if sealed(out):state['completed'].append(i);state['pending'].remove(i)
    else:ready.append((i,out,args))
   atomic(state_dir/'checkpoint.json',state)
   groups={}
   for i,out,args in ready:
    if stage in ('optimization','robustness'):
     key=tuple(args[args.index('--'+flag)+1] for flag in ('size','neighborhood','mode'))
    else:key=(i,)
    groups.setdefault(key,[]).append(dict(id=i,out=str(out),args=args))
   queue=[jobs[i:i+a.batch_size] for jobs in groups.values() for i in range(0,len(jobs),a.batch_size)];running={}
   while queue or running:
    if getattr(a,'stop_file',None) and Path(a.stop_file).exists():raise KeyboardInterrupt('Controlled stop requested')
    available=available_memory()
    safe=worker_count(n_request,memory_mb,a.headroom_mb)
    current=[(memory_fn(info['child']) or memory_mb*1024**2) for info in running.values()]
    reserves=sum(max(0,memory_mb*1024**2-m) for m in current)
    free=available-a.headroom_mb*1024**2-reserves
    count_limit=n_request or max(1,(os.cpu_count() or 1)//2)
    # Under ordinary pressure run sequentially and let the OS page normally.
    # Under critical pressure defer NEW work; never kill a resident worker.
    critical=available<256*1024**2
    sequential=not running and not critical
    while queue and len(running)<count_limit and not critical and ((safe>0 and free>=memory_mb*1024**2) or sequential):
     jobs=queue.pop(0);tag=uuid.uuid4().hex[:12];spec=state_dir/(tag+'.tasks.json');progress=state_dir/(tag+'.progress.json');log=state_dir/(tag+'.log')
     atomic(spec,dict(tasks=jobs,progress=str(progress)))
     handle=log.open('a',encoding='utf-8');child=subprocess.Popen([sys.executable,'-B','-m','experiments.batch_worker','--spec',str(spec)],cwd=root,stdout=handle,stderr=subprocess.STDOUT,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(root),**{k:str(c['blas_threads']) for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS')}),start_new_session=os.name!='nt')
     running[child.pid]=dict(child=child,jobs=jobs,handle=handle,progress=progress,started=time.time(),peak=0,log=str(log));free-=memory_mb*1024**2;safe-=1
     sequential=False
     print('Started',stage,'batch',tag,'tasks',len(jobs),'workers',len(running),flush=True)
    if queue and not running:
     if state['status']!='Waiting for resources':
      state['status']='Waiting for resources';atomic(state_dir/'checkpoint.json',state)
      print('Critical memory pressure; waiting and retrying automatically.',flush=True)
     time.sleep(5);continue
    if state['status']!='Running':
     state['status']='Running';atomic(state_dir/'checkpoint.json',state)
    for pid,info in list(running.items()):
     child=info['child'];memory=memory_fn(child)
     if memory is not None:info['peak']=max(memory,info['peak'])
     progress=json.loads(info['progress'].read_text()) if info['progress'].exists() else {}
     task_started=progress.get('started',info['started'])
     if child.poll() is None:
      # RSS and elapsed time are monitored, not hard reservation/time limits.
      # Actual worker exceptions, failed seals and user interruption still stop safely.
      continue
     info['handle'].close()
     if child.returncode:raise RuntimeError('Batch worker failed; inspect '+info['log'])
     for job in info['jobs']:
      if not sealed(Path(job['out'])):raise RuntimeError('Returned task seal missing: '+job['id'])
      state['completed'].append(job['id']);state['pending'].remove(job['id'])
     state['batches'].append(dict(log=info['log'],seconds=time.time()-info['started'],peak_resident_bytes=info['peak'],tasks=len(info['jobs'])))
     del running[pid];atomic(state_dir/'checkpoint.json',state)
    time.sleep(.5)
  state['status']='Completed';atomic(state_dir/'checkpoint.json',state);print('Completed portable controller workflow.',flush=True);return 0
 except BaseException as e:
  for info in locals().get('running',{}).values():
   if info['child'].poll() is None:terminate_owned_worker(info['child'])
   state['batches'].append(dict(log=info['log'],seconds=time.time()-info['started'],peak_resident_bytes=info['peak'],tasks=len(info['jobs']),status='Interrupted' if isinstance(e,KeyboardInterrupt) else 'Failed'))
   info['handle'].close()
  if not isinstance(e,KeyboardInterrupt):state['failed'].append(repr(e))
  state['status']='Interrupted' if isinstance(e,KeyboardInterrupt) else 'Failed';atomic(state_dir/'checkpoint.json',state);raise
