"""Focused reboot, worker-gap, PID-reuse and exclusive-migration checks."""
import json,os,subprocess,sys,tempfile,time,unittest
from pathlib import Path
from bootstrap import activate
activate()
from campaign_guard import live_campaigns,try_parent_lease
class GuardTests(unittest.TestCase):
 def test_reboot_discovers_new_coordinator_family_without_historic_pids(self):
  rows=[{'ProcessId':22548,'ParentProcessId':13228,'CommandLine':'python docs\\others\\scientific-campaign-final\\dp-start-recovery\\wait_and_recover.py'}, {'ProcessId':22720,'ParentProcessId':22548,'CommandLine':'python -m experiments.scientific_campaign run'}, {'ProcessId':3248,'ParentProcessId':22720,'CommandLine':'python -m experiments.scientific_campaign run'}, {'ProcessId':9268,'ParentProcessId':3248,'CommandLine':'python -m experiments.scientific_campaign worker'}, {'ProcessId':25852,'ParentProcessId':9268,'CommandLine':'python worker.py'}]
  self.assertEqual({r['pid'] for r in live_campaigns(rows)}, {22548,22720,3248,9268,25852})
 def test_new_coordinator_blocks_worker_gap_without_reading_or_writing_artifacts(self):
  rows=[{'ProcessId':22548,'ParentProcessId':13228,'CommandLine':'python docs/others/scientific-campaign-final/dp-start-recovery/wait_and_recover.py'}]
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);lease,status=try_parent_lease([root],scan=lambda:rows)
   self.assertIsNone(lease);self.assertEqual(status['phase'],'waiting_live_campaigns');self.assertEqual(list(root.iterdir()),[])
 def test_reused_old_pid_is_not_campaign_identity(self):
  self.assertEqual(live_campaigns([{'ProcessId':24744,'ParentProcessId':0,'CommandLine':'python unrelated.py'}]),[])
 def test_orphan_worker_blocks(self):
  rows=[{'ProcessId':25852,'ParentProcessId':0,'CommandLine':'python -m experiments.scientific_campaign worker --case N50-B10-walking'}]
  self.assertEqual(live_campaigns(rows)[0]['pid'],25852)
 def test_stopped_but_unfinished_parent_does_not_authorize_migration(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'PROGRESS.json').write_text(json.dumps({'active':None,'completed':{}}));lease,status=try_parent_lease([root],scan=lambda:[])
   self.assertIsNone(lease);self.assertEqual(status['phase'],'waiting_terminal_checkpoints')
 def test_discovery_failure_is_not_empty_machine(self):
  def fail():raise RuntimeError('CIM failed')
  with self.assertRaises(RuntimeError):try_parent_lease([],scan=fail)
 def test_parent_reappearing_during_lease_check_is_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'PROGRESS.json').write_text(json.dumps({'status':'complete','active':None}));calls=iter([[],[{'ProcessId':123,'ParentProcessId':0,'CommandLine':'python -m experiments.scientific_campaign run'}]])
   lease,status=try_parent_lease([root],scan=lambda:next(calls));self.assertIsNone(lease);self.assertEqual(status['phase'],'parent_state_changed')
 def test_real_native_lock_prevents_concurrent_migration(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'PROGRESS.json').write_text(json.dumps({'status':'finished_with_blocked','active':None}));ready=root/'ready'
   code="from bootstrap import activate;activate();from portable_runtime import file_lock;from pathlib import Path;import time,sys;\nwith file_lock(Path(sys.argv[1])/'COORDINATOR.lock',native=True):\n Path(sys.argv[1]+'/ready').write_text('1');time.sleep(1.5)"
   child=subprocess.Popen([sys.executable,'-B','-c',code,str(root)])
   try:
    until=time.monotonic()+10
    while not ready.exists() and child.poll() is None and time.monotonic()<until:time.sleep(.02)
    self.assertTrue(ready.exists());lease,status=try_parent_lease([root],scan=lambda:[]);self.assertIsNone(lease);self.assertEqual(status['phase'],'waiting_parent_locks')
   finally:child.wait(timeout=15)
   lease,status=try_parent_lease([root],scan=lambda:[]);self.assertIsNotNone(lease);lease.close()

 def test_empty_process_inventory_is_not_proof_of_idle_machine(self):
  from unittest.mock import patch
  from types import SimpleNamespace
  from campaign_guard import discover_processes
  with patch('campaign_guard.subprocess.run',return_value=SimpleNamespace(stdout='[]')):
   with self.assertRaises(RuntimeError):discover_processes()
