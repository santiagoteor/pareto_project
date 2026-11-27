"""Existing independent NSGA-II; same canonical model domain and validation."""
import argparse,json,time
from collections import Counter
from pathlib import Path
from experiments.run import atomic,sealed
from scoring import Limit,Oracle,Stop,profiled_evolution
import evolution

def main():
 import statistical_campaign as scientific
 p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--stage');p.add_argument('--folder',required=True);p.add_argument('--size',type=int);p.add_argument('--neighborhood');p.add_argument('--mode');p.add_argument('--window');p.add_argument('--model');a=p.parse_args()
 cfg=json.loads(Path(a.config).read_text(encoding='utf-8-sig'));out=Path(a.folder)
 if sealed(out):return
 import os
 from bootstrap import PROJECT
 for relative,h in cfg['_sources'].items():
  if scientific.sha(Path(cfg.get('_code_root',PROJECT))/relative)!=h:raise RuntimeError('Active source changed during execution: '+relative)
 os.environ['PARETO_CASE_ROOT']=cfg['_case_root'];out.mkdir(parents=True,exist_ok=True)
 fit=Path(cfg['_fitting_root'])/f'{a.window}-{a.model}-{a.mode}';d,meta=scientific.case_domain(scientific.population(),cfg,a.size,a.neighborhood,a.mode,a.window,a.model,fit)
 if d is None:atomic(out/'EXCLUDED.json',meta);scientific.seal(out);return
 fronts=[];timing=[];settings=cfg['_nsga2']
 from evaluation_logging import EvaluationLog
 reference=[len(d.clients)*max(t.cost for t in d.tours)*1.01+1.,len(d.clients)*max(t.history for t in d.tours)*1.01+1.]
 observer=EvaluationLog(out,reference,cfg.get('_logging',{}),scientific.hypervolume) if cfg.get('_logging',{}).get('enabled',True) else None
 try:
  for seed in settings['seeds']:
   cp=out/f'seed-{seed}.checkpoint.json';saved=json.loads(cp.read_text(encoding='utf-8-sig')) if cp.exists() else {};limit=Limit(settings['evaluations'],settings['seconds'],saved.get('used',0),saved.get('elapsed',0));oracle=Oracle(d,limit,state=saved);profile=Counter()
   if observer:
    observer.begin('nsga-'+str(seed),dict(algorithm='nsga2',seed=seed));original=oracle.evaluate
    def observed(plan):
     value=original(plan);observer.record(plan,value);return value
    oracle.evaluate=observed
   def checkpoint(state):atomic(cp,dict(used=limit.used,elapsed=limit.elapsed(),archive=oracle.archive,counts=oracle.counts,nsga=state))
   with profiled_evolution(evolution,profile):state=evolution.nsga2(oracle,seed,limit,settings['population'],saved.get('nsga'),checkpoint)
   if observer:observer.end('nsga-'+str(seed),dict(proposals=limit.used,score_screenings=0))
   rows=[]
   for r in oracle.archive.values():
    result=d.validate(r['plan']);rows.append(dict(r,historical_units=d.units,model=d.model,physical_identity=result['historical']['physical_identity'],lengths=result['lengths'],nodal=result['nodal'],coverage=result['lengths']['valid_linear_m']/result['lengths']['annotated_m']))
   atomic(out/f'seed-{seed}.front.json',rows);fronts.extend(rows);timing.append(dict(seed=seed,queries=limit.used,elapsed_seconds=limit.elapsed(),stop=state.get('stop_reason'),overhead=dict(profile)))
  atomic(out/'front.json',scientific.front(fronts));atomic(out/'performance.json',timing);scientific.seal(out)
 finally:
  if observer:observer.close()
  d.base.oracle.close()
if __name__=='__main__':main()
