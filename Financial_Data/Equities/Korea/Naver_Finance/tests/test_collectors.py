import datetime as dt
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import pandas as pd

import daily_screen
import historical as cli_history
from naver_source import (
    CAPS, INDEX, PAGED, UNIVERSE, DataError, KST, NaverClient, ProviderError,
    cap_for_date, historical, integer, market_anchor, market_caps, raw_prices,
    universe_codes,
)
from prices import save

DAY = "2025-01-03"
OLDER = "2025-01-02"


def row(day=DAY, regular=100, final=101, amount=123456):
    return {"tradingDateKst": day, "openingPrice": 100, "highPrice": 105,
            "lowPrice": 95, "regularMarketClosingPrice": regular,
            "closingPrice": final, "tradingVolume": 1234, "tradingValue": amount}


def page(items, more=False, total=None, index=0):
    return {"items": items, "hasNext": more, "totalCount": len(items) if total is None else total,
            "index": index, "size": 100}


def chart(*rows):
    return repr([["날짜", "시가", "고가", "저가", "종가", "거래량"],
                 *[[day.replace("-", ""), 100, 105, 95, close, 1234] for day, close in rows]])


class FakeClient:
    chart_url = "https://fchart.stock.naver.com/siseJson.nhn"

    def __init__(self, pages=None, chart_text=None):
        self.pages = pages or {}
        self.chart_text = chart_text or chart((DAY, 101))
        self.calls = []

    def json(self, url, params):
        self.calls.append((url, params))
        key = (url, params.get("index", params.get("page", 0)))
        return self.pages[key]

    def text(self, url, params):
        self.calls.append((url, params))
        return self.chart_text


def market_response(code, cap, quote=100, date=DAY):
    return {"totalCount": 1, "stocks": [{"itemCode": code, "stockName": "Synthetic",
            "marketValueRaw": cap, "closePrice": quote, "localTradedAt": date}]}


