"""Focused atomic output regressions, including a real Windows sharing violation."""
import ctypes,errno,json,os,tempfile,threading,time,unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from src.arc_routing.atomic_io import atomic_write
from src.arc_routing.common import save
class AtomicTests(unittest.TestCase):
 def test_transient_replace_retries_and_unique_temporaries(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'state.json';p.write_text('{}');real=os.replace;seen=[]
   def replace(a,b):
    seen.append(str(a))
    if len(seen)<3:raise PermissionError(errno.EACCES,'temporary sharing failure')
    real(a,b)
   with patch('src.arc_routing.atomic_io.os.replace',side_effect=replace):atomic_write(p,lambda f:f.write('{"ok":true}'),delay=0)
   self.assertEqual(json.loads(p.read_text()),{'ok':True});self.assertEqual(len(seen),3);self.assertEqual(len(set(seen)),1);self.assertNotEqual(seen[0],str(p)+'.tmp');self.assertFalse(list(Path(d).glob('*.tmp')))
 def test_existing_destination_reuse_requires_identical_content(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'state.json';save(p,{'x':1})
   with patch('src.arc_routing.atomic_io.os.replace',side_effect=AssertionError('identical file must be verified and reused')):save(p,{'x':1})
   save(p,{'x':2});self.assertEqual(json.loads(p.read_text()),{'x':2})
 def test_persistent_failure_preserves_both_payloads(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'state.json';p.write_text('{"old":1}')
   with patch('src.arc_routing.atomic_io.os.replace',side_effect=PermissionError(errno.EACCES,'persistent')) as call:
    with self.assertRaises(PermissionError) as error:atomic_write(p,lambda f:f.write('{"new":2}'),attempts=3,delay=0)
   self.assertEqual(call.call_count,3);self.assertEqual(json.loads(p.read_text()),{'old':1});temps=list(Path(d).glob('*.tmp'));self.assertEqual(len(temps),1);self.assertEqual(json.loads(temps[0].read_text()),{'new':2});self.assertTrue(error.exception.__notes__)
 def test_non_transient_failure_not_hidden(self):
  with tempfile.TemporaryDirectory() as d:
   with patch('src.arc_routing.atomic_io.os.replace',side_effect=OSError(errno.ENOSPC,'disk full')) as call:
    with self.assertRaises(OSError):atomic_write(Path(d)/'x',lambda f:f.write('valid'),delay=0)
   self.assertEqual(call.call_count,1)
 def test_concurrent_same_audit_payload_has_no_temp_collision(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'audit.json';row={'code':'Ok','request':[1,2],'sha':'verified'}
   with ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(lambda _:save(p,row),range(16)))
   self.assertEqual(json.loads(p.read_text()),row);self.assertFalse(list(Path(d).glob('*.tmp')))
 def test_stream_and_csv_preserve_content(self):
  from src.arc_routing.result_stream import write_array
  from experiments.scientific_campaign import table
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);write_array(p/'rows.json',iter([{'x':1},{'x':2}]))
   self.assertEqual(json.loads((p/'rows.json').read_text()),[{'x':1},{'x':2}]);table(p/'rows.csv',[{'x':1}]);self.assertEqual((p/'rows.csv').read_text(encoding='utf-8-sig').strip(),'x\n1')
 @unittest.skipUnless(os.name=='nt','Windows sharing semantics')
 def test_real_windows_lock_is_retried_until_release(self):
  from ctypes import wintypes
  api=ctypes.windll.kernel32;api.CreateFileW.restype=wintypes.HANDLE
  api.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,wintypes.LPVOID,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE];api.CloseHandle.argtypes=[wintypes.HANDLE]
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'locked.json';p.write_text('{"old":1}')
   handle=api.CreateFileW(str(p),0x80000000,1,None,3,128,None)
   self.assertNotEqual(handle,ctypes.c_void_p(-1).value)
   def release():time.sleep(.12);api.CloseHandle(handle)
   thread=threading.Thread(target=release);thread.start()
   try:atomic_write(p,lambda f:f.write('{"new":2}'))
   finally:thread.join()
   self.assertEqual(json.loads(p.read_text()),{'new':2})

 def test_legacy_json_bytes_reused_without_replacement(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'legacy.json';row={'unicode':'?','number':1.234567890123}
   p.write_text(json.dumps(row,indent=2,allow_nan=False),encoding='utf-8');before=p.read_bytes()
   with patch('src.arc_routing.atomic_io.os.replace',side_effect=AssertionError('legacy identical content should be reused')):save(p,row)
   self.assertEqual(p.read_bytes(),before)
