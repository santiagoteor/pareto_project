"""Extend unchanged common-portfolio/support controls to the corrected N20 cell."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from scripts.submission_comparisons import read,save,sha,csvout,unique,frontidx
from src.arc_routing.common import key,load_rules
from src.arc_routing.catalogue import continuation_valid
from experiments.arc_extension import hydrate
P=PROJECT;ROOT=P/'outputs/arc/continuity-20261130/N20';OUT=P/'outputs/arc/alignment-20261130/corrected-common';OUT.mkdir(exist_ok=True);assert (ROOT/'COMPLETE.json').exists();folder=ROOT/'N20/B08/driving';cat=hydrate(folder/'catalogue.json');paths=cat['paths'];prov=read(ROOT/'fields_provenance.json');_,_,rules,costfn=load_rules();rule=rules['driving'];inst=read(folder.parent/'instance.json')
for period in ['2024-2025','2023-2025']:
 d=OUT/period;d.mkdir(exist_ok=True)
 if (d/'COMPLETE.json').exists():continue
 labels=[f for f in prov if f.startswith(period)];pool={};original={};sources=[]
 for label in labels:
  original[label]=read(folder/label/'front.json');f=folder/label/'evaluated.json';sources.append(dict(file=str(f),sha256=sha(f)))
  for r in read(f):
   if r['feasible']:
    if r['id'] in pool:assert abs(pool[r['id']]['objectives'][0]-r['objectives'][0])<1e-8
    else:pool[r['id']]=r
 rr=list(pool.values());ids=[r['id'] for r in rr];byid={v:i for i,v in enumerate(ids)};C=np.array([r['objectives'][0] for r in rr]);cov=np.array([r['coverage'] for r in rr]);U=np.array([r['unknown_m'] for r in rr]);E=np.array([r['distance_m']-r['valid_linear_m'] for r in rr]);pids=list(paths);pi={pid:i for i,pid in enumerate(pids)};ix=np.full((len(rr),max(len(r['path_ids']) for r in rr)),len(pids),dtype=np.int32);maxerror=0.;joins=0
 for i,r in enumerate(rr):
  ix[i,:len(r['path_ids'])]=[pi[p] for p in r['path_ids']];assert sorted(j for t in r['plan'] for j in t)==list(range(1,21));money=0
  for t in r['tours']:
   pp=[paths[z] for z in t['path_ids']];chain=[0,*t['order'],0];assert all(p['origin']==a and p['destination']==b for a,b,p in zip(chain,chain[1:],pp));assert all(continuation_valid(cat,s,a,b) for s,a,b in zip(t['order'],t['path_ids'],t['path_ids'][1:]));joins+=len(t['order']);duration=rule.preparation_min+rule.service_min*len(t['order'])+sum(p['duration_s'] for p in pp)/60;assert duration<=rule.maximum_duration_min+1e-8;assert sum(inst['clients'][j-1]['Demand'] for j in t['order'])<=rule.capacity;_,_,cost=costfn(distance_km=sum(p['distance_m'] for p in pp)/1000,total_duration_min=duration,route_count=1,route_start_time_per_route_min=rule.preparation_min,cost_per_km=rule.cost_per_km,labor_cost_per_hour=rule.labor_per_hour);money+=cost
  maxerror=max(maxerror,abs(money-r['objectives'][0]))
 assert maxerror<1e-8
 common=[];guards=[];fronts={}
 for label in labels:
  fit=read(prov[label]['file']);rates=dict(zip(fit['unit_ids'],fit['rates']));hp=np.array([sum(l/1000*rates[u] for u,l in paths[pid]['unit_lengths_m'].items()) for pid in pids]+[0]);H=hp[ix].sum(axis=1);ff=frontidx(C,H);vv=unique([[float(C[i]),float(H[i])] for i in ff]);ov=unique([r['objectives'] for r in original[label]])
  for r in original[label]:assert abs(H[byid[r['id']]]-r['objectives'][1])<1e-8
  low=min(ff,key=lambda i:(H[i],C[i],ids[i]));cheap=min(ff,key=lambda i:(C[i],H[i],ids[i]));same=lambda v,u:all(abs(x-y)<=1e-9 for x,y in zip(v,u));common.append(dict(size=20,neighborhood='B08',mode='driving',period=period,field=label,pool=len(rr),original_vectors=len(ov),shared_vectors=len(vv),original_vectors_absent=sum(not any(same(v,u) for u in vv) for v in ov),new_vectors=sum(not any(same(v,u) for u in ov) for v in vv),premium_eur=float(C[low]-C[cheap]),H_at_cheapest=float(H[cheap]),H_min=float(H[low]),units=prov[label]['units']));fronts[label]=[dict(id=ids[i],objectives=[float(C[i]),float(H[i])]) for i in ff]
  anchor=min(original[label],key=lambda r:(*r['objectives'],r['id']));signatures={}
  for r in original[label]:
   if same(r['objectives'],anchor['objectives']):signatures.setdefault((round(r['coverage'],9),round(r['unknown_m'],6),round(r['distance_m']-r['valid_linear_m'],6)),r)
  for si,r in enumerate(signatures.values()):
   for g in ['A','B']:
    mask=(cov>=r['coverage']-1e-9)&(U<=r['unknown_m']+1e-6)
    if g=='B':mask &= E<=r['distance_m']-r['valid_linear_m']+1e-6
    ii=frontidx(C,H,mask);assert ii;z=min(ii,key=lambda i:(H[i],C[i],ids[i]));guards.append(dict(size=20,neighborhood='B08',mode='driving',period=period,field=label,guard=g,anchor_signature=si,conditional_H_min=float(H[z]),unconditioned_H_min=float(H[low]),pool_minimum_lost=bool(H[z]>H[low]+1e-9)))
 csvout(d/'COMMON.csv',common);csvout(d/'COVERAGE_CONDITIONS.csv',guards);save(d/'FRONTS.json',fronts);save(d/'SOURCE.json',dict(sources=sources,catalogue_sha256=sha(folder/'catalogue.json'),pool_identity_sha256=key(ids),solutions_checked=len(rr),service_continuations_checked=joins,maximum_cost_replay_error=maxerror,no_new_routes_or_fits=True));save(d/'COMPLETE.json',dict(script_sha256=sha(Path(__file__))));print(period,len(rr),'solutions checked',flush=True)
common=[];guards=[]
import csv
for d in sorted(OUT.iterdir()):
 if not d.is_dir():continue
 common.extend(csv.DictReader((d/'COMMON.csv').open()));guards.extend(csv.DictReader((d/'COVERAGE_CONDITIONS.csv').open()))
csvout(OUT/'COMMON.csv',common);csvout(OUT/'COVERAGE_CONDITIONS.csv',guards)
changed=sum(int(r['new_vectors'])>0 or int(r['original_vectors_absent'])>0 for r in common);loss={}
for g in ['A','B']:
 groups={}
 for r in guards:
  if r['guard']==g:groups.setdefault(r['field'],[]).append(r['pool_minimum_lost']=='True')
 assert all(all(v)==any(v) for v in groups.values()),'Anchor-dependent counts must be reported separately'
 loss[g]=sum(all(v) for v in groups.values())
save(OUT/'SUMMARY.json',dict(corrected_fields=len(common),fronts_changed=changed,pool_minimum_lost=loss,combined_N20_fronts_changed=70+changed,combined_N20_A=69+loss['A'],combined_N20_B=70+loss['B'],combined_usable_cases_N8_N20=168,method_unchanged=True));print(read(OUT/'SUMMARY.json'))
