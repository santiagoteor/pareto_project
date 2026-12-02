import copy,unittest
from src.arc_routing.rate_interface import RateBundle
class RateTests(unittest.TestCase):
    def setUp(self):
        self.payload=dict(schema='vehicles-rates-1',group='cycling',years=[2024,2025],source='synthetic unit fixture only',units='assigned-events/km/year',status='synthetic_test',corridors=dict(a=dict(mean=0.,kind='observed',provenance='fixture confirmed zero'),b=dict(mean=None,kind='unknown',provenance='fixture missing')),intersections=dict(j=dict(mean=2.,kind='estimated',provenance='fixture only')))
    def parse(self,data=None):return RateBundle.parse(data or self.payload,mode='cycling',years=[2024,2025],allow_test_fixture=True)
    def test_unknown_is_not_zero_and_components_separate(self):
        b=self.parse();self.assertEqual(b.corridor_rates(['a']),{'a':0.});self.assertEqual(b.intersection_rates(),{'j':2.})
        for required in [['b'],['missing']]:
            with self.assertRaises(ValueError):b.corridor_rates(required)
        with self.assertRaises(TypeError):b.combined_objective()  # Explicit geometry/visit contract required.
    def test_mode_period_status_and_fixture_admission(self):
        for mode,years in [('walking',[2024,2025]),('cycling',[2023,2024,2025])]:
            with self.assertRaises(ValueError):RateBundle.parse(self.payload,mode=mode,years=years,allow_test_fixture=True)
        with self.assertRaises(ValueError):RateBundle.parse(self.payload,mode='cycling',years=[2024,2025])
        for value in [-1.,float('nan'),float('inf')]:
            d=copy.deepcopy(self.payload);d['corridors']['a']['mean']=value
            with self.assertRaises(ValueError):self.parse(d)
if __name__=='__main__':unittest.main()
