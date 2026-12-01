import unittest
from fractions import Fraction
from src.spatial.assignment_cascade import cascade,weighted_inventory

U={'c1':{'type':'corridor'},'c2':{'type':'corridor'},'j1':{'type':'intersection'},'j2':{'type':'intersection'}}
def event(n=1,state='uncertain',candidates=None,unit=None,level=False):
    return dict(year=2024,expediente=str(n),event_id=f'2024|{n}',participation=dict(motorised=True,cycling=True,pedestrian=False),spatial_assignment=dict(state=state,candidates=candidates or ['c1','c2'],unit=unit,level_conflict=level))

class AssignmentTests(unittest.TestCase):
    def test_confirmed_unchanged(self):
        self.assertEqual(cascade(event(state='corridor',unit='c1'),U)['weights'],{'c1':1})
    def test_single_candidate(self):
        self.assertEqual(cascade(event(candidates=['c2']),U)['weights'],{'c2':1})
    def test_intersection_priority_and_multiple_junctions(self):
        self.assertEqual(cascade(event(candidates=['c1','j1']),U)['weights'],{'j1':1})
        self.assertEqual(cascade(event(candidates=['c1','j1','j2','j1']),U)['weights'],{'j1':Fraction(1,2),'j2':Fraction(1,2)})
    def test_uniform_corridors(self):
        self.assertEqual(cascade(event(),U)['weights'],{'c1':Fraction(1,2),'c2':Fraction(1,2)})
    def test_exclusions_precedence(self):
        for state in ['outside','unassignable']:
            self.assertEqual(cascade(event(state=state,level=True),U)['rule'],'excluded_'+state)
        self.assertEqual(cascade(event(level=True),U)['weights'],{})
    def test_exact_conservation_with_overlapping_groups(self):
        _,counts,report=weighted_inventory([event(1),event(2,level=True),event(3,candidates=['j1'])],U)
        self.assertEqual(report['assigned'],{'all':2,'motorised':2,'cycling':2})
        self.assertEqual(sum(v for (u,y,g),v in counts.items() if g=='all'),2)
    def test_bad_evidence_rejected(self):
        for e in [event(candidates=['absent']),event(unit='c1',state='corridor',level=True)]:
            with self.assertRaises(ValueError):cascade(e,U)
        with self.assertRaises(ValueError):weighted_inventory([event(),event()],U)

if __name__=='__main__':unittest.main()
