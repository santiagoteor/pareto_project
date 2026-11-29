"""Independent subset-label reference on complete small acquired-path domains."""
import itertools,json,hashlib,time,argparse
from pathlib import Path
from decimal import Decimal,localcontext
from functools import lru_cache
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import load_rules,key
from scripts.submission_comparisons import read,sha,save,csvout,unique

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);a=ap.parse_args();out=a.out;out.mkdir(parents=True,exist_ok=True);root=PROJECT/"outputs/arc/definitive/20261128T125420Z";_,_,rules,costfn=load_rules();rule=rules["walking"];prov=read(root/"fields_provenance.json");field="2024-2025-observed-walking"
 spec=dict(cases=["N8/"+b+"/walking/"+field for b in ["B04","B08","B10"]],selection="All three N8 areas, capacity-limited walking, primary observed period; fixed before computation",label_cap_per_subset=100000,seconds_per_case=60,scope="Finite acquired physical-path set and recorded continuation constraints only; no unrestricted-road or complete-safety certificate")
 if (out/"PREDECLARED.json").exists():assert read(out/"PREDECLARED.json")==spec
 else:save(out/"PREDECLARED.json",spec)
 result=[]
 for b in ["B04","B08","B10"]:
  d=out/b
  if (d/"COMPLETE.json").exists():result.append(read(d/"RESULT.json"));continue
  d.mkdir(exist_ok=True);folder=root/"N8"/b/"walking";cat=read(folder/"catalogue.json");inst=read(folder.parent/"instance.json");n=len(inst["clients"]);demands=[float(c["Demand"]) for c in inst["clients"]];assert n==8 and min(demands)>0;maxk=max(k for k in range(1,n+1) if sum(sorted(demands)[:k])<=rule.capacity);assert maxk<=3
  rates=read(prov[field]["file"]);rates=dict(zip(rates["unit_ids"],rates["rates"]));paths=cat["paths"];pairs={(p["u"],p["v"]):p["paths"] for p in cat["pairs"]};term={}
  for pid,p in paths.items():
   r=read(p["body_file"])["routes"][0];coords=r["geometry"]["coordinates"];nodes=r["legs"][0]["annotation"]["nodes"];term[pid]=[key(dict(nodes=nodes[-2:],coords=coords[-2:])),key(dict(nodes=nodes[:2],coords=coords[:2]))]
  t0=time.perf_counter();tours={};allcounts={};trials=0;feasible=0;rejected_turns=0;maxerr=0.;maxlabels=0;generated=0
  D=lambda x:Decimal(str(x));stop=lambda:(_ for _ in ()).throw(RuntimeError("Bounded reference incomplete")) if time.perf_counter()-t0>60 else None
  def prune(v):
   nonlocal maxlabels
   v.sort(key=lambda x:(x[0],x[1]));kept=[];best=None
   for r in v:
    if best is None or r[1]<best:kept.append(r);best=r[1]
   maxlabels=max(maxlabels,len(kept))
   if len(kept)>100000:raise RuntimeError("Reference label cap reached")
   return kept
  with localcontext() as ctx:
   ctx.prec=40
   hp={pid:sum((D(l)/D(1000)*D(rates[u]) for u,l in p["unit_lengths_m"].items()),D(0)) for pid,p in paths.items()}
   for k in range(1,maxk+1):
    for order in itertools.permutations(range(1,n+1),k):
     if sum(demands[i-1] for i in order)>rule.capacity:continue
     mask=sum(1<<(i-1) for i in order);chain=[0,*order,0]
     for selected in itertools.product(*(pairs[u,v] for u,v in zip(chain,chain[1:]))):
      trials+=1;stop();pp=[paths[pid] for pid in selected]
      if not all(cat["transitions"].get(key([s,term[pa][0],term[pb][1]]),{}).get("valid",False) for s,pa,pb in zip(order,selected,selected[1:])):rejected_turns+=1;continue
      duration=rule.preparation_min+rule.service_min*k+sum(p["duration_s"] for p in pp)/60
      if duration>rule.maximum_duration_min+1e-8:continue
      c=sum((D(p["travel_cost_eur"]) for p in pp),D(0))+D(rule.service_min)*D(rule.labor_per_hour)/D(60)*D(k);h=sum((hp[pid] for pid in selected),D(0));tour={"order":list(order),"path_ids":list(selected)};tours.setdefault(mask,[]).append((c,h,[tour]));allcounts[mask]=allcounts.get(mask,0)+1;feasible+=1
   pruned={m:prune(v) for m,v in tours.items()}
   @lru_cache(None)
   def dp(mask):
    nonlocal generated
    stop()
    if not mask:return [(D(0),D(0),[])]
    pivot=mask&-mask;labels=[]
    for tm,v in pruned.items():
     if tm&pivot and tm&mask==tm:
      for t in v:
       for r in dp(mask^tm):labels.append((t[0]+r[0],t[1]+r[1],t[2]+r[2]));generated+=1
    return prune(labels)
   @lru_cache(None)
   def number(mask):
    if not mask:return 1
    pivot=mask&-mask;return sum(k*number(mask^m) for m,k in allcounts.items() if m&pivot and m&mask==m)
   try:
    front=dp((1<<n)-1);complete=True;failure=None
   except RuntimeError as e:front=[];complete=False;failure=str(e)
   witnesses=[]
   for c,h,tt in front:
    total=0.;hf=0.;assert sorted(i for t in tt for i in t["order"])==list(range(1,n+1))
    for t in tt:
     pp=[paths[pid] for pid in t["path_ids"]];duration=rule.preparation_min+rule.service_min*len(t["order"])+sum(p["duration_s"] for p in pp)/60;assert duration<=rule.maximum_duration_min+1e-8
     _,_,m=costfn(distance_km=sum(p["distance_m"] for p in pp)/1000,total_duration_min=duration,route_count=1,route_start_time_per_route_min=rule.preparation_min,cost_per_km=rule.cost_per_km,labor_cost_per_hour=rule.labor_per_hour);total+=m;hf+=sum(sum(l/1000*rates[u] for u,l in p["unit_lengths_m"].items()) for p in pp)
    maxerr=max(maxerr,abs(float(c)-total),abs(float(h)-hf));witnesses.append(dict(objectives=[float(c),float(h)],tours=tt))
   assert maxerr<1e-8
   original=read(folder/field/"front.json");ev=unique([r["objectives"] for r in witnesses]);ov=unique([r["objectives"] for r in original]);hit=sum(any(all(abs(a-b)<=1e-9 for a,b in zip(v,u)) for u in ov) for v in ev);bad=sum(any(all(a<=b+1e-9 for a,b in zip(v,u)) and any(a<b-1e-9 for a,b in zip(v,u)) for v in ev) for u in ov)
   r=dict(neighborhood=b,size=8,mode="walking",field=field,complete=complete,failure=failure,capacity=rule.capacity,demands=demands,three_smallest_demand=sum(sorted(demands)[:3]),maximum_customers_per_tour=maxk,minimum_sum_for_next_cardinality=sum(sorted(demands)[:maxk+1]),physical_tour_combinations_tested=trials,physical_tours_feasible=feasible,turn_rejections=rejected_turns,complete_physical_solutions=number((1<<n)-1),generated_labels=generated,max_labels_per_subset=maxlabels,exact_finite_path_vectors=len(ev),heuristic_vectors=len(ov),exact_vectors_recovered=hit,heuristic_vectors_dominated_by_reference=bad,seconds=time.perf_counter()-t0,independent_cost_H_error=maxerr,catalogue_sha256=sha(folder/"catalogue.json"),instance_sha256=sha(folder.parent/"instance.json"),field_sha256=sha(prov[field]["file"]),objective_numeric_scope="40-digit decimal sums of recorded coefficients; comparison tolerance1e-9; GLIMS replay error<1e-8",not_unrestricted_network_global_optimality=True)
  save(d/"FRONT.json",witnesses);save(d/"RESULT.json",r);save(d/"COMPLETE.json",dict(script_sha256=sha(Path(__file__)),result_sha256=sha(d/"RESULT.json")));result.append(r);print(b,r["complete"],len(ev),"vectors",flush=True)
 csvout(out/"RESULTS.csv",result);save(out/"RESULTS.json",result)
if __name__=="__main__":main()
