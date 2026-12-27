import csv
import datetime as dt
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from krx_source import (
    COLUMNS, ENDPOINT, KST, DataError, KRXClient, ProviderError, daily_screen,
    historical, normalize, parse_page, save,
)
from daily_screen import main as daily_main
from historical import main as historical_main

NOW = dt.datetime(2026, 12, 27, 14, tzinfo=KST)


def item(day="20261224", code="000001", isin="KR7000001001", **changes):
    return {
        "basDt": day, "srtnCd": code, "isinCd": isin, "itmsNm": "Synthetic",
        "mrktCtg": "KOSPI", "mkp": "100", "hipr": "110", "lopr": "90",
        "clpr": "105", "trqu": "123", "trPrc": "12345",
        "mrktTotAmt": "105000", "lstgStCnt": "1000", **changes,
    }


def response(rows, total, page, size, code="00"):
    return {"response": {
        "header": {"resultCode": code},
        "body": {"items": {"item": rows}, "totalCount": str(total),
                 "pageNo": page, "numOfRows": size},
    }}


class Fake:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = []
        self.requests = 0

    def json(self, params):
        self.calls.append(params)
        self.requests += 1
        return next(self.responses)


class CollectorTests(unittest.TestCase):
    def test_latest_available_daily_all(self):
        a = item()
        b = item(code="000002", isin="KR7000002001")
        client = Fake([response([], 0, 1, 1), response([], 0, 1, 1),
                       response([a], 2, 1, 1), response([b], 2, 2, 1),
                       response([a], 2, 1, 1)])
        rows, total = daily_screen(client, page_size=1, now=NOW)
        self.assertEqual(total, 2)
        self.assertEqual([r["code"] for r in rows], ["000001", "000002"])
        self.assertEqual([p["basDt"] for p in client.calls],
                         ["20261226", "20261225", "20261224", "20261224", "20261224"])
        self.assertIsNone(rows[0]["adjusted_close"])
        self.assertEqual(rows[0]["market_cap"], 105000)
        self.assertEqual(rows[0]["listed_shares"], 1000)
        self.assertEqual(rows[0]["status"], "ok")
        self.assertEqual(rows[0]["volume_value_basis"], "krx_all_sessions")

    def test_daily_explicit_does_not_fallback(self):
        f = Fake([response([], 0, 1, 100)])
        with self.assertRaises(DataError):
            daily_screen(f, date="2026-12-24", now=NOW)
        self.assertEqual(len(f.calls), 1)

    def test_daily_sample_does_not_scan_remaining_pages(self):
        f = Fake([response([item()], 100, 1, 1)] * 2)
        rows, total = daily_screen(f, date="2026-12-24", sample_size=1, now=NOW)
        self.assertEqual((len(rows), total, len(f.calls)), (1, 100, 2))
        self.assertEqual(rows[0]["universe_scope"], "sample")

    def test_daily_count_changes_fail(self):
        f = Fake([response([item()], 2, 1, 1),
                  response([item(code="000002", isin="KR7000002001")], 3, 2, 1)])
        with self.assertRaisesRegex(DataError, "total changed"):
            daily_screen(f, date="2026-12-24", page_size=1, now=NOW)

    def test_daily_first_page_revision_fail(self):
        f = Fake([response([item()], 1, 1, 100),
                  response([item(trqu="456")], 1, 1, 100)])
        with self.assertRaisesRegex(DataError, "First page changed"):
            daily_screen(f, date="2026-12-24", now=NOW)

    def test_daily_duplicate_fail(self):
        f = Fake([response([item()], 2, 1, 1),
                  response([item()], 2, 2, 1), response([item()], 2, 1, 1)])
        with self.assertRaisesRegex(DataError, "Duplicate"):
            daily_screen(f, date="2026-12-24", page_size=1, now=NOW)

    def test_daily_wrong_date_fail(self):
        f = Fake([response([item("20261223")], 1, 1, 100)] * 2)
        with self.assertRaisesRegex(DataError, "outside selected date"):
            daily_screen(f, date="2026-12-24", now=NOW)

    def test_empty_lookback_fail(self):
        f = Fake([response([], 0, 1, 100)] * 3)
        with self.assertRaises(DataError):
            daily_screen(f, lookback_days=3, now=NOW)
        self.assertEqual(f.requests, 3)

    def test_page_limit_fail(self):
        f = Fake([response([item()], 20, 1, 1)])
        with self.assertRaisesRegex(DataError, "truncate"):
            daily_screen(f, date="2026-12-24", max_pages=1, page_size=1, now=NOW)

    def test_historical_inclusive_and_sorted(self):
        first = response([item("20261223"), item("20261221"), item("20261222")], 3, 1, 100)
        f = Fake([first, first])
        rows = historical(f, "000001", "2026-12-21", "2026-12-22", now=NOW)
        self.assertEqual([r["date"] for r in rows], ["2026-12-21", "2026-12-22"])
        self.assertEqual(f.calls[0]["beginBasDt"], "20261221")
        self.assertEqual(f.calls[0]["endBasDt"], "20261223")
        self.assertEqual(f.calls[0]["srtnCd"], "000001")

    def test_historical_other_code_rejected(self):
        f = Fake([response([item(code="000002")], 1, 1, 100)] * 2)
        with self.assertRaisesRegex(DataError, "different security"):
            historical(f, "000001", "2026-12-24", "2026-12-24", now=NOW)

    def test_historical_code_reuse_rejected(self):
        f = Fake([response([item("20261223"), item(isin="KR7000002001")], 2, 1, 100)] * 2)
        with self.assertRaisesRegex(DataError, "multiple ISINs"):
            historical(f, "000001", "2026-12-23", "2026-12-24", now=NOW)

    def test_historical_before_coverage_rejected_no_network(self):
        f = Fake([])
        with self.assertRaisesRegex(DataError, "begins 2020"):
            historical(f, "000001", "2019-01-01", "2020-01-02", now=NOW)
        self.assertEqual(f.requests, 0)

    def test_today_daily_rejected_no_network(self):
        f = Fake([])
        with self.assertRaises(DataError):
            daily_screen(f, date="2026-12-27", now=NOW)
        self.assertEqual(f.requests, 0)

    def test_missing_and_zero_preserved(self):
        row = normalize(item(mkp="0", trPrc=""), NOW.isoformat(), "test")
        self.assertEqual(row["open"], 0)
        self.assertIsNone(row["trading_value"])
        self.assertIn("missing_trading_value", row["status"])
        self.assertIn("zero_ohlc_unverified", row["status"])

    def test_market_cap_large_integer_exact_and_reported_not_computed(self):
        row = normalize(item(mrktTotAmt="9007199254740993"), NOW.isoformat(), "test")
        self.assertEqual(row["market_cap"], 9007199254740993)
        self.assertIn("market_cap_share_price_mismatch", row["status"])

    def test_ohlc_invalid_rejected(self):
        with self.assertRaises(DataError):
            normalize(item(hipr="104"), NOW.isoformat(), "test")

    def test_market_cls_supported_and_conflict_rejected(self):
        raw = item()
        raw["mrktCls"] = raw.pop("mrktCtg")
        self.assertEqual(normalize(raw, NOW.isoformat(), "test")["market"], "KOSPI")
        raw["mrktCtg"] = "KOSDAQ"
        with self.assertRaises(DataError):
            normalize(raw, NOW.isoformat(), "test")

    def test_error_envelope_no_success(self):
        with self.assertRaises(ProviderError):
            parse_page(response([], 0, 1, 100, code="22"), 1, 100)
        with self.assertRaises(ProviderError):
            parse_page({"error": "denied"}, 1, 100)

    def test_page_metadata_count_checks(self):
        with self.assertRaises(DataError):
            parse_page(response([item()], 2, 1, 100), 1, 100)
        with self.assertRaises(DataError):
            parse_page(response([item()], 1, 2, 100), 1, 100)
        with self.assertRaises(DataError):
            parse_page(response([item()], 1, 1, 200), 1, 100)

    def test_csv_schema_and_atomic_failure(self):
        row = normalize(item(), NOW.isoformat(), "test")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "test.csv"
            save([row], path)
            before = path.read_bytes()
            with path.open(encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                self.assertEqual(reader.fieldnames, COLUMNS)
                actual = next(reader)
                self.assertEqual(actual["code"], "000001")
                self.assertEqual(actual["adjusted_close"], "")
            with self.assertRaises(ValueError):
                save([{**row, "unexpected": 1}], path)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(list(Path(d).iterdir()), [path])

    def test_cli_unauthorized_never_writes(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "test.csv"
            self.assertEqual(daily_main([str(path)]), 1)
            self.assertEqual(historical_main(["000001", "2026-12-24", "2026-12-24", str(path)]), 1)
            self.assertFalse(path.exists())

    def test_cli_failed_session_preserves_existing_output(self):
        f = Fake([response([], 0, 1, 100)])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "test.csv"
            path.write_text("prior", encoding="utf-8")
            with patch("daily_screen.make_client", return_value=f):
                ret = daily_main([str(path), "--date", "2026-12-24", "--authorized"])
            self.assertEqual(ret, 1)
            self.assertEqual(path.read_text(encoding="utf-8"), "prior")

    def test_request_key_encoding_and_budget(self):
        client = KRXClient(authorized=True, api_key="abc%2B%2F%3D", max_requests=1)
        mock = io.BytesIO(json.dumps(response([], 0, 1, 100)).encode())
        with patch.object(client.opener, "open", return_value=mock) as op:
            client.json({"basDt": "20261224"})
            url = op.call_args.args[0].full_url
            self.assertEqual(url.split("?")[0], ENDPOINT)
            self.assertEqual(parse_qs(urlsplit(url).query)["serviceKey"], ["abc+/="])
            with self.assertRaises(ProviderError):
                client.json({})
        self.assertEqual(client.requests, 1)

    def test_http_error_does_not_leak_key(self):
        client = KRXClient(authorized=True, api_key="test-secret")
        with patch.object(client.opener, "open", side_effect=HTTPError(
                ENDPOINT + "?serviceKey=test-secret", 403, "denied", {}, None)):
            with self.assertRaises(ProviderError) as ctx:
                client.json({})
        self.assertNotIn("test-secret", str(ctx.exception))
        self.assertEqual(client.requests, 1)


if __name__ == "__main__":
    unittest.main()
