"""Arc-domain adapter to the unchanged fixed-portfolio robustness procedure."""
from types import SimpleNamespace
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save,sha,key

def run_robustness(cat,instance,field,provenance,optimization,out,data,settings):
 from statistical_campaign import robustness
 mode=field.rsplit('-',1)[1];model=field[10:-(len(mode)+1)];years=list(range(int(field[:4]),int(field[5:9])+1))
 original=read(optimization/'evaluated.json');rows=[r for r in original if r['feasible']];coefficients=[];portfolio=[]
 for i,row in enumerate(rows):
  units={}
  for pid in row['path_ids']:
   for u,l in cat['paths'][pid]['unit_lengths_m'].items():units[u]=units.get(u,0.)+l
  coefficients.append({'unit_lengths_m':units})
  lengths={name:row[name] for name in ('valid_linear_m','invalid_denominator_m','intersection_m')};lengths.update(annotated_m=row['distance_m'],unassociated_m=row['unknown_m'])
  portfolio.append(dict(physical_identity=row['id'],plan=[i],objectives=row['objectives'],lengths=lengths,coverage=row['coverage'],original_customer_plan=row['plan'],physical_path_ids=row['path_ids']))
 # Synthetic plan=[i] indexes an aggregate coefficient record, never a new tour.
 # No exact closed-tour enumeration is applicable to this new search domain.
 adapter=optimization/'robustness_input';adapter.mkdir(exist_ok=True);save(adapter/'portfolio.json',portfolio)
 fitted=read(provenance['file']);d=SimpleNamespace(clients=instance['clients'],model=model,bandwidth=fitted.get('bandwidth_km'),coefficients=coefficients)
 cfg=dict(settings,_exact_enabled=False,exact_n8_robustness=False,_sources={'model':sha(PROJECT/'src/science/historical_models.py'),'population':sha(PROJECT/'src/science/statistical_data.py'),'procedure':sha(PROJECT/'src/science/statistical_campaign.py'),'population_payload':key(data)},_cache_root=str(PROJECT/'cache/arc'))
 out.mkdir(parents=True,exist_ok=True)
 robustness(d,data,cfg,out,adapter,mode,years)
 save(out/'ADAPTER.json',{'portfolio_solutions':len(portfolio),'search_domain':'discovered arc/path portfolio only','exact_domain':False,'coefficient_aggregation':'sum traversed selected physical-path unit lengths, multiplicity preserved','fitting_source':provenance,'unchanged_procedure_sha256':cfg['_sources']['procedure'],'bootstrap_replicates':cfg['bootstrap_replicates'],'no_reoptimization':True})
