"""Physical aliases preserve service IDs, zero motion and actual turn restrictions."""
import copy,unittest
from types import SimpleNamespace
from src.arc_routing.logical_paths import bind_logical_paths,validate_bindings
from src.arc_routing.catalogue import terminal,tour_continuations_valid
from src.arc_routing.common import key
from src.arc_routing.path_dp import FixedPlanDP
from src.arc_routing.certification import validate_rows

def fixture(allowed=True):
 def path(pid,u,v,stationary=False):
  a=[0.,0.] if u==0 else[1.,0.];b=[0.,0.] if v==0 else[1.,0.]
  return dict(id=pid,origin=u,destination=v,body={'routes':[{'geometry':{'coordinates':[a,b]},'legs':[{'annotation':{'nodes':[] if stationary else [1,2] if u==0 else [2,1]}}]}]},distance_m=0. if stationary else 100.,duration_s=0. if stationary else 30.,travel_cost_eur=0. if stationary else .125,unit_lengths_m={} if stationary else {'C':100.},ledger=[],stationary_transfer=stationary)
 paths={'out':path('out',0,1),'in':path('in',1,0),'z12':path('z12',1,2,True),'z21':path('z21',2,1,True)}
 pairs=[{'u':u,'v':v,'paths':[pid]} for u,v,pid in [(0,1,'out'),(0,2,'out'),(1,0,'in'),(2,0,'in'),(1,2,'z12'),(2,1,'z21')]]
 transitions={key([1,terminal(paths['out'],True),terminal(paths['in'],False)]):{'valid':allowed,'witness_body_sha256':'existing_verified_native_turn'}}
 return dict(paths=paths,pairs=pairs,transitions=transitions,snaps=[{'location':[0.,0.]},{'location':[1.,0.]},{'location':[1.,0.]}])
class LogicalTests(unittest.TestCase):
 def test_reproduces_shared_moving_path_OD_error(self):
  cat=fixture();row={'plan':[[2,1]],'tours':[{'order':[2,1],'path_ids':['out','z21','in']}],'path_ids':['out','z21','in']}
  with self.assertRaisesRegex(AssertionError,'OD mismatch'):validate_rows([row],cat,{'clients':[{},{}]},None,None,None)
 def test_exact_alias_binding_and_stationary_services(self):
  cat=fixture();old=copy.deepcopy(cat);report=bind_logical_paths(cat);self.assertEqual(len(report['repairs']),2);self.assertTrue(validate_bindings(cat));self.assertEqual(cat['paths']['z21'],old['paths']['z21'])
  for r in report['repairs']:
   alias=cat['paths'][r['logical_path_id']];source=cat['paths'][r['source_path_id']]
   for field in ('body','distance_m','duration_s','travel_cost_eur','unit_lengths_m','ledger'):self.assertEqual(alias[field],source[field])
  rule=SimpleNamespace(capacity=20,service_min=5,preparation_min=5,labor_per_hour=12,maximum_duration_min=480)
  e=FixedPlanDP(cat,{'clients':[{'Demand':7},{'Demand':9}]},rule,{'C':2.});labels=e.fixed_tour((2,1));self.assertTrue(labels)
  for label in labels:self.assertEqual(len(label.paths),3);self.assertEqual(label.order,(2,1));self.assertAlmostEqual(label.history,.4);self.assertEqual(label.duration,16.);self.assertTrue(tour_continuations_valid(cat,(2,1),label.paths))
 def test_stationary_leg_cannot_bypass_forbidden_turn(self):
  cat=fixture(False);bind_logical_paths(cat);rule=SimpleNamespace(capacity=20,service_min=5,preparation_min=5,labor_per_hour=12,maximum_duration_min=480)
  e=FixedPlanDP(cat,{'clients':[{'Demand':7},{'Demand':9}]},rule,{'C':2.});self.assertFalse(e.fixed_tour((2,1)))
 def test_noncoincident_relabel_is_rejected(self):
  cat=fixture();cat['snaps'][2]['location']=[2.,0.]
  with self.assertRaises(ValueError):bind_logical_paths(cat)
 def test_short_and_long_path_lists_rejected_before_zip(self):
  cat=fixture()
  self.assertFalse(tour_continuations_valid(cat,[2,1],['out','in']));self.assertFalse(tour_continuations_valid(cat,[2,1],['out','z21','in','in']))
  row={'plan':[[2,1]],'tours':[{'order':[2,1],'path_ids':['out','in']}],'path_ids':['out','in']}
  with self.assertRaisesRegex(AssertionError,'count mismatch'):validate_rows([row],cat,{'clients':[{},{}]},None,None,None)

 def test_acquisition_provenance_follows_the_logical_OD(self):
  cat=fixture();cat['attempts']=[{'origin':0,'destination':2,'path_id':'out','preference':'economic_priority'}]
  report=bind_logical_paths(cat);a=cat['attempts'][0]
  self.assertNotEqual(a['path_id'],'out');self.assertEqual(a['source_acquisition_path_id'],'out');self.assertEqual(cat['paths'][a['path_id']]['destination'],2)

 def test_acquire_keeps_distinct_ODs_for_coincident_customers(self):
  import tempfile
  from pathlib import Path
  from unittest.mock import patch
  from src.arc_routing.catalogue import acquire
  snaps=[{'postal':[0.,0.],'location':[0.,0.]},{'postal':[1.,0.],'location':[1.,0.]},{'postal':[1.,0.],'location':[1.,0.]}]
  inst={'depot':{'lon':0.,'lat':0.},'clients':[{'Longitude':1.,'Latitude':0.},{'Longitude':1.,'Latitude':0.}],'service_points':{'driving':snaps}}
  def nearest(cache,host,service,mode,coords,params):return {'waypoints':[{'location':coords[0],'hint':'h'}]},True
  def route(cache,host,mode,coords,params):
   body={'waypoints':[{'location':c} for c in coords],'routes':[{'geometry':{'coordinates':coords},'distance':100.,'duration':30.,'weight':30.,'legs':[{'annotation':{'nodes':[1,2] if coords[0]==[0.,0.] else [2,1],'distance':[100.],'duration':[30.]},'steps':[]}]}]}
   return body,True,[{'cache_hit':True}]
  with tempfile.TemporaryDirectory() as d,patch('src.arc_routing.catalogue.request',side_effect=nearest),patch('src.arc_routing.catalogue.request_route',side_effect=route),patch('src.arc_routing.catalogue.evaluate_path',return_value={'ledger':[],'unit_lengths_m':{'C':100.}}),patch('src.arc_routing.catalogue.continuations',return_value=({},0,0)):
   cat=acquire(inst,'driving',{'economic_priority':'local'},SimpleNamespace(_arc_transfer_identity='fixture'),{'H':{'C':2.}},Path(d)/'requests',SimpleNamespace(cost_per_km=.25,labor_per_hour=12.),'local',support_policy='final_rates')
  self.assertTrue(validate_bindings(cat));pairs={(p['u'],p['v']):p['paths'][0] for p in cat['pairs']};self.assertNotEqual(pairs[0,1],pairs[0,2]);self.assertEqual(cat['paths'][pairs[0,1]]['body'],cat['paths'][pairs[0,2]]['body'])
