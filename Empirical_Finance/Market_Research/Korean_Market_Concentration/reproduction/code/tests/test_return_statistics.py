import unittest

import numpy as np
import pandas as pd

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from performance import return_statistics


class ReturnStatisticsTests(unittest.TestCase):
    def test_initial_loss_is_drawdown(self):
        result = return_statistics(pd.DataFrame({'A': [-.2, .1]}))
        self.assertAlmostEqual(result.loc['A', 'max_drawdown'], -.2)
        self.assertAlmostEqual(result.loc['A', 'annual_geometric_return'], .88 ** 126 - 1)

    def test_statistics_reject_wrong_chronology(self):
        dates = pd.date_range('2024-01-01', periods=3)
        ordered = pd.DataFrame({'A': [.5, -.5, .5]}, index=dates)
        self.assertAlmostEqual(return_statistics(ordered).loc['A', 'max_drawdown'], -.5)
        with self.assertRaises(ValueError):
            return_statistics(ordered.iloc[[1, 0, 2]])
        with self.assertRaises(ValueError):
            return_statistics(ordered.set_axis([dates[0], dates[0], dates[2]]))

    def test_statistics_reject_invalid_annualization(self):
        returns = pd.DataFrame({'A': [-.2, .1]})
        for frequency in [np.nan, np.inf, -np.inf, 0]:
            with self.subTest(frequency=frequency):
                with self.assertRaises(ValueError):
                    return_statistics(returns, periods_per_year=frequency)

    def test_statistics_reject_ambiguous_or_empty_assets(self):
        with self.assertRaises(ValueError):
            return_statistics(pd.DataFrame())
        with self.assertRaises(ValueError):
            return_statistics(pd.DataFrame([[.1, .2]], columns=['A', 'A']))


    def test_missing_and_annualization(self):
        values = pd.DataFrame({'A': [.1, np.nan, -.2, .05], 'B': [0., 0., np.nan, 0.]})
        result = return_statistics(values, periods_per_year=12, risk_free_per_period=.002)
        self.assertEqual(result.columns.tolist(), ['observations', 'annual_arithmetic_return',
            'annual_geometric_return', 'annual_volatility', 'sharpe', 'max_drawdown'])
        self.assertEqual(result.index.name, 'asset')
        self.assertEqual(result.loc['A', 'observations'], 3)
        sample = values.A.dropna()
        self.assertAlmostEqual(result.loc['A', 'annual_arithmetic_return'], sample.mean()*12)
        self.assertAlmostEqual(result.loc['A', 'annual_geometric_return'], (1.1*.8*1.05)**4-1)
        self.assertAlmostEqual(result.loc['A', 'annual_volatility'], sample.std(ddof=1)*np.sqrt(12))
        self.assertAlmostEqual(result.loc['A', 'sharpe'], (sample.mean()-.002)/sample.std(ddof=1)*np.sqrt(12))
        self.assertAlmostEqual(result.loc['A', 'max_drawdown'], -.2)
        self.assertTrue(np.isnan(result.loc['B', 'sharpe']))
        self.assertEqual(result.loc['B', 'max_drawdown'], 0.)

    def test_invalid_return_values(self):
        for values in [[np.nan, np.nan], [.1, np.inf], [-np.inf, .1], [-1.01, .1]]:
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    return_statistics(pd.DataFrame({'A': values}))

    def test_total_loss_and_single_observation(self):
        result = return_statistics(pd.DataFrame({'A': [-1.], 'B': [.05]}), periods_per_year=1)
        self.assertEqual(result.loc['A', 'annual_geometric_return'], -1.)
        self.assertEqual(result.loc['A', 'max_drawdown'], -1.)
        self.assertTrue(np.isnan(result.loc['B', 'annual_volatility']))
        self.assertTrue(np.isnan(result.loc['B', 'sharpe']))


if __name__ == '__main__':
    unittest.main()
