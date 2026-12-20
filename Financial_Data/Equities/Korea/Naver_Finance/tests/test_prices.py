import unittest
import tempfile
from pathlib import Path
from backfill import parse_chart
from daily_update import parse_daily, update

class PriceTests(unittest.TestCase):
    def test_chart(self):
        text = repr([["날짜","시가","고가","저가","종가","거래량"], ["20200102",10,12,9,11,100]])
        frame = parse_chart(text,"005930","2020-01-01","2020-01-03")
        self.assertEqual(frame.iloc[0].code,"005930")
        self.assertEqual(frame.iloc[0].close,11)

    def test_daily_update(self):
        html = "<table><tr><th>날짜</th><th>시가</th><th>고가</th><th>저가</th><th>종가</th><th>거래량</th></tr><tr><td>2020.01.02</td><td>10</td><td>12</td><td>9</td><td>11</td><td>100</td></tr></table>"
        frame = parse_daily(html,"005930")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"daily.csv"
            update(frame,path)
            update(frame,path)
            self.assertEqual(len(path.read_text().splitlines()),2)
            changed = frame.copy()
            changed["close"] = 12
            with self.assertRaises(ValueError):
                update(changed,path)

if __name__ == "__main__":
    unittest.main()
