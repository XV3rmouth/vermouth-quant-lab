import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from features import daily_features, monthly_signals, FEATURES


class FeatureTests(unittest.TestCase):
    def setUp(self):
        self.cal=pd.bdate_range("2020-01-01",periods=200)
        close=np.arange(200)+100.
        self.data=pd.DataFrame({"date":self.cal,"symbol":"SYNTHETIC","open":close,
                                "high":close*1.01,"low":close*.99,"close":close,"volume":1000})

    def test_formula_and_prefix_invariance(self):
        f=daily_features(self.data,self.cal)
        last=f.iloc[-1]
        self.assertAlmostEqual(last.mom126,299/173-1)
        self.assertAlmostEqual(last.drawdown63,0)
        self.assertAlmostEqual(last.range21,.02)
        prefix=self.data.iloc[:150]
        pd.testing.assert_frame_equal(f.iloc[:150].reset_index(drop=True),
                                      daily_features(prefix,self.cal[:150]))

    def test_missing_history_and_exact_month_end(self):
        gap=self.data.drop(index=130)
        f=daily_features(gap,self.cal)
        self.assertTrue(f.loc[f.date.ge(self.cal[131]), FEATURES].isna().all().all())
        signals=monthly_signals(f,self.cal)
        self.assertNotIn(self.cal[-1],signals.date.tolist())
        ends=self.cal.to_series().groupby(self.cal.to_period("M")).last().iloc[:-1]
        self.assertTrue(signals.date.isin(ends).all())

    def test_invalid_ohlcv_and_split_candidate(self):
        for bad in [pd.concat([self.data,self.data.iloc[[0]]]),
                    self.data.assign(low=lambda q:q.high*2),
                    self.data.assign(close=lambda q:q.close.where(q.index!=180,5),
                                     low=lambda q:q.low.where(q.index!=180,4))]:
            with self.assertRaises(ValueError):
                daily_features(bad,self.cal)


if __name__=="__main__":
    unittest.main()
