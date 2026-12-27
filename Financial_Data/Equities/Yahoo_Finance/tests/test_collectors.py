import datetime as dt
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import pandas as pd

from daily_screen import cap_fields, screen, universe
from historical import main as historical_main
from daily_screen import main as screen_main
from yahoo_source import (
    DataError, NoPrice, ProviderError, YahooClient, eligible_day, historical,
    market_anchor, normalize_yahoo_prices, save,
)

DAY = dt.date(2025, 12, 23)
NOW = dt.datetime(2025, 12, 24, 3, tzinfo=dt.timezone.utc)


def now():
    return NOW


def bar(day=DAY, zone="Asia/Seoul", adj=True):
    frame = pd.DataFrame({"Open": [100.0], "High": [110.0], "Low": [95.0],
                          "Close": [105.0], "Volume": [123456]}, index=pd.DatetimeIndex([day], tz=zone))
    if adj:
        frame["Adj Close"] = 102.5
    return frame


def quote(symbol, **extra):
    return dict(symbol=symbol, quoteType="EQUITY", exchange="KSC",
                marketCap=12345678901234567, currency="KRW", **extra)


class HistoryTests(unittest.TestCase):
    def test_three_markets_and_inclusive_dates(self):
        for region, ticker, zone in [
            ("kr", "005930.KS", "Asia/Seoul"), ("us", "AAPL", "America/New_York"),
            ("jp", "7203.T", "Asia/Tokyo")]:
            with self.subTest(region=region):
                client = Mock()
                client.history.return_value = bar(zone=zone)
                frame = historical(client, ticker, region, DAY, DAY, now=now)
                client.history.assert_called_once_with(ticker, DAY, DAY)
                self.assertEqual(frame.iloc[0].date, DAY)
                self.assertEqual(frame.iloc[0].ticker, ticker)
                self.assertEqual(frame.iloc[0].close, 105)
                self.assertEqual(frame.iloc[0].adjusted_close, 102.5)
                self.assertEqual(frame.iloc[0].status, "ok")
                self.assertNotIn("market_cap", frame)
                self.assertNotIn("trading_value", frame)

    def test_noah_multiindex_and_missing_adjusted_close(self):
        frame = bar(adj=False)
        frame.columns = pd.MultiIndex.from_tuples([(c, "005930.KS") for c in frame.columns])
        result = normalize_yahoo_prices(frame, "005930.KS", "kr", DAY, DAY)
        self.assertEqual(result.iloc[0].status, "missing_adjusted_close")
        self.assertTrue(pd.isna(result.iloc[0].adjusted_close))

    def test_duplicate_and_wrong_date(self):
        frame = bar()
        for invalid in [pd.concat([frame, frame]), bar(DAY - dt.timedelta(days=1))]:
            with self.assertRaises(DataError):
                normalize_yahoo_prices(invalid, "AAPL", "us", DAY, DAY)

    def test_invalid_price_or_volume(self):
        for column, value in [("High", 1), ("Close", -1), ("Volume", 1.5), ("Open", float("inf"))]:
            with self.subTest(column=column):
                frame = bar()
                frame[column] = value
                with self.assertRaises(DataError):
                    normalize_yahoo_prices(frame, "AAPL", "us", DAY, DAY)

    def test_missing_price_is_not_zero_or_filled(self):
        frame = bar()
        frame["Close"] = None
        result = normalize_yahoo_prices(frame, "AAPL", "us", DAY, DAY)
        self.assertTrue(pd.isna(result.iloc[0].close))
        self.assertEqual(result.iloc[0].status, "missing_close")

    def test_current_local_unfinished_date(self):
        self.assertEqual(eligible_day("kr", NOW), DAY)
        self.assertEqual(eligible_day("us", NOW), DAY)
        self.assertEqual(eligible_day("jp", NOW), DAY)
        client = Mock()
        with self.assertRaises(DataError):
            historical(client, "005930.KS", "kr", DAY, DAY + dt.timedelta(days=1), now=now)
        client.history.assert_not_called()

    def test_client_passes_explicit_yfinance_parameters(self):
        yf = Mock()
        yf.Ticker.return_value.history.return_value = bar()
        client = YahooClient(authorized=True, yf=yf)
        client.history("AAPL", DAY, DAY)
        kwargs = yf.Ticker.return_value.history.call_args.kwargs
        self.assertEqual(kwargs["end"], "2025-12-24")
        self.assertEqual(kwargs["start"], "2025-12-23")
        for field in ("auto_adjust", "prepost", "actions", "repair", "back_adjust"):
            self.assertIs(kwargs[field], False)
        self.assertIs(kwargs["raise_errors"], True)

    def test_permission_gate_and_cli(self):
        yf = Mock()
        with self.assertRaises(DataError):
            YahooClient(yf=yf)
        yf.Ticker.assert_not_called()
        for main, args in [(historical_main, ["kr", "005930.KS", str(DAY), str(DAY), "out.csv"]),
                           (screen_main, ["kr", "out.csv"])]:
            with self.assertRaises(SystemExit) as ctx:
                main(args)
            self.assertEqual(ctx.exception.code, 2)

    def test_rate_limit_and_budget_abort(self):
        yf = Mock()
        yf.Ticker.return_value.history.side_effect = RuntimeError("429")
        client = YahooClient(authorized=True, yf=yf, max_calls=1)
        with self.assertRaises(ProviderError):
            client.history("AAPL", DAY, DAY)
        with self.assertRaises(ProviderError):
            client.history("AAPL", DAY, DAY)
        self.assertEqual(yf.Ticker.call_count, 1)


