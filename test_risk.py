import math
import statistics
import unittest
from risk import measure, sample


class RiskChecks(unittest.TestCase):
    def test_covariance_against_daily_series(self):
        rows = sample(0.4)
        direct = statistics.stdev(0.6*a + 0.4*b for a, b in rows)*math.sqrt(252)
        self.assertAlmostEqual(measure(rows)["volatility"], direct)

    def test_known_losses_and_compounding(self):
        m = measure([(-0.1, 0), (-0.2, 0), (0, 0), (0.3, 0)], 1, 100, 0.75)
        self.assertAlmostEqual(m["max_drawdown"], 0.28)
        self.assertEqual(m["var"], 10)
        self.assertEqual(m["expected_shortfall"], 15)

    def test_invalid_data(self):
        for v in [math.nan, math.inf, -1.1]:
            with self.assertRaises(ValueError):
                measure([(v, 0), (0, 0)])

    def test_hedge(self):
        self.assertAlmostEqual(measure([(0.1, -0.1),(-0.1, 0.1)], 0.5)["volatility"], 0)
        self.assertGreater(measure(sample(0.9))["var"], measure(sample(-0.5))["var"])
