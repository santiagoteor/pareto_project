import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from rates.counts import CASCADE, CURRENT, check_weights, corridor_counts, load_weights


def event(n, unit=None, year=2024, motorised=True, cycling=False, pedestrian=False):
    return dict(event_id=f'e{n}', year=year, spatial_assignment=dict(unit=unit),
                participation=dict(motorised=motorised, cycling=cycling, pedestrian=pedestrian))


class CountTests(unittest.TestCase):
    def test_current_assignment_when_no_cascade_file(self):
        events = [event(1, 'c1', cycling=True), event(2), event(3, 'j1'), event(4, 'c1', year=2023)]
        source, weights = load_weights(events, Path('does-not-exist.csv'))
        counts = corridor_counts(events, weights, ['c1'])
        self.assertEqual(source, CURRENT)
        self.assertEqual(dict(counts), {('c1', 2024, 'motorised'): 1, ('c1', 2024, 'cycling'): 1})

    def test_cascade_fractional_weights(self):
        events = [event(1, year=2025), event(2)]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'EVENT_WEIGHTS.csv'
            path.write_text('event_id,unit,numerator,denominator\ne1,c1,1,2\ne1,c2,1,2\n', encoding='utf-8')
            source, weights = load_weights(events, path)
        counts = corridor_counts(events, weights, ['c1', 'c2'])
        self.assertEqual(source, CASCADE)
        self.assertEqual(weights['e2'], {})
        self.assertEqual(counts['c1', 2025, 'motorised'], Fraction(1, 2))
        self.assertEqual(sum(counts.values()), 1)

    def test_weights_must_add_to_one(self):
        with self.assertRaises(ValueError):
            check_weights({'e1': {'c1': Fraction(1, 2)}})


if __name__ == '__main__':
    unittest.main()
