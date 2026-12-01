import unittest
from scripts.export_route_explorer import representatives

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
if __name__=='__main__':unittest.main()
