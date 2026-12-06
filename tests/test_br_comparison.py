import unittest
from tests.test_intersection_visits import evaluator,piece,OUT,ENTRY,EXIT
from src.arc_routing.intersection_visits import PathVisitIndex,visit_counts
class EndpointTests(unittest.TestCase):
 def evaluate(self,parts,ev=None):
  ix=PathVisitIndex(ev or evaluator(),visit_policy='circulation',endpoint_rule='adaptive')
  for i,part in enumerate(parts):ix.add(i,part)
  return visit_counts(ix.evaluate(range(len(parts))))
 def test_no_stationary_or_unknown_invention(self):
  zero=piece(1,1,start=0,end=0,distance=0,state='zero_distance',status='lineage')
  self.assertEqual(self.evaluate([[zero]]),{'accepted':{},'pending':{}})
  unknown=piece(inside=False,state='unmatched_physical',distance=1)
  self.assertTrue(self.evaluate([[OUT,ENTRY],[unknown],[EXIT,OUT]])['pending'])
 def test_levels_and_contours_not_homologated(self):
  ev=evaluator();ev.segment_map['s']['tags']={'layer':'0'}
  self.assertFalse(self.evaluate([[OUT,ENTRY],[EXIT,OUT]],ev)['accepted'])
  self.assertFalse(self.evaluate([[OUT,dict(ENTRY,source_area=True)],[dict(EXIT,source_area=True),OUT]])['accepted'])
 def test_boundary_composition_and_genuine_reentry(self):
  path=[OUT,ENTRY,EXIT,OUT]
  self.assertEqual(self.evaluate([path,path])['accepted'],{'J':2})
  self.assertEqual(self.evaluate([[OUT,ENTRY],[EXIT,OUT]])['accepted'],{'J':1})
 def test_default_preserved_and_invalid_policy(self):
  self.assertEqual(PathVisitIndex(evaluator()).endpoint_rule,'canonical')
  with self.assertRaises(ValueError):PathVisitIndex(evaluator(),endpoint_rule='other')


class ImportTests(unittest.TestCase):
 def test_legacy_src_cannot_shadow_canonical_spatial_package(self):
  import os,subprocess,sys
  from pathlib import Path
  from bootstrap import CODE,PROJECT
  env=dict(os.environ,PARETO_PROJECT_ROOT=str(PROJECT),PYTHONPATH=str(PROJECT/'research/experiment')+os.pathsep+str(CODE))
  code="from pathlib import Path;import bootstrap;bootstrap.activate();import src.spatial.visits as v;assert Path(v.__file__).resolve().is_relative_to(bootstrap.CODE);import experiments.br_comparison"
  r=subprocess.run([sys.executable,'-B','-c',code],cwd=CODE,env=env,capture_output=True,text=True)
  self.assertEqual(r.returncode,0,r.stderr)
