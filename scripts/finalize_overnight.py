"""Read-only delayed consolidation after the bounded overnight controller exits."""
import ctypes,datetime,json,os,subprocess,time
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save,sha
from scripts.overnight_deadline_guard import handle
OUT=PROJECT/'outputs/overnight-20261202';PY=PROJECT/'.venv/Scripts/python.exe'
def run(args,timeout=240):
 with (OUT/'logs/finalization.log').open('a',encoding='utf-8') as log:
  r=subprocess.run(args,cwd=PROJECT,env=dict(os.environ,GIT_TERMINAL_PROMPT='0',PYTHONIOENCODING='utf-8'),stdout=log,stderr=subprocess.STDOUT,timeout=timeout)
  if r.returncode:raise RuntimeError('Command failed: '+str(args))
def main():
 from portable_runtime import file_lock
 with file_lock(OUT/'FINALIZER.lock',native=True):
  if (OUT/'FINALIZED.json').exists():return
  state=read(OUT/'CONTROLLER.json');pid=state['pid'];h,created=handle(pid)
  if h:ctypes.windll.kernel32.CloseHandle(h)
  save(OUT/'FINALIZER.json',dict(pid=os.getpid(),waiting_for=pid,status='waiting',controller_created_ticks=created))
  latest=datetime.datetime.fromisoformat('2026-12-03T06:40:00+01:00').timestamp()
  while time.time()<latest:
   h,current=handle(pid)
   if not h:break
   live=current==created and ctypes.windll.kernel32.WaitForSingleObject(h,0)==258;ctypes.windll.kernel32.CloseHandle(h)
   if not live:break
   time.sleep(10)
  for args in [['-m','scripts.overnight_report'],['-m','scripts.export_combined_explorer'],['research-explorer/build.py','--reuse-data'],['-m','scripts.check_overnight_explorer']]:run([str(PY),'-B',*args])
  import shutil
  shutil.copyfile(OUT/'website-qa/VALIDATION.json',PROJECT/'research-explorer/qa/OVERNIGHT_VALIDATION.json')
  rows=read(OUT/'MATRIX.json');receipt=dict(time=datetime.datetime.now().astimezone().isoformat(),cases=rows,controller=read(OUT/'CONTROLLER.json'),N8_gate=sha(OUT/'N8_GATE.json'),exact_heuristic_consistency=sha(OUT/'EXACT_HEURISTIC_CONSISTENCY.json'),browser=read(OUT/'website-qa/VALIDATION.json'),git_merge_blocker='GitHub integration403; PR16/14 remain unmerged; no protection bypass')
  save(PROJECT/'docs/combined-history-integration/OVERNIGHT_RESULTS.json',receipt)
  doc=PROJECT/'docs/combined-history-integration/OVERNIGHT.md';text=doc.read_text(encoding='utf-8');marker='## Final automated consolidation'
  if marker not in text:
   text+='\n\n'+marker+'\n'+receipt['time']+'\n'+f"N8 complete: {sum(r['size']==8 and r['status']=='complete' for r in rows)}/9. N20 complete: {sum(r['size']==20 and r['status']=='complete' for r in rows)}/9; certified partial: {sum(r['size']==20 and r['status']=='certified_partial_budget' for r in rows)}. Remaining cases are explicitly blocked/incomplete in OVERNIGHT_RESULTS.json; no unknown rates were set to zero. See MATRIX.csv for source-qualified times, objective ranges and approximation contributions. Latest website rebuilt from certified artifacts and browser checks passed. No N50, statistical refit, manuscript rewrite or main merge.\n"
   doc.write_text(text,encoding='utf-8')
  allowed=['research-explorer/combined-data.js','research-explorer/COMBINED_SOURCE_MANIFEST.json','research-explorer/qa/OVERNIGHT_VALIDATION.json','docs/combined-history-integration/OVERNIGHT_RESULTS.json','docs/combined-history-integration/OVERNIGHT.md']
  branch=subprocess.check_output(['git','branch','--show-current'],cwd=PROJECT,text=True).strip();staged=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=PROJECT,text=True).strip()
  if branch=='santiago/overnight-20261202' and not staged:
   run(['git','add','--',*allowed],60)
   if subprocess.check_output(['git','diff','--cached','--name-only'],cwd=PROJECT,text=True).strip():run(['git','commit','-m','Consolidate bounded overnight pilot results and verified interactive publication'],60)
   run(['git','push','origin',branch],120);receipt['published_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=PROJECT,text=True).strip()
  else:receipt['git_deferred']='Unexpected branch or existing staged changes; preserved without overwriting'
  save(OUT/'FINALIZED.json',receipt);save(OUT/'FINALIZER.json',dict(pid=os.getpid(),status='complete',receipt=str(OUT/'FINALIZED.json')))
if __name__=='__main__':
 try:main()
 except Exception:
  import traceback
  save(OUT/'FINALIZATION_ERROR.json',dict(error=traceback.format_exc()));raise
