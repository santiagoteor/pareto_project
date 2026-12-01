import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from bootstrap import PROJECT
from src.runtime.host_paths import glims_root,chrome_executable

class HostPathsTests(unittest.TestCase):
    def test_glims_config_relative_and_environment_override(self):
        with patch.dict(os.environ,{},clear=True):
            self.assertEqual(glims_root({'glims_root':'../../GLIMS'}),(PROJECT/'../../GLIMS').resolve())
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{'PARETO_GLIMS_ROOT':d}):
            self.assertEqual(glims_root({'glims_root':'ignored'}),Path(d).resolve())
    def test_browser_override_and_system_path(self):
        with tempfile.TemporaryDirectory() as d:
            browser=Path(d)/'browser';browser.write_bytes(b'')
            with patch.dict(os.environ,{'CHROME_EXECUTABLE':str(browser)}):self.assertEqual(chrome_executable(),str(browser))
        with patch.dict(os.environ,{},clear=True),patch('src.runtime.host_paths.shutil.which',return_value='/usr/bin/chromium'):
            self.assertEqual(chrome_executable(),'/usr/bin/chromium')
    def test_invalid_browser_override_fails_explicitly(self):
        with patch.dict(os.environ,{'CHROME_EXECUTABLE':'definitely-missing-browser'}),patch('src.runtime.host_paths.shutil.which',return_value=None):
            with self.assertRaises(FileNotFoundError):chrome_executable()

if __name__=='__main__':unittest.main()
