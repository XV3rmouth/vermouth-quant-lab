import unittest

import numpy as np
import pandas as pd

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allocation import efficient_frontier, rebalance_plan, sampled_portfolios, return_moments


class AllocationTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(2)
        self.returns = pd.DataFrame(rng.normal([.0001, .0004, .0008], [.003, .008, .015], size=(500, 3)), columns=['A', 'B', 'C'])

    def test_frontier_budget_bounds_and_targets(self):
        result = efficient_frontier(self.returns, points=5, upper=.7)
        weights = result.filter(like='weight:')
        np.testing.assert_allclose(weights.sum(axis=1), 1, atol=1e-7)
        self.assertTrue(weights.ge(-1e-7).all().all())
        self.assertTrue(weights.le(.7 + 1e-7).all().all())
        self.assertTrue(result.expected_return.is_monotonic_increasing)
        self.assertTrue(result.volatility.is_monotonic_increasing)
        with self.assertRaises(ValueError):
            efficient_frontier(self.returns, upper=.2)

    def test_random_seed_is_reproducible(self):
        pd.testing.assert_frame_equal(sampled_portfolios(self.returns, samples=10), sampled_portfolios(self.returns, samples=10))

    def test_numeric_string_returns_use_normalized_values(self):
        expected_mean, expected_cov = return_moments(self.returns)
        mean, cov = return_moments(self.returns.astype(str))
        pd.testing.assert_series_equal(mean, expected_mean)
        pd.testing.assert_frame_equal(cov, expected_cov)

    def test_invalid_frequency_and_duplicate_observations(self):
        for frequency in [np.nan, np.inf, -np.inf, 0]:
            with self.subTest(frequency=frequency):
                with self.assertRaises(ValueError):
                    return_moments(self.returns, periods_per_year=frequency)
        duplicate = self.returns.copy()
        duplicate.index = [0] * len(duplicate)
        with self.assertRaises(ValueError):
            return_moments(duplicate)

    def test_fractional_sample_and_frontier_counts_rejected(self):
        with self.assertRaises(ValueError):
            sampled_portfolios(self.returns, samples=2.5)
        with self.assertRaises(ValueError):
            efficient_frontier(self.returns, points=2.5)

    def test_rebalance_budget_and_band(self):
        values = pd.Series({'A': 60., 'B': 40.})
        target = pd.Series({'A': .5, 'B': .5})
        result = rebalance_plan(values, target)
        self.assertAlmostEqual(result.trade_value.sum(), 0)
        self.assertEqual(rebalance_plan(values, target, band=.11).trade_value.abs().sum(), 0)
        self.assertAlmostEqual(rebalance_plan(values, target, capital=120).trade_value.sum(), 20)


if __name__ == '__main__':
    unittest.main()
