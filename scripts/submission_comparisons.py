"""Read-only common-portfolio, coverage and search-history evidence."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import argparse,csv,json,hashlib,time,math
from pathlib import Path
import numpy as np
from bootstrap import activate,PROJECT
activate()
from statistical import pareto
from src.arc_routing.common import load_rules,key

def read(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,d):Path(p).write_text(json.dumps(d,indent=2,allow_nan=False),encoding="utf-8")
def csvout(p,rr):
 if not rr:return
 kk=sorted(set().union(*(r.keys() for r in rr)))
 with Path(p).open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,kk);w.writeheader();w.writerows({k:json.dumps(v) if isinstance(v,(list,dict)) else v for k,v in r.items()} for r in rr)
def unique(vv):
 out=[]
 for v in sorted(vv):
  if not any(abs(v[0]-u[0])<=1e-9 and abs(v[1]-u[1])<=1e-9 for u in out):out.append(v)
 return out
def frontidx(c,h,mask=None):
 ii=np.arange(len(c)) if mask is None else np.flatnonzero(mask)
 return [int(ii[j]) for j in pareto(c[ii],h[ii])] if len(ii) else []
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);ap.add_argument("--sizes",type=int,nargs="+",default=[8,20]);a=ap.parse_args();out=a.out;out.mkdir(parents=True,exist_ok=True);root=PROJECT/"outputs/arc/definitive/20261128T125420Z";prov=read(root/"fields_provenance.json");_,_,rules,costfn=load_rules();cfg=read(root/"config.json")
 spec=dict(sizes=a.sizes,areas=cfg["neighborhoods"],modes=cfg["modes"],periods=cfg["periods"],selection="All complete N8/N20 group-windows, not chosen by outcomes",coverage_conditions=["A: valid fraction at least cheapest-vector anchor; unknown metres no greater","B: A and total linear omission no greater"],anchors="All distinct coverage/unknown/omission signatures among original cheapest objective-vector ties",scope="Diagnostic finite subsets; original objectives/results unchanged; no safety-equivalence claim")
 if (out/"SPEC.json").exists():assert read(out/"SPEC.json")==spec
 else:save(out/"SPEC.json",spec)
 for n in a.sizes:
  for b in cfg["neighborhoods"]:
   for m in cfg["modes"]:
    folder=root/f"N{n}"/b/m;catfile=folder/"catalogue.json"
    if not catfile.exists():continue
    cat=read(catfile);inst=read(folder.parent/"instance.json");rule=rules[m];paths=cat["paths"];term={};bodyproof={}
    for pid,p in paths.items():
     body=read(p["body_file"]);r=body["routes"][0];coords=r["geometry"]["coordinates"];nodes=r["legs"][0]["annotation"]["nodes"]
     term[pid]=[key(dict(nodes=nodes[-2:],coords=coords[-2:])),key(dict(nodes=nodes[:2],coords=coords[:2]))];bodyproof[pid]=dict(file=p["body_file"],sha256=sha(p["body_file"]))
    for period in cfg["periods"]:
     d=out/f"N{n}-{b}-{m}-{period}"
     if (d/"COMPLETE.json").exists():continue
     labels=[f for f in prov if f.startswith(period+"-") and f.endswith("-"+m)];assert all((folder/f/"COMPLETE.json").exists() for f in labels),"Group is incomplete"
     d.mkdir(exist_ok=True);pool={};sources=[];original={}
     for f in labels:
      source=folder/f/"evaluated.json";original[f]=read(folder/f/"front.json")
      for r in read(source):
       if not r["feasible"]:continue
       if r["id"] in pool:assert abs(pool[r["id"]]["objectives"][0]-r["objectives"][0])<1e-8
       else:pool[r["id"]]=r
      sources.append(dict(file=str(source),sha256=sha(source)))
     if not pool:
      empty=[dict(size=n,neighborhood=b,mode=m,period=period,field=f,pool=0,original_vectors=0,shared_vectors=0,original_vectors_absent=0,new_vectors=0,premium_eur=None,H_min=None,units=prov[f]["units"],status="No feasible retained solution; not a zero-cost or zero-index outcome") for f in labels]
      badjobs=[]
      for f in labels:
       for j in read(folder/f/"search_jobs.json"):badjobs.append(dict(size=n,neighborhood=b,mode=m,field=f,method=j["method"],alpha=j["alpha"],epsilon=j["epsilon"],seed=j["seed"],iterations=j["native_iterations_completed"],returned_feasible=j["returned_feasible"],seconds=j["seconds"],proposals=j["stats"].get("path_proposals",0),distinct_plans=j["stats"].get("distinct_plans",0),archive_logging_available=False))
      csvout(d/"COMMON.csv",empty);csvout(d/"SEARCH_JOBS.csv",badjobs);save(d/"SOURCE.json",dict(sources=sources,catalogue=str(catfile),catalogue_sha256=sha(catfile),solutions=0));save(d/"COMPLETE.json",dict(status="Empty feasible pool documented, not repaired",script_sha256=sha(Path(__file__)),files={p.name:sha(p) for p in d.iterdir() if p.is_file()}));print(d.name,"no feasible retained solution",flush=True);continue
     rr=list(pool.values());count=len(rr);C=np.array([r["objectives"][0] for r in rr]);cov=np.array([r["coverage"] for r in rr]);U=np.array([r["unknown_m"] for r in rr]);E=np.array([r["distance_m"]-r["valid_linear_m"] for r in rr]);ids=[r["id"] for r in rr];byid={v:i for i,v in enumerate(ids)};pids=list(paths);pi={pid:i for i,pid in enumerate(pids)};ix=np.full((count,max(len(r["path_ids"]) for r in rr)),len(pids),dtype=np.int32)
     for i,r in enumerate(rr):ix[i,:len(r["path_ids"])]=[pi[v] for v in r["path_ids"]]
     maxcash=0.;joins=0;maxdur=0.;checked=0
     for r in rr:
      assert sorted(i for tour in r["plan"] for i in tour)==list(range(1,n+1));total=0.;flat=[]
      for tour in r["tours"]:
       order=tour["order"];pp=[paths[i] for i in tour["path_ids"]];flat.extend(tour["path_ids"]);assert len(pp)==len(order)+1;chain=[0,*order,0];load=sum(inst["clients"][i-1]["Demand"] for i in order);duration=rule.preparation_min+rule.service_min*len(order)+sum(p["duration_s"] for p in pp)/60;assert load<=rule.capacity+1e-8 and duration<=rule.maximum_duration_min+1e-8
       for u,v,p in zip(chain,chain[1:],pp):assert p["origin"]==u and p["destination"]==v
       for stop,pa,pb in zip(order,tour["path_ids"],tour["path_ids"][1:]):
        witness=cat["transitions"].get(key([stop,term[pa][0],term[pb][1]]));assert witness and witness["valid"];assert witness["expected_nodes"]==witness["witness_nodes"];joins+=1
       _,_,money=costfn(distance_km=sum(p["distance_m"] for p in pp)/1000,total_duration_min=duration,route_count=1,route_start_time_per_route_min=rule.preparation_min,cost_per_km=rule.cost_per_km,labor_cost_per_hour=rule.labor_per_hour);total+=money;maxdur=max(maxdur,abs(duration-tour["duration_min"]))
      assert flat==r["path_ids"];maxcash=max(maxcash,abs(total-r["objectives"][0]));checked+=1
     assert maxcash<1e-8 and maxdur<1e-8
     source=dict(sources=sources,catalogue=str(catfile),catalogue_sha256=sha(catfile),instance_sha256=sha(folder.parent/"instance.json"),pool_identity_sha256=key(ids),solutions=count,monetary_max_error=maxcash,duration_max_error=maxdur,checked_solutions=checked,checked_service_continuations=joins,body_provenance=bodyproof,no_new_OSRM_requests=True)
     reuse=(n==8 and b=="B04" and m=="cycling" and period=="2024-2025");old=PROJECT/"outputs/arc/article-progress-20261129/common-portfolio";cached=None
     if reuse:
      receipt=read(old/"SOURCE.json");assert receipt["sources"]==sources and receipt["catalogue_sha256"]==sha(catfile);cached=read(old/"PLOT_DATA.json");assert np.max(np.abs(C-np.array(cached["cost"])))<1e-9;source["reused_prior_field_scores"]=str(old)
     comparisons=[];guards=[];fronts={};search=[];seedrows=[]
     for f in labels:
      fit=read(prov[f]["file"]);rates=dict(zip(fit["unit_ids"],fit["rates"]));HP=np.array([sum(l/1000*rates[u] for u,l in paths[pid]["unit_lengths_m"].items()) for pid in pids]+[0.]);H=np.asarray(cached["fields"][f]) if cached else HP[ix].sum(axis=1);ff=frontidx(C,H);vv=unique([[float(C[i]),float(H[i])] for i in ff]);ov=unique([r["objectives"] for r in original[f]])
      for i in ff:assert not np.any((C<=C[i]+1e-9)&(H<=H[i]+1e-9)&((C<C[i]-1e-9)|(H<H[i]-1e-9)))
      for r in original[f]:assert abs(H[byid[r["id"]]]-r["objectives"][1])<1e-8
      low=min(ff,key=lambda i:(H[i],C[i],ids[i]));cheap=min(ff,key=lambda i:(C[i],H[i],ids[i]));left=sum(not any(abs(v[0]-u[0])<=1e-9 and abs(v[1]-u[1])<=1e-9 for u in vv) for v in ov);entered=sum(not any(abs(v[0]-u[0])<=1e-9 and abs(v[1]-u[1])<=1e-9 for u in ov) for v in vv)
      comparisons.append(dict(size=n,neighborhood=b,mode=m,period=period,field=f,pool=count,original_vectors=len(ov),shared_vectors=len(vv),original_vectors_absent=left,new_vectors=entered,premium_eur=float(C[low]-C[cheap]),H_at_cheapest=float(H[cheap]),H_min=float(H[low]),units=prov[f]["units"]));fronts[f]=[dict(id=ids[i],objectives=[float(C[i]),float(H[i])]) for i in ff]
      anchor=min(original[f],key=lambda r:(r["objectives"][0],r["objectives"][1]));ties=[r for r in original[f] if all(abs(x-y)<=1e-9 for x,y in zip(r["objectives"],anchor["objectives"]))];signatures={}
      for r in ties:signatures.setdefault((round(r["coverage"],9),round(r["unknown_m"],6),round(r["distance_m"]-r["valid_linear_m"],6)),r)
      for si,r in enumerate(signatures.values()):
       for guard in ["A","B"]:
        mask=(cov>=r["coverage"]-1e-9)&(U<=r["unknown_m"]+1e-6)
        if guard=="B":mask &= E<=r["distance_m"]-r["valid_linear_m"]+1e-6
        ii=frontidx(C,H,mask);assert ii;z=min(ii,key=lambda i:(H[i],C[i],ids[i]));c=min(ii,key=lambda i:(C[i],H[i],ids[i]));guards.append(dict(size=n,neighborhood=b,mode=m,period=period,field=f,guard=guard,anchor_signature=si,anchor_support_signatures=len(signatures),anchor_ties=len(ties),anchor_id=r["id"],eligible=int(mask.sum()),shared_pool=count,vectors=len(unique([[float(C[i]),float(H[i])] for i in ii])),premium_eur=float(C[z]-C[c]),H_min=float(H[z]),unconditioned_H_min=float(H[low]),unconditioned_low_retained=bool(mask[low]),low_id=ids[z],low_coverage=float(cov[z]),low_unknown_m=float(U[z])))
      jobs=read(folder/f/"search_jobs.json");seeds={};eps={}
      for j in jobs:
       histories=j.get("improvement_history",[]);it=[e for e in histories if e["stage"]=="m3_ils_iteration"];last=next((e["arc_monitor"]["current_front_objectives"] for e in reversed(histories) if "arc_monitor" in e),[]);seeds.setdefault(j["seed"],[]).extend(last)
       search.append(dict(size=n,neighborhood=b,mode=m,field=f,method=j["method"],alpha=j["alpha"],epsilon=j["epsilon"],seed=j["seed"],iterations=j["native_iterations_completed"],last_accepted=max([e["detail"]["iteration"] for e in it if e["detail"].get("accepted")]+[0]),accepted_at_cap=any(e["detail"].get("accepted") and e["detail"]["iteration"]==cfg["search"]["iterations"] for e in it),returned_feasible=j["returned_feasible"],epsilon_returned_feasible=j.get("returned_epsilon_feasible"),epsilon_feasible_discovered=j.get("epsilon_feasible_discovered"),seconds=j["seconds"],proposals=j["stats"].get("path_proposals",0),distinct_plans=j["stats"].get("distinct_plans",0),archive_logging_available=bool(last)))
      for seed,ss in seeds.items():
       v=unique(ss);aC=np.array([x[0] for x in v]);aH=np.array([x[1] for x in v]);ii=frontidx(aC,aH);svec=[[float(aC[i]),float(aH[i])] for i in ii];attained=sum(any(abs(v[0]-u[0])<=1e-9 and abs(v[1]-u[1])<=1e-9 for u in svec) for v in ov);seedrows.append(dict(size=n,neighborhood=b,mode=m,field=f,seed=seed,recorded_seed_vectors=len(svec),official_vectors=len(ov),official_vectors_attained=attained,scope="Union of last recorded per-job feasible archives; not a full per-seed evaluation trace"))
     csvout(d/"COMMON.csv",comparisons);csvout(d/"COVERAGE_CONDITIONS.csv",guards);csvout(d/"SEARCH_JOBS.csv",search);csvout(d/"SEED_ARCHIVES.csv",seedrows);save(d/"FRONTS.json",fronts);save(d/"SOURCE.json",source);save(d/"COMPLETE.json",dict(script_sha256=sha(Path(__file__)),files={p.name:sha(p) for p in d.iterdir() if p.is_file()}));print(d.name,count,"feasible physical solutions checked",flush=True)
 for name in ["COMMON.csv","COVERAGE_CONDITIONS.csv","SEARCH_JOBS.csv","SEED_ARCHIVES.csv"]:
  allrows=[]
  for f in sorted(out.glob("N*/"+name)):allrows.extend(csv.DictReader(f.open(encoding="utf-8")))
  csvout(out/name,allrows)
 print("Completed",out,flush=True)
if __name__=="__main__":main()
