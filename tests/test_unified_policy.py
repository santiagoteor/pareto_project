import copy,tempfile,unittest
from pathlib import Path
from src.arc_routing.certified_store import CertifiedStore
from src.arc_routing.distance_reconciliation import distance_receipt,RouteDistanceMismatch
from src.arc_routing.catalogue import tour_continuations_valid,terminal
from src.arc_routing.common import key
from tests.test_certified_store import row,valid
from tests.test_arc_routing import fixture
class UnifiedTests(unittest.TestCase):
 def test_exact_DP_float_equivalence_preserves_appearance(self):
  with tempfile.TemporaryDirectory() as d:
   with CertifiedStore(Path(d)/'db',{'domain':'same'}) as s:
    a=row();a['duration_min']=86.49000000000001;s.certify([a],valid)
    b=copy.deepcopy(a);b['duration_min']=86.49;b['objectives'][0]+=2e-15
    refs=s.certify([b],valid);out=list(s.rows(refs))[0]
    self.assertEqual(out['duration_min'],b['duration_min']);self.assertEqual(out['objectives'],b['objectives'])
    bad=copy.deepcopy(b);bad['objectives'][1]+=.001
    with self.assertRaises(ValueError):s.certify([bad],valid)
 def test_real_archived_distance_discrepancies(self):
  for d,a in [(140.,139.064963),(258.7,258.13643),(353.4,352.415399),(446.9,446.00393),(1875.8,1874.656477),(144.7,144.178116)]:
   x=distance_receipt({'distance':d,'legs':[{'annotation':{'distance':[a]}}]},a)
   self.assertEqual(x['route_m'],d);self.assertEqual(x['annotation_m'],a)
  with self.assertRaises(RouteDistanceMismatch):distance_receipt({'distance':100.,'legs':[{'annotation':{'distance':[90.]}}]},90.)
 def test_stationary_keeps_real_turn_restriction(self):
  c,inst,r=fixture();a=c['paths'][str((0,1))];b=c['paths'][str((2,0))];b['body']['routes'][0]['geometry']['coordinates'][0]=[1,0]
  z=c['paths'][str((1,2))];z.update(stationary_transfer=True,distance_m=0.,duration_s=0.,travel_cost_eur=0.);z['body']['routes'][0]['geometry']['coordinates']=[[1,0],[1,0]]
  for x in c['transitions'].values():x['valid']=False
  self.assertFalse(tour_continuations_valid(c,[1,2],[a['id'],z['id'],b['id']]))
  c['transitions'][key([2,terminal(a,True),terminal(b,False)])]={'valid':True}
  self.assertTrue(tour_continuations_valid(c,[1,2],[a['id'],z['id'],b['id']]))
  z['duration_s']=1.;self.assertFalse(tour_continuations_valid(c,[1,2],[a['id'],z['id'],b['id']]))
 def test_stationary_no_distance_or_h_invented(self):
  self.assertEqual(distance_receipt({'distance':0.,'legs':[{'annotation':{'distance':[]}}]},0.)['annotation_m'],0.)

 def test_DP_and_exact_preserve_last_moving_path(self):
  from src.arc_routing.path_dp import FixedPlanDP
  from src.arc_routing.path_exact import held_karp
  c,inst,r=fixture();inst['clients']=[{'Demand':7},{'Demand':9}];r.capacity=20
  for u,v in [(1,2),(2,1)]:
   z=c['paths'][str((u,v))];z.update(stationary_transfer=True,distance_m=0.,duration_s=0.,travel_cost_eur=0.,unit_lengths_m={})
   z['body']['routes'][0]['geometry']['coordinates']=[[1,0],[1,0]]
  for v in c['paths'].values():
   if v['id']==str((2,0)):v['body']['routes'][0]['geometry']['coordinates'][0]=[1,0]
   if v['id']==str((0,2)):v['body']['routes'][0]['geometry']['coordinates'][-1]=[1,0]
  for a in c['paths'].values():
   for b in c['paths'].values():
    for stop in [1,2]:c['transitions'][key([stop,terminal(a,True),terminal(b,False)])]={'valid':True}
  e=FixedPlanDP(c,inst,r,{'C':1.});labels=e.fixed_tour((1,2));self.assertTrue(labels)
  self.assertTrue(held_karp(FixedPlanDP(c,inst,r,{'C':1.})))
  for q in c['transitions'].values():q['valid']=False
  self.assertFalse(FixedPlanDP(c,inst,r,{'C':1.}).fixed_tour((1,2)))
