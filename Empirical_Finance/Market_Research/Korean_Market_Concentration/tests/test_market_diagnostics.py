import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from market_diagnostics import (
    gap, top_two, set_top, weighted_gap_statistics,
    compare_earnings_and_prices, size_split, share_split, scores, explained,
)


class MarketDiagnosticsTests(unittest.TestCase):
    def test_same_sample_and_weight_matching(self):
        cap = np.array([60., 20., 15., 5.])
        ret = np.array([.5, .1, -.2, -.1])
        top = top_two(cap)
        np.testing.assert_array_equal(top, [True, True, False, False])
        matched = set_top(cap, top, .4)
        self.assertAlmostEqual(matched[top].sum(), .4)
        self.assertAlmostEqual(matched[0] / matched[1], 3)
        self.assertAlmostEqual(matched[2] / matched[3], 3)
        r = gap(cap, ret)
        self.assertAlmostEqual(r["index"], .285)
        self.assertAlmostEqual(r["gap"], np.log1p(.285) - np.log1p(0.))
        self.assertAlmostEqual(r["index"], weighted_gap_statistics(cap / cap.sum(), ret)["index"])
        self.assertAlmostEqual(gap(cap[~top], ret[~top])["index"], -.175)

    def test_earnings_and_price_cross_table(self):
        data = pd.DataFrame(dict(before=[-4., 4., 3., 1.], after=[-1., 2., 3., 2.],
                                 cap=[10., 20., 10., 5.], price=[0., -.1, .01, .2]))
        result = compare_earnings_and_prices(data)
        self.assertEqual(result["earnings_up"], 2)
        self.assertEqual(result["unchanged"], 1)
        self.assertEqual(result["up_rose"], 1)
        self.assertEqual(result["up_flat"], 1)
        self.assertAlmostEqual(result["change_weighted"], 2/45)
        self.assertEqual(result["gross_increase"], 4)
        self.assertEqual(result["gross_decrease"], -2)

    def test_shapley_accounting(self):
        a = (np.array([.2,.2,.6]), np.array([.3,.4,.2]), np.eye(3))
        b = (np.array([.3,.3,.4]), np.array([.5,.5,.3]), np.eye(3))
        r = size_split(a, b)
        self.assertAlmostEqual(sum(r[k] for k in ("weight","vol_samsung","vol_hynix","vol_rest","correlation")), 1)
        share = share_split(a, b, np.array([True,True,False]))
        self.assertTrue(np.isfinite(share["weight"]))

    def test_projection_and_constant_firm(self):
        x = np.array([[1.,0.],[-1.,0.],[1.,0.],[-1.,0.]])
        self.assertAlmostEqual(explained(x, x), .5)
        self.assertAlmostEqual(explained(x, x[:, ::-1]), 0)
        r = np.array([[.01,.02,0.],[.02,-.01,0.],[-.01,.03,0.],[.04,.01,0.]])
        z = scores(r)
        self.assertTrue(np.isfinite(z).all())
        np.testing.assert_array_equal(z[:,2], np.zeros(4))


if __name__ == "__main__":
    unittest.main()
