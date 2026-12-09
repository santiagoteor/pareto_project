"""Archived-results-only publication regression checks."""
import importlib.util,json,random,unittest,csv,hashlib,io
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/publication-20261208'
spec=importlib.util.spec_from_file_location('publication_results',ROOT/'scripts/publication_results.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class PublicationTests(unittest.TestCase):
 def test_dominance_with_ties(self):
  rng=random.Random(101);ps=[dict(physical=str(i),objectives=[rng.randrange(10),rng.randrange(10)]) for i in range(100)];ps.extend([dict(physical='tiny',objectives=[1e-10,9.])])
  def dominates(a,b):return all(x<=y+1e-9 for x,y in zip(a,b)) and any(x<y-1e-9 for x,y in zip(a,b))
  expected={p['physical'] for p in ps if not any(dominates(q['objectives'],p['objectives']) for q in ps)}
  self.assertEqual({p['physical'] for p in m.nd(ps)},expected)
 def test_singleton_hv(self):self.assertAlmostEqual(m.hv([dict(objectives=[2,3])],[4,6]),.25)
 def test_original_epsilon_and_missing_outcomes(self):
  rows=list(csv.DictReader(io.StringIO((OUT/'EPSILON_ORIGINAL.csv').read_text(encoding='utf-8-sig'))));self.assertEqual(len(rows),405);self.assertEqual(sum(r['attained']=='True' for r in rows),376)
  for r in rows:self.assertAlmostEqual(float(r['epsilon']),float(r['H_min_ref'])+float(r['q'])*(float(r['H_C_ref'])-float(r['H_min_ref'])),places=9)
  self.assertTrue(all(r['attained']=='False' and int(r['external_admissible_physical'])>0 for r in rows if r['case']=='N50-B10-driving' and r['seed']=='101'))
 def test_distinct_method_provenance(self):
  rows=list(csv.DictReader(io.StringIO((OUT/'RUN_BASES_AND_METRICS.csv').read_text(encoding='utf-8-sig'))))
  for method,n in [('economic_reference',135),('weighted_sum',675),('epsilon_constraint',405)]:self.assertEqual(sum(r['method']==method for r in rows),n)
 def test_sources_unchanged(self):
  sources=json.loads((OUT/'SOURCE_MANIFEST.json').read_text(encoding='utf-8'))
  for rel,h in sources.items():self.assertEqual(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),h,rel)
 def test_database_metadata_unchanged(self):
  for name,st in json.loads((OUT/'DATABASE_PRESERVATION.json').read_text()).items():
   x=Path(name).stat();self.assertEqual([x.st_size,x.st_mtime_ns],st)
if __name__=='__main__':unittest.main()
