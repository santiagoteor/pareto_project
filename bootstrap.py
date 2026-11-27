"""Activate canonical root code only. Historical research is read-only input."""
import sys,os
from pathlib import Path
CODE=Path(__file__).resolve().parent
PROJECT=Path(os.environ.get('PARETO_PROJECT_ROOT',str(CODE))).resolve()
DATA=PROJECT/'resources/data' if (PROJECT/'resources/data').exists() else PROJECT/'research/experiment'
def activate():
 if os.environ.get('PARETO_FORBIDDEN_ROOT') and not getattr(activate,'guard_installed',False):
  import json
  roots=[os.environ['PARETO_FORBIDDEN_ROOT']]+json.loads(os.environ.get('PARETO_FORBIDDEN_ROOTS','[]'))
  def audit(event,args):
   if event=='open' and args and isinstance(args[0],(str,bytes)):
    try:p=Path(os.fsdecode(args[0])).resolve()
    except (OSError,ValueError):return
    if not p.is_relative_to(PROJECT) and any(p.is_relative_to(Path(root).resolve()) for root in roots):raise PermissionError('Original research/dependency access denied in clean worker')
  sys.addaudithook(audit);activate.guard_installed=True
 for d in reversed(['src/science','src/spatial','src/runtime','src/optimization','src/instances','src/reporting']):
  p=str(CODE/d)
  if p not in sys.path:sys.path.insert(0,p)
 return PROJECT
