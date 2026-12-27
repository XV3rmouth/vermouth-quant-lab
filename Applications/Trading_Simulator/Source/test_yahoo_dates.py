import datetime as dt
import unittest
from yahoo_builder import selection_request, build_dataset
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
from yahoo_dates import MIN_DATE, picker_bounds, clamp_date, month_grid, shift_month, parse_iso

class DatesTest(unittest.TestCase):
    today=dt.date(2024,3,1)
    def test_bounds_and_manual_invalid(self):
        self.assertEqual(picker_bounds("start","2024-02-29",self.today),(MIN_DATE,dt.date(2024,2,29)))
        self.assertEqual(picker_bounds("end","2024-02-27",self.today),(dt.date(2024,2,27),dt.date(2024,2,29)))
        for other in ("","2010-02-30","2024-03-01","2009-12-31","20240229"):
            self.assertEqual(picker_bounds("end",other,self.today),(MIN_DATE,dt.date(2024,2,29)))
        self.assertIsNone(parse_iso("2023-02-29"))

    def test_leap_calendar(self):
        self.assertEqual(sum(d>0 for week in month_grid(2024,2) for d in week),29)
        self.assertEqual(sum(d>0 for week in month_grid(2023,2) for d in week),28)
        self.assertEqual(shift_month(2024,12,1),(2025,1))
        self.assertEqual(shift_month(2024,1,-1),(2023,12))

    def test_short_selection_no_provider_requests(self):
        with self.assertRaisesRegex(ValueError,"at least 62"):
            selection_request("AAPL","2024-01-01","2024-01-31",self.today)
        self.assertEqual(selection_request("aapl,005930.ks","2023-12-01","2024-02-29",self.today),
                         ("AAPL, 005930.KS","2023-12-01","2024-02-29"))
        fetch=Mock()
        with TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                build_dataset("005930.KS","2023-12-01","2024-02-29",Path(tmp),authorized=True,
                              fetch=fetch,calendar=lambda *_:["2024-01-02"],today=self.today,progress=lambda _:None)
            fetch.assert_not_called()
            self.assertFalse(list(Path(tmp).rglob("*.dune")))

    def test_clamp(self):
        lo,hi=picker_bounds("end","2024-02-27",self.today)
        for text,expected in (("2010-01-01",lo),("2024-03-30",hi),("2024-02-28",dt.date(2024,2,28)),("",hi)):
            self.assertEqual(clamp_date(text,lo,hi),expected)

if __name__=="__main__":
    unittest.main()
