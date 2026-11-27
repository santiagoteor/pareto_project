"""Explicit provenance-to-runtime path mapping. No sealed record is rewritten."""
import contextlib,hashlib,json,os,sys
from pathlib import Path as NativePath
from bootstrap import DATA as _DATA,PROJECT as _PROJECT
EXPERIMENT=NativePath(_DATA)
RESEARCH=EXPERIMENT.parent
PROJECT=NativePath(_PROJECT).resolve()
PROJECTS=NativePath(os.environ.get('PROJECTS_ROOT',str(PROJECT.parents[1]))).resolve()
ORIGINAL='E:/UPV/Proyectos/Otros/ClaudeGPT/test/Scientific-Papers/Paper_Vehicles/03_methodology/chatgpt'
GLIMS=NativePath(os.environ.get('GLIMS_ROOT',str(PROJECTS/'GLIMS'))).resolve()
_snapshot_path=PROJECT/'research/dependencies/SNAPSHOT.json'
if _snapshot_path.exists():
 _snapshot=json.loads(_snapshot_path.read_text(encoding='utf-8'))
 def _dependency_matches(root):
  return all((root/name).is_file() and hashlib.sha256((root/name).read_bytes()).hexdigest()==h for name,h in _snapshot['files'].items())
 if not _dependency_matches(GLIMS):
  if os.environ.get('GLIMS_ROOT'):raise RuntimeError('Explicit GLIMS_ROOT differs from pinned scientific dependency; do not modify external GLIMS')
  _pinned=PROJECT/'research/dependencies/glims-legacy'
  if not _dependency_matches(_pinned):raise RuntimeError('Neither sibling GLIMS nor verified dependency snapshot matches')
  GLIMS=_pinned
os.environ.setdefault('GLIMS_ROOT',str(GLIMS))
os.environ['PYTHONPATH']=str(EXPERIMENT)+os.pathsep+os.environ.get('PYTHONPATH','')
MAPPINGS=[(ORIGINAL,RESEARCH),('E:/UPV/Proyectos/Vehicles/pareto_project',PROJECT),('E:/UPV/Proyectos/GLIMS',GLIMS),('E:/UPV/Proyectos/hybrid-lastmile-sim',PROJECTS/'hybrid-lastmile-sim')]
def relocate(value):
 text=os.fspath(value).replace('\\','/')
 if text.startswith('@data/'):return str(EXPERIMENT/text[6:])
 current=str(PROJECT).replace('\\','/')
 if text.casefold()==current.casefold() or text.casefold().startswith(current.casefold()+'/'):return text
 for old,new in MAPPINGS:
  if text.casefold()==old.casefold() or text.casefold().startswith(old.casefold()+'/'):
   return str(new)+text[len(old):]
 if os.name!='nt' and len(text)>2 and text[1:3]==':/':raise ValueError('Unmapped absolute provenance path: '+text)
 return text
class Path(type(NativePath())):
 def __new__(cls,*parts):return super().__new__(cls,*[relocate(p) for p in parts])
 def __init__(self,*parts):super().__init__(*[relocate(p) for p in parts])
 def __truediv__(self,key):return type(self)(str(self),key)
 def __rtruediv__(self,key):return type(self)(key,str(self))
EXPERIMENT=Path(EXPERIMENT);RESEARCH=Path(RESEARCH);PROJECT=Path(PROJECT);PROJECTS=Path(PROJECTS);GLIMS=Path(GLIMS)
class _Locks:
 LK_NBLCK=1;LK_UNLCK=2
 @staticmethod
 def locking(fd,mode,length):
  if os.name=='nt':
   import msvcrt
   return msvcrt.locking(fd,msvcrt.LK_UNLCK if mode==2 else msvcrt.LK_NBLCK,length)
  import fcntl
  return fcntl.lockf(fd,fcntl.LOCK_UN if mode==2 else fcntl.LOCK_EX|fcntl.LOCK_NB,length)
msvcrt=_Locks()
@contextlib.contextmanager
def file_lock(path,blocking=False,native=False):
 path=NativePath(path) if native else Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('a+b') as f:
  if f.tell()==0:f.write(b'0');f.flush()
  import time
  while True:
   f.seek(0)
   try:msvcrt.locking(f.fileno(),1,1);break
   except OSError:
    if not blocking:raise
    time.sleep(.1)
  try:yield
  finally:f.seek(0);msvcrt.locking(f.fileno(),2,1)