class CollectorTests(unittest.TestCase):
    def test_historical_price_definitions(self):
        client = FakeClient({(PAGED.format(code="005930"), 0):
                             page([row(), row(OLDER, 990, 990)])},
                            chart((OLDER, 99), (DAY, 101)))
        # Price rows intentionally use a different legacy close to simulate a split.
        frame, error = historical(client, "005930", OLDER, DAY)
        self.assertIsNone(error)
        self.assertEqual(frame.date.tolist(), [OLDER, DAY])
        self.assertEqual(frame.close.tolist(), [990, 100])
        self.assertEqual(frame.adjusted_close.tolist(), [99, 101])
        self.assertEqual(frame.final_close.tolist(), [990, 101])
        self.assertEqual(frame.trading_value.tolist(), [123456, 123456])
        self.assertNotIn("market_cap", frame.columns)
        self.assertTrue(frame.status.eq("ok").all())

    def test_missing_adjusted_keeps_missing(self):
        client = FakeClient({(PAGED.format(code="005930"), 0): page([row()])},
                            chart((OLDER, 99)))
        frame, error = historical(client, "005930", DAY, DAY)
        self.assertIsNotNone(error)
        self.assertTrue(pd.isna(frame.adjusted_close.iloc[0]))
        self.assertEqual(frame.status.iloc[0], "missing_adjusted_close")

    def test_missing_regular_not_replaced_by_final(self):
        client = FakeClient({(PAGED.format(code="005930"), 0): page([row(regular=None)])})
        frame, _ = historical(client, "005930", DAY, DAY)
        self.assertTrue(pd.isna(frame.close.iloc[0]))
        self.assertEqual(frame.final_close.iloc[0], 101)
        self.assertEqual(frame.status.iloc[0], "missing_daily_fields")

    def test_missing_amount_not_estimated(self):
        client = FakeClient({(PAGED.format(code="005930"), 0): page([row(amount=None)])})
        frame, _ = historical(client, "005930", DAY, DAY)
        self.assertTrue(pd.isna(frame.trading_value.iloc[0]))
        self.assertEqual(frame.status.iloc[0], "missing_daily_fields")

    def test_chart_only_retained(self):
        client = FakeClient({(PAGED.format(code="005930"), 0): page([row()])},
                            chart((OLDER, 99), (DAY, 101)))
        frame, _ = historical(client, "005930", OLDER, DAY)
        self.assertEqual(frame.status.tolist(), ["chart_only", "ok"])

    def test_pagination_multiple_pages_and_bounds(self):
        days = [(dt.date(2025, 1, 3) - dt.timedelta(days=i)).isoformat() for i in range(101)]
        client = FakeClient({
            (PAGED.format(code="005930"), 0): page([row(d) for d in days[:100]], True, 101),
            (PAGED.format(code="005930"), 1): page([row(days[100])], False, 101, 1),
        })
        frame = raw_prices(client, "005930", days[-1], DAY)
        self.assertEqual(len(frame), 101)
        with self.assertRaisesRegex(DataError, "Page limit"):
            raw_prices(client, "005930", days[-1], DAY, max_pages=1)

    def test_duplicate_and_total_rejected(self):
        client = FakeClient({(PAGED.format(code="005930"), 0): page([row(), row()])})
        with self.assertRaisesRegex(DataError, "overlap"):
            raw_prices(client, "005930", OLDER, DAY)
        client = FakeClient({(PAGED.format(code="005930"), 0): page([row()], False, 2)})
        with self.assertRaisesRegex(DataError, "count"):
            raw_prices(client, "005930", OLDER, DAY)

    def test_page_overlap_across_boundary_rejected(self):
        days = [(dt.date(2025, 1, 3) - dt.timedelta(days=i)).isoformat() for i in range(100)]
        client = FakeClient({
            (PAGED.format(code="005930"), 0): page([row(d) for d in days], True, 101),
            (PAGED.format(code="005930"), 1): page([row(days[-1])], False, 101, 1),
        })
        with self.assertRaisesRegex(DataError, "overlap"):
            raw_prices(client, "005930", "2024-01-01", DAY)

    def test_integer_precision(self):
        self.assertEqual(integer("9,007,199,254,740,993", "cap"), 9007199254740993)
        for invalid in [True, -1, "1.5", "1,2", 1.0, None, ""]:
            with self.subTest(invalid=invalid), self.assertRaises(DataError):
                integer(invalid, "amount")

    def test_universe_reconciles_and_preserves_codes(self):
        client = FakeClient({(UNIVERSE, 0): page([{"itemCode": "000001"}, {"itemCode": "0001A0"}])})
        self.assertEqual(universe_codes(client), ["000001", "0001A0"])
        client = FakeClient({(UNIVERSE, 0): page([{"itemCode": "000001"}, {"itemCode": "000001"}])})
        with self.assertRaisesRegex(DataError, "Duplicate"):
            universe_codes(client)
        client = FakeClient({(UNIVERSE, 0): page([{"itemCode": "000001"}], False, 2)})
        with self.assertRaisesRegex(DataError, "incomplete"):
            universe_codes(client)

    def test_market_caps_integer_not_rounded(self):
        client = FakeClient({
            (CAPS.format(market="KOSPI"), 1): market_response("005930", "9,007,199,254,740,993"),
            (CAPS.format(market="KOSDAQ"), 1): market_response("000001", 500000),
        })
        caps = market_caps(client)
        self.assertEqual(caps["005930"]["market_cap"], 9007199254740993)
        self.assertEqual(caps["000001"]["market"], "KOSDAQ")

    def test_market_cap_reference_date_and_quote(self):
        bar = {"close": 100, "final_close": 101}
        cap = {"market_cap": 1000, "quote": 100, "date": dt.date.fromisoformat(DAY)}
        self.assertEqual(cap_for_date(cap, bar, dt.date.fromisoformat(DAY)),
                         (1000, "quote_matches_regular_close_dated"))
        cap["quote"] = 101
        self.assertEqual(cap_for_date(cap, bar, dt.date.fromisoformat(DAY)),
                         (1000, "quote_matches_final_close_dated"))
        cap["quote"] = 102
        self.assertEqual(cap_for_date(cap, bar, dt.date.fromisoformat(DAY))[0], None)
        cap["quote"], cap["date"] = 100, dt.date.fromisoformat(OLDER)
        self.assertEqual(cap_for_date(cap, bar, dt.date.fromisoformat(DAY)),
                         (None, "stale_market_cap"))

    def test_market_anchor_close_and_weekend(self):
        pages = {(INDEX.format(market=m), 0): {"marketStatus": "CLOSE", "localTradedAt": DAY}
                 for m in ("KOSPI", "KOSDAQ")}
        client = FakeClient(pages)
        self.assertEqual(market_anchor(client, now=dt.datetime(2025, 1, 4, 10, tzinfo=KST)),
                         dt.date.fromisoformat(DAY))
        with self.assertRaisesRegex(DataError, "20:15"):
            market_anchor(client, now=dt.datetime(2025, 1, 3, 17, tzinfo=KST))
        pages[(INDEX.format(market="KOSDAQ"), 0)]["marketStatus"] = "OPEN"
        with self.assertRaisesRegex(DataError, "not confirmed closed"):
            market_anchor(client, now=dt.datetime(2025, 1, 4, 10, tzinfo=KST))

    def test_screen_same_date_full_universe_and_missing(self):
        client = FakeClient({
            (UNIVERSE, 0): page([{"itemCode": "005930"}, {"itemCode": "000001"}]),
            (CAPS.format(market="KOSPI"), 1): market_response("005930", "9,007,199,254,740,993"),
            (CAPS.format(market="KOSDAQ"), 1): market_response("000001", 500000),
            (PAGED.format(code="005930"), 0): page([row()]),
            (PAGED.format(code="000001"), 0): page([row(OLDER)]),
        })
        with patch.object(daily_screen, "market_anchor", return_value=dt.date.fromisoformat(DAY)):
            frame, count = daily_screen.screen(client)
        self.assertEqual(count, 2)
        self.assertEqual(frame.code.tolist(), ["000001", "005930"])
        self.assertTrue(pd.isna(frame.iloc[0].close))
        self.assertIn("no_daily_row", frame.iloc[0].status)
        self.assertEqual(frame.iloc[1].market_cap, 9007199254740993)
        self.assertEqual(frame.iloc[1].status, "ok")
        self.assertTrue(frame.date.eq(DAY).all())

    def test_screen_flags_adjusted_final_disagreement(self):
        client = FakeClient({
            (UNIVERSE, 0): page([{"itemCode": "005930"}]),
            (CAPS.format(market="KOSPI"), 1): market_response("005930", 100000),
            (CAPS.format(market="KOSDAQ"), 1): market_response("000001", 500000),
            (PAGED.format(code="005930"), 0): page([row()]),
        }, chart((DAY, 99)))
        with patch.object(daily_screen, "market_anchor", return_value=dt.date.fromisoformat(DAY)):
            frame, _ = daily_screen.screen(client, sample_size=1)
        self.assertEqual(frame.status.iloc[0], "adjusted_vs_final_close_mismatch")
        self.assertEqual(frame.adjusted_close.iloc[0], 99)
        self.assertEqual(frame.universe_scope.iloc[0], "sample")

    def test_screen_rejects_market_date_rollover(self):
        client = FakeClient({
            (UNIVERSE, 0): page([{"itemCode": "005930"}]),
            (CAPS.format(market="KOSPI"), 1): market_response("005930", 100000),
            (CAPS.format(market="KOSDAQ"), 1): market_response("000001", 500000),
            (PAGED.format(code="005930"), 0): page([row()]),
        })
        with patch.object(daily_screen, "market_anchor", side_effect=[
            dt.date.fromisoformat(DAY), dt.date.fromisoformat("2025-01-06"),
        ]), self.assertRaisesRegex(DataError, "changed"):
            daily_screen.screen(client)

    def test_screen_network_denial_stops_immediately(self):
        client = FakeClient()
        with patch.object(daily_screen, "market_anchor", return_value=dt.date.fromisoformat(DAY)), \
             patch.object(daily_screen, "universe_codes", return_value=["000001", "005930"]), \
             patch.object(daily_screen, "market_caps", return_value={}), \
             patch.object(daily_screen, "historical", side_effect=ProviderError("HTTP 429")) as collect:
            with self.assertRaises(ProviderError):
                daily_screen.screen(client)
            self.assertEqual(collect.call_count, 1)

    def test_network_authorization_and_http_failure(self):
        with self.assertRaises(ValueError):
            NaverClient(authorized=False)
        with self.assertRaises(ValueError):
            NaverClient(authorized=True, delay=0.01)
        client = NaverClient(authorized=True)
        with patch.object(client.opener, "open", side_effect=HTTPError(
            PAGED, 429, "Too Many Requests", {}, None,
        )) as opener, self.assertRaisesRegex(ProviderError, "HTTP 429"):
            client.json(PAGED.format(code="005930"), {"index": 0})
        self.assertEqual(opener.call_count, 1)

    def test_cli_without_authorization_makes_no_network_call(self):
        for cli, args in [
            (cli_history, ["005930", OLDER, DAY, "never.csv"]),
            (daily_screen, ["never.csv"]),
        ]:
            with patch.object(cli, "NaverClient") as ctor, \
                 patch("sys.stderr", new=io.StringIO()), self.assertRaises(SystemExit):
                cli.main(args)
            ctor.assert_not_called()

    def test_csv_atomic_preserves_exact_integer(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "out.csv"
            save(pd.DataFrame({"code": ["000001"], "market_cap": [9007199254740993]}), path)
            self.assertEqual(path.read_text(), "code,market_cap\n000001,9007199254740993\n")
            self.assertEqual(list(path.parent.iterdir()), [path])


if __name__ == "__main__":
    unittest.main()
