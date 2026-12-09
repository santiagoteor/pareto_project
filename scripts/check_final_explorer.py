"""Compatibility entry point: use the single approved Research Explorer checks."""
from pathlib import Path
import subprocess,sys
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1]
 raise SystemExit(subprocess.call([sys.executable,'-B',str(root/'research-explorer/tests/browser_consolidation.py'),'--label','after'],cwd=root))
