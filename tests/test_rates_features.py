import unittest

from rates.features import corridor_features, road_group


def unit(uid, km=0.1, kind='corridor'):
    return dict(id=uid, type=kind, reference_km=km, denominator_valid=True)


def rel(segment, uid, metres, status='lineage'):
    return dict(segment=segment, unit=uid, overlap_m=metres, status=status)


TAGS = {
    'main': dict(highway='primary', oneway='yes', maxspeed='50'),
    'home': dict(highway='residential', oneway='no', maxspeed='30'),
    'home_untagged': dict(highway='residential', oneway='-1'),
    'third': dict(highway='tertiary'),
    'bike': dict(highway='cycleway'),
    'foot': dict(highway='footway'),
}


class FeatureTests(unittest.TestCase):
    def one(self, relations, overlap=None, **kwargs):
        return corridor_features([unit('c', **kwargs)], TAGS, relations, overlap)[0]

    def test_groups(self):
        self.assertEqual([road_group(h) for h in ('trunk_link', 'tertiary_link', 'service', 'pedestrian', 'footway')],
                         ['principal', 'conexion', 'local', 'calmada', 'otro'])

    def test_dominant_values_use_lineage_length_only(self):
        row = self.one([rel('main', 'c', 40), rel('home', 'c', 60), rel('main', 'c', 500, 'rejected')])
        self.assertEqual((row['tipo_via'], row['oneway'], row['limite_30'], row['limite_rellenado']),
                         ('local', 0, 1, False))

    def test_oneway_needs_strictly_more_than_half(self):
        self.assertEqual(self.one([rel('main', 'c', 50), rel('home', 'c', 50)])['oneway'], 0)
        self.assertEqual(self.one([rel('main', 'c', 51), rel('home', 'c', 49)])['oneway'], 1)

    def test_missing_speed_filled_by_group(self):
        local = self.one([rel('home_untagged', 'c', 10)])
        third = self.one([rel('third', 'c', 10)])
        self.assertEqual((local['limite_30'], local['limite_rellenado'], local['oneway']), (1, True, 1))
        self.assertEqual((third['limite_30'], third['limite_rellenado']), (0, True))

    def test_cycleway_any_status_but_rejected(self):
        base = rel('home', 'c', 10)
        self.assertEqual(self.one([base, rel('bike', 'c', 5, 'pending_installation')])['carril_bici'], 1)
        self.assertEqual(self.one([base, rel('bike', 'c', 5, 'rejected')])['carril_bici'], 0)

    def test_exclusions(self):
        self.assertEqual(self.one([rel('home', 'c', 10)], km=0)['exclusion'], 'reference_km_nulo_o_cero')
        self.assertEqual(self.one([rel('home', 'c', 10)], km=None)['exclusion'], 'reference_km_nulo_o_cero')
        self.assertEqual(self.one([rel('foot', 'c', 10)])['exclusion'], 'tipo_de_via_otro')
        self.assertEqual(self.one([])['exclusion'], 'sin_segmentos_lineage')
        self.assertEqual(corridor_features([unit('j', kind='intersection')], TAGS, []), [])

    def test_length_without_the_metres_inside_an_intersection_circle(self):
        row = self.one([rel('home', 'c', 10)], overlap={'c': 20.0}, km=0.1)
        self.assertAlmostEqual(row['longitud_km'], 0.08)
        self.assertEqual((row['solape_cruce_m'], row['reference_km'], row['exclusion']), (20.0, 0.1, None))
        self.assertAlmostEqual(self.one([rel('home', 'c', 10)], km=0.1)['longitud_km'], 0.1)

    def test_corridor_left_without_length_is_excluded_with_that_reason(self):
        row = self.one([rel('home', 'c', 10)], overlap={'c': 100.0}, km=0.1)
        self.assertEqual((row['exclusion'], row['reference_km']), ('longitud_solapada_con_cruce', 0.1))
        self.assertLessEqual(row['longitud_km'], 1e-9)
        # Zero reference length keeps its own reason; the overlap check comes after it.
        self.assertEqual(self.one([], overlap={'c': 5.0}, km=0)['exclusion'], 'reference_km_nulo_o_cero')
        # No lineage segments and no length left: the overlap reason comes first.
        self.assertEqual(self.one([], overlap={'c': 100.0}, km=0.1)['exclusion'], 'longitud_solapada_con_cruce')


if __name__ == '__main__':
    unittest.main()
