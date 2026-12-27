import unittest

from exercise import differential_sharpe, path_summary


class ObjectiveTests(unittest.TestCase):
    def test_equal_growth_different_risk(self):
        a = path_summary((0, 0))
        b = path_summary((-0.2, 0.25))
        self.assertAlmostEqual(a[0], b[0])
        self.assertAlmostEqual(a[1], 0)
        self.assertAlmostEqual(b[1], 0.2)

    def test_differential_sharpe(self):
        self.assertAlmostEqual(differential_sharpe(0.02, 0, 0.0004), 1)
        self.assertAlmostEqual(differential_sharpe(-0.02, 0, 0.0004), -1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            differential_sharpe(0.01, 0, 0)
        with self.assertRaises(ValueError):
            path_summary((0.02, -1))
