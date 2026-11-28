"""Wait for the owned parent campaign, then run only its zero-OD supplemental cell."""
import argparse,ctypes,json,os,subprocess,time,hashlib
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--parent-pid',type=int,required=True);ap.add_argument('--resume');a=ap.parse_args();root=P/'research/runtime-snapshots/zero-od-v1';manifest=json.loads((root/'MANIFEST.json').read_text(encoding='utf-8'))
 for name,h in manifest['snapshot_sources'].items():
  assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,'Frozen supplement runtime changed: '+name
 proof=json.loads((P/'outputs/arc/zero-od/VALIDATION.json').read_text(encoding='utf-8'));assert proof['passed'];assert hashlib.sha256((P/'configs/arc-zero-od.json').read_bytes()).hexdigest()==proof['config_sha256']
 if a.parent_pid:
  k=ctypes.WinDLL('kernel32',use_last_error=True);k.OpenProcess.restype=ctypes.c_void_p;k.WaitForSingleObject.argtypes=[ctypes.c_void_p,ctypes.c_ulong];k.CloseHandle.argtypes=[ctypes.c_void_p]
  handle=k.OpenProcess(0x00100000,False,a.parent_pid)
  if handle:
   print('Waiting for parent PID',a.parent_pid,flush=True)
   try:
    while True:
     result=k.WaitForSingleObject(handle,30000)
     if result==0:break
     if result!=0x102:raise OSError('Cannot safely wait for parent campaign')
   finally:k.CloseHandle(handle)
  else:
   if ctypes.get_last_error()!=87:raise OSError('Cannot establish safe parent termination')
   print('Parent no longer running',flush=True)
 env=dict(os.environ,PARETO_PROJECT_ROOT=str(P),PYTHONPATH=str(root),PYTHONDONTWRITEBYTECODE='1')
 cmd=[str(P/'.venv/Scripts/python.exe'),'-B','-m','experiments.arc_campaign','--config','configs/arc-zero-od.json']
 if a.resume:cmd+=['--resume',a.resume]
 print('Starting standalone supplement with frozen runtime',root,flush=True)
 result=subprocess.run(cmd,cwd=root,env=env);raise SystemExit(result.returncode)
if __name__=='__main__':main()
