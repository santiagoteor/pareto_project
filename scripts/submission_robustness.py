"""Summarize archived perturbations, never refit or reoptimize."""
import argparse,collections,time,shutil
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from scripts.submission_comparisons import read,sha,save,csvout

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);ap.add_argument("--sizes",type=int,nargs="+",default=[8,20]);ap.add_argument("--reuse",type=Path);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True);root=PROJECT/"outputs/arc/definitive/20261128T125420Z";rows=[];details=[]
 for s in read(root/"summary.json"):
  if s["size"] not in a.sizes:continue
  d=a.out/f"N{s['size']}-{s['neighborhood']}-{s['mode']}-{s['field']}";f=root/f"N{s['size']}"/s["neighborhood"]/s["mode"]/s["field"]
  if not (f/"robustness/ADAPTER.json").exists():continue
  if a.reuse and not d.exists() and (a.reuse/d.name/"COMPLETE.json").exists():shutil.copytree(a.reuse/d.name,d)
  if (d/"COMPLETE.json").exists():rows.append(read(d/"SUMMARY.json"));details+=read(d/"DETAILS.json");continue
  d.mkdir(exist_ok=True);front=read(f/"front.json");base=dict(size=s["size"],neighborhood=s["neighborhood"],mode=s["mode"],field=s["field"],usable_portfolio=bool(front));row=dict(base);dd=[]
  if front:
   cheap=min(front,key=lambda r:(r["objectives"][0],r["objectives"][1]));low=min(front,key=lambda r:(r["objectives"][1],r["objectives"][0]));ce={r["id"] for r in front if all(abs(x-y)<=1e-9 for x,y in zip(r["objectives"],cheap["objectives"]))};le={r["id"] for r in front if all(abs(x-y)<=1e-9 for x,y in zip(r["objectives"],low["objectives"]))};portfolio=read(f/"robustness_input/portfolio.json");ci=[i for i,r in enumerate(portfolio) if r["physical_identity"] in ce];li=[i for i,r in enumerate(portfolio) if r["physical_identity"] in le];positive=low["objectives"][0]>cheap["objectives"][0]+1e-9;row["positive_premium"]=positive
   deletion=read(f/"robustness/single_event_deletions.json");good=[r for r in deletion.get("rows",[]) if r.get("estimable") and r.get("indices") is not None];loss=sum(min(r["indices"][i] for i in li)>=min(r["indices"][i] for i in ci)-1e-9 for r in good) if positive else None;row.update(deletions_tested=deletion.get("tested",0),deletions_eligible=deletion.get("eligible",0),deletions_estimable=len(good),deletion_endpoint_family_dominated_by_cheapest=loss,deletion_scope=deletion.get("selection"));del deletion,good
   annual=read(f/"robustness/temporal.json");row.update(annual_fields=len(annual),annual_estimable=sum(bool(r.get("estimable")) for r in annual),annual_low_family_efficient=sum(bool(set(li).intersection(r["efficient_plan_indices"])) for r in annual if r.get("estimable")))
   for r in annual:dd.append(dict(base,kind="retrospective annual",year=r.get("year"),estimable=r.get("estimable"),original_low_family_efficient=bool(set(li).intersection(r.get("efficient_plan_indices",[]))) if r.get("estimable") else None,scope=r.get("scope")))
   bands=read(f/"robustness/bandwidth_sensitivity.json");row["saved_bandwidth_fields"]=len(bands)
   for r in bands:
    indices=r.get("indices");loss=(min(indices[i] for i in li)>=min(indices[i] for i in ci)-1e-9) if positive and indices is not None else None;dd.append(dict(base,kind="saved KDE bandwidth",bandwidth_km=r.get("bandwidth_km"),selected_for_primary=r.get("selected_for_primary"),endpoint_family_dominated_by_cheapest=loss,scope="Pairwise endpoint certificate only; not full Pareto stability"))
   stress=read(f/"robustness/2021_stress.json");row.update(stress2021_available=stress.get("indices") is not None,stress2021_compatibility_unresolved=stress.get("compatibility_unresolved"),stress2021_in_primary_comparisons=False)
  else:row["scope"]="Empty portfolio, no solution-selection sensitivity outcome"
  save(d/"SUMMARY.json",row);save(d/"DETAILS.json",dd);save(d/"COMPLETE.json",dict(script_sha256=sha(Path(__file__)),front_sha256=sha(f/"front.json"),adapter_sha256=sha(f/"robustness/ADAPTER.json")));rows.append(row);details+=dd
 csvout(a.out/"SUMMARY.csv",rows);csvout(a.out/"DETAILS.csv",details);save(a.out/"SCOPE.json",dict(saved_only=True,new_fits=0,new_searches=0,event_deletion="Existing identity-selected cap, not exhaustive; cheapest-endpoint domination is a sufficient certificate of loss, not a complete Pareto test",annual="Retrospective annual fields, not the forward validation",bandwidth="Existing saved sensitivity; primary setting not changed",stress2021="Compatibility unresolved; excluded from primary comparisons"));print("Summarized saved sensitivities",len(rows),flush=True)
if __name__=="__main__":main()
