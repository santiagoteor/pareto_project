"""Freeze sealed N8 evidence only; no routing, fitting or optimization."""
import argparse,csv,hashlib,json,math,statistics
from pathlib import Path
from datetime import datetime,timezone

def read(p):return json.loads(p.read_text(encoding="utf-8"))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding="utf-8")
def csvout(p,rows):
 with p.open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
def same(a,b):return all(abs(x-y)<=1e-9 for x,y in zip(a,b))
def compact(r):
 return dict(id=r["id"],cost=r["objectives"][0],H=r["objectives"][1],distance_m=r["distance_m"],duration_min=r["duration_min"],coverage=r["coverage"],unknown_m=r["unknown_m"],linear_missing_m=r["distance_m"]-r["valid_linear_m"],intersection_m=r["intersection_m"],invalid_denominator_m=r["invalid_denominator_m"],valid_linear_m=r["valid_linear_m"],nodal_component=r["nodal_component"])
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--project",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args();P=args.project;root=P/"outputs/arc/definitive/20261128T125420Z";old=P/"outputs/arc/article-progress-20261129";out=args.output
 assert not out.exists(),"A frozen snapshot must never be overwritten"
 oldhash={str(p.relative_to(old)):sha(p) for p in old.rglob("*") if p.is_file()};out.mkdir(parents=True)
 checkpoint=read(root/"CHECKPOINT.json");fields=read(root/"fields_provenance.json");cfg=read(root/"config.json");expected={(b,f.rsplit("-",1)[1],f) for b in cfg["neighborhoods"] for f in fields};assert len(expected)==84
 entries=[c for c in read(root/"summary.json") if c["size"]==8];assert {(c["neighborhood"],c["mode"],c["field"]) for c in entries}==expected
 endpoints=[];frontrows=[];sources=[];robust=[];families=[]
 for c in sorted(entries,key=lambda x:(x["neighborhood"],x["mode"],x["field"])):
  b,m,f=c["neighborhood"],c["mode"],c["field"];folder=root/"N8"/b/m/f;label=f"N8/{b}/{m}/{f}";assert label+"/search" in checkpoint["completed"] and label+"/robustness" in checkpoint["completed"]
  assert (folder/"COMPLETE.json").is_file() and (folder/"robustness/ADAPTER.json").is_file()
  front=read(folder/"front.json");assert front and all(r["feasible"] and r["glims_cost_validated"] and r["historical_objective_validated"] and r["physical_paths_preserved"] and r["full_route_historical_index"] is None for r in front)
  cheap=min(front,key=lambda r:(*r["objectives"],r["id"]));low=min(front,key=lambda r:(r["objectives"][1],r["objectives"][0],r["id"]));ce=[r for r in front if same(r["objectives"],cheap["objectives"])];le=[r for r in front if same(r["objectives"],low["objectives"])];premium=low["objectives"][0]-cheap["objectives"][0]
  row=dict(neighborhood=b,mode=m,field=f,window=f[:9],model=f[10:-(len(m)+1)],units=fields[f]["units"],vectors=c["nondominated_vectors"],physical_front=len(front),retained=c["unique_evaluated_solutions"],evaluated_calls=c["evaluated_calls"],optimization_seconds=c["optimization_seconds"],cost_min=cheap["objectives"][0],cost_at_min_H=low["objectives"][0],premium_eur=premium,H_at_min_cost=cheap["objectives"][1],H_min=low["objectives"][1],H_reduction_pct=(100*(cheap["objectives"][1]-low["objectives"][1])/cheap["objectives"][1]) if cheap["objectives"][1]>0 else None,cheap_id=cheap["id"],low_id=low["id"],cheap_ties=len(ce),low_ties=len(le))
  for prefix,group,rep in [("cheap",ce,cheap),("low",le,low)]:
   for metric in ["coverage","unknown_m","distance_m","valid_linear_m","intersection_m","invalid_denominator_m","duration_min"]:
    row[prefix+"_"+metric]=rep[metric];row[prefix+"_"+metric+"_min"]=min(r[metric] for r in group);row[prefix+"_"+metric+"_max"]=max(r[metric] for r in group)
  row.update(delta_coverage_pp=100*(low["coverage"]-cheap["coverage"]),delta_unknown_m=low["unknown_m"]-cheap["unknown_m"],delta_linear_missing_m=(low["distance_m"]-low["valid_linear_m"])-(cheap["distance_m"]-cheap["valid_linear_m"]),coverage_lower_all_ties=max(r["coverage"] for r in le)<min(r["coverage"] for r in ce)-1e-9,coverage_lower_some_ties=min(r["coverage"] for r in le)<max(r["coverage"] for r in ce)-1e-9,unknown_greater_all_ties=min(r["unknown_m"] for r in le)>max(r["unknown_m"] for r in ce)+1e-6,unknown_greater_some_ties=max(r["unknown_m"] for r in le)>min(r["unknown_m"] for r in ce)+1e-6,linear_missing_greater_all_ties=min(r["distance_m"]-r["valid_linear_m"] for r in le)>max(r["distance_m"]-r["valid_linear_m"] for r in ce)+1e-6,jobs_at_cap=c.get("native_jobs_reaching_iteration_cap",0),jobs_improving_at_cap=c.get("native_jobs_improving_at_cap",0));endpoints.append(row)
  for kind,group in [("minimum_cost_vector",ce),("minimum_H_vector",le)]:
   for r in group:families.append(dict(neighborhood=b,mode=m,field=f,endpoint=kind,**compact(r)))
  for r in front:frontrows.append(dict(neighborhood=b,mode=m,field=f,**compact(r)))
  portfolio=read(folder/"robustness_input/portfolio.json");idx={r["physical_identity"]:i for i,r in enumerate(portfolio)};ci={idx[r["id"]] for r in ce};li={idx[r["id"]] for r in le}
  draws=read(folder/"robustness/bootstrap.json");good=[d for d in draws if d.get("estimable")];assert len(draws)==200
  rob=dict(neighborhood=b,mode=m,field=f,draws=len(draws),estimable=len(good),unestimable=len(draws)-len(good),cheap_family_efficient=sum(bool(ci.intersection(d["efficient_plan_indices"])) for d in good),low_family_efficient=sum(bool(li.intersection(d["efficient_plan_indices"])) for d in good),cheap_representative_efficient=sum(idx[cheap["id"]] in d["efficient_plan_indices"] for d in good),low_representative_efficient=sum(idx[low["id"]] in d["efficient_plan_indices"] for d in good));robust.append(rob);del draws,good,portfolio
  for name in ["front.json","COMPLETE.json","robustness/ADAPTER.json","robustness/bootstrap.json","robustness_input/portfolio.json"]:
   q=folder/name;sources.append(dict(case=label,file=str(q),sha256=sha(q)))
 positive=[r for r in endpoints if r["premium_eur"]>1e-9]
 counts=dict(cases=84,robustness_cases=84,positive_premium=len(positive),lower_coverage_selected=sum(r["delta_coverage_pp"]<-1e-7 for r in positive),greater_unknown_selected=sum(r["delta_unknown_m"]>1e-6 for r in positive),both_selected=sum(r["delta_coverage_pp"]<-1e-7 and r["delta_unknown_m"]>1e-6 for r in positive),lower_coverage_all_ties=sum(r["coverage_lower_all_ties"] for r in positive),lower_coverage_some_ties=sum(r["coverage_lower_some_ties"] for r in positive),greater_unknown_all_ties=sum(r["unknown_greater_all_ties"] for r in positive),greater_unknown_some_ties=sum(r["unknown_greater_some_ties"] for r in positive),more_linear_missing_all_ties=sum(r["linear_missing_greater_all_ties"] for r in positive),endpoint_ties=sum(r["cheap_ties"]>1 or r["low_ties"]>1 for r in endpoints),max_premium_eur=max(r["premium_eur"] for r in endpoints),min_cheap_coverage=min(r["cheap_coverage"] for r in endpoints),max_cheap_coverage=max(r["cheap_coverage"] for r in endpoints),cases_improving_at_cap=sum(bool(r["jobs_improving_at_cap"]) for r in endpoints))
 groups=[]
 for dimension in ["mode","model","window","neighborhood"]:
  for value in sorted({r[dimension] for r in endpoints}):
   rr=[r for r in endpoints if r[dimension]==value];pp=[r for r in rr if r["premium_eur"]>1e-9];groups.append(dict(dimension=dimension,value=value,cases=len(rr),positive_premium=len(pp),lower_coverage_all_ties=sum(r["coverage_lower_all_ties"] for r in pp),greater_unknown_all_ties=sum(r["unknown_greater_all_ties"] for r in pp),max_premium_eur=max(r["premium_eur"] for r in rr),median_optimization_seconds=statistics.median(r["optimization_seconds"] for r in rr)))
 old_after={str(p.relative_to(old)):sha(p) for p in old.rglob("*") if p.is_file()};assert oldhash==old_after
 save(out/"SUMMARY.json",counts);save(out/"ENDPOINTS.json",endpoints);save(out/"SOURCES.json",sources);save(out/"PRIOR_SNAPSHOT_HASHES.json",oldhash);csvout(out/"ENDPOINTS.csv",endpoints);csvout(out/"FRONT_SUPPORT.csv",frontrows);csvout(out/"ENDPOINT_TIES.csv",families);csvout(out/"ROBUSTNESS.csv",robust);csvout(out/"GROUP_SUMMARY.csv",groups)
 save(out/"MANIFEST.json",dict(created_utc=datetime.now(timezone.utc).isoformat(),scope="Complete sealed N8 block only; N20/N50 not definitive",source_root=str(root),script_sha256=sha(Path(__file__)),source_configuration_sha256=sha(root/"config.json"),source_manifest_sha256=sha(root/"sources.json"),prior_snapshot=str(old),prior_snapshot_unchanged=True,endpoint_rule="Lexicographic objectives then physical ID; all endpoint-vector ties retained with ranges",no_routing_fitting_optimization=True,files={p.name:sha(p) for p in out.iterdir() if p.is_file()}))
 print(json.dumps(counts));print(out)
if __name__=="__main__":main()
