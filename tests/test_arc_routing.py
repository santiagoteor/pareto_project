"""Focused arc-adapter invariants; fixture is not a scientific instance."""
import unittest,copy,contextlib,io
from types import SimpleNamespace
from bootstrap import activate
activate()
from src.arc_routing.search import MatrixView,Oracle,solve_native,nondominated
from src.arc_routing.catalogue import terminal
from src.arc_routing.common import key
import numpy as np
def fixture():
 n=4;paths={};pairs=[];trans={}
 for i in range(n+1):
  for j in range(n+1):
   if i==j:continue
   pid=str((i,j));p={'id':pid,'body':{'routes':[{'geometry':{'coordinates':[[i,0],[j,0]]},'legs':[{'annotation':{'nodes':[i+1,j+1]}}]}]},'travel_cost_eur':1+abs(i-j)*.1,'duration_s':30.,'distance_m':100.,'unit_lengths_m':{'C':100.},'valid_linear_m':100.,'unknown_m':0.,'intersection_m':0.,'invalid_denominator_m':0.,'confirmed_m':100.,'contextual_m':0.,'pushing_bike_m':0.}
   paths[pid]=p;pairs.append({'u':i,'v':j,'paths':[pid]})
 for stop in range(1,n+1):
  for i in range(n+1):
   for j in range(n+1):
    if i==stop or j==stop:continue
    trans[key([stop,terminal(paths[str((i,stop))],True),terminal(paths[str((stop,j))],False)])]={'valid':True}
 return {'paths':paths,'pairs':pairs,'transitions':trans},{'clients':[{'Demand':1} for _ in range(n)]},SimpleNamespace(capacity=2,preparation_min=5.,service_min=5.,maximum_duration_min=480.,cost_per_km=.25,labor_per_hour=12.)
class ArcTests(unittest.TestCase):
 def test_directed_sparse(self):
  m=MatrixView(3,{(0,1):2.,(1,0):7.})
  self.assertEqual(m[0,1],2);self.assertEqual(m[1,0],7);self.assertTrue(np.isinf(m[1,2]));self.assertEqual(m[np.ix_([0,1],[0,1])].shape,(2,2))
 def test_native_and_integrity(self):
  from src.arc_routing.search import native_modules
  _,ils=native_modules()
  original=ils.calculate_routes_matrix_cost
  cat,inst,rule=fixture();o=Oracle(cat,inst,rule,{'C':2.},.5)
  with contextlib.redirect_stdout(io.StringIO()):res=solve_native(o,42,3)
  self.assertIs(original,ils.calculate_routes_matrix_cost)
  r=o.evaluate(res[1]);self.assertTrue(r['feasible']);self.assertEqual(sum(r['tours'][i]['load'] for i in range(len(r['tours']))),4)
  with self.assertRaises(ValueError):o.evaluate([[1,1,2],[3,4]])
  self.assertGreater(o.stats['solution_cache_hits'],0)
 def test_epsilon_and_bad_turn(self):
  cat,inst,rule=fixture();o=Oracle(cat,inst,rule,{'C':2.},.5,epsilon=.01,path_substitution=False)
  r=o.evaluate([[1,2],[3,4]]);self.assertGreater(o.score(MatrixView(5,o.arcscore),r['plan']),1000)
  for t in cat['transitions'].values():t['valid']=False
  self.assertFalse(Oracle(cat,inst,rule,{'C':2.},.5).evaluate([[1,2],[3,4]])['feasible'])
 def test_guide_envelope_blind_spot(self):
  from experiments.arc_readiness import interval
  # A nondominated point can never minimize a weighted sum. Epsilon=6
  # nevertheless admits the middle point at lower cost than the last.
  terms={'a':(0.,10.),'b':(6.,6.),'c':(10.,0.)}
  result=interval(list(terms),terms)
  self.assertIsNone(result['b'])
  self.assertIsNotNone(result['a']);self.assertIsNotNone(result['c'])
  self.assertEqual(min((v for v in terms.values() if v[1]<=6),key=lambda v:v[0]),terms['b'])
  self.assertEqual(interval(['x','y'],{'x':(1.,1.),'y':(2.,2.)})['y'],None)
 def test_substitution_recovers_unsupported_path(self):
  cat,inst,rule=fixture();inst['clients']=inst['clients'][:1];rule.service_min=0.;rule.preparation_min=0.
  base=cat['paths'][str((0,1))];pair=next(p for p in cat['pairs'] if (p['u'],p['v'])==(0,1));pair['paths']=[]
  for pid,c,h in [('a',0.,10.),('b',6.,6.),('c',10.,0.)]:
   p=copy.deepcopy(base);p.update(id=pid,travel_cost_eur=c,unit_lengths_m={'C':1000*h});cat['paths'][pid]=p;pair['paths'].append(pid)
  cat['paths'][str((1,0))].update(travel_cost_eur=0.,unit_lengths_m={'C':0.})
  baseline=Oracle(cat,inst,rule,{'C':1.},1.,epsilon=6.,path_substitution=False).evaluate([[1]])
  self.assertEqual(baseline['objectives'],[10.,0.])
  o=Oracle(cat,inst,rule,{'C':1.},1.,epsilon=6.);row=o.evaluate([[1]])
  self.assertEqual(row['objectives'],[6.,6.]);self.assertEqual(row['path_ids'][0],'b')
  self.assertGreater(o.stats['path_moves_accepted'],0)
  low_cost=Oracle(cat,inst,rule,{'C':1.},0.,epsilon=6.).evaluate([[1]])
  self.assertEqual(low_cost['objectives'],[6.,6.]) # accept higher cost to remove bound violation
  for r in o.evaluated.values():
   self.assertEqual(r['plan'],[[1]]);self.assertTrue(r['feasible'])
   self.assertAlmostEqual(r['objectives'][0],sum(cat['paths'][p]['travel_cost_eur'] for p in r['path_ids']))
  # Long alternate cannot be accepted merely because it satisfies epsilon.
  cat['paths']['b']['duration_s']=60000.
  invalid=Oracle(cat,inst,rule,{'C':1.},1.,epsilon=6.).evaluate([[1]])
  self.assertNotIn('b',invalid['path_ids'])
 def test_pareto(self):
  rows=[{'feasible':True,'objectives':v} for v in [[1,3],[2,2],[3,3]]]
  self.assertEqual(len(nondominated(rows)),2)
if __name__=='__main__':unittest.main()
