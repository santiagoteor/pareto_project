"""Six-case N8 access approximation pilot: archived paths only, strict modal rates."""
import os,time,json,copy,shutil,traceback
from pathlib import Path
from bootstrap import PROJECT,CODE,activate
activate()
from src.arc_routing.common import read,save,sha,key
from src.arc_routing.spatial import load_context
from src.arc_routing.access_approximation import AccessContext
from experiments.combined_rates_pilot import preflight,prepare,compute
from portable_runtime import file_lock
RUN='combined-pilot-20261202-access-v1';OUT=PROJECT/'outputs/arc/combined-pilot'/RUN;PARENT=PROJECT/'outputs/arc/combined-pilot/combined-pilot-20261202-eligible-v2'
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 with file_lock(OUT/'DRIVER.lock',native=True):return run()
def run():
 cfg=read(CODE/'configs/combined-rates-access-pilot.json');receipt,b=preflight(cfg);assert receipt['ready'];base=load_context();sources={str(f.relative_to(CODE)):sha(f) for f in [Path(__file__),CODE/'experiments/combined_rates_pilot.py',*sorted((CODE/'src/arc_routing').glob('*.py'))]};identity=key(dict(config=cfg,sources=sources,rates={m:{k:sha(PROJECT/n) for k,n in fields.items()} for m,fields in cfg['rates'].items()}))
 if (OUT/'RUN.json').exists() and read(OUT/'RUN.json')['identity']!=identity:raise ValueError('Frozen source/config/rate identity changed')
 save(OUT/'RUN.json',dict(identity=identity,sources=sources,config=cfg,parent=str(PARENT),new_paths_acquired=0));start=time.time()
 for area,mode in [('B08','cycling'),('B08','walking'),('B04','cycling'),('B04','walking'),('B10','walking'),('B10','cycling')]:
  case=OUT/f'N8/{area}/{mode}';case.mkdir(parents=True,exist_ok=True)
  if (case/'COMPLETE.json').exists():continue
  save(OUT/'DRIVER.json',dict(pid=os.getpid(),status='running',area=area,mode=mode,runtime=str(CODE)))
  try:
   inst=PARENT/f'audit/{area}/instance.json';local=copy.deepcopy(cfg);local['allow_sparse_supported_domain']=True;local['versioned_instances']={f'N8/{area}':dict(path=str(inst.relative_to(PROJECT)),sha256=sha(inst))};save(case/'resolved-config.json',local)
   raw=PROJECT/f'outputs/arc/combined-pilot/combined-pilot-20261202-eligible-recovery-v1/N8/{area}/{mode}/catalogue-raw.json'
   if not (case/'catalogue-raw.json').exists():shutil.copyfile(raw,case/'catalogue-raw.json')
   ctx=AccessContext(base,b[mode],mode);prepared=prepare(local,OUT,8,area,mode,b[mode],context_override=ctx)
   print('OPTIMIZATION',area,mode,'paths',len(prepared[1]['paths']),flush=True);result=compute(local,prepared,b[mode]);print('COMPLETE',area,mode,json.dumps(result),flush=True)
  except Exception as e:save(case/'BLOCKED.json',dict(error=repr(e),traceback=traceback.format_exc()));print('BLOCKED',area,mode,repr(e),flush=True)
  save(OUT/'PROGRESS.json',dict(completed=[str(f.relative_to(OUT)) for f in OUT.glob('N8/*/*/COMPLETE.json')],blocked=[str(f.relative_to(OUT)) for f in OUT.glob('N8/*/*/BLOCKED.json')]))
 save(OUT/'DRIVER.json',dict(pid=os.getpid(),status='finished',seconds=time.time()-start));return 0
if __name__=='__main__':raise SystemExit(main())