def read_receipt():return json.loads(((EXPERIMENT/'portability.json') if (EXPERIMENT/'portability.json').exists() else (RESEARCH/'migration/PORTABLE.json')).read_text(encoding='utf-8'))
def imported_physical_cache(barrio,mode):
 receipt=read_receipt()
 value=receipt.get('physical_cache_aliases',{}).get(barrio+'|'+mode)
 return Path(value) if value else None

def imported_campaign(a,sha):
 """IO-only migration receipt, not a fabricated match to the original source hash."""
 receipt=read_receipt();base=EXPERIMENT/'biobjective/runs/statistical-008'/receipt['origin_namespace']
 old=json.loads((base/'campaign.json').read_text(encoding='utf-8'))
 # Only the unchanged registered configuration may inherit completed scientific tasks.
 if sha(a.config)!=old['_configuration_file_sha256'] or a.effort!='standard':return None
 old['_legacy_sources']=old['_sources'];old['_scientific_sources']=old['_sources']
 old['_sources']={name:sha(EXPERIMENT/name) for name in old['_sources']}
 for name in ('portable_runtime.py','experiments/executor.py','experiments/batch_worker.py'):old['_sources'][name]=sha(EXPERIMENT/name)
 expected=receipt['portable_source_hashes']
 for name,h in old['_sources'].items():
  if expected.get(name)!=h:raise RuntimeError('Portable source changed since migration validation: '+name)
 old['_output']=str(base);old['_fitting_root']=str(Path(old['_fitting_root']))
 old['_migration_receipt_sha256']=sha(RESEARCH/'migration/PORTABLE.json')
 old['_execution_identity']=hashlib.sha256(json.dumps(dict(origin=old['_identity'],sources=old['_sources'],migration=old['_migration_receipt_sha256']),sort_keys=True).encode()).hexdigest()
 old['_portable']=True
 return old,base

def available_memory():
 if os.name=='nt':
  import ctypes
  class Status(ctypes.Structure):
   _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(x,ctypes.c_ulonglong) for x in ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]
  s=Status();s.length=ctypes.sizeof(s)
  if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):raise OSError('Memory status unavailable')
  return int(s.available)
 values={line.split(':')[0]:int(line.split()[1])*1024 for line in NativePath('/proc/meminfo').read_text().splitlines()}
 return values['MemAvailable']
