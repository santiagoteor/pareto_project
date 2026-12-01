import unittest
from fractions import Fraction

from rates.counts import YEARS
from rates.junctions import VARIABLES, junction_features, load_segments
from rates.run_junctions import fit_junctions, junction_bundle, junction_rates
from rates.run_spf import DATA, read
from src.arc_routing.rate_integration import NODE_UNITS, evaluate_components
from src.arc_routing.rate_interface import RateBundle


def metres(lon, lat):
    return lon, lat  # test coordinates are already in metres


def segment(way, nodes, coords, **tags):
    return dict(way=way, nodes=nodes, coords=coords, tags=tags)


def junction(node):
    return dict(id='J' + node, type='intersection', nodes=[node])


SEGMENTS = [
    segment('through', ['a', 'n'], [(-100, 0), (0, 0)], highway='secondary'),
    segment('through', ['n', 'b'], [(0, 0), (100, 0)], highway='secondary'),
    segment('side', ['n', 'c'], [(0, 0), (0, 100)], highway='residential'),
    segment('walk', ['n', 'd'], [(0, 0), (0, -100)], highway='footway'),
    segment('lights', ['e', 'f'], [(20, 20), (25, 20)], highway='footway', crossing='traffic_signals'),
]


class JunctionFeatureTests(unittest.TestCase):
    def test_branches_are_distinct_road_ways(self):
        row = junction_features([junction('n')], SEGMENTS, project=metres)[0]
        self.assertEqual((row['ramas'], row['ramas_extremos'], row['tipo_via']), (2, 3, 'principal'))
        self.assertEqual((row['semaforo'], row['exclusion']), (1, 'ramas_2_o_menos'))
        row = junction_features([junction('n')], SEGMENTS, project=metres, branch_key='ramas_extremos')[0]
        self.assertEqual((row['ramas_4mas'], row['exclusion']), (0, None))

    def test_signal_radius(self):
        far = SEGMENTS[:4] + [segment('lights', ['e', 'f'], [(31, 0), (40, 0)], crossing='traffic_signals')]
        self.assertEqual(junction_features([junction('n')], far, project=metres)[0]['semaforo'], 0)


@unittest.skipUnless((DATA / 'support' / 'units.geojson').is_file(), 'prepared inputs not installed')
class JunctionBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        units = [f['properties'] for f in read(DATA / 'support' / 'units.geojson')['features']]
        cls.ids = {u['id'] for u in units if u['type'] == 'intersection'}
        cls.features = junction_features(units, load_segments(read(DATA / 'support' / 'segments.geojson')['features']))
        # Synthetic counts: this checks coverage and format, not the fitted values.
        fitted = [r for r in cls.features if not r['exclusion']]
        counts = {(r['unit'], YEARS[0], 'cycling'): Fraction((i % 7 == 0) * (1 + r['ramas_4mas'] + i % 3))
                  for i, r in enumerate(fitted)}
        cls.model = fit_junctions(fitted, [counts[r['unit'], YEARS[0], 'cycling'] for r in fitted], 'cycling')
        cls.rates = junction_rates(cls.model, cls.features, counts)
        cls.data = junction_bundle(cls.model, cls.features, 'cascada', cls.rates)

    def test_every_intersection_has_a_rate(self):
        self.assertTrue(self.model.converged)
        bundle = RateBundle.parse(self.data, mode='cycling', years=list(YEARS))
        rates = bundle.intersection_rates()
        self.assertEqual(set(rates), self.ids)
        self.assertTrue(all(v is not None and v > 0 for v in rates.values()))
        with self.assertRaises(NotImplementedError):
            bundle.combined_objective()

    def test_excluded_are_predicted_with_reason(self):
        excluded = next(r['unit'] for r in self.features if r['exclusion'])
        record = self.data['intersections'][excluded]
        self.assertEqual(record['kind'], 'predicted')
        self.assertIn('ramas_2_o_menos', record['provenance'])
        self.assertNotIn('ramas_4mas', set(VARIABLES) - set(self.model.variables))

    def test_routing_reader_accepts_intersection_component(self):
        unit = sorted(self.ids)[0]

        class Visits:
            def evaluate(self, keys):
                return [dict(unit=unit, accepted=True, origin_inside=False)]

        merged = dict(self.data, units='estimated-assigned-events/km/year', corridors={})
        self.assertEqual(merged['intersection_units'], NODE_UNITS)
        bundle = RateBundle.parse(merged, mode='cycling', years=list(YEARS))
        result = evaluate_components(bundle, [], visit_index=Visits(), tours=[['p']])
        self.assertAlmostEqual(result['nodal_partial'], self.rates[unit][0])


if __name__ == '__main__':
    unittest.main()
