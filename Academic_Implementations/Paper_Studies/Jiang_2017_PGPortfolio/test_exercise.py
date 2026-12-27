import unittest

from exercise import drift, rebalance_cost


class WeightAccountingTests(unittest.TestCase):
    def test_drift(self):
        gross, post = drift((0.5, 0.5), (1.2, 0.8))
        self.assertAlmostEqual(gross, 1)
        self.assertAlmostEqual(post[0], 0.6)
        self.assertAlmostEqual(sum(post), 1)

    def test_turnover(self):
        turnover, cost = rebalance_cost((0.6, 0.4), (0.5, 0.5), 0.01)
        self.assertAlmostEqual(turnover, 0.1)
        self.assertAlmostEqual(cost, 0.001)
        self.assertEqual(rebalance_cost((0.4, 0.6), (0.4, 0.6), 0.01), (0, 0))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            drift((0.8, 0.8), (1, 1))
        with self.assertRaises(ValueError):
            drift((0.5, 0.5), (1, 0))
