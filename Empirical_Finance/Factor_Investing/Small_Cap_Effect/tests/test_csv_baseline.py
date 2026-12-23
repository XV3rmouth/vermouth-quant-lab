import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
import pandas as pd
from run_csv import prepare, calculate


class TestBaseline(unittest.TestCase):
    def setUp(self):
        self.calendar = ["2020-01-31","2020-02-28","2020-03-31"]
        rows = [(day, str(k).zfill(6), (100*(1+(11-k)*.01)**i), k*1000)
                for i, day in enumerate(self.calendar) for k in range(1,11)]
        self.formation = pd.DataFrame(rows, columns=["date","code","close","market_cap"])
        self.prices = self.formation.drop(columns="market_cap")

    def test_size_effect_and_point_in_time(self):
        panel,audit = prepare(self.formation,self.prices,self.calendar)
        self.assertEqual(len(panel), 20)
        monthly, spread, summary = calculate(panel)
        self.assertAlmostEqual(spread.iloc[0].SMB_ew,.09)
        self.assertEqual(audit.missing_endpoint.sum(),0)
        self.assertEqual(panel.loc[panel.decile.eq(1),"code"].unique().tolist(),["000001"])
        self.assertEqual(len(summary),33)

    def test_universe_exit_is_not_missing(self):
        formation=self.formation.loc[~((self.formation.date==self.calendar[-1]) & self.formation.code.eq("000001"))]
        panel,audit=prepare(formation,self.prices,self.calendar)
        self.assertEqual(audit.universe_exit_with_price.sum(),1)
        self.assertEqual(audit.missing_endpoint.sum(),0)

    def test_missing_endpoint_withholds_metrics(self):
        bad=~((self.prices.date==self.calendar[-1]) & self.prices.code.eq("000001"))
        formation=self.formation.loc[bad]
        panel,audit=prepare(formation,self.prices.loc[bad],self.calendar)
        self.assertEqual(audit.missing_endpoint.sum(),1)
        with self.assertRaises(ValueError):
            calculate(panel)

    def test_bad_calendar_duplicate_and_price_conflict(self):
        for args in [(self.formation,self.prices,[self.calendar[0],self.calendar[-1]]),
                     (pd.concat([self.formation,self.formation.iloc[[0]]]),self.prices,self.calendar),
                     (self.formation,self.prices.assign(close=lambda p:p.close*1.01),self.calendar)]:
            with self.assertRaises(ValueError):
                prepare(*args)


if __name__ == "__main__":
    unittest.main()
