import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from ncav_signal import build_targets


class TestNCAV(unittest.TestCase):
    def setUp(self):
        self.filings=pd.DataFrame([("A","2019-12-31","2020-03-01",300,50,10),
                                   ("A","2019-12-31","2020-07-01",100,90,10),
                                   ("B","2019-12-31","2020-03-01",200,50,5),
                                   ("C","2019-12-31","2020-03-01",300,50,-1)],
                                  columns=["code","fiscal_end_date","available_from","current_assets","total_liabilities","net_income"])
        self.market=pd.DataFrame([(d,s,100) for d in ("2020-04-01","2020-08-01") for s in "ABC"],
                                 columns=["signal_date","code","market_cap"])
    def run_targets(self,filings,market,mode="equal"):
        return build_targets(filings,market,min_ncav_ratio=1,top_n=2,positive_net_income=True,weighting_mode=mode)
    def test_pit_revisions_and_positive_income(self):
        target,audit=self.run_targets(self.filings,self.market)
        self.assertEqual(target.code.tolist(),["A","B","B"])
        self.assertEqual(target.ncav_ratio.tolist(),[2.5,1.5,1.5])
        self.assertEqual(audit.selected.tolist(),[2,1])
    def test_weighting_modes_and_duplicate_rejection(self):
        for mode in ("equal","rank","ncav_value"):
            target,_=self.run_targets(self.filings,self.market,mode)
            self.assertTrue(target.groupby("signal_date").target_weight.sum().sub(1).abs().lt(1e-10).all())
        with self.assertRaises(ValueError):
            self.run_targets(pd.concat([self.filings,self.filings.iloc[[0]]]),self.market)


if __name__=="__main__":
    unittest.main()
