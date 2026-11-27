"""Batch registered tasks for one physical domain; reuse geometry/data in memory.
No new science or search settings; called only by the existing controller.
"""
from bootstrap import activate
activate()
import argparse,json,os,sys,time
from pathlib import Path as NativePath
ROOT=NativePath(__file__).resolve().parents[1];
from experiments.run import atomic,sealed
import statistical_campaign

def main():
 p=argparse.ArgumentParser();p.add_argument('--spec',required=True);a=p.parse_args();spec=json.loads(NativePath(a.spec).read_text());progress=NativePath(spec['progress'])
 # Cached physical domains intentionally outlive one task. Their SQLite oracle
 # must close once at batch exit, not in each task's finally block.
 source=statistical_campaign.load_physical_case;owned={}
 def batch_case(*args,**kwargs):
  value=source(*args,**kwargs);oracle=value[0].oracle
  if id(oracle) not in owned:
   owned[id(oracle)]=(oracle,oracle.close);oracle.close=lambda:None
  return value
 statistical_campaign.load_physical_case=batch_case
 try:
  for task in spec['tasks']:
   started=time.time();cpu=time.process_time();atomic(progress,dict(task=task['id'],state='Running',started=started))
   # argv is precisely the original registered worker argument vector.
   sys.argv=[str(ROOT/'biobjective'/task['args'][0]),*task['args'][1:]]
   if task['args'][0]=='nsga_worker.py':
    import nsga_worker
    nsga_worker.main()
   else:statistical_campaign.main()
   if not sealed(NativePath(task['out'])):raise RuntimeError('Batch worker returned without seal')
   atomic(progress,dict(task=task['id'],state='Completed',started=started,seconds=time.time()-started,cpu_seconds=time.process_time()-cpu))
 finally:
  statistical_campaign.load_physical_case=source
  for oracle,close in owned.values():
   oracle.close=close;close()
 print('Registered physical-domain batch complete.',flush=True)
if __name__=='__main__':main()
