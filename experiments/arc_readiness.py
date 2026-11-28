"""Focused pre-definitive evidence. Reads frozen pilots; no campaign resumption."""
import argparse,csv,json,time,math,itertools
from collections import Counter,defaultdict
from pathlib import Path
from datetime import datetime,timezone
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save,sha,key
from framework import dominates
PILOTS=[PROJECT/'outputs/arc/N8/20261128T105526Z_arc-pilot',PROJECT/'outputs/arc/N8/20261128T110536Z_arc-pilot',PROJECT/'outputs/arc/N20/20261128T112156Z_arc-pilot']
def relation_inventory(out):
 import osmium,importlib.metadata
 glims=Path('E:/UPV/Proyectos/GLIMS');city=glims/'data/osrm/barcelona.osm.pbf';parent=glims/'data/osrm/spain-latest.osm.pbf'
 class City(osmium.SimpleHandler):
  def __init__(self):super().__init__();self.ways=set();self.types=Counter();self.relations=0;self.restrictions=[];self.examples=[]
  def way(self,w):self.ways.add(w.id)
  def relation(self,r):
   self.relations+=1;tags=dict(r.tags);self.types[tags.get('type','missing')]+=1
   if tags.get('type')=='restriction':self.restrictions.append({'id':r.id,'tags':tags})
   if len(self.examples)<5:self.examples.append({'id':r.id,'tags':tags})
 t=time.perf_counter();c=City();c.apply_file(str(city),locations=False)
 result={'city_file':str(city),'city_sha256':sha(city),'city_ways':len(c.ways),'city_relations':c.relations,'city_relation_types':dict(c.types),'city_restrictions':c.restrictions,'reader':'pyosmium '+importlib.metadata.version('osmium'),'elapsed_city_seconds':time.perf_counter()-t}
 save(out/'RELATIONS.json',result);save(PROJECT/'docs/ARC_EXTENSION_PROGRESS.json',{'stage':'country relation provenance','output':str(out),'city_relation_count':c.relations,'definitive_started':False})
 class Parent(osmium.SimpleHandler):
  def __init__(self):super().__init__();self.total=0;self.types=Counter();self.local=[];self.node_refs=set()
  def relation(self,r):
   self.total+=1;tags=dict(r.tags);self.types[tags.get('type','missing')]+=1
   if tags.get('type')!='restriction':return
   ways=[m.ref for m in r.members if m.type=='w']
   if ways and all(w in c.ways for w in ways):
    ms=[{'type':m.type,'ref':m.ref,'role':m.role} for m in r.members]
    self.local.append({'id':r.id,'version':r.version,'tags':tags,'members':ms})
    self.node_refs.update(m['ref'] for m in ms if m['type']=='n')
 if parent.exists():
  p=Parent();p.apply_file(str(parent),locations=False)
  class Nodes(osmium.SimpleHandler):
   def __init__(self):super().__init__();self.found=set()
   def node(self,n):
    if n.id in p.node_refs:self.found.add(n.id)
  ns=Nodes();ns.apply_file(str(city),locations=False)
  complete=[r for r in p.local if all(m['ref'] in ns.found for m in r['members'] if m['type']=='n')]
  result.update(parent_file=str(parent),parent_sha256=sha(parent),parent_relations=p.total,parent_relation_types=dict(p.types),parent_restrictions_with_all_city_ways=len(p.local),complete_local_restrictions=len(complete),incomplete_local_restrictions=len(p.local)-len(complete),elapsed_total_seconds=time.perf_counter()-t)
  save(out/'LOCAL_PARENT_RESTRICTIONS.json',complete)
  if c.relations==0 and complete:result['finding']='Relations missing in city input, not evidence that Barcelona has no restrictions; local country source contains complete member-ID-compatible restrictions. Exact city extraction command/snapshot coherence not yet established.'
 save(out/'RELATIONS.json',result);return result
