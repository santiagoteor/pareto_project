import math
import unittest
from fractions import Fraction

import numpy as np
from scipy.stats import nbinom, poisson

from rates.validation import Dataset, compare, deciles, nb_loglik, spatial, spatial_folds, temporal


def dataset(n=600, per_unit=1.5, seed=3):
    rng = np.random.default_rng(seed)
    rows, counts, points = [], {}, []
    for i in range(n):
        row = dict(unit=f'u{i}', tipo_via=('local', 'principal')[i % 2], semaforo=int(rng.integers(2)))
        rate = per_unit * math.exp(1.2 * (row['tipo_via'] == 'principal') - 0.6)
        for year in (2024, 2025):
            counts[row['unit'], year, 'cycling'] = Fraction(int(rng.poisson(rate * rng.gamma(3.0, 1 / 3.0))))
        rows.append(row)
        points.append((float(rng.uniform(0, 4000)), float(rng.uniform(0, 4000))))
    return Dataset('cruce', rows, [1.0] * n, points, counts, ('principal', 'semaforo'))


class ValidationTests(unittest.TestCase):
    def test_loglik_matches_scipy(self):
        y, mu = np.array([0, 1, 4]), np.array([0.3, 1.0, 2.5])
        np.testing.assert_allclose(nb_loglik(y, mu, 0.5), nbinom.logpmf(y, 2.0, 2.0 / (2.0 + mu)))
        np.testing.assert_allclose(nb_loglik(y, mu, 0.0), poisson.logpmf(y, mu))
        with self.assertRaises(ValueError):
            nb_loglik([1], [0.0], 0.5)

    def test_folds_keep_blocks_together(self):
        points = [(x * 100.0, y * 100.0) for x in range(30) for y in range(20)]
        folds = spatial_folds(points)
        self.assertEqual(set(folds), set(range(5)))
        blocks = {}
        for (x, y), fold in zip(points, folds):
            blocks.setdefault((x // 500, y // 500), set()).add(fold)
        self.assertTrue(all(len(v) == 1 for v in blocks.values()))
        self.assertEqual(folds, spatial_folds(points))

    def test_deciles_conserve_totals(self):
        rows = deciles(np.arange(1, 26), np.ones(25))
        self.assertEqual(len(rows), 10)
        self.assertEqual(sum(r['observado'] for r in rows), 25)
        self.assertEqual(sum(r['predicho'] for r in rows), 325)
        self.assertLess(rows[0]['predicho'], rows[-1]['predicho'])

    def test_verdicts(self):
        base = np.linspace(-2, -1, 50)
        self.assertEqual(compare(base + 0.1, base)['veredicto'], 'gana')
        self.assertEqual(compare(base, base + 0.1)['veredicto'], 'pierde')
        self.assertEqual(compare(base, base[::-1])['veredicto'], 'no distinguible')

    def test_informative_model_beats_null_out_of_sample(self):
        data = dataset()
        result, reason = temporal(data, 'cycling')
        self.assertIsNone(reason)
        verdicts = {(c['a'], c['b']): c['veredicto'] for c in result['comparisons']}
        self.assertEqual(verdicts['SPF 2024', 'nulo'], 'gana')
        self.assertEqual(verdicts['EB 2024', 'conteo 2024'], 'gana')
        result, reason = spatial(data, 'cycling', spatial_folds(data.points))
        self.assertIsNone(reason)
        self.assertEqual(result['comparisons'][0]['veredicto'], 'gana')
        self.assertEqual(sum(f['unidades'] for f in result['folds']), len(data.rows))

    def test_too_few_accidents_is_reported_not_forced(self):
        data = dataset(n=40, per_unit=0.05)
        self.assertIsNone(temporal(data, 'cycling')[0])
        self.assertIn('insuficientes', temporal(data, 'cycling')[1])
        self.assertIsNone(spatial(data, 'cycling', spatial_folds(data.points))[0])


if __name__ == '__main__':
    unittest.main()
