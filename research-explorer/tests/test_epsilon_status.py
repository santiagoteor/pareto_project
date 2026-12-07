"""Read-only regression against original completed jobs, not inferred method membership."""
import importlib.util,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('epsilon_status_export',ROOT/'export_epsilon_status.py');export=importlib.util.module_from_spec(spec);spec.loader.exec_module(export)
class EpsilonStatusTests(unittest.TestCase):
 def test_exact_reported_case_and_two_positive_controls(self):
  index=export.unpack(ROOT/'final/index.js');saved=json.loads((ROOT/'epsilon-status.js').read_text(encoding='utf-8').split('=',1)[1].rstrip(';\n'))
  for key,expected in [('N50-B10-driving-101',(0,0)),('N8-B10-driving-101',(3,5)),('N20-B10-driving-101',(3,5))]:
   with self.subTest(case=key):
    evidence=export.collect(key,index);self.assertEqual(saved['cases'][key],evidence)
    self.assertEqual(evidence['completed_jobs'],3);self.assertEqual((evidence['attained_targets'],evidence['front_counts']['epsilon_constraint']),expected)
  e=saved['cases']['N50-B10-driving-101'];self.assertEqual(e['exploration_appearances'],38);self.assertEqual(e['distinct_exploration_solutions'],32)
  self.assertEqual(e['front_counts']['B'],2);self.assertEqual(e['front_counts']['C'],9)
  self.assertTrue(all(j['admissible_count']==0 and j['minimum_explored_H']>j['epsilon'] for j in e['jobs']))
 def test_canonical_loader_and_explicit_empty_state(self):
  for name in ['application.template.html','index.html']:
   s=(ROOT/name).read_text(encoding='utf-8');self.assertIn('src="epsilon-status.js',s);self.assertIn('src="epsilon-empty-state.js',s)
  self.assertIn('renderEpsilonEmptyState', (ROOT/'explorer.js').read_text(encoding='utf-8'))
if __name__=='__main__':unittest.main()
