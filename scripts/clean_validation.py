"""Strict clean-checkout runner: deny reads from original data/code and native GLIMS."""
import os,sys,runpy
from pathlib import Path
P=Path(__file__).resolve().parents[1]
blocked=os.environ.get('PARETO_FORBIDDEN_ROOT','')
def audit(event,args):
 if event=='open' and args and isinstance(args[0],(str,bytes)):
  try:path=Path(os.fsdecode(args[0])).resolve()
  except (ValueError,OSError):return
  if blocked and path.is_relative_to(Path(blocked).resolve()) and not path.is_relative_to(P):raise PermissionError('Original project access blocked in clean validation')
sys.addaudithook(audit);sys.path.insert(0,str(P));sys.argv=[str(P/'run.py'),*sys.argv[1:]];runpy.run_path(str(P/'run.py'),run_name='__main__')
