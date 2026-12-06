import unittest,copy,contextlib,io
from bootstrap import activate
activate()
from src.arc_routing.search import Oracle,solve_native
from src.arc_routing.catalogue import terminal
from src.arc_routing.common import key,load_rules
from tests.test_arc_routing import fixture
import inspect
@unittest.skipUnless('runtime-snapshots' in inspect.getsourcefile(Oracle),'Run with the isolated zero-OD runtime')
class ZeroTests(unittest.TestCase):
 def setup_case(self):
  cat,inst,rule=fixture();inst['clients']=[{'Demand':7},{'Demand':9}];rule.capacity=20
  for u,v in [(1,2),(2,1)]:
   p=cat['paths'][str((u,v))];p.update(stationary_transfer=True,distance_m=0.,duration_s=0.,travel_cost_eur=0.,unit_lengths_m={},valid_linear_m=0.,confirmed_m=0.)
   p['body']['routes'][0]['geometry']['coordinates']=[[1,0],[1,0]];p['body']['routes'][0]['legs'][0]['annotation']['nodes']=[]
  # Explicit same-location continuation witnesses; zero does not grant a turn.
  for stop in [1,2]:
   for a in cat['paths'].values():
    for b in cat['paths'].values():cat['transitions'][key([stop,terminal(a,True),terminal(b,False)])]={'valid':True}
  return cat,inst,rule
 def test_operations_and_constraints(self):
  cat,inst,rule=self.setup_case();o=Oracle(cat,inst,rule,{'C':1.},.5);r=o.evaluate([[1,2]]);self.assertTrue(r['feasible']);self.assertEqual(r['tours'][0]['load'],16);self.assertEqual(r['duration_min'],16.)
  expected=sum(cat['paths'][p]['travel_cost_eur'] for p in r['path_ids'])+2*rule.service_min/60*rule.labor_per_hour;self.assertAlmostEqual(r['objectives'][0],expected);self.assertAlmostEqual(r['objectives'][1],.2)
  rule.capacity=9;o=Oracle(cat,inst,rule,{'C':1.},.5);self.assertFalse(o.evaluate([[1,2]])['feasible']);self.assertTrue(o.evaluate([[1],[2]])['feasible'])
  for t in cat['transitions'].values():t['valid']=False
  rule.capacity=20;self.assertFalse(Oracle(cat,inst,rule,{'C':1.},.5).evaluate([[1,2]])['feasible'])
 def test_native(self):
  cat,inst,rule=self.setup_case();o=Oracle(cat,inst,rule,{'C':1.},.5)
  with contextlib.redirect_stdout(io.StringIO()):res=solve_native(o,42,3)
  r=o.evaluate(res[1]);self.assertTrue(r['feasible']);self.assertEqual(sorted(i for t in r['plan'] for i in t),[1,2]);self.assertEqual(sum(t['load'] for t in r['tours']),16)
  cat['paths'][str((1,2))]['duration_s']=1.;self.assertFalse(Oracle(cat,inst,rule,{'C':1.},.5).evaluate([[1,2]])['feasible'])
if __name__=='__main__':unittest.main()
