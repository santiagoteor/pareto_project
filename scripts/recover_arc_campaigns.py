"""Resume only unfinished stages using explicitly amended frozen recovery sources."""
import os,subprocess,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def main():
 results=[]
 for label in ['parent','supplement']:
  meta=json.loads((P/f'outputs/arc/recovery-20261129/{label}.json').read_text());runtime=Path(meta['runtime']);env=dict(os.environ,PARETO_PROJECT_ROOT=str(P),PYTHONPATH=str(runtime),PYTHONDONTWRITEBYTECODE='1')
  print('Resuming',label,meta['run'],flush=True)
  result=subprocess.run([str(P/'.venv/Scripts/python.exe'),'-B','-m','experiments.arc_campaign','--config',meta['config'],'--resume',meta['run']],cwd=runtime,env=env)
  results.append({'campaign':label,'exit_code':result.returncode})
  (P/'outputs/arc/recovery-20261129/STATUS.json').write_text(json.dumps(results,indent=2))
 subprocess.run([str(P/'.venv/Scripts/python.exe'),'-B','scripts/finalize_arc_reports.py'],cwd=P)
if __name__=='__main__':main()
