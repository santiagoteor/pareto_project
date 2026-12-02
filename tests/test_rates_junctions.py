import unittest
from fractions import Fraction

from rates.counts import YEARS
from rates.junction_review import reconcile_pairs, review_markdown, suspicious
from rates.junctions import (VARIABLES, group_counts, junction_features, load_segments, physical_id,
                             physical_junctions)
from rates.run_junctions import fit_junctions, junction_bundle, junction_rates
from rates.run_spf import DATA, read
from src.arc_routing.rate_integration import NODE_UNITS, evaluate_components
from src.arc_routing.rate_interface import RateBundle


def metres(lon, lat):
    return lon, lat  # test coordinates are already in metres


def segment(way, nodes, coords, **tags):
    return dict(way=way, nodes=nodes, coords=coords, tags=tags)


def junction(node, signature=(None, None, None, None)):
    return dict(id='J' + node, type='intersection', nodes=[node], signature=list(signature))


SEGMENTS = [
    segment('through', ['a', 'n'], [(-100, 0), (0, 0)], highway='secondary'),
    segment('through', ['n', 'b'], [(0, 0), (100, 0)], highway='secondary'),
    segment('side', ['n', 'c'], [(0, 0), (0, 100)], highway='residential'),
    segment('walk', ['n', 'd'], [(0, 0), (0, -100)], highway='footway'),
    segment('lights', ['e', 'f'], [(20, 20), (25, 20)], highway='footway', crossing='traffic_signals'),
]


class JunctionFeatureTests(unittest.TestCase):
    def test_branches_are_road_segment_ends(self):
        row = junction_features([junction('n')], SEGMENTS, project=metres)[0]
        self.assertEqual((row['ramas'], row['vias'], row['tipo_via']), (3, 2, 'principal'))
        self.assertEqual((row['semaforo'], row['ramas_4mas'], row['exclusion']), (1, 0, None))
        row = junction_features([junction('n')], SEGMENTS, project=metres, branch_key='vias')[0]
        self.assertEqual(row['exclusion'], 'ramas_2_o_menos')

    def test_area_segments_are_not_branches(self):
        segments = SEGMENTS + [segment('plaza', ['n', 'p'], [(0, 0), (30, 30)], highway='pedestrian', area='yes')]
        row = junction_features([junction('n')], segments, project=metres)[0]
        self.assertEqual((row['ramas'], row['ramas_con_area']), (3, 4))
        self.assertEqual(junction_features([junction('n')], segments, project=metres, count_area=True)[0]['ramas'], 4)

    def test_signal_radius(self):
        far = SEGMENTS[:4] + [segment('lights', ['e', 'f'], [(31, 0), (40, 0)], crossing='traffic_signals')]
        self.assertEqual(junction_features([junction('n')], far, project=metres)[0]['semaforo'], 0)


def crossing(extra=(), signature=(None, None, None, None), gap=10.0):
    """Two nodes `gap` metres apart joined by one way, each with its own side street."""
    units = [junction('a', signature), junction('b', signature)] + list(extra)
    segments = [
        segment('main', ['w', 'a'], [(-50, 0), (0, 0)], highway='secondary'),
        segment('main', ['a', 'b'], [(0, 0), (gap, 0)], highway='secondary'),
        segment('main', ['b', 'e'], [(gap, 0), (gap + 50, 0)], highway='secondary'),
        segment('north', ['a', 'n'], [(0, 0), (0, 60)], highway='residential'),
        segment('south', ['b', 's'], [(gap, 0), (gap, -60)], highway='residential'),
    ]
    return units, segments


