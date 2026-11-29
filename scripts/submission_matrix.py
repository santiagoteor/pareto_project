"""Freeze available sealed matrix evidence; optionally wait for the existing runner."""
import argparse,csv,json,hashlib,time,ctypes,os
from pathlib import Path
from datetime import datetime,timezone
from bootstrap import activate,PROJECT
activate()
from scripts.submission_comparisons import read,sha,save,csvout

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);ap.add_argument("--cache",type=Path,required=True);ap.add_argument("--wait-pid",type=int);ap.add_argument("--require-complete",action="store_true");a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True);a.cache.mkdir(parents=True,exist_ok=True)
 if (a.out/"MANIFEST.json").exists():raise FileExistsError("Never overwrite frozen analysis")
 sourcehash=sha(Path(__file__));helper=PROJECT/"scripts/submission_comparisons.py";helperhash=sha(helper)
 if a.wait_pid:
  k=ctypes.WinDLL("kernel32",use_last_error=True);k.OpenProcess.argtypes=[ctypes.c_uint32,ctypes.c_int,ctypes.c_uint32];k.OpenProcess.restype=ctypes.c_void_p;k.WaitForSingleObject.argtypes=[ctypes.c_void_p,ctypes.c_uint32];k.CloseHandle.argtypes=[ctypes.c_void_p];handle=k.OpenProcess(0x00100000,False,a.wait_pid)
  save(a.out/"WAITING.json",dict(pid=a.wait_pid,source_sha256=sourcehash,helper_sha256=helperhash,scope="Read-only consolidation after existing campaign/supplement/report wrapper exits; never launches optimization"));print("Waiting for existing wrapper",a.wait_pid,flush=True)
  if not handle and ctypes.get_last_error()!=87:raise OSError("Cannot safely open existing wrapper; no premature final collection")
  if handle:
   while True:
    status=k.WaitForSingleObject(handle,30000)
    if status==0:break
    if status!=258:raise OSError("Cannot safely monitor existing wrapper")
   k.CloseHandle(handle)
  assert sourcehash==sha(Path(__file__)) and helperhash==sha(helper),"Reporting source changed during wait"
 roots=[PROJECT/"outputs/arc/definitive/20261128T125420Z",PROJECT/"outputs/arc/definitive/20261128T190431Z"];cfg=read(roots[0]/"config.json");prov=read(roots[0]/"fields_provenance.json");expected={(n,b,f.rsplit("-",1)[1],f) for n in cfg["sizes"] for b in cfg["neighborhoods"] for f in prov};lookup={};rootreceipts=[]
 for root in roots:
  c=read(root/"CHECKPOINT.json");raw=(root/"summary.json").read_bytes() if (root/"summary.json").exists() else b"[]";rootreceipts.append(dict(root=str(root),status=c.get("status"),summary_sha256=hashlib.sha256(raw).hexdigest(),sources_sha256=sha(root/"sources.json"),configuration_sha256=sha(root/"config.json")))
  rcfg=read(root/"config.json");assert all(rcfg[k]==cfg[k] for k in ["search","robustness","acquisition_preferences"])
  for s in json.loads(raw):
   k=(s["size"],s["neighborhood"],s["mode"],s["field"]);f=root/f"N{k[0]}"/k[1]/k[2]/k[3]
   if (f/"COMPLETE.json").exists() and (f/"robustness/ADAPTER.json").exists():
    if k in lookup:assert sha(f/"front.json")==sha(lookup[k][1]/"front.json"),"Conflicting duplicate case"
    lookup[k]=(s,f)
 old=PROJECT/"outputs/arc/article-n8-complete-20261129";previous={(r["neighborhood"],r["mode"],r["field"]):r for r in csv.DictReader((old/"ROBUSTNESS.csv").open(encoding="utf-8"))};rows=[];traces=[];figures=[]
 for k,(s,f) in sorted(lookup.items()):
  identity="-".join(map(str,k));cache=a.cache/(identity+".json");sig=dict(front=sha(f/"front.json"),search=sha(f/"COMPLETE.json"),robustness=sha(f/"robustness/ADAPTER.json"))
  if cache.exists():
   saved=read(cache);assert saved["signature"]==sig;row=saved["row"]
  else:
   front=read(f/"front.json");row=dict(size=k[0],neighborhood=k[1],mode=k[2],field=k[3],period=k[3][:9],model=k[3][10:-(len(k[2])+1)],vectors=s["nondominated_vectors"],physical_front=len(front),retained=s["unique_evaluated_solutions"],evaluated_calls=s["evaluated_calls"],optimization_seconds=s["optimization_seconds"],native_seconds=s["native_calls_seconds"],jobs=s["jobs"],jobs_improving_at_cap=s.get("native_jobs_improving_at_cap",0),source_case=str(f),valid_portfolio=bool(front),status="Validated nonempty saved front" if front else "Completed execution, no feasible retained solution; no objective/coverage inference")
   if front:
    cheap=min(front,key=lambda r:(r["objectives"][0],r["objectives"][1],r["id"]));low=min(front,key=lambda r:(r["objectives"][1],r["objectives"][0],r["id"]));ce=[r for r in front if all(abs(x-y)<=1e-9 for x,y in zip(r["objectives"],cheap["objectives"]))];le=[r for r in front if all(abs(x-y)<=1e-9 for x,y in zip(r["objectives"],low["objectives"]))]
    assert all(r["historical_objective_validated"] and r["glims_cost_validated"] and r["physical_paths_preserved"] for r in front)
    row.update(cost_min=cheap["objectives"][0],cost_at_min_H=low["objectives"][0],premium_eur=low["objectives"][0]-cheap["objectives"][0],H_at_min_cost=cheap["objectives"][1],H_min=low["objectives"][1],cheap_coverage=cheap["coverage"],low_coverage=low["coverage"],cheap_unknown_m=cheap["unknown_m"],low_unknown_m=low["unknown_m"],cheap_distance_m=cheap["distance_m"],low_distance_m=low["distance_m"],lower_coverage_all_ties=max(r["coverage"] for r in le)<min(r["coverage"] for r in ce)-1e-9,greater_unknown_all_ties=min(r["unknown_m"] for r in le)>max(r["unknown_m"] for r in ce)+1e-6,greater_linear_omission_all_ties=min(r["distance_m"]-r["valid_linear_m"] for r in le)>max(r["distance_m"]-r["valid_linear_m"] for r in ce)+1e-6)
    if k[0]==8:
     r=previous[k[1],k[2],k[3]];row.update(bootstrap_draws=int(r["draws"]),bootstrap_estimable=int(r["estimable"]),low_family_efficient=int(r["low_family_efficient"]),cheap_family_efficient=int(r["cheap_family_efficient"]),bootstrap_source="Reused frozen N8 summary; no draw rerun")
    else:
     portfolio=read(f/"robustness_input/portfolio.json");ix={r["physical_identity"]:i for i,r in enumerate(portfolio)};ci={ix[r["id"]] for r in ce};li={ix[r["id"]] for r in le};draws=read(f/"robustness/bootstrap.json");good=[d for d in draws if d.get("estimable")];row.update(bootstrap_draws=len(draws),bootstrap_estimable=len(good),low_family_efficient=sum(bool(li.intersection(d["efficient_plan_indices"])) for d in good),cheap_family_efficient=sum(bool(ci.intersection(d["efficient_plan_indices"])) for d in good),bootstrap_source="Existing saved draws summarized; no refits/reoptimization");del draws,good,portfolio
   else:row.update(bootstrap_estimable=None,bootstrap_source="Empty portfolio has no meaningful solution-selection robustness")
   temp=cache.with_suffix(".tmp");save(temp,dict(signature=sig,row=row));os.replace(temp,cache)
  rows.append(row);traces.append(dict(case=list(k),source=str(f),**sig))
  for name in ["pareto.svg","discovery.svg"]:
   q=f/name
   if q.exists():figures.append(dict(size=k[0],neighborhood=k[1],mode=k[2],field=k[3],kind=name,file=str(q),sha256=sha(q)))
 bysize=[]
 for n in cfg["sizes"]:
  rr=[r for r in rows if r["size"]==n];vv=[r for r in rr if r["valid_portfolio"]];pp=[r for r in vv if r["premium_eur"]>1e-9];expectedn=sum(k[0]==n for k in expected);bysize.append(dict(size=n,expected=expectedn,stages_complete=len(rr),nonempty_feasible_cases=len(vv),empty_cases=len(rr)-len(vv),missing=expectedn-len(rr),positive_premium=len(pp),lower_coverage=sum(r["lower_coverage_all_ties"] for r in pp),more_unknown=sum(r["greater_unknown_all_ties"] for r in pp),max_premium=max((r["premium_eur"] for r in vv),default=None),meaningful_bootstrap_draws=sum(r.get("bootstrap_estimable",0) or 0 for r in vv)))
 missing=sorted(expected-set(lookup));manifest=dict(captured_utc=datetime.now(timezone.utc).isoformat(),all_executions_accounted_for=not missing,all_cases_have_feasible_portfolios=not missing and all(r["valid_portfolio"] for r in rows),expected_cases=len(expected),sealed_search_and_robustness_cases=len(rows),missing_cases=missing,empty_cases=[r for r in rows if not r["valid_portfolio"]],roots=rootreceipts,script_sha256=sourcehash,original_configuration_unchanged=True,reported_fronts_are_heuristic=True,require_complete_requested=a.require_complete)
 csvout(a.out/"CASES.csv",rows);csvout(a.out/"SIZE_SUMMARY.csv",bysize);csvout(a.out/"FIGURE_INDEX.csv",figures);save(a.out/"SOURCES.json",traces);save(a.out/"MANIFEST.json",manifest)
 lines=["# Consolidated saved arc evidence","", "No new optimization, routes, assignments or fits. Complete executions and usable feasible portfolios are distinct.","", "|N|Expected|Sealed cases|Usable portfolios|Empty|Missing|Positive-premium cases|Lower coverage|More unknown|", "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
 for r in bysize:lines.append("|"+"|".join(str(r[k]) for k in ["size","expected","stages_complete","nonempty_feasible_cases","empty_cases","missing","positive_premium","lower_coverage","more_unknown"])+"|")
 lines+=["", "The empty N20/B08/driving cell requires a scientific disposition; execution completion is not a valid Pareto comparison. N50 missing rows remain pending. See the separate local-continuation diagnosis. Results concern partial historical indices, never complete-route safety or global Pareto optimality."];(a.out/"SUMMARY.md").write_text("\n".join(lines),encoding="utf-8");print(bysize,flush=True)
 if a.require_complete and missing:raise SystemExit("Final collection incomplete; missing cases recorded, no completed-matrix claim")
if __name__=="__main__":main()
