"""Independent local experimental deadline, stdlib-only; never touches scientific results."""
import argparse,ctypes,datetime,json,os,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/overnight-20261202';REG=OUT/'DEADLINE_REGISTRY.json'
START_CUTOFF=datetime.datetime.fromisoformat('2026-12-03T06:00:00+01:00').timestamp()
STOP_CUTOFF=datetime.datetime.fromisoformat('2026-12-03T06:30:00+01:00').timestamp()
def save(file,data):
 file.parent.mkdir(parents=True,exist_ok=True);tmp=file.with_suffix(file.suffix+'.tmp');tmp.write_text(json.dumps(data,indent=2),encoding='utf-8');tmp.replace(file)
def handle(pid,terminate=False):
 k=ctypes.windll.kernel32;k.OpenProcess.restype=ctypes.c_void_p;k.GetProcessTimes.argtypes=[ctypes.c_void_p,*([ctypes.c_void_p]*4)];k.CloseHandle.argtypes=[ctypes.c_void_p];k.TerminateProcess.argtypes=[ctypes.c_void_p,ctypes.c_uint];k.WaitForSingleObject.argtypes=[ctypes.c_void_p,ctypes.c_uint]
 h=k.OpenProcess(0x100000|0x1000|(1 if terminate else 0),False,pid)
 if not h:return None,None
 c=ctypes.c_ulonglong();e=ctypes.c_ulonglong();a=ctypes.c_ulonglong();b=ctypes.c_ulonglong()
 if not k.GetProcessTimes(h,ctypes.byref(c),ctypes.byref(e),ctypes.byref(a),ctypes.byref(b)):k.CloseHandle(h);return None,None
 return h,c.value
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--register',type=int);ap.add_argument('--legacy-stop-at-six',action='store_true');ap.add_argument('--name');ap.add_argument('--status-file');a=ap.parse_args();OUT.mkdir(exist_ok=True,parents=True)
 if a.register:
  h,created=handle(a.register)
  if not h:raise SystemExit('Process not alive; not registered')
  ctypes.windll.kernel32.CloseHandle(h);rows=json.loads(REG.read_text()) if REG.exists() else [];rows=[r for r in rows if r['pid']!=a.register];rows.append(dict(pid=a.register,created_ticks=created,name=a.name,status_file=a.status_file,stop_at=START_CUTOFF if a.legacy_stop_at_six else STOP_CUTOFF));save(REG,rows);print('Registered',a.register);return
 save(OUT/'DEADLINE_GUARD.json',dict(pid=os.getpid(),status='monitoring',no_new_jobs_after=START_CUTOFF,hard_stop=STOP_CUTOFF))
 while time.time()<STOP_CUTOFF+60:
  now=time.time()
  if now>=START_CUTOFF:save(OUT/'NO_NEW_EXPERIMENTS.json',dict(active=True,time=datetime.datetime.now().astimezone().isoformat()))
  rows=json.loads(REG.read_text()) if REG.exists() else []
  for row in rows:
   if now<row['stop_at']:continue
   h,created=handle(row['pid'],True)
   if not h:continue
   try:
    if created!=row['created_ticks']:continue
    if ctypes.windll.kernel32.WaitForSingleObject(h,0)!=258:continue
    receipt=dict(process=row,time=datetime.datetime.now().astimezone().isoformat(),action='deadline_stop_after_periodic_checkpoint; completed atomic outputs retained')
    if row.get('status_file') and Path(row['status_file']).exists():receipt['last_controller_state']=json.loads(Path(row['status_file']).read_text())
    save(OUT/f"DEADLINE_STOP_{row['pid']}.json",receipt);ctypes.windll.kernel32.TerminateProcess(h,130)
   finally:ctypes.windll.kernel32.CloseHandle(h)
  time.sleep(10)
 save(OUT/'DEADLINE_GUARD.json',dict(pid=os.getpid(),status='finished',time=datetime.datetime.now().astimezone().isoformat()))
if __name__=='__main__':main()
