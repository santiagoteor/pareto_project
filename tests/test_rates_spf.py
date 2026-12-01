import math
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

import numpy as np

from rates.run_spf import corridor_eb, rate_bundle
from rates.spf import SENSITIVITY_VARIABLES, fit_spf, load_models, offset_check, predict_mu, save_models
from src.arc_routing.rate_integration import evaluate_components, require_dimensions
from src.arc_routing.rate_interface import RateBundle


def synthetic(n=1500, types=('local', 'principal', 'conexion', 'calmada'), seed=7):
    rng = np.random.default_rng(seed)
    rows, counts = [], []
    for i in range(n):
        row = dict(unit=f'c{i}', tipo_via=types[i % len(types)], oneway=int(rng.integers(2)),
                   carril_bici=int(rng.integers(2)), limite_30=int(rng.integers(2)),
                   reference_km=float(rng.uniform(0.05, 0.5)), exclusion=None)
        mu = row['reference_km'] * 2 * math.exp(1.0 + 0.8 * (row['tipo_via'] == 'principal'))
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
        self.assertAlmostEqual(m.coefficients['const']['beta'], 1.0, delta=0.25)
        self.assertAlmostEqual(m.coefficients['principal']['beta'], 0.8, delta=0.25)
        self.assertAlmostEqual(m.k, 0.5, delta=0.2)

    def test_prediction_scales_with_exposure_and_round_trips(self):
        row = dict(self.rows[0], reference_km=0.2)
        mu = self.model.predict_mu(row)
        self.assertAlmostEqual(mu, 0.4 * self.model.rate(row))
        self.assertAlmostEqual(self.model.predict_mu(dict(row, years=1)), mu / 2)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'models.json'
            save_models({'cycling': self.model}, path)
            self.assertAlmostEqual(predict_mu(row, 'cycling', load_models(path)), mu)
        with self.assertRaises(ValueError):
            self.model.predict_mu(dict(row, tipo_via='otro'))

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
        rows = [self.rows[0], dict(self.rows[1], exclusion='tipo_de_via_otro')]
        counts = {('c0', 2024, 'cycling'): Fraction(1, 2)}
        estimates = corridor_eb(self.model, rows, counts)
        self.assertEqual(list(estimates), ['c0'])
        data = rate_bundle(self.model, rows, 'cascada', estimates)
        bundle = RateBundle.parse(data, mode='cycling', years=[2024, 2025])  # no test-fixture permission
        require_dimensions(bundle)
        self.assertAlmostEqual(bundle.corridor_rates(['c0'])['c0'], estimates['c0'].rate)
        self.assertEqual(data['corridors']['c0']['kind'], 'estimated')
        for token in ('mu=', 'N=0.5', 'w=', 'k='):
            self.assertIn(token, data['corridors']['c0']['provenance'])
        self.assertEqual((data['corridors']['c1']['mean'], data['corridors']['c1']['kind']), (None, 'unknown'))
        with self.assertRaises(ValueError):
            bundle.corridor_rates(['c1'])
        path = dict(distance_m=100, unit_lengths_m={'c0': 100})
        self.assertAlmostEqual(evaluate_components(bundle, [path])['linear_partial'], 0.1 * estimates['c0'].rate)

    def test_offset_check_recovers_proportional_length(self):
        check = offset_check(self.rows, self.counts, 2, self.model.variables)
        self.assertAlmostEqual(check['beta'], 1.0, delta=0.2)
        self.assertTrue(check['low'] < check['beta'] < check['high'])


if __name__ == '__main__':
    unittest.main()
