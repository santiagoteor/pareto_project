"""Regeneration uses the canonical player; no scientific-data or browser work."""
import importlib.util,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from bootstrap import CODE

spec=importlib.util.spec_from_file_location('explorer_build',CODE/'research-explorer/build.py')
build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)

class ExplorerGenerationTests(unittest.TestCase):
    def test_in_place_preserves_manual_player_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);player=root/'route-explorer.js';content=b'// researcher-confirmed manual player\r\n'
            player.write_bytes(content)
            with patch.object(build,'HERE',root):build.copy_shared_runtime(root)
            self.assertEqual(player.read_bytes(),content)

    def test_export_replaces_stale_player_from_canonical_source(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);source=root/'source';target=root/'target';source.mkdir();target.mkdir()
            for name in build.SHARED_RUNTIME:(source/name).write_bytes(('canonical '+name+'\n').encode())
            (target/'route-explorer.js').write_bytes(b'obsolete exported player')
            with patch.object(build,'HERE',source):build.copy_shared_runtime(target)
            for name in build.SHARED_RUNTIME:self.assertEqual((target/name).read_bytes(),(source/name).read_bytes())

if __name__=='__main__':unittest.main()
