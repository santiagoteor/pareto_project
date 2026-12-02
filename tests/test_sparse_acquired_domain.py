import unittest
from types import SimpleNamespace
from bootstrap import activate
activate()
from src.arc_routing.search import Oracle
from src.arc_routing.combined_pipeline import CombinedGuideOracle
class SparseDomain(unittest.TestCase):
 def test_missing_arc_is_infeasible_and_never_zero(self):
  o=object.__new__(Oracle);o.route_cache={};o.chosen={};o.instance={'clients':[{'Demand':6}]}
  r=o.one_route((1,));self.assertFalse(r['feasible']);self.assertTrue(r['unsupported_arc']);self.assertEqual(r['historical_partial'],float('inf'));self.assertEqual(r['path_ids'],[])
 def test_combined_certification_does_not_replace_missing_with_zero(self):
  o=object.__new__(CombinedGuideOracle);r={'unsupported_arc':True,'feasible':False,'historical_partial':float('inf')}
  self.assertEqual(o.certify_tour(r),r)
if __name__=='__main__':unittest.main()