def physical_cores():
 if os.name=='nt':
  import ctypes,struct
  size=ctypes.c_ulong();fn=ctypes.windll.kernel32.GetLogicalProcessorInformationEx
  fn(0,None,ctypes.byref(size));data=ctypes.create_string_buffer(size.value)
  if fn(0,data,ctypes.byref(size)):
   count=offset=0
   while offset<size.value:
    relationship,length=struct.unpack_from('<II',data.raw,offset)
    if not length:break
    count+=relationship==0;offset+=length
   if count:return count
 else:
  try:
   records=NativePath('/proc/cpuinfo').read_text().strip().split('\n\n');keys=set()
   for record in records:
    fields=dict(line.split(':',1) for line in record.splitlines() if ':' in line)
    clean={k.strip():v.strip() for k,v in fields.items()}
    if 'core id' in clean:keys.add((clean.get('physical id','0'),clean['core id']))
   if keys:return len(keys)
  except OSError:pass
 return max(1,(os.cpu_count() or 1)//2)
def worker_count(requested=0,per_worker_mb=3072,headroom_mb=1536):
 memory=max(0,available_memory()-headroom_mb*1024**2)
 safe=memory//(per_worker_mb*1024**2);physical=physical_cores()
 load_cap=physical
 if hasattr(os,'getloadavg'):
  load_cap=max(0,int(physical-os.getloadavg()[0]))
 return max(0,min(requested or physical,physical,safe,load_cap))


def execution_authorized():
 import socket
 p=RESEARCH/'migration/OWNERSHIP.json'
 if not p.exists():return (EXPERIMENT/'RESOURCE_MANIFEST.json').exists()
 d=json.loads(p.read_text())
 return bool(d.get('source_quiescent_verified')) and d.get('owner_host')==socket.gethostname()


def process_descendants(pid):
 if os.name!='nt':return [pid]
 import ctypes
 from ctypes import wintypes
 class Entry(ctypes.Structure):
  _fields_=[('size',wintypes.DWORD),('usage',wintypes.DWORD),('pid',wintypes.DWORD),('heap',ctypes.c_size_t),('module',wintypes.DWORD),('threads',wintypes.DWORD),('parent',wintypes.DWORD),('priority',wintypes.LONG),('flags',wintypes.DWORD),('name',wintypes.WCHAR*260)]
 dll=ctypes.WinDLL('kernel32',use_last_error=True);dll.CreateToolhelp32Snapshot.argtypes=[wintypes.DWORD,wintypes.DWORD];dll.CreateToolhelp32Snapshot.restype=wintypes.HANDLE
 handle=dll.CreateToolhelp32Snapshot(2,0)
 if handle==ctypes.c_void_p(-1).value:raise OSError('Cannot enumerate worker descendants')
 pairs=[];entry=Entry();entry.size=ctypes.sizeof(entry)
 dll.Process32FirstW.argtypes=[wintypes.HANDLE,ctypes.POINTER(Entry)];dll.Process32NextW.argtypes=dll.Process32FirstW.argtypes;dll.CloseHandle.argtypes=[wintypes.HANDLE]
 try:
  ok=dll.Process32FirstW(handle,ctypes.byref(entry))
  while ok:pairs.append((int(entry.pid),int(entry.parent)));ok=dll.Process32NextW(handle,ctypes.byref(entry))
 finally:dll.CloseHandle(handle)
 result={pid}
 while True:
  new={p for p,parent in pairs if parent in result}
  if new<=result:break
  result|=new
 return sorted(result)

def process_tree_memory(child):
 if os.name!='nt':
  try:return int((NativePath('/proc')/str(child.pid)/'statm').read_text().split()[1])*os.sysconf('SC_PAGE_SIZE')
  except (OSError,ValueError):return None
 import ctypes
 from ctypes import wintypes
 class Memory(ctypes.Structure):
  _fields_=[('cb',wintypes.DWORD),('faults',wintypes.DWORD)]+[(n,ctypes.c_size_t) for n in ('peak','working','q1','q2','q3','q4','page','peakpage')]
 dll=ctypes.WinDLL('kernel32',use_last_error=True);dll.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];dll.OpenProcess.restype=wintypes.HANDLE;dll.CloseHandle.argtypes=[wintypes.HANDLE]
 op=ctypes.WinDLL('psapi').GetProcessMemoryInfo;op.argtypes=[wintypes.HANDLE,ctypes.POINTER(Memory),wintypes.DWORD]
 total=0
 for pid in process_descendants(child.pid):
  handle=dll.OpenProcess(0x410,False,pid)
  if not handle:
   if pid==child.pid and child.poll() is None:return None
   continue
  try:
   data=Memory();data.cb=ctypes.sizeof(data)
   if not op(handle,ctypes.byref(data),data.cb):return None
   total+=int(data.working)
  finally:dll.CloseHandle(handle)
 return total

def terminate_owned_worker(child):
 if child.poll() is not None:return
 if os.name=='nt':
  import subprocess
  result=subprocess.run(['taskkill','/PID',str(child.pid),'/T','/F'],capture_output=True)
  if result.returncode and child.poll() is None:raise RuntimeError('Cannot stop owned worker tree')
 else:
  import signal
  os.killpg(child.pid,signal.SIGTERM)
 child.wait()


def compatible_fitting(c,sha):
 receipt=read_receipt();base=EXPERIMENT/'biobjective/runs/statistical-008'/receipt['origin_namespace'];old=json.loads((base/'campaign.json').read_text())
 if any(c.get(k)!=old.get(k) for k in ('validation','quadrature_relative_tolerance','_runtime')):return None
 for name,h in receipt['portable_source_hashes'].items():
  if sha(EXPERIMENT/name)!=h:return None
 return dict(root=str(Path(old['_fitting_root'])),scientific_sources=old['_sources'],origin=old['_identity'])


def scientific_mapper_sha(path):
 p=Path(path);name=('src/'+p.name) if p.is_relative_to(NativePath(__file__).resolve().parents[1]/'spatial') else p.relative_to(EXPERIMENT).as_posix();receipt=read_receipt()
 proof=receipt['namespace_ast_equivalence'].get(name)
 actual=hashlib.sha256(p.read_bytes()).hexdigest()
 if not proof or actual!=proof['portable_sha256']:raise RuntimeError('Namespace compatibility proof missing or changed: '+name)
 # Historical scientific-code identity, explicitly distinct from current runtime-file SHA.
 return proof['original_sha256']
