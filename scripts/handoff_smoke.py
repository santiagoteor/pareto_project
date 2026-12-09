"""Installation-only subset of the official N8 consumer; no complete campaign.
Unchanged scientific config/seed/budget. Runs initialization, A, B and one WS/epsilon job.
Always use a new isolated checkout: cache writes are under that checkout.
"""
import argparse,dataclasses,json,os,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',default='configs/final-prepared/N8-B10-driving.json');p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 if os.environ.get('PYTHONHASHSEED')!='101':return subprocess.call([sys.executable,'-B',__file__,*sys.argv[1:]],env=dict(os.environ,PYTHONHASHSEED='101'),cwd=R)
 from experiments.official_routing import load_prepared,source_identity
 from src.arc_routing.campaign_execution import Execution,allocation,economic
 from src.arc_routing.certified_store import CertifiedStore
 from src.arc_routing.certification import annotate
 from src.arc_routing.dp_search import DPOracle
 from src.arc_routing.common import save,sha,peak_rss
 cfg=json.loads((R/a.config).read_text());assert cfg['case']=='N8-B10-driving';out=a.out.resolve()
 if (out/'SMOKE.json').exists():raise FileExistsError('Use a new smoke folder; completed validation is never overwritten')
 out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();prepared=load_prepared(cfg);ex=Execution(cfg,prepared,source_identity());seed=101
 with CertifiedStore(out/'solutions.sqlite',ex.domain,origin={'seed':seed,'stage':'installation-only'})as store:
  init,charged=ex.initialize(out,seed,store);remaining=allocation(len(charged),cfg['method_plan_budget'])[0]
  A=ex.search(out,'A-cost',0.,None,seed,init['solutions'],charged,remaining,store);anchor=economic(A['solutions']);row=store.get(anchor['physical']);plan=tuple(tuple(t)for t in row['plan']);engine=ex.engine();labels=engine.plan_front(plan);assembly=DPOracle(ex.cat,ex.inst,ex.rule,ex.rates,0.,engine=engine)
  br=store.certify((annotate(assembly.assemble(plan,[engine.materialize_tour(t)for t in label.parts]))for label in labels),ex.validator);save(out/'B.json',{'fixed_plan':plan,'solutions':br,'installation_only':True})
  ws=ex.search(out,'C-weighted-0',cfg['weights'][0],None,seed,init['solutions'],charged,allocation(len(charged),cfg['method_plan_budget'],len(cfg['weights']))[0],store)
  epsilon,alpha=cfg['fixed_epsilon_jobs'][1];ep=ex.search(out,'C-epsilon-1',alpha,epsilon,seed,init['solutions'],charged,allocation(len(charged),cfg['method_plan_budget'],len(cfg['fixed_epsilon_jobs']))[1],store)
  count=store.integrity();save(out/'SMOKE.json',dict(complete=True,installation_only=True,not_a_complete_scientific_comparison=True,case=cfg['case'],seed=seed,config_sha256=sha(R/a.config),iterations=cfg['iterations'],patience=cfg['patience'],method_plan_budget=cfg['method_plan_budget'],A=anchor,B_physical=len(br),WS_physical=len(ws['solutions']),epsilon_admissible=sum(r['objectives'][1]<=epsilon+1e-8 for r in ep['solutions']),certified_physical_rows=count,source_identity=source_identity(),elapsed_seconds=time.perf_counter()-start,peak_rss_bytes=peak_rss(),OSRM_queries=0))
 print(out/'SMOKE.json');return 0
if __name__=='__main__':raise SystemExit(main())
