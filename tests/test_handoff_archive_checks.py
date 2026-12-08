import random,unittest
from scripts.handoff_archive_checks import dominated_vectors,dominates
class ArchiveAuditTests(unittest.TestCase):
 def test_prefix_minimum_matches_original_predicate(self):
  rng=random.Random(123)
  for _ in range(10):
   vs=[(rng.randrange(8)+rng.choice([0,2e-10,-2e-10]),rng.randrange(8)+rng.choice([0,2e-10,-2e-10]))for i in range(45)]
   expected={v for v in vs if any(dominates(q,v)for q in vs)}
   self.assertEqual(set(dominated_vectors(vs)),expected)
 def test_coincident_and_close_values_remain_unrounded(self):
  vs=[(1,3),(1,3),(1+1e-12,2),(2,1)];self.assertEqual(dominated_vectors(vs),[(1,3)])
if __name__=='__main__':unittest.main()
