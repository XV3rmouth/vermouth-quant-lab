"""Synthetic offline tests; no provider requests or production data."""
import datetime as dt
import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from yahoo_builder import (
    build_dataset, date_range, fetch_history, normalize, parse_tickers,
    PRICE_MODEL, MARKETS,
)

FIRST = dt.date(2024, 1, 1)
LAST = dt.date(2024, 6, 30)
TODAY = dt.date(2024, 7, 1)
DAYS = [d.date().isoformat() for d in pd.bdate_range(FIRST, periods=100)]


def dataset(ticker="AAPL", market="US", dates=DAYS):
    currency, zone, _ = MARKETS[market]
    frame = pd.DataFrame({
        "Open": 99.0, "High": 102.0, "Low": 98.0, "Close": 100.0,
        "Adj Close": 100.0, "Volume": 10000, "Dividends": 0.0, "Stock Splits": 0.0,
    }, index=pd.DatetimeIndex(dates, tz=zone))
    meta = {"symbol": ticker, "currency": currency, "exchangeTimezoneName": zone,
            "exchangeName": {"US":"NMS", "KR":"KOE" if ticker.endswith(".KQ") else "KSC", "JP":"JPX"}[market],
            "instrumentType": "EQUITY"}
    return frame, meta


class YahooBuilderTest(unittest.TestCase):
    def test_input(self):
        self.assertEqual(parse_tickers("aapl, 005930.ks\n7203.t;BRK-B"), [
            ("AAPL", "US"), ("005930.KS", "KR"), ("7203.T", "JP"), ("BRK-B", "US")])
        for bad in ("", "AAPL,aapl", "^GSPC", "EURUSD=X", "AAPL/US", ".L", "A..B"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_tickers(bad)
        self.assertEqual(parse_tickers("VOD.L,0700.HK,BHP.AX"), [("VOD.L",None),("0700.HK",None),("BHP.AX",None)])
        for a, b in (("2009-12-31", "2024-01-02"), ("2024-07-01", "2024-07-01"),
                     ("2024-02-02", "2024-01-01"), ("20240101", "2024-01-10")):
            with self.assertRaises(ValueError):
                date_range(a, b, TODAY)
        self.assertEqual(date_range(str(FIRST), str(LAST), TODAY), (FIRST, LAST))

    def test_adapter_contract(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        frame, meta = dataset()
        obj = Mock()
        obj.history.return_value = frame
        obj.get_history_metadata.return_value = meta
        lib = SimpleNamespace(Ticker=Mock(return_value=obj))
        with patch.dict("sys.modules", {"yfinance": lib}):
            out, identity = fetch_history("AAPL", FIRST, LAST)
        self.assertIs(out, frame)
        self.assertIs(identity, meta)
        lib.Ticker.assert_called_once_with("AAPL")
        obj.history.assert_called_once_with(start="2024-01-01", end="2024-07-01",
            interval="1d", prepost=False, actions=True, auto_adjust=False,
            back_adjust=False, repair=False, keepna=True, rounding=False,
            timeout=20, raise_errors=True)

    def test_mapping_metadata(self):
        from types import MappingProxyType
        frame, meta = dataset()
        a, q = normalize(frame, MappingProxyType(meta), "AAPL", "US", FIRST, LAST, DAYS)
        self.assertEqual(len(a["bars"]), 100)
        self.assertEqual(q["status"], "READY")
        with self.assertRaises(ValueError):
            normalize(frame, MappingProxyType({**meta, "symbol": "MSFT"}), "AAPL", "US", FIRST, LAST, DAYS)

    def test_non_session_placeholders(self):
        frame, meta = dataset()
        holiday = "2024-01-06"
        placeholder = frame.iloc[:1].copy()
        placeholder.index = pd.DatetimeIndex([holiday], tz=frame.index.tz)
        placeholder["Volume"] = 0
        combined = pd.concat([frame, placeholder]).sort_index()
        a, q = normalize(combined, meta, "AAPL", "US", FIRST, LAST, DAYS)
        self.assertEqual(q["ignored_zero_volume_non_sessions"], [holiday])
        self.assertEqual(q["provider_rows"], 101)
        self.assertEqual(q["excluded_returned_rows"], 1)
        self.assertEqual(q["missing_or_invalid_internal_sessions"], [])
        self.assertEqual(len(a["bars"]), 100)
        for col, value in (("Volume", 1), ("Dividends", 1), ("Stock Splits", 2),
                           ("Volume", float("nan")), ("Dividends", float("nan"))):
            bad = placeholder.astype(float).copy()
            bad[col] = value
            with self.subTest(col=col, value=value), self.assertRaisesRegex(ValueError, holiday):
                normalize(pd.concat([frame, bad]).sort_index(), meta, "AAPL", "US", FIRST, LAST, DAYS)
        placeholder.index = pd.DatetimeIndex(["2023-12-31"], tz=frame.index.tz)
        with self.assertRaisesRegex(ValueError, "outside requested range"):
            normalize(pd.concat([frame, placeholder]).sort_index(), meta, "AAPL", "US", FIRST, LAST, DAYS)

    def test_gap_does_not_invent_action_boundary(self):
        frame, meta = dataset()
        frame.iloc[:20, frame.columns.get_loc("Adj Close")] = 20
        frame = frame.drop(frame.index[20])
        a, q = normalize(frame, meta, "AAPL", "US", FIRST, LAST, DAYS)
        self.assertEqual(q["flagged_boundaries"], {})
        self.assertEqual(q["missing_or_invalid_internal_sessions"], [DAYS[20]])
        self.assertEqual(q["run_ranges"], [
            {"first": DAYS[0], "last": DAYS[19], "rows": 20},
            {"first": DAYS[21], "last": DAYS[-1], "rows": 79}])
        self.assertEqual(a["bars"][0]["d"], DAYS[21])

    def test_adjustment_and_action_columns(self):
        frame, meta = dataset()
        frame.iloc[:70, frame.columns.get_loc("Adj Close")] = 98
        frame.iloc[70, frame.columns.get_loc("Dividends")] = 2
        frame.iloc[80, frame.columns.get_loc("Stock Splits")] = 2
        asset, q = normalize(frame, meta, "AAPL", "US", FIRST, LAST, DAYS)
        self.assertEqual(asset["price_model"], PRICE_MODEL)
        self.assertEqual(asset["bars"][0]["c"], 98)
        self.assertAlmostEqual(asset["bars"][0]["o"], 99 * .98)
        self.assertEqual(asset["bars"][70]["c"], 100)
        self.assertEqual(set(asset["bars"][80]), set("dohlcv"))
        self.assertEqual(len(q["reported_actions"]), 2)
        self.assertEqual(q["flagged_boundaries"], {})
        self.assertEqual(q["selected_rows"], 100)

    def test_gap_and_discontinuities(self):
        frame, meta = dataset()
        frame = frame.drop(frame.index[20])
        asset, q = normalize(frame, meta, "AAPL", "US", FIRST, LAST, DAYS)
        self.assertEqual(q["missing_or_invalid_internal_sessions"], [DAYS[20]])
        self.assertEqual(asset["bars"][0]["d"], DAYS[21])
        self.assertEqual(len(asset["bars"]), 79)
        frame, meta = dataset()
        frame.iloc[:25, frame.columns.get_loc("Adj Close")] = 500
        frame.iloc[25, frame.columns.get_loc("Stock Splits")] = 5
        asset, q = normalize(frame, meta, "AAPL", "US", FIRST, LAST, DAYS)
        self.assertIn(DAYS[25], q["flagged_boundaries"])
        self.assertEqual(asset["bars"][0]["d"], DAYS[25])
        self.assertEqual(len(asset["bars"]), 75)
        frame, meta = dataset()
        frame.iloc[20, frame.columns.get_loc("Dividends")] = 2
        asset, q = normalize(frame, meta, "AAPL", "US", FIRST, LAST, DAYS)
        self.assertIn(DAYS[20], q["flagged_boundaries"])
        self.assertEqual(asset["bars"][0]["d"], DAYS[20])

    def test_bad_rows_and_metadata(self):
        frame, meta = dataset()
        for patch_meta in ({"currency":"CAD"}, {"symbol":"MSFT"}, {"instrumentType":"INDEX"}, {"exchangeTimezoneName":"Asia/Tokyo"}):
            with self.assertRaises(ValueError):
                normalize(frame, {**meta, **patch_meta}, "AAPL", "US", FIRST, LAST, DAYS)
        with self.assertRaises(ValueError):
            normalize(frame.drop(columns=["Adj Close"]), meta, "AAPL", "US", FIRST, LAST, DAYS)
        with self.assertRaises(ValueError):
            normalize(pd.concat([frame.iloc[:1], frame]), meta, "AAPL", "US", FIRST, LAST, DAYS)
        for bad in (float("nan"), 0, -1, 2.5):
            broken = frame.astype(float).copy()
            broken.iloc[40, broken.columns.get_loc("Volume")] = bad
            asset, report = normalize(broken, meta, "AAPL", "US", FIRST, LAST, DAYS)
            self.assertIsNone(asset)
            self.assertEqual(report["status"], "INSUFFICIENT_HISTORY")
            self.assertEqual(report["invalid_dates"], [DAYS[40]])

    def test_complete_build_and_engine(self):
        calls = []
        def get(ticker, first, last):
            calls.append(ticker)
            market = dict(parse_tickers(ticker))[ticker]
            return dataset(ticker, market)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                build_dataset("AAPL", str(FIRST), str(LAST), root,
                              fetch=get, calendar=lambda *args: DAYS, today=TODAY)
            self.assertEqual(calls, [])
            p = build_dataset("AAPL,005930.KS,7203.T", str(FIRST), str(LAST), root,
                              authorized=True, fetch=get, calendar=lambda *args: DAYS,
                              today=TODAY, progress=lambda s: None)
            d = json.loads(p.read_text())
            report = json.loads((p.parent / "coverage.report.json").read_text())
            self.assertEqual(d["basis"], "price-only")
            self.assertEqual(len(d["assets"]), 3)
            self.assertEqual(d["version"], hashlib.sha256(json.dumps(d["assets"], sort_keys=True).encode()).hexdigest())
            self.assertEqual(report["sha256"], hashlib.sha256(p.read_bytes()).hexdigest())
            self.assertEqual(report["common_range_after_warmup"]["maximum_combined_period"], 39)
            self.assertEqual(report["status"], "STRUCTURE_CHECKED")
            code = """
const fs=require('fs'), vm=require('vm'), assert=require('assert/strict');
vm.runInThisContext(fs.readFileSync('market.js','utf8')+'\\n'+fs.readFileSync('engine.js','utf8')+
`const data=JSON.parse(fs.readFileSync(process.argv[1],'utf8'));
assert.match(validate(data)[0],/Yahoo adjusted/);
const start=startDates(data.assets,20)[0], a=virtualize(data.assets,virtualScale(data.assets,start));
let s=session(a,start,10000,data.version);s.localCurrency='P';s.virtual={};
assert.equal(lastBar(a[0],start).c,100);
place(s,a,{id:a[0].id,side:'Buy',kind:'Current Close',method:'Quantity',amount:10,tif:'DAY'});
advance(s,a,dates(a)[dates(a).indexOf(start)+1]);
place(s,a,{id:a[0].id,side:'Sell',kind:'Current Close',method:'Max',amount:0,tif:'DAY'});
assert.equal(held(s,a[0].id),0); assert.equal(cycleStats(s,2).gross.zero,1);
assert.ok(!s.log.some(x=>x.status==='Split'||x.status==='Dividend'));
assert.ok(Number.isFinite(buyHold(s,a).curve.at(-1)[1]));`);
"""
            subprocess.run(["node", "-e", code, str(p)], check=True)
            old = p.read_bytes()
            p2 = build_dataset("AAPL,005930.KS,7203.T", str(FIRST), str(LAST), root,
                               authorized=True, fetch=get, calendar=lambda *args: DAYS,
                               today=TODAY, progress=lambda s: None)
            self.assertNotEqual(p.parent, p2.parent)
            self.assertEqual(json.loads(p2.read_bytes())["assets"], json.loads(old)["assets"])
            self.assertEqual(p.stem, p2.stem)

    def test_global_reference_and_observed_session_validation(self):
        from yahoo_builder import confirmed_identity, expected_days
        for ticker, exchange, currency, zone, market in (
            ("VOD.L", "LSE", "GBp", "Europe/London", "X-LSE"),
            ("RELIANCE.NS", "NSI", "INR", "Asia/Kolkata", "X-NSI"),
            ("0700.HK", "HKG", "HKD", "Asia/Hong_Kong", "X-HKG"),
        ):
            frame, meta = dataset()
            frame.index = pd.DatetimeIndex(DAYS, tz=zone)
            meta.update(symbol=ticker, exchangeName=exchange, currency=currency,
                        exchangeTimezoneName=zone, longName="Synthetic")
            identity = confirmed_identity(meta, ticker)
            self.assertEqual(identity["market"], market)
            reference = None if exchange == "NSI" else DAYS
            asset, quality = normalize(frame, meta, ticker, market, FIRST, LAST, reference)
            self.assertEqual(asset["currency"], currency)
            self.assertEqual(asset["exchange"], exchange)
            self.assertEqual(quality["calendar_quality"], "provider-observed" if reference is None else "reference")
            if reference is None:
                self.assertIsNone(expected_days(market, FIRST, LAST))
                self.assertIsNone(quality["reference_calendar"])
                gap = frame.drop(frame.index[12:22])
                a, q = normalize(gap, meta, ticker, market, FIRST, LAST, None)
                self.assertEqual(q["unverified_long_gap_boundaries"], [DAYS[22]])
                self.assertEqual(len(a["bars"]), 78)
            for change in ({"instrumentType":"CRYPTOCURRENCY"}, {"instrumentType":"FUTURE"},
                           {"currency":"<b>"}, {"exchangeTimezoneName":"Invalid/Timezone"},
                           {"exchangeName":""}, {"symbol":"WRONG"}):
                with self.assertRaises(ValueError):
                    confirmed_identity({**meta, **change}, ticker)

    def test_no_partial_dataset_or_secret_error(self):
        def get(ticker, *_):
            if ticker == "MSFT":
                raise RuntimeError("secret-cookie")
            return dataset(ticker)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaisesRegex(ValueError, "No dataset created"):
                build_dataset("AAPL,MSFT", str(FIRST), str(LAST), root, authorized=True,
                    fetch=get, calendar=lambda *args: DAYS, today=TODAY, progress=lambda s: None)
            self.assertEqual(list(root.rglob("*.dune")), [])
            report = next(root.rglob("coverage.report.json")).read_text()
            self.assertNotIn("secret-cookie", report)
            self.assertEqual(json.loads(report)["status"], "FAILED")

if __name__ == "__main__":
    unittest.main()
