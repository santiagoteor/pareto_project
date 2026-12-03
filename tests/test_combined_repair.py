"""Focused numerical, exact-lineage and final-partition regressions."""
import copy,unittest
from types import SimpleNamespace
from bootstrap import activate
activate()
from src.arc_routing.spatial import delivered_classification
from src.arc_routing.combined_history import support_distance,require_partition
from src.arc_routing.combined_pipeline import compile_catalogue
from tests.test_rate_integration import bundle
from tests.test_intersection_visits import evaluator,OUT

class RepairTests(unittest.TestCase):
 def context(self,typ='corridor'):
  s=dict(id='s',way='7',nodes=[0,1],tags={})
  unit=dict(id='C',type=typ,nodes=[0],signature=[None]*4,reference_segments=['s'],duplicate_axis=False)
  other=dict(unit,id='D',reference_segments=[])
  ev=SimpleNamespace(segment_map={'s':s},edges={(0,1):[s]},units={'C':unit,'D':other})
  return SimpleNamespace(ev=ev,units=ev.units,classify=lambda p:dict(kind='unknown',rule='multiple_context_corridors' if typ=='corridor' else 'pending_intersection_or_boundary'))
 def piece(self):return dict(segment='s',u=0,v=1,source_area=False,evidence=[dict(unit='C',status='lineage'),dict(unit='D',status='pending')])
 def test_prepared_archive_preserves_original_paths_stops_and_identity(self):
  import tempfile,json,hashlib
  from pathlib import Path
  from experiments.combined_rates_pilot import prepared_catalogue
  original={'snaps':[{'location':[2.,41.]}],'paths':{'old':{'distance_m':1.,'duration_s':2.,'travel_cost_eur':3.}}}
  with tempfile.TemporaryDirectory() as d:
   file=Path(d)/'paths.json';candidate=copy.deepcopy(original);candidate['paths']['new']={'distance_m':2.};file.write_text(json.dumps(candidate));spec={'path':str(file),'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}
   self.assertEqual(prepared_catalogue(original,spec),candidate)
   candidate['paths']['old']['distance_m']=9.;file.write_text(json.dumps(candidate))
   with self.assertRaises(ValueError):prepared_catalogue(original,spec)
   spec['sha256']=hashlib.sha256(file.read_bytes()).hexdigest()
   with self.assertRaises(ValueError):prepared_catalogue(original,spec)
 def test_rounding_is_not_spatial_tolerance(self):
  p=dict(distance_m=100.,unit_lengths_m={'C':100.049},ledger=[dict(osrm_m=100.049)],body=dict(routes=[dict(distance=100.,legs=[dict(annotation=dict(distance=[100.049]))])]),duration_s=20,travel_cost_eur=3)
  original=copy.deepcopy(p);self.assertEqual(support_distance(p),100.049)
  require_partition(dict(paths={'p':p}),dict(source='test',assignment_policy='test',paths={'p':[dict(start_m=0,end_m=100.049,type='corridor',unit='C')]}));self.assertEqual(p,original)
  p['ledger'][0]['osrm_m']=100.06;p['body']['routes'][0]['legs'][0]['annotation']['distance']=[100.06]
  self.assertEqual(support_distance(p),100.06)
  p['ledger'][0]['osrm_m']=101.1;p['body']['routes'][0]['legs'][0]['annotation']['distance']=[101.1]
  with self.assertRaises(ValueError):support_distance(p)
 def test_annotation_ledger_mismatch_is_rejected(self):
  p=dict(distance_m=1.,ledger=[dict(osrm_m=.9)],body=dict(routes=[dict(distance=1.,legs=[dict(annotation=dict(distance=[1.]))])]))
  with self.assertRaises(ValueError):support_distance(p)
 def test_unique_reference_over_weak_geometry_without_using_rates(self):
  c=self.context();p=self.piece();self.assertEqual(delivered_classification(c,p)['unit'],'C');self.assertEqual(c.classify(p)['kind'],'unknown')
 def test_multiple_lineages_and_missing_reference_remain_unknown(self):
  c=self.context();p=self.piece();c.units['D']['reference_segments']=['s'];p['evidence'][1]['status']='lineage';self.assertEqual(delivered_classification(c,p)['kind'],'unknown')
  c.units['C']['reference_segments']=[];c.units['D']['reference_segments']=[];self.assertEqual(delivered_classification(c,p)['kind'],'unknown')
 def test_levels_contours_and_rejected_lineage_are_not_recovered(self):
  for change in ['level','area','rejected']:
   c=self.context();p=self.piece()
   if change=='level':c.ev.segment_map['s']['tags']['layer']='-1'
   if change=='area':p['source_area']=True
   if change=='rejected':p['evidence'][0]['status']='rejected'
   self.assertEqual(delivered_classification(c,p)['kind'],'unknown')
 def test_grouped_lineage_can_share_one_physical_identity(self):
  c=self.context('intersection');p=self.piece();p['evidence'][1]['status']='lineage'
  self.assertEqual(delivered_classification(c,p,{'C':'P','D':'P'})['unit'],'P')
  self.assertEqual(delivered_classification(c,p,{'C':'P','D':'Q'})['kind'],'unknown')
 def test_proven_intersection_union_does_not_choose_or_merge_groups(self):
  c=self.context('intersection');p=self.piece();p['evidence'][1]['status']='lineage'
  r=delivered_classification(c,p,{'C':'P','D':'Q'},allow_proven_intersection_union=True)
  self.assertEqual(r['units'],['P','Q']);self.assertIsNone(r['unit'])
  p['evidence'][1]['status']='pending'
  r=delivered_classification(c,p,{'C':'P','D':'Q'},allow_proven_intersection_union=True)
  self.assertEqual(r['unit'],'P');self.assertNotIn('units',r)
 def test_distinct_intersection_visits_share_union_distance_only_once(self):
  from tests.test_intersection_visits import ENTRY,piece
  from src.arc_routing.combined_pipeline import merge_rate_bundles
  ev=evaluator();ev.coords.update({2:(1.,0.),3:(3.,0.)});ev.units={'J1':dict(id='J1',type='intersection',nodes=[1],signature=[None]*4),'J2':dict(id='J2',type='intersection',nodes=[2],signature=[None]*4)}
  seg=dict(id='s',way='7',nodes=[0,1,2,3],tags={});ev.segment_map={'s':seg};ev.edges={(u,v):[seg] for u,v in [(0,1),(1,2),(2,3)]}
  def evidence(p,ids):return dict(p,evidence=[dict(unit=u,status='lineage') for u in ids])
  ledger=[OUT,evidence(ENTRY,['J1']),evidence(piece(1,2,end=1,distance=1),['J1','J2']),evidence(piece(2,3),['J2']),OUT]
  ctx=SimpleNamespace(ev=ev,units=ev.units,classify=lambda p:dict(kind='unknown',rule='pending_intersection_or_boundary') if len(p['evidence'])>1 else dict(kind='intersection',unit=p['evidence'][0]['unit']) if p['evidence'] else dict(kind='corridor',unit='C'))
  c=bundle().payload;n=dict(c,units='assigned-events/year',intersection_units='assigned-events/year',representation='eb_nb2_physical_intersection',intersections={'J1':dict(mean=3.,kind='estimated',provenance='fixture'),'J2':dict(mean=5.,kind='estimated',provenance='fixture')})
  b=merge_rate_bundles(c,n,mode='cycling',years=[2024,2025],allow_test_fixture=True,intersection_groups={'J1':'P','J2':'Q'})
  raw=dict(paths={'p':dict(distance_m=9.,unit_lengths_m={'C':4.},ledger=ledger)},pairs=[dict(u=0,v=1,paths=['p'])]);cat,ix,part,report=compile_catalogue(raw,ctx,b)
  r=b.combined_objective(cat,[['p']],visit_index=ix,partition=part)
  self.assertEqual(r['accepted_visits'],{'P':1,'Q':1});self.assertEqual(r['nodal_partial'],8.);self.assertEqual(r['intersection_supported_m'],5.);self.assertTrue(r['historical_objective_complete']);self.assertAlmostEqual(r['combined_objective'],8.008)
 def test_unnamed_without_lineage_is_not_inferred(self):
  c=self.context();p=self.piece();p['evidence'][0]['status']='pending';self.assertEqual(delivered_classification(c,p)['kind'],'unknown')
 def test_final_partition_replaces_stale_corridor_lengths(self):
  ev=evaluator();ctx=SimpleNamespace(ev=ev,classify=lambda p:dict(kind='corridor',unit='C'))
  raw=dict(paths={'p':dict(distance_m=2.,unit_lengths_m={'stale':999.},ledger=[OUT])},pairs=[dict(u=0,v=1,paths=['p'])]);original=copy.deepcopy(raw)
  cat,ix,part,report=compile_catalogue(raw,ctx,bundle());self.assertEqual(cat['paths']['p']['unit_lengths_m'],{'C':2.});self.assertEqual(raw,original);self.assertEqual(cat['paths']['p']['confirmed_m'],2.);self.assertEqual(cat['paths']['p']['contextual_m'],0.);self.assertAlmostEqual(bundle().combined_objective(cat,[['p']],visit_index=ix,partition=part)['combined_objective'],.004)
if __name__=='__main__':unittest.main()
