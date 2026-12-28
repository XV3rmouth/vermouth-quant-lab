import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from analyze import analyze_members
from diagnostics import risk_parts, change_parts, lagged_pair, trailing_residual, expanding_predict


class ConcentrationTests(unittest.TestCase):
    def setUp(self):
        self.calendar = pd.date_range("2020-01-01", periods=5)
        self.members = pd.DataFrame([
            (d, symbol, cap, r * (-1)**i + i*.001)
            for i, d in enumerate(self.calendar)
            for symbol, cap, r in [("005930", 60, .02), ("000660", 20, -.01), ("X", 20, .03)]
        ], columns=["date", "security", "prior_market_cap", "price_return"])

    def test_cap_redistribution_and_exclusion(self):
        day, stats, annual, risk = analyze_members(self.members, self.calendar)
        self.assertAlmostEqual(day.iloc[0].candidate, .6*.02 + .2*(-.01) + .2*.03)
        self.assertAlmostEqual(day.iloc[0]["cap_0.05"], .05*.02 + .05*(-.01) + .90*.03)
        self.assertAlmostEqual(day.iloc[0].exclude_both, .03)
        self.assertAlmostEqual(day.iloc[0].candidate_hhi, .36+.04+.04)
        self.assertAlmostEqual(day.iloc[0].cap_excess, .70)
        np.testing.assert_allclose(risk.rc, risk.weight*risk.beta+risk.timing, atol=1e-12)
        self.assertEqual(stats.loc["candidate", "observations"], 5)

    def test_missing_date_or_invalid_returns_fails(self):
        for bad in (self.members.iloc[3:], pd.concat([self.members, self.members.iloc[[0]]]),
                    self.members.assign(price_return=-1.1)):
            with self.assertRaises(ValueError):
                analyze_members(bad, self.calendar)

    def test_risk_change_identity(self):
        asset = pd.Series([.01,-.02,.03,.02])
        market = pd.Series([-.01,.02,.04,.03])
        a = risk_parts(pd.Series([.1,.2,.15,.3]), asset, market)
        b = risk_parts(pd.Series([.3,.3,.4,.5]), asset, market)
        d = change_parts(a,b)
        self.assertAlmostEqual(d["risk_change"], d["size_effect"]+d["sensitivity_effect"]+d["timing_effect"])

    def test_temporal_alignment(self):
        x = pd.Series([1.,2.,3.,4.,5.])
        y = pd.Series([11.,12.,13.,14.,15.])
        self.assertEqual(lagged_pair(x,y,1).y.tolist(), [12.,13.,14.,15.])
        base = trailing_residual(x,y,window=2)
        bumped = trailing_residual(x, y.mask(y.index==4, 500), window=2)
        pd.testing.assert_series_equal(base.iloc[:4], bumped.iloc[:4])
        features = pd.DataFrame({"x": x})
        pred = expanding_predict(y, features, 3)
        bumped = expanding_predict(y.mask(y.index==3, 500), features, 3)
        self.assertAlmostEqual(pred.iloc[0], bumped.iloc[0])


if __name__ == "__main__":
    unittest.main()