class ScreenTests(unittest.TestCase):
    def test_region_query_arguments(self):
        for region in ("kr", "us", "jp"):
            yf = Mock()
            client = YahooClient(authorized=True, yf=yf)
            client.screen_page(region, 250, 250)
            yf.EquityQuery.assert_called_once_with("eq", ["region", region])
            yf.screen.assert_called_once_with(yf.EquityQuery.return_value, offset=250,
                                              size=250, sortField="ticker", sortAsc=True)

    def test_pagination(self):
        client = Mock()
        client.screen_page.side_effect = [
            {"total": 3, "quotes": [quote("A"), quote("B")]},
            {"total": 3, "quotes": [quote("C")]},
        ]
        self.assertEqual([item[0] for item in universe(client, "us", page_size=2, now=now)], ["A", "B", "C"])
        self.assertEqual(client.screen_page.call_args_list[1].args, ("us", 2, 2))

    def test_duplicate_change_empty_and_page_budget_fail(self):
        first = {"total": 2, "quotes": [quote("A")]}
        for second in [{"total": 2, "quotes": [quote("A")]},
                       {"total": 3, "quotes": [quote("B")]}, {"total": 2, "quotes": []}]:
            client = Mock()
            client.screen_page.side_effect = [first, second]
            with self.assertRaises(DataError):
                universe(client, "kr", now=now)
        client = Mock()
        client.screen_page.return_value = first
        with self.assertRaises(DataError):
            universe(client, "kr", max_pages=1, now=now)

    def test_anchor_requires_matching_korean_dates(self):
        client = Mock()
        client.history.side_effect = [bar(), bar(DAY - dt.timedelta(days=1))]
        with self.assertRaises(DataError):
            market_anchor(client, "kr", now=now)

    def test_screen_retains_missing_symbol_and_exact_snapshot_cap(self):
        client = Mock()
        client.screen_page.return_value = {"total": 2, "quotes": [quote("005930.KS"), {"symbol": "000660.KS"}]}
        client.history.side_effect = [bar(), bar(), bar(), NoPrice("missing"), bar(), bar()]
        result, total = screen(client, "kr", now=now)
        self.assertEqual(total, 2)
        self.assertEqual(len(result), 2)
        self.assertTrue(result.date.eq(DAY).all())
        self.assertEqual(result.iloc[0].market_cap, 12345678901234567)
        self.assertEqual(result.iloc[0].market_cap_basis, "provider_screener_current_snapshot_not_historical")
        self.assertEqual(result.iloc[1].status, "missing_daily_row;missing_market_cap;missing_currency")
        self.assertTrue(pd.isna(result.iloc[1].close))
        self.assertTrue(pd.isna(result.iloc[1].market_cap))

    def test_us_and_japan_screen_paths(self):
        for region, ticker, zone, benchmark in [
            ("us", "AAPL", "America/New_York", "^GSPC"),
            ("jp", "7203.T", "Asia/Tokyo", "^N225"),
        ]:
            with self.subTest(region=region):
                client = Mock()
                client.screen_page.return_value = {"total": 1, "quotes": [quote(ticker)]}
                client.history.return_value = bar(zone=zone)
                frame, total = screen(client, region, now=now)
                self.assertEqual(total, 1)
                self.assertEqual(list(frame.ticker), [ticker])
                self.assertEqual(list(frame.date), [DAY])
                self.assertEqual(client.history.call_args_list[0].args[0], benchmark)
                self.assertEqual(client.history.call_args_list[-1].args[0], benchmark)

    def test_sample_and_benchmark_change(self):
        client = Mock()
        client.screen_page.return_value = {"total": 2, "quotes": [quote("A"), quote("B")]}
        client.history.return_value = bar()
        result, total = screen(client, "us", sample_size=1, now=now)
        self.assertEqual(total, 2)
        self.assertEqual(list(result.universe_scope), ["sample"])
        client.history.side_effect = [bar(), bar(), bar(DAY - dt.timedelta(days=1))]
        with self.assertRaises(DataError):
            screen(client, "us", sample_size=1, now=now)

    def test_provider_error_does_not_continue(self):
        client = Mock()
        client.screen_page.return_value = {"total": 2, "quotes": [quote("A"), quote("B")]}
        client.history.side_effect = [bar(), ProviderError("rate limit")]
        with self.assertRaises(ProviderError):
            screen(client, "us", now=now)
        self.assertEqual(client.history.call_count, 2)

    def test_market_cap_no_proxy_and_quote_time_separate(self):
        fields = cap_fields({"regularMarketTime": 1766510000, "marketCap": 123.4}, NOW.isoformat())
        self.assertIsNone(fields["market_cap"])
        self.assertIsNone(fields["market_cap_snapshot_at"])
        self.assertIsNotNone(fields["quote_time_utc"])

    def test_atomic_save_preserves_existing_on_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "out.csv"
            path.write_text("existing", encoding="utf-8")
            with patch.object(pd.DataFrame, "to_csv", side_effect=OSError("write failed")):
                with self.assertRaises(OSError):
                    save(pd.DataFrame({"x": [1]}), path)
            self.assertEqual(path.read_text(), "existing")
            self.assertEqual(list(Path(directory).iterdir()), [path])


if __name__ == "__main__":
    unittest.main()
