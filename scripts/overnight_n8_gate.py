"""Read-only validation of all nine sealed N8 cases, no optimization."""
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save,sha,load_rules
from experiments.combined_rates_pilot import preflight,certify
from src.arc_routing.combined_pipeline import compile_catalogue
from src.arc_routing.spatial import load_context
from src.arc_routing.access_approximation import AccessContext
plan=read(PROJECT/'configs/overnight-plan.json');cohorts={};proof=[]
for ident,rel in plan['n8_sources'].items():
 folder=PROJECT/rel;d=read(folder/'COMPLETE.json');e=read(folder/'exact.json');meta=read(folder/'PREPARED.json');inst=read(folder/'instance.json');cat=read(folder/'catalogue.json');area=ident.split('|')[1]
 assert d['complete'] and e['complete'] and e['validation']['complete_deliveries'] and e['validation']['capacity_duration_continuity']
 assert d['optimization_seed']==101 and len(inst['clients'])==8 and sum(c['Demand'] for c in inst['clients'])==60
 assert len({tuple(s['location']) for s in cat['snaps']})==9
 assert sha(folder/'catalogue.json')==meta['catalogue_sha256']
 for job in (folder/'jobs').glob('*.json'):
  j=read(job);assert j['complete'] and j['iterations']==100 and j['patience']==20 and j['optimization_seed']==101
  assert j['validation']['complete_deliveries'] and j['validation']['capacity_duration_continuity']
 ih=sha(folder/'instance.json');assert area not in cohorts or cohorts[area]==ih;cohorts[area]=ih
 proof.append(dict(case=ident,source=rel,instance_sha256=ih,complete_sha256=sha(folder/'COMPLETE.json'),exact_sha256=sha(folder/'exact.json'),distinct_service_points=9,exact_vectors=d['exact_vectors']))
cfg=read(PROJECT/'configs/overnight-combined.json');receipt,b=preflight(cfg);assert receipt['ready']
f=PROJECT/plan['n8_sources']['8|B04|walking'];cat=read(f/'catalogue.json');inst=read(f/'instance.json')
for p in cat['paths'].values():p['ledger']=p.get('raw_ledger',p['ledger']);p['unit_lengths_m']=p.get('raw_unit_lengths_m',p['unit_lengths_m'])
ctx=AccessContext(load_context(),b['walking'],'walking').bind(cat)
cat,index,partition,_=compile_catalogue(cat,ctx,b['walking']);_,_,rules,costfn=load_rules();row=read(f/'front.json')[0]
v=certify([row],cat,inst,rules['walking'],b['walking'],costfn,index,partition)
save(PROJECT/'outputs/overnight-20261202/CERTIFIER_REPLAY.json',dict(validation=v,original_source=str(f/'front.json'),one_actual_retained_row=True))
save(PROJECT/'outputs/overnight-20261202/N8_GATE.json',dict(ready=True,cases=proof,cohorts=cohorts,partial_return_domain_evidence='DOMAIN_IMPACT.json',faster_certifier_replay='CERTIFIER_REPLAY.json',scope='Nine complete N8 cases; certified exact finite-domain references; matched seed101/100iterations/patience20; not global road-network optimality'))
print('N8 gate passed: nine cases; actual certificate replay passed')
