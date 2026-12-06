"""One independent, deadline-aware overnight case; outputs never overwrite a prior run."""
import argparse,copy,datetime,json,os,shutil,time,traceback
from pathlib import Path
from bootstrap import PROJECT,CODE,activate
activate()
from src.arc_routing.common import read,save,sha,key
from src.arc_routing.spatial import load_context
from src.arc_routing.access_approximation import AccessContext
from experiments.combined_rates_pilot import preflight,prepare,compute
from portable_runtime import file_lock

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--size',type=int,default=8);ap.add_argument('--area',required=True);ap.add_argument('--mode',required=True);ap.add_argument('--run-id',default='overnight-20261202-r10');ap.add_argument('--instance',type=Path);ap.add_argument('--raw',type=Path);ap.add_argument('--prepare-only',action='store_true');a=ap.parse_args()
 cfg=read(CODE/'configs/overnight-combined.json');out=PROJECT/'outputs/arc/combined-pilot'/a.run_id;case=out/f'N{a.size}/{a.area}/{a.mode}';case.mkdir(parents=True,exist_ok=True)
 with file_lock(case/'WORKER.lock',native=True):
  save(case/'WORKER.json',dict(pid=os.getpid(),status='starting',runtime=str(CODE),started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
  if (case/'COMPLETE.json').exists():return 0
  if time.time()>=datetime.datetime.fromisoformat(cfg['execution_start_cutoff']).timestamp():save(case/'WORKER.json',dict(pid=os.getpid(),status='no_new_jobs_deadline'));return 2
  receipt,bundles=preflight(cfg)
  if not receipt['ready']:raise ValueError(receipt)
  if a.size==20 and not read(PROJECT/'outputs/overnight-20261202/N8_GATE.json').get('ready'):raise ValueError('All nine N8 configurations must validate first')
  if a.instance:cfg['versioned_instances']={f'N{a.size}/{a.area}':dict(path=str(a.instance.resolve().relative_to(PROJECT)),sha256=sha(a.instance))}
  if a.raw and not (case/'catalogue-raw.json').exists():shutil.copyfile(a.raw,case/'catalogue-raw.json')
  cfg['allow_sparse_supported_domain']=True
  if a.size==20:cfg['maximum_job_seconds']=240
  sources={str(f.relative_to(CODE)):sha(f) for f in [Path(__file__),CODE/'experiments/combined_rates_pilot.py',*sorted((CODE/'src/arc_routing').glob('*.py'))]}
  identity=key(dict(config=cfg,sources=sources,rates={m:{k:sha(PROJECT/f) for k,f in v.items()} for m,v in cfg['rates'].items()},intersection_groups=sha(PROJECT/cfg['intersection_groups']),instance=sha(a.instance) if a.instance else None))
  if (case/'IDENTITY.json').exists() and read(case/'IDENTITY.json')['identity']!=identity:raise ValueError('Frozen case identity changed')
  save(case/'IDENTITY.json',dict(identity=identity,sources=sources,config=cfg));save(case/'resolved-config.json',cfg)
  try:
   base=load_context();ctx=AccessContext(base,bundles[a.mode],a.mode)
   with file_lock(PROJECT/'cache/arc/combined-preprocessing.lock',native=True):
    prepared=prepare(cfg,out,a.size,a.area,a.mode,bundles[a.mode],context_override=ctx)
   if a.prepare_only:
    save(case/'WORKER.json',dict(pid=os.getpid(),status='prepared_only',runtime=str(CODE)));return 0
   save(case/'WORKER.json',dict(pid=os.getpid(),status='optimizing',runtime=str(CODE)))
   compute_cfg=copy.deepcopy(cfg)
   if a.size==20:
    stop=min(datetime.datetime.fromisoformat(cfg['execution_stop_deadline']).timestamp(),time.time()+900)
    compute_cfg['execution_stop_deadline']=datetime.datetime.fromtimestamp(stop,datetime.timezone.utc).isoformat()
    save(case/'ATTEMPT_BUDGET.json',dict(optimization_wall_seconds=900,maximum_job_seconds=240,actual_stop=compute_cfg['execution_stop_deadline'],iterations_unchanged=100,patience_unchanged=20))
   result=compute(compute_cfg,prepared,bundles[a.mode]);save(case/'WORKER.json',dict(pid=os.getpid(),status='complete',runtime=str(CODE),result=result));print(json.dumps(result),flush=True);return 0
  except Exception as e:
   if a.size==20 and 'prepared' in locals():
    attempts=sorted((case/'attempts').glob('*.json'),key=lambda f:f.stat().st_mtime,reverse=True)
    if attempts:
     try:
      from experiments.combined_rates_pilot import annotate,certify
      from framework import nondominated
      attempt=read(attempts[0]);rows=nondominated([annotate(r) for r in attempt.get('front',[]) if r.get('feasible')])
      if rows:
       _,cat,instance,rule,costfn,index,partition=prepared;validation=certify(rows,cat,instance,rule,bundles[a.mode],costfn,index,partition)
       save(case/'PARTIAL_CERTIFIED.json',dict(complete=False,certified=True,method='weighted_sum' if attempt['epsilon'] is None else 'epsilon_constraint',variant=attempt['variant'],alpha=attempt['alpha'],epsilon=attempt['epsilon'],optimization_seed=cfg['pilot_seed'],front=rows,validation=validation,reason=repr(e),source_attempt=str(attempts[0]),scope='Certified discovered portfolio from interrupted bounded search; not a completed scalarization or final front'))
     except Exception as certification_error:save(case/'PARTIAL_CERTIFICATION_ERROR.json',dict(error=repr(certification_error)))
   save(case/'BLOCKED.json',dict(error=repr(e),traceback=traceback.format_exc()));save(case/'WORKER.json',dict(pid=os.getpid(),status='blocked_or_interrupted',error=repr(e),runtime=str(CODE)));print(traceback.format_exc(),flush=True);return 2
if __name__=='__main__':raise SystemExit(main())
