"""Necessary local continuation checks on a saved empty case; no new routes."""
from pathlib import Path
import collections
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import key
from scripts.submission_comparisons import read,save,csvout,sha

def main():
 root=PROJECT/"outputs/arc/definitive/20261128T125420Z";folder=root/"N20/B08/driving";out=PROJECT/"outputs/arc/submission-evidence-20261129/empty-N20-B08-driving";out.mkdir(exist_ok=True)
 if (out/"COMPLETE.json").exists():return
 cat=read(folder/"catalogue.json");paths=cat["paths"];term={}
 for pid,p in paths.items():
  r=read(p["body_file"])["routes"][0];cs=r["geometry"]["coordinates"];ns=r["legs"][0]["annotation"]["nodes"];term[pid]=[key(dict(nodes=ns[-2:],coords=cs[-2:])),key(dict(nodes=ns[:2],coords=cs[:2]))]
 rows=[]
 for stop in range(1,21):
  inc=[p for p in paths.values() if p["destination"]==stop];outs=[p for p in paths.values() if p["origin"]==stop];valid=missing=badnodes=long=total=0;examples=[]
  for a in inc:
   for b in outs:
    if a["origin"]==b["destination"] and a["origin"]!=0:continue
    total+=1;w=cat["transitions"].get(key([stop,term[a["id"]][0],term[b["id"]][1]]))
    if not w:missing+=1;continue
    valid+=bool(w["valid"]);badnodes+=w["expected_nodes"]!=w["witness_nodes"];long+=w["witness_distance_m"]>=10
    if not w["valid"] and len(examples)<3:examples.append(dict(incoming=a["id"],outgoing=b["id"],**w))
  rows.append(dict(customer=stop,incoming_paths=len(inc),outgoing_paths=len(outs),eligible_in_out_pairs=total,accepted_continuations=valid,missing_certificates=missing,node_sequence_disagreements=badnodes,witness_at_least10m=long,examples=examples))
 failed=collections.Counter();identities=set();appearances=0
 for f in folder.iterdir():
  if not (f/"COMPLETE.json").exists():continue
  for r in read(f/"evaluated.json"):
   if r["id"] in identities:continue
   identities.add(r["id"]);appearances+=1
   for t in r["tours"]:
    for s,a,b in zip(t["order"],t["path_ids"],t["path_ids"][1:]):
     if not cat["transitions"].get(key([s,term[a][0],term[b][1]]),{}).get("valid",False):failed[s]+=1
 zero=[r["customer"] for r in rows if r["accepted_continuations"]==0];csvout(out/"CUSTOMERS.csv",rows);save(out/"EVIDENCE.json",dict(customers=rows,unique_retained_failed_solutions=appearances,failed_continuation_appearances_by_customer=dict(failed),zero_admissible_local_continuations=zero,interpretation="A zero is a necessary-local-condition infeasibility certificate only for the saved acquired-path/continuation-rule domain; not Barcelona graph disconnection or legal-access proof",new_queries=0,scientific_rules_changed=False,catalogue_sha256=sha(folder/"catalogue.json")));save(out/"COMPLETE.json",dict(script_sha256=sha(Path(__file__)),zero_admissible_local_continuations=zero));print("Zero admissible local continuations:",zero,"failed solutions",appearances)
if __name__=="__main__":main()
