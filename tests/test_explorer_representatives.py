import unittest
from scripts.export_route_explorer import representatives,common_portfolio_counts
import tempfile
from pathlib import Path

def rows(vectors):return [dict(id=str(i),objectives=list(v)) for i,v in enumerate(vectors)]

class RepresentativeSelection(unittest.TestCase):
    def test_singleton_and_two_vectors_never_force_intermediate(self):
        self.assertEqual(len(representatives(rows([(1,2),(1,2)]))),1)
        self.assertEqual([r['role'] for r in representatives(rows([(1,9),(9,1)]))],['minimum_cost','minimum_index'])
    def test_normalized_ideal_selects_actual_interior_without_filtering_input(self):
        source=rows([(1,9),(3,4),(5,3),(9,1)]);chosen=representatives(source)
        self.assertEqual([r['id'] for r in chosen],['0','1','3']);self.assertEqual(len(source),4)
    def test_dominated_numeric_artifact_and_empty_front(self):
        self.assertEqual(representatives([]),[])
        self.assertEqual(len(representatives(rows([(1,2+1e-14),(2,2)]))),1)
class CounterProvenance(unittest.TestCase):
    def test_missing_trace_is_not_zero_evaluations(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'SEARCH_JOBS.csv').write_text('field,proposals,distinct_plans\nf,,\n')
            r=common_portfolio_counts(p,'f');self.assertIsNone(r['recorded_search_proposals']);self.assertIsNone(r['distinct_plans_job_sum'])
    def test_retained_pool_and_repeated_job_counts_are_separate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'COMMON.csv').write_text('field,pool\nf,9\n');(p/'SEARCH_JOBS.csv').write_text('field,proposals,distinct_plans\nf,7,3\nf,5,3\n')
            r=common_portfolio_counts(p,'f');self.assertEqual(r,dict(retained_common_pool=9,recorded_search_proposals=12,distinct_plans_job_sum=6));self.assertNotIn('unique_evaluated_physical_solutions',r)

if __name__=='__main__':unittest.main()
