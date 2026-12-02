"""Persistent sequential driver for the existing approved staged combined-H pilot."""
import os,sys,json,time,subprocess,datetime
from pathlib import Path
from bootstrap import PROJECT,CODE,activate
activate()
from portable_runtime import file_lock,available_memory
from src.arc_routing.common import save,read
RUN_ID='combined-pilot-20261202'

def main():
 out=PROJECT/'outputs/arc/combined-pilot'/RUN_ID;out.mkdir(parents=True,exist_ok=True);logs=out/'logs';logs.mkdir(exist_ok=True)
 cfg=CODE/'configs/combined-rates-pilot.json';state={'run_id':RUN_ID,'pid':os.getpid(),'runtime':str(CODE),'config':str(cfg),'stages':[],'status':'running'}
 def record(**kw):
  state.update(kw,updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());save(out/'DRIVER.json',state)
 with file_lock(out/'DRIVER.lock',native=True):
  record()
  for stage in ['preflight','smoke','n8','n20']:
   if stage=='smoke' and (out/'SMOKE.json').exists() and read(out/'SMOKE.json').get('complete'):
    state['stages'].append({'stage':stage,'status':'previously_complete'});record();continue
   if stage=='n20' and not list((out/'N8').glob('*/*/COMPLETE.json')):
    record(status='blocked_no_successful_n8');return 2
   while available_memory()<256*1024**2:record(status='waiting_temporary_critical_memory');time.sleep(30)
   cmd=[sys.executable,'-B','-u','-m','experiments.combined_rates_pilot','--config',str(cfg),'--stage',stage,'--run-id',RUN_ID]
   with (logs/(stage+'.log')).open('a',encoding='utf-8') as log:
    log.write('\nSTAGE '+stage+' '+datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n');log.flush()
    child=subprocess.Popen(cmd,cwd=CODE,env=dict(os.environ,PARETO_PROJECT_ROOT=str(PROJECT),PYTHONPATH=str(CODE),PYTHONDONTWRITEBYTECODE='1'),stdout=log,stderr=subprocess.STDOUT)
    record(status='running',current_stage=stage,worker_pid=child.pid,command=cmd);print(json.dumps(state),flush=True);code=child.wait()
   state['stages'].append({'stage':stage,'exit_code':code});record(worker_pid=None)
   if code and (stage in ('preflight','smoke') or code!=2):record(status='blocked',blocked_stage=stage);return code
   # N8 exit2 preserves independent valid cases; N20 itself enforces matching N8 completion.
  record(status='finished_with_blocked_cases' if any(s.get('exit_code') for s in state['stages']) else 'complete');return 0
if __name__=='__main__':raise SystemExit(main())
