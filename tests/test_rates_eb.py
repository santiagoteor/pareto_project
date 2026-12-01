import unittest

from rates.eb import empirical_bayes


class EBTests(unittest.TestCase):
    def test_example(self):
        e = empirical_bayes(rate=1.0, observed=5, exposure=2.0, k=0.5)
        self.assertEqual((e.mu, e.w, e.expected, e.rate), (2.0, 0.5, 3.5, 1.75))

    def test_weight_range_and_shrinkage_between_mu_and_observed(self):
        for rate in (0.001, 0.5, 20.0):
            for observed in (0, 0.25, 3, 40):
                for k in (0.0, 0.017, 2.5):
                    e = empirical_bayes(rate, observed, 0.4, k)
                    self.assertTrue(0 < e.w <= 1)
                    low, high = sorted((e.mu, e.observed))
                    self.assertTrue(low - 1e-12 <= e.expected <= high + 1e-12)

    def test_invalid_inputs(self):
        for arguments in ((0, 1, 1, 1), (1, -1, 1, 1), (1, 1, 0, 1), (1, 1, 1, -0.1), (1, float('nan'), 1, 1)):
            with self.assertRaises(ValueError):
                empirical_bayes(*arguments)


if __name__ == '__main__':
    unittest.main()