def interval(paths,terms):
 # Exact scalarization envelope of the AVAILABLE OD alternatives only.
 envelopes={}
 for i,p in enumerate(paths):
  lo,hi=0.,1.
  ci,hi0=terms[p]
  for q in paths:
   if q==p:continue
   cj,hj=terms[q];a=ci-cj;b=(hi0-ci)-(hj-cj)
   if abs(b)<1e-14:
    if a>1e-12:lo,hi=1.,0.;break
   elif b>0:hi=min(hi,-a/b)
   else:lo=max(lo,-a/b)
  envelopes[p]=[max(0.,lo),min(1.,hi)] if lo<=hi+1e-12 else None
 return envelopes
def finite_evidence(out):
 rows=[];curves=[];probes=[];enrichment=[]
 for run in PILOTS:
  if not (run/'COMPLETE.json').exists():continue
  cats=read(run/'catalogue_summary.json');fits=read(run/'fields_provenance.json')
  for s in read(run/'summary.json'):
   label=s['field'];mode=s['mode'];folder=run/label;catalogue=read(run/(mode+'_catalogue.json'));field=read(fits[label]['file']);rates=dict(zip(field['unit_ids'],field['rates']));curve=read(folder/'convergence.json');cs,hs=[v/1.01 for v in curve['reference']]
   terms={pid:(p['travel_cost_eur']/cs,sum(l/1000*rates[u] for u,l in p['unit_lengths_m'].items())/hs) for pid,p in catalogue['paths'].items()}
   unsupported=[]
   for pair in catalogue['pairs']:
    env=interval(pair['paths'],terms)
    for pid,valid in env.items():
     v=terms[pid]
     if valid is None and not any(dominates(terms[q],v) for q in pair['paths'] if q!=pid):unsupported.append({'u':pair['u'],'v':pair['v'],'path':pid,'normalized_objectives':v})
   jobs=read(folder/'search_jobs.json');eps=[j for j in jobs if j['epsilon'] is not None]
   targets={j['epsilon'] for j in eps}
   base_label='2024-2025-observed-'+mode
   if base_label in fits:
    bfield=read(fits[base_label]['file']);brates=dict(zip(bfield['unit_ids'],bfield['rates']))
    bh={pid:sum(l/1000*brates[u] for u,l in p['unit_lengths_m'].items()) for pid,p in catalogue['paths'].items()}
    # Normalize each model by its own median-positive field as in acquisition.
    positive=sorted(v for v in rates.values() if v>0);scale=positive[len(positive)//2] if positive else 1.
    bpositive=sorted(v for v in brates.values() if v>0);bscale=bpositive[len(bpositive)//2] if bpositive else 1.
    for alpha in [.5,.9]:
     changed=0
     for pair in catalogue['pairs']:
      def pick(rr,rs):
       def score(pid):
        p=catalogue['paths'][pid]
        return ((1-alpha)*p['travel_cost_eur']/(12/3600)+alpha*(60*sum(l/1000*rr[u] for u,l in p['unit_lengths_m'].items())/rs+600*(p['distance_m']-p['valid_linear_m'])/1000),pid)
       return min(pair['paths'],key=score)
      changed+=pick(rates,scale)!=pick(brates,bscale)
     enrichment.append({'run':str(run),'field':label,'mode':mode,'alpha':alpha,'changed_existing_pool_choices':changed,'pairs':len(catalogue['pairs']),'domain':'Frozen available paths only, not model-specific OSRM acquisition or front sensitivity'})

   rows.append({'run':str(run),'field':label,'mode':mode,'size':read(run/'COMPLETE.json')['size'],'available_paths':len(catalogue['paths']),'unsupported_nondominated_od_paths':len(unsupported),'examples':unsupported[:8],'epsilon_targets':len(targets),'targets_missed_by_all_jobs':sum(not any(j['returned_epsilon_feasible'] for j in eps if j['epsilon']==t) for t in targets),'epsilon_jobs':len(eps),'epsilon_return_successes':sum(j.get('returned_epsilon_feasible') is True for j in eps),'epsilon_return_failures':sum(j.get('returned_epsilon_feasible') is False for j in eps),'failed_jobs_with_feasible_discovery':sum(j.get('returned_epsilon_feasible') is False and j.get('epsilon_feasible_discovered',0)>0 for j in eps),'native_seconds':sum(j['seconds'] for j in jobs)})
   samples=curve['curves']
   if samples:
    final=samples[-1]['hypervolume'];initial=samples[0]['hypervolume'];span=final-initial
    earliest=next((r for r in samples if r['hypervolume']>=initial+.99*span-1e-10),samples[-1])
    curves.append({'run':str(run),'field':label,'initial_hv':initial,'final_hv':final,'absolute_improvement':span,'evaluation_calls':samples[-1]['evaluation_calls'],'first_99pct_observed_gain_call':earliest['evaluation_calls'],'fraction_calls_at_99pct_gain':earliest['evaluation_calls']/samples[-1]['evaluation_calls'],'reference':curve['reference'],'limitation':'Pooled target/seed order, not a within-job convergence certificate'})
   # Acquisition sensitivity screening on frozen path POOL (not a new OSRM network optimum).
   if label.startswith('2024-2025-observed'):
    positives=sorted(v for v in rates.values() if v>0);scale=positives[len(positives)//2] if positives else 1
    base={}
    for alpha in [0,.25,.5,.75,.9,1.]:
     for guard in [0,300,600,1200]:
      chosen=[]
      for pair in catalogue['pairs']:
       def score(pid):
        p=catalogue['paths'][pid];econ=p['travel_cost_eur']/(12/3600);hist=sum(l/1000*rates[u] for u,l in p['unit_lengths_m'].items())/scale
        unsupported_m=p['distance_m']-p['valid_linear_m']
        return ((1-alpha)*econ+alpha*(60*hist+guard*unsupported_m/1000),pid)
       chosen.append(min(pair['paths'],key=score))
      base[alpha,guard]=chosen
    for (alpha,guard),chosen in base.items():
     reference=base[.5,600] if alpha not in (0,.9) else base[alpha,600]
     probes.append({'run':str(run),'mode':mode,'size':read(run/'COMPLETE.json')['size'],'alpha':alpha,'guard':guard,'changed_pool_choices':sum(a!=b for a,b in zip(chosen,reference)),'pairs':len(chosen),'domain':'Existing OD pool only; stock soft road/turn weighting not reconstructible from monetary cost; not an OSRM acquisition rerun'})
 save(out/'GUIDE_LIMITATIONS.json',rows);save(out/'CONVERGENCE_EVIDENCE.json',curves);save(out/'FROZEN_POOL_SENSITIVITY.json',probes);save(out/'FROZEN_POOL_MODEL_SCREEN.json',enrichment)
 return {'cases':len(rows),'cases_with_unsupported_od_paths':sum(r['unsupported_nondominated_od_paths']>0 for r in rows),'epsilon_jobs':sum(r['epsilon_jobs'] for r in rows),'epsilon_return_failures':sum(r['epsilon_return_failures'] for r in rows),'epsilon_targets':sum(r['epsilon_targets'] for r in rows),'targets_missed_by_all_jobs':sum(r['targets_missed_by_all_jobs'] for r in rows)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--relations',action='store_true');ap.add_argument('--out');a=ap.parse_args()
 out=Path(a.out) if a.out else PROJECT/'outputs/arc/readiness'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');out.mkdir(parents=True,exist_ok=True)
 save(PROJECT/'docs/ARC_EXTENSION_PROGRESS.json',{'status':'running','stage':'focused cached evidence','output':str(out),'definitive_started':False})
 summary=finite_evidence(out);save(out/'SUMMARY.json',summary);print('Finite evidence',summary,flush=True)
 if a.relations:
  relation_result=relation_inventory(out)
  summary['relations']={k:v for k,v in relation_result.items() if k not in ('city_restrictions','city_relation_types','parent_relation_types')}
 save(out/'SUMMARY.json',summary);save(PROJECT/'docs/ARC_EXTENSION_PROGRESS.json',{'status':'focused evidence available; definitive gate not approved by evidence yet','output':str(out),'summary':summary,'definitive_started':False})
 print(str(out),flush=True)
if __name__=='__main__':main()