class PhysicalGroupTests(unittest.TestCase):
    def test_transitive_grouping_and_internal_link(self):
        units, segments = crossing(extra=[junction('c')])
        segments.append(segment('main', ['e', 'c'], [(60, 0), (68, 0)], highway='secondary'))
        features, groups = physical_junctions(units, segments, project=metres)
        owner = {r['unit']: r['grupo'] for r in features}
        self.assertEqual(owner['Ja'], owner['Jb'])
        self.assertEqual(len(groups), 2)  # c is 58 m away, not linked
        group = next(g for g in groups if g['n_members'] == 2)
        # Without the internal a-b segment: main west, main east, north and south.
        self.assertEqual((group['ramas'], group['ramas_4mas'], group['tipo_via']), (4, 1, 'principal'))
        self.assertEqual(group['members'], ['Ja', 'Jb'])

    def test_chain_is_closed_transitively(self):
        units = [junction(n) for n in 'abc']
        segments = [segment('main', ['a', 'b'], [(0, 0), (10, 0)], highway='residential'),
                    segment('main', ['b', 'c'], [(10, 0), (20, 0)], highway='residential')]
        # a and c are 20 m apart (not directly linked) but both are linked to b.
        _, groups = physical_junctions(units, segments, project=metres)
        self.assertEqual([g['n_members'] for g in groups], [3])

    def test_different_level_or_no_shared_way_is_not_grouped(self):
        units, segments = crossing()
        units[1] = junction('b', ('1', None, None, None))
        self.assertEqual(len(physical_junctions(units, segments, project=metres)[1]), 2)
        units, segments = crossing()
        # No segment joins a and b and every way is different: no way is shared.
        segments = [dict(s, way=s['way'] + s['nodes'][0]) for s in segments if s['nodes'] != ['a', 'b']]
        self.assertEqual(len(physical_junctions(units, segments, project=metres)[1]), 2)
        units, segments = crossing(gap=16.0)  # farther than 15 m
        self.assertEqual(len(physical_junctions(units, segments, project=metres)[1]), 2)

    def test_stable_ids_and_singleton_equals_junction(self):
        units, segments = crossing(gap=30.0)
        features, groups = physical_junctions(units, segments, project=metres)
        again = physical_junctions(list(reversed(units)), segments, project=metres)[1]
        self.assertEqual(sorted(g['unit'] for g in groups), sorted(g['unit'] for g in again))
        self.assertEqual(physical_id(['Jb', 'Ja']), physical_id(['Ja', 'Jb']))
        self.assertTrue(all(g['unit'].startswith('P-') for g in groups))
        for g in groups:
            row = next(r for r in features if r['unit'] == g['members'][0])
            self.assertEqual((g['ramas'], g['tipo_via'], g['semaforo']), (row['ramas'], row['tipo_via'], row['semaforo']))

    def test_counts_are_summed_over_members(self):
        units, segments = crossing()
        _, groups = physical_junctions(units, segments, project=metres)
        counts = {('Ja', 2024, 'cycling'): Fraction(1, 2), ('Jb', 2024, 'cycling'): Fraction(1, 3),
                  ('Jb', 2025, 'cycling'): Fraction(1)}
        total = group_counts(counts, groups)
        self.assertEqual(total, {(groups[0]['unit'], 2024, 'cycling'): Fraction(5, 6),
                                 (groups[0]['unit'], 2025, 'cycling'): Fraction(1)})


class ReviewTests(unittest.TestCase):
    def test_reconciliation_names_the_reason(self):
        units, segments = crossing()
        features, groups = physical_junctions(units, segments, project=metres)
        pairs = [dict(first='Ja', second='Jb', shared_ways=['main'], distance_m=10.0)]
        result = reconcile_pairs(pairs, features, groups, units)
        self.assertEqual(result['reasons'], {'agrupados': 1})
        self.assertEqual((result['units_first'], result['units_both']), (1, 2))
        self.assertEqual(len(suspicious(groups, 15)), 1)
        text = review_markdown(groups, features, segments, units)
        self.assertIn(groups[0]['unit'], text)
        self.assertIn('https://www.openstreetmap.org/node/a', text)


@unittest.skipUnless((DATA / 'support' / 'units.geojson').is_file(), 'prepared inputs not installed')
class JunctionBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        units = [f['properties'] for f in read(DATA / 'support' / 'units.geojson')['features']]
        cls.ids = {u['id'] for u in units if u['type'] == 'intersection'}
        cls.features, cls.groups = physical_junctions(
            units, load_segments(read(DATA / 'support' / 'segments.geojson')['features']))
        # Synthetic counts: this checks coverage and format, not the fitted values.
        fitted = [g for g in cls.groups if not g['exclusion']]
        cls.counts = {(g['unit'], YEARS[0], 'cycling'): Fraction((i % 7 == 0) * (1 + g['ramas_4mas'] + i % 3))
                      for i, g in enumerate(fitted)}
        cls.model = fit_junctions(fitted, [cls.counts[g['unit'], YEARS[0], 'cycling'] for g in fitted], 'cycling')
        cls.rates = junction_rates(cls.model, cls.groups, cls.counts)
        cls.data = junction_bundle(cls.model, cls.features, cls.groups, 'cascada', cls.rates)

    def test_every_unit_has_a_group_and_a_rate(self):
        self.assertTrue(self.model.converged)
        self.assertEqual({r['unit'] for r in self.features}, self.ids)
        self.assertTrue(all(r['grupo'].startswith('P-') for r in self.features))
        self.assertEqual(sum(g['n_members'] for g in self.groups), len(self.ids))
        bundle = RateBundle.parse(self.data, mode='cycling', years=list(YEARS))
        rates = bundle.intersection_rates()
        self.assertEqual(set(rates), self.ids)
        self.assertTrue(all(v is not None and v > 0 for v in rates.values()))
        with self.assertRaises(TypeError):  # Combined API requires explicit paths, visits and partition.
            bundle.combined_objective()

    def test_members_share_one_rate_and_provenance(self):
        group = next(g for g in self.groups if g['n_members'] > 1)
        means = {self.data['intersections'][u]['mean'] for u in group['members']}
        self.assertEqual(len(means), 1)
        for u in group['members']:
            text = self.data['intersections'][u]['provenance']
            self.assertIn(group['unit'], text)
            self.assertTrue(all(m in text for m in group['members']))

    def test_excluded_are_predicted_with_reason(self):
        excluded = next(g for g in self.groups if g['exclusion'])
        record = self.data['intersections'][excluded['members'][0]]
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
        group = next(r['grupo'] for r in self.features if r['unit'] == unit)
        self.assertAlmostEqual(result['nodal_partial'], self.rates[group][0])


if __name__ == '__main__':
    unittest.main()
