"""Run each scientific notebook in a new kernel; no optimization imports."""
import json,sys,os
from pathlib import Path
import nbformat
from nbclient import NotebookClient
ROOT=Path(__file__).resolve().parents[1]
results=[]
for p in sorted((ROOT/'notebooks').glob('*.ipynb')):
 nb=nbformat.read(p,as_version=4)
 # This script must run with the isolated environment whose python3 kernelspec
 # is registered under the same prefix; JUPYTER_PATH is set by setup commands.
 NotebookClient(nb,timeout=600,kernel_name='vehicles-final',resources={'metadata':{'path':str(ROOT)}}).execute()
 nbformat.write(nb,p);results.append(dict(notebook=p.name,cells=len(nb.cells),completed=True))
 print(p.name,flush=True)
(ROOT/'docs/scientific-final/NOTEBOOK_VALIDATION.json').write_text(json.dumps(dict(python=sys.version,interpreter=sys.executable,kernels='new kernel per notebook',results=results),indent=2),encoding='utf-8')
