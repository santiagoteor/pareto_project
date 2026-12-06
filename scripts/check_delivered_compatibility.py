"""Bounded production delivery compatibility; no statistical fitting or routing."""
import csv,json,hashlib,time
from collections import defaultdict,Counter
from pathlib import Path
from bootstrap import DATA,PROJECT,activate
activate()
from rates.counts import load_weights,corridor_counts
from rates.lengths import junction_overlaps
from rates.junctions import load_segments
from src.arc_routing.spatial import load_context
from src.arc_routing.common import load_rules
from experiments.combined_rates_pilot import preflight

def main():
 start=time.perf_counter();out=PROJECT/'outputs/rates/delivery';report={'compatible':False,'statistical_fits':0,'routing_queries':0};dest=out/'COMPATIBILITY.json'
 def save():dest.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
 def rows(p):return list(csv.DictReader(Path(p).open(encoding='utf-8-sig',newline='')))
 def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
 try:
  hist=DATA/'outputs/harmonized-history';support=hist/'support';inputs=read(PROJECT/'outputs/rates/inputs.json')
  report['source_hashes']={n:{'expected':h,'actual':sha(hist/n if n=='events_enriched.json' else support/n)} for n,h in inputs.items()};assert all(v['expected']==v['actual'] for v in report['source_hashes'].values())
  inv=PROJECT/'resources/weighted-inventory-v1';manifest=read(inv/'MANIFEST.json');assert sha(inv/'EVENT_WEIGHTS.csv')==manifest['files']['EVENT_WEIGHTS.csv'];report['event_weights_sha256']=sha(inv/'EVENT_WEIGHTS.csv')
  uf=read(support/'units.geojson')['features'];units={f['properties']['id']:f['properties'] for f in uf};events=read(hist/'events_enriched.json');assignment,weights=load_weights(events,inv/'EVENT_WEIGHTS.csv');assert assignment=='cascada'
  for kind,filename in [('corridor','conteos_corredor.csv'),('intersection','conteos_cruce.csv')]:
   actual=corridor_counts(events,weights,[u for u,v in units.items() if v['type']==kind]);published={(r['unit'],int(r['year']),r['group']):float(r['weighted_events']) for r in rows(PROJECT/'outputs/rates'/filename)}
   errors=[str(k) for k in set(actual)|set(published) if abs(float(actual.get(k,0))-published.get(k,0))>1e-10];assert not errors,errors[:5]
   report[kind+'_count_replay']={'matches':True,'nonzero_cells':len(published),'total_mass_by_group':{g:sum(float(v) for (u,y,group),v in actual.items() if group==g) for g in ['motorised','cycling','pedestrian']}}
  features=rows(PROJECT/'outputs/rates/corredores_variables.csv');feature={r['unit']:r for r in features};legacy=[r for r in features if not r['exclusion'] and r['denominator_valid']=='False'];excluded=[r for r in features if r['exclusion']=='longitud_solapada_con_cruce'];assert len(legacy)==147 and len(excluded)==23
  corrected={r['unit'] for r in features if float(r['solape_cruce_m'])>1e-6};axes=read(support/'axes.geojson')['features'];segment_features=read(support/'segments.geojson')['features']
  overlaps=junction_overlaps(uf,[f for f in axes if f['properties']['unit'] in corrected],load_segments(segment_features))
  for r in features:
   assert abs(float(r['reference_km'])-units[r['unit']]['reference_km'])<1e-10
   assert abs(float(r['longitud_km'])-(float(r['reference_km'])-float(r['solape_cruce_m'])/1000))<1e-10
   if r['unit'] in corrected:assert abs(overlaps.get(r['unit'],0)-float(r['solape_cruce_m']))<1e-6
  cfg=read(PROJECT/'configs/combined-rates-pilot.json');receipt,bundles=preflight(cfg);assert not receipt['missing'] and not receipt['invalid'];assert set(bundles)==set(cfg['modes'])
  for mode,b in bundles.items():
   for r in legacy:assert r['unit'] in b.corridor_rates([r['unit']]) and float(r['longitud_km'])>1e-9
   for r in excluded:
    assert b.payload['corridors'][r['unit']]['mean'] is None
    try:b.corridor_rates([r['unit']])
    except ValueError:pass
    else:raise AssertionError('Unknown coefficient accepted')
  excluded_ids={r['unit'] for r in excluded};assert not any(any(u in excluded_ids for u in w) for w in weights.values())
  report['denominators']={'legacy_flag_false_fitted':147,'corrected_exclusions':23,'excluded_event_mass':0,'corrected_corridors':len(corrected),'overlap_m':sum(overlaps.values()),'legacy_flags_not_used_as_veto':True,'unknowns_still_rejected':True,'affected_legacy_units':[r['unit'] for r in legacy],'excluded_units':sorted(excluded_ids)}
  mapping=read(PROJECT/cfg['intersection_groups']);signatures=defaultdict(set)
  for j,p in mapping.items():assert units[j]['type']=='intersection';signatures[p].add(tuple(units[j]['signature']))
  assert all(len(s)==1 for s in signatures.values());report['physical_mapping']={'J':len(mapping),'P':len(signatures),'literal_levels_consistent':True}
  # Check the actual routing mapper uses these same files; do not rebuild geometry.
  print('Loading existing routing context...',flush=True);context=load_context();assert context.ev.spatial_run.resolve()==support.resolve();assert set(context.units)==set(units)
  for uid in feature:assert context.units[uid]['reference_km']==units[uid]['reference_km']
  report['routing_support']={'same_support_directory':str(support),'same_units':True,'same_relations_and_axes':True,'delivered_support_opt_in':True,'full_tour_strict_partition_and_unknown_rate_gate':'existing compile_catalogue/evaluate_combined remains required for every acquired path/tour; unavailable geometry is not certified'}
  report['compatible']=True;report['seconds']=time.perf_counter()-start;save();print(json.dumps({k:v for k,v in report.items() if k not in ['source_hashes','denominators']},ensure_ascii=True),flush=True)
 except Exception as e:report['error']=repr(e);save();raise
if __name__=='__main__':main()
