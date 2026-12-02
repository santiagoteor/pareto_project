import math
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

import numpy as np

from rates.features import reference_features
from rates.run_spf import corridor_eb, impute_corridors, rate_bundle, unknown_reason
from rates.spf import (LENGTH_TERM, PROPORTIONAL_VARIABLES, SENSITIVITY_VARIABLES, fit_spf, length_elasticity,
                       load_models, predict_mu, save_models)
from src.arc_routing.rate_integration import evaluate_components, require_dimensions
from src.arc_routing.rate_interface import RateBundle


def synthetic(n=1500, types=('local', 'principal', 'conexion', 'calmada'), seed=7, exponent=1.0):
    """Accidents proportional to longitud_km ** exponent (1: the fixed-offset form is true)."""
    rng = np.random.default_rng(seed)
    rows, counts = [], []
    for i in range(n):
        row = dict(unit=f'c{i}', tipo_via=types[i % len(types)], oneway=int(rng.integers(2)),
                   carril_bici=int(rng.integers(2)), limite_30=int(rng.integers(2)),
                   reference_km=0.0, longitud_km=float(rng.uniform(0.05, 0.5)), exclusion=None)
        row['reference_km'] = row['longitud_km']
        mu = row['longitud_km'] ** exponent * 2 * math.exp(1.0 + 0.8 * (row['tipo_via'] == 'principal'))
        counts.append(int(rng.poisson(mu * rng.gamma(2.0, 0.5))))
        rows.append(row)
    return rows, counts


class SPFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.counts = synthetic()
        cls.model = fit_spf(cls.rows, cls.counts, 'cycling', 2)

    def test_recovers_known_parameters(self):
        m = self.model
        self.assertTrue(m.converged)
        self.assertIn(LENGTH_TERM, m.variables)
        self.assertAlmostEqual(m.coefficients['const']['beta'], 1.0, delta=0.4)
        self.assertAlmostEqual(m.coefficients['principal']['beta'], 0.8, delta=0.25)
        self.assertAlmostEqual(m.k, 0.5, delta=0.2)

    def test_length_elasticity_recovered_and_contains_one_when_proportional(self):
        c = length_elasticity(self.model)
        self.assertTrue(c['low'] < 1.0 < c['high'])
        rows, counts = synthetic(2500, exponent=0.6, seed=3)
        c = length_elasticity(fit_spf(rows, counts, 'cycling', 2))
        self.assertAlmostEqual(c['beta'], 0.6, delta=0.15)
        self.assertFalse(c['contains_one'])

    def test_rate_is_mu_over_length_and_years(self):
        row = dict(self.rows[0], longitud_km=0.2)
        mu = self.model.predict_mu(row)
        self.assertAlmostEqual(self.model.rate(row) * 0.2 * 2, mu)
        self.assertAlmostEqual(self.model.predict_mu(dict(row, years=1)), mu / 2)
        # Doubling the length multiplies mu by 2 ** beta_L, not by 2.
        beta = self.model.coefficients[LENGTH_TERM]['beta']
        self.assertAlmostEqual(self.model.predict_mu(dict(row, longitud_km=0.4)) / mu, 2 ** beta)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'models.json'
            save_models({'cycling': self.model}, path)
            self.assertAlmostEqual(predict_mu(row, 'cycling', load_models(path)), mu)
        with self.assertRaises(ValueError):
            self.model.predict_mu(dict(row, tipo_via='otro'))

    def test_fixed_offset_is_proportional(self):
        model = fit_spf(self.rows, self.counts, 'cycling', 2, PROPORTIONAL_VARIABLES)
        self.assertNotIn(LENGTH_TERM, model.variables)
        self.assertIsNone(length_elasticity(model))
        row = dict(self.rows[0], longitud_km=0.2)
        self.assertAlmostEqual(model.predict_mu(dict(row, longitud_km=0.4)) / model.predict_mu(row), 2.0)
        self.assertAlmostEqual(model.rate(dict(row, longitud_km=0.4)), model.rate(row))

    def test_dummy_without_cases_is_dropped(self):
        rows, counts = synthetic(600, types=('local', 'principal', 'conexion'))
        model = fit_spf(rows, counts, 'pedestrian', 2)
        self.assertTrue(model.converged)
        self.assertNotIn('calmada', model.variables)
        self.assertTrue(any('calmada' in d for d in model.decisions))

    def test_speed_limit_only_in_sensitivity_model(self):
        self.assertNotIn('limite_30', self.model.variables)
        without = {k: v for k, v in self.rows[0].items() if k != 'limite_30'}
        self.assertGreater(self.model.predict_mu(without), 0)
        model = fit_spf(self.rows, self.counts, 'cycling', 2, SENSITIVITY_VARIABLES)
        self.assertIn('limite_30', model.variables)

    def test_no_overdispersion_falls_back_to_poisson(self):
        rows, _ = synthetic(400)
        counts = [int(i % 5 == 0) for i in range(len(rows))]  # at most one accident: underdispersed
        model = fit_spf(rows, counts, 'pedestrian', 2)
        self.assertTrue(model.converged)
        self.assertEqual(model.k, 0)
        self.assertTrue(any('k = 0' in d for d in model.decisions))

    def test_fractional_counts(self):
        model = fit_spf(self.rows, [c / 2 for c in self.counts], 'cycling', 2)
        self.assertTrue(model.converged)

    def test_bundle_validated_readable_and_excluded_corridor_stays_unknown(self):
        rows = [self.rows[0], dict(self.rows[1], exclusion='longitud_solapada_con_cruce', longitud_km=0.0)]
        counts = {('c0', 2024, 'cycling'): Fraction(1, 2)}
        estimates = corridor_eb(self.model, rows, counts)
        self.assertEqual(list(estimates), ['c0'])
        data = rate_bundle(self.model, rows, 'cascada', estimates)
        bundle = RateBundle.parse(data, mode='cycling', years=[2024, 2025])  # no test-fixture permission
        require_dimensions(bundle)
        self.assertAlmostEqual(bundle.corridor_rates(['c0'])['c0'], estimates['c0'].rate)
        # The EB rate per km is N_EB / (longitud_km * years).
        self.assertAlmostEqual(estimates['c0'].rate * rows[0]['longitud_km'] * 2, estimates['c0'].expected)
        self.assertEqual(data['corridors']['c0']['kind'], 'estimated')
        for token in ('mu=', 'N=0.5', 'w=', 'k='):
            self.assertIn(token, data['corridors']['c0']['provenance'])
        self.assertEqual((data['corridors']['c1']['mean'], data['corridors']['c1']['kind']), (None, 'unknown'))
        with self.assertRaises(ValueError):
            bundle.corridor_rates(['c1'])
        path = dict(distance_m=100, unit_lengths_m={'c0': 100})
        self.assertAlmostEqual(evaluate_components(bundle, [path])['linear_partial'], 0.1 * estimates['c0'].rate)


class ImputationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.counts = synthetic()
        cls.model = fit_spf(cls.rows, cls.counts, 'cycling', 2)
        cls.tags = {'s1': dict(highway='secondary', oneway='yes'), 's2': dict(highway='secondary'),
                    's3': dict(highway='footway'), 'b': dict(highway='cycleway')}
        cls.lengths = {'s1': 30.0, 's2': 10.0, 's3': 5.0, 'b': 8.0}

    def unit(self, uid, segments):
        return dict(id=uid, type='corridor', reference_segments=segments)

    def test_reference_features_use_the_original_segments(self):
        ref = reference_features(self.unit('a', ['s1', 's2']), self.tags, self.lengths, [])
        self.assertEqual((ref['tipo_via'], ref['oneway'], ref['carril_bici']), ('principal', 1, 0))
        relations = [dict(segment='b', status='pending_installation'), dict(segment='b', status='rejected')]
        self.assertEqual(reference_features(self.unit('a', ['s1']), self.tags, self.lengths, relations)['carril_bici'], 1)
        self.assertEqual(reference_features(self.unit('a', ['s1']), self.tags, self.lengths, relations[1:])['carril_bici'], 0)
        self.assertIsNone(reference_features(self.unit('a', ['zz']), self.tags, self.lengths, []))

    def test_only_corridors_with_length_and_tags_are_imputed(self):
        base = dict(reference_km=0.1, solape_cruce_m=0.0, longitud_km=0.1, exclusion='sin_segmentos_lineage',
                    tipo_via='local', oneway=0, carril_bici=0)
        features = [dict(base, unit='ok'), dict(base, unit='zero', longitud_km=0.0, exclusion='longitud_solapada_con_cruce'),
                    dict(base, unit='stub', reference_km=0.0, longitud_km=0.0, exclusion='reference_km_nulo_o_cero'),
                    dict(base, unit='notags'), dict(base, unit='foot'),
                    dict(base, unit='fit', exclusion=None)]
        references = {u: dict(highway='secondary', tipo_via='principal', oneway=1, carril_bici=0)
                      for u in ('ok', 'zero', 'stub', 'fit')}
        references['foot'] = dict(highway='footway', tipo_via='otro', oneway=0, carril_bici=0)
        imputed = impute_corridors(self.model, features, references)
        self.assertEqual(list(imputed), ['ok'])
        self.assertEqual(unknown_reason(features[1], references['zero']), 'longitud_cero_tras_quitar_metros_de_cruce')
        self.assertTrue(unknown_reason(features[2], references['stub']).startswith('longitud_cero'))
        self.assertEqual(unknown_reason(features[3], None), 'sin_etiquetas_osm_suficientes')
        self.assertEqual(unknown_reason(features[4], references['foot']), 'tipo_de_via_sin_modelo')
        self.assertIsNone(unknown_reason(features[0], references['ok']))

        estimates = corridor_eb(self.model, [features[5]], {})
        data = rate_bundle(self.model, features, 'cascada', estimates, 'validated', imputed, references)
        record = data['corridors']['ok']
        self.assertEqual(record['kind'], 'predicted')
        self.assertIn('imputed (EB weight w=1)', record['provenance'])
        self.assertAlmostEqual(record['mean'], self.model.rate(imputed['ok']['row']))
        for unit in ('zero', 'stub', 'notags', 'foot'):
            self.assertEqual((data['corridors'][unit]['mean'], data['corridors'][unit]['kind']), (None, 'unknown'))
            self.assertIn('no imputable', data['corridors'][unit]['provenance'])
        bundle = RateBundle.parse(data, mode='cycling', years=[2024, 2025])  # loads without the test-fixture flag
        self.assertGreater(bundle.corridor_rates(['ok', 'fit'])['ok'], 0)
        path = dict(distance_m=100, unit_lengths_m={'ok': 50})
        self.assertGreater(evaluate_components(bundle, [path])['linear_partial'], 0)
        with self.assertRaises(ValueError):
            evaluate_components(bundle, [dict(distance_m=10, unit_lengths_m={'zero': 10})])


if __name__ == '__main__':
    unittest.main()
