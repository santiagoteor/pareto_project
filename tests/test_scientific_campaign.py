import json,tempfile,unittest,copy
from pathlib import Path
from unittest.mock import patch
from tests.test_official_routing import setup
from evaluator import Rules
from src.arc_routing.campaign_execution import allocation,execute_cell,economic

class CampaignTests(unittest.TestCase):
 def test_initialization_and_search_ceiling(self):
  self.assertEqual(sum(allocation(1108,2400,5))+1108,2400)
  self.assertEqual(sum(allocation(1108,2400,3))+1108,2400)
  self.assertEqual(allocation(2400,2400,3),[0,0,0])
  with self.assertRaises(ValueError):allocation(2401,2400,3)
 def test_approved_cost_tie_break(self):
  rows=[dict(id='a',objectives=[1.,9.]),dict(id='b',objectives=[1.+1e-12,3.]),dict(id='c',objectives=[1.1,0.])]
  self.assertEqual(economic(rows)['id'],'b')
 def test_certificate_warming_preserves_seed_trajectory(self):
  cfg={'iterations':3,'patience':2,'candidate_limit':12,'method_plan_budget':2400,'weights':[0.,1.],
   'fixed_epsilon_jobs':[[100.,.5]],'search_limits':{},'budget_policy':'distinct initialization charged before fixed independent quotas'}
  prepared=list(setup());prepared[2]=Rules(**vars(prepared[2]));prepared=tuple(prepared)
  validate=lambda rows,*args,**kw:dict(validated_solutions=len(rows),cost_error=0.,historical_error=0.)
  with tempfile.TemporaryDirectory() as d,patch('src.arc_routing.campaign_execution.scientific_identity',return_value={'full_scientific_domain':'fixture'}),patch('src.arc_routing.campaign_execution.certify',side_effect=validate):
   base=Path(d)
   with patch('src.arc_routing.campaign_execution.PROJECT',base/'warm'):
    execute_cell(cfg,base/'first',101,prepared,{'source':'fixed'})
    warm=execute_cell(cfg,base/'warm202',202,prepared,{'source':'fixed'})
   with patch('src.arc_routing.campaign_execution.PROJECT',base/'cold'):
    cold=execute_cell(cfg,base/'cold202',202,prepared,{'source':'fixed'})
   self.assertEqual(warm['A'],cold['A'])
   self.assertGreater(warm['cache_rows_at_start'],0);self.assertEqual(cold['cache_rows_at_start'],0)
   for file in (base/'warm202/jobs').glob('*.json'):
    a=json.loads(file.read_text());b=json.loads((base/'cold202/jobs'/file.name).read_text())
    for key in ('solutions','history','consulted_plans','final_incumbent','initial_incumbent','new_budget_units'):self.assertEqual(a[key],b[key])
   for method in ('weighted','epsilon'):
    budget=json.loads((base/'warm202/budget'/(method+'.json')).read_text());self.assertLessEqual(budget['charged_units'],2400)
   with patch('src.arc_routing.campaign_execution.solve_certified',side_effect=AssertionError('completed search repeated')),patch('src.arc_routing.campaign_execution.PROJECT',base/'warm'):
    self.assertEqual(execute_cell(cfg,base/'warm202',202,prepared,{'source':'fixed'}),warm)

 def test_valid_single_plan_pool_is_not_forced_diverse(self):
  from tests.test_combined_history import fixture
  from tests.test_rate_integration import bundle
  from src.arc_routing.initialization import common_initialization
  from src.arc_routing.combined_history import CombinedFixedPlanDP
  from src.arc_routing.dp_search import DPOracle
  cat,inst,rule,index,part=fixture(1);b=bundle()
  def factory(alpha):
   engine=CombinedFixedPlanDP(b,cat,inst,rule,visit_index=index,exclude_origin=False,partition=part,require_complete_visits=True)
   return DPOracle(cat,inst,rule,{'C':2},alpha,engine=engine)
  with self.assertRaises(ValueError):common_initialization(factory,101,2,2)
  rows,meta=common_initialization(factory,101,2,2,require_multiple_plans=False)
  self.assertTrue(rows);self.assertEqual(len(meta['guides']),3)
