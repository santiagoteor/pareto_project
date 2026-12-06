"""Package derived scientific evidence without copying private inputs or SQLite."""
import argparse,hashlib,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if a.output.exists():raise FileExistsError('Never overwrite an existing distribution package')
 paths=[]
 for folder in ('docs/scientific-final','notebooks'):
  paths.extend(q for q in (ROOT/folder).rglob('*') if q.is_file() and '.ipynb_checkpoints' not in q.parts and q.name not in ('evidence.json','VECTORES_Y_TESTIGOS.csv'))
 paths.extend(ROOT/q for q in ('src/reporting/final_analysis.py','src/reporting/final_figures.py','src/reporting/final_extra_figures.py','bootstrap.py','run.py','requirements.txt','requirements-analysis.txt','scripts/validate_final_notebooks.py'))
 paths.extend(ROOT/'research-explorer/final'/(f'N{n}-B10-walking-101.js') for n in (8,20,50))
 paths.append(ROOT/'research-explorer/final/MANIFEST.json')
 a.output.parent.mkdir(parents=True,exist_ok=True)
 manifest={q.relative_to(ROOT).as_posix():hashlib.sha256(q.read_bytes()).hexdigest() for q in sorted(paths)}
 with zipfile.ZipFile(a.output,'x',compression=zipfile.ZIP_DEFLATED) as z:
  for q in sorted(paths):z.write(q,q.relative_to(ROOT).as_posix())
  z.writestr('DISTRIBUTION_MANIFEST.json',json.dumps(dict(files=manifest,scope='analysis and publication only; not a full campaign backup',external_backup=False),indent=2))
 print(json.dumps(dict(path=str(a.output.resolve()),sha256=hashlib.sha256(a.output.read_bytes()).hexdigest(),files=len(paths),external_backup=False)))
if __name__=='__main__':main()
