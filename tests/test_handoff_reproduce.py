import tempfile,unittest,hashlib,sys
from pathlib import Path
from unittest.mock import patch
from scripts import handoff_reproduce
class TransferChecks(unittest.TestCase):
 def test_changed_archived_metadata_is_rejected(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'source.json';p.write_bytes(b'validated');h=hashlib.sha256(p.read_bytes()).hexdigest();self.assertEqual(handoff_reproduce.checked(Path(d),p.name,h),p);p.write_bytes(b'modified')
   with self.assertRaises(ValueError):handoff_reproduce.checked(Path(d),p.name,h)
 def test_official_analysis_cannot_be_overwritten(self):
  with patch.object(sys,'argv',['handoff_reproduce','--analysis',str(handoff_reproduce.R/'docs/scientific-final/analysis')]):
   with self.assertRaises(ValueError):handoff_reproduce.main()
if __name__=='__main__':unittest.main()
