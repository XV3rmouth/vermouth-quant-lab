import json
import os
import sqlite3
import unittest
from datetime import date, timedelta
from unittest.mock import MagicMock, patch

from collection import (
    ChartClient, CollectionError, PATH, TR_ID, collect, date_windows,
    initialize, parse_prices, request_parameters,
)

START = date(2020, 1, 2)
CODE = "000001"


def row(day=START, **updates):
    return {
        "stck_bsop_date": day.strftime("%Y%m%d"),
        "stck_oprc": "100", "stck_hgpr": "110",
        "stck_lwpr": "90", "stck_clpr": "105",
        "acml_vol": "20", "acml_tr_pbmn": "2000",
        **updates,
    }


def payload(*rows):
    return {"rt_cd": "0", "output2": list(rows)}


class CollectionTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        initialize(self.connection)
        self.addCleanup(self.connection.close)
        self.client = MagicMock()
        self.client.environment = "demo"

    def run_collection(self, raw, *, start=START, end=START, basis="original", expected=None):
        self.client.fetch.return_value = raw
        return list(collect(self.client, self.connection, CODE, start, end, basis,
                            expected_sessions=expected))

    def count(self):
        return self.connection.execute("SELECT COUNT(*) FROM kis_daily_prices").fetchone()[0]

    def test_windows_cover_exact_range_and_fit_provider_limit(self):
        end = START + timedelta(days=250)
        windows = list(date_windows(START, end))
        self.assertEqual(windows[0][0], START)
        self.assertEqual(windows[-1][1], end)
        self.assertTrue(all((right - left).days < 90 for left, right in windows))
        self.assertTrue(all(a[1] + timedelta(days=1) == b[0] for a, b in zip(windows, windows[1:])))
        params = request_parameters(CODE, START, START, "adjusted")
        self.assertEqual(params["FID_ORG_ADJ_PRC"], "0")
        self.assertEqual(params["FID_COND_MRKT_DIV_CODE"], "J")
        self.assertEqual(params["FID_PERIOD_DIV_CODE"], "D")
        self.assertEqual(request_parameters(CODE, START, START, "original")["FID_ORG_ADJ_PRC"], "1")

    def test_idempotence_and_price_basis_separation(self):
        first = self.run_collection(payload(row()), expected={START})[0]
        self.assertEqual(first["inserted"], 1)
        self.assertEqual(first["coverage"], "MATCHED_EXPECTED_SESSIONS")
        recurring = self.run_collection(payload(row(stck_clpr="105.00")))[0]
        self.assertEqual(recurring["unchanged"], 1)
        self.assertEqual(recurring["coverage"], "COVERAGE_UNKNOWN")
        self.run_collection(payload(row(stck_clpr="101")), basis="adjusted")
        self.assertEqual(self.count(), 2)
        self.assertEqual(self.connection.execute(
            "SELECT close_price FROM kis_daily_prices WHERE price_basis='original'").fetchone()[0], "105")

    def test_environment_keys_are_separate(self):
        self.run_collection(payload(row()))
        self.client.environment = "real"
        self.run_collection(payload(row(stck_clpr="106")))
        self.assertEqual(self.count(), 2)

    def test_conflict_rolls_back_entire_window(self):
        later = START + timedelta(days=1)
        self.run_collection(payload(row(later)), start=later, end=later)
        with self.assertRaises(CollectionError):
            self.run_collection(payload(row(), row(later, stck_clpr="106")), end=later)
        self.assertEqual(self.count(), 1)

    def test_missing_sessions_reported_not_complete(self):
        later = START + timedelta(days=1)
        report = self.run_collection(payload(row()), end=later, expected={START, later})[0]
        self.assertEqual(report["coverage"], "MISSING_EXPECTED_SESSIONS")
        self.assertEqual(report["missing_expected_dates"], [later.isoformat()])
        self.assertEqual(self.count(), 1)

    def test_unexpected_calendar_date_is_rejected(self):
        with self.assertRaises(CollectionError):
            self.run_collection(payload(row()), expected=set())
        self.assertEqual(self.count(), 0)

    def test_empty_is_unknown_or_missing_not_complete(self):
        self.assertEqual(self.run_collection(payload())[0]["coverage"], "EMPTY_UNVERIFIED")
        self.assertEqual(self.run_collection(payload(), expected={START})[0]["coverage"],
                         "MISSING_EXPECTED_SESSIONS")
        self.assertEqual(self.count(), 0)

    def test_invalid_rows_are_rejected(self):
        bad = [
            row(stck_clpr="0"), row(stck_hgpr="95"), row(stck_lwpr="101", stck_oprc="100"),
            row(stck_clpr="NaN"), row(acml_vol="-1"), row(stck_bsop_date="20200230"),
            row(stck_bsop_date=""), row(START + timedelta(days=1)), row(acml_vol="9223372036854775808"),
        ]
        for invalid in bad:
            with self.subTest(invalid=invalid):
                with self.assertRaises(CollectionError):
                    self.run_collection(payload(row(), invalid))
                self.assertEqual(self.count(), 0)

    def test_duplicate_values_normalized(self):
        self.assertEqual(len(parse_prices(payload(row(), row(stck_clpr="105.0")), START, START)), 1)
        with self.assertRaises(CollectionError):
            parse_prices(payload(row(), row(stck_clpr="106")), START, START)

    def test_zero_volume_and_optional_turnover(self):
        result = parse_prices(payload({}, row(acml_vol="0", acml_tr_pbmn="")), START, START)
        self.assertEqual(result[0].volume, 0)
        self.assertIsNone(result[0].trading_value)

    def test_error_payloads_and_invalid_symbol(self):
        for invalid in ({}, {"rt_cd": "1", "output2": [row()]},
                        {"rt_cd": "0", "output2": None}, payload(*([row()] * 101)),
                        {"rt_cd": "0", "output1": {"stck_shrn_iscd": "999999"}, "output2": [row()]}):
            with self.assertRaises(CollectionError):
                self.run_collection(invalid)
        with self.assertRaises(ValueError):
            request_parameters("ABC", START, START, "original")
        self.assertEqual(self.count(), 0)

    @patch("collection.http.client.HTTPSConnection")
    def test_adapter_rejects_unsupported_endpoint_without_network(self, connection):
        params = request_parameters(CODE, START, START, "original")
        client = ChartClient("demo")
        with self.assertRaises(CollectionError):
            client.get(path="/orders", tr_id=TR_ID, params=params)
        with self.assertRaises(CollectionError):
            client.get(path=PATH, tr_id=TR_ID, params={**params, "extra": "bad"})
        with patch.object(client, "fetch", return_value={"rt_cd": "0"}) as fetch:
            self.assertEqual(client.get(path=PATH, tr_id=TR_ID, params=params), {"rt_cd": "0"})
            fetch.assert_called_once_with(CODE, START, START, "original")
        connection.assert_not_called()

    @patch.dict(os.environ, {}, clear=True)
    @patch("collection.http.client.HTTPSConnection")
    def test_credentials_required_before_network(self, connection):
        with self.assertRaises(CollectionError):
            ChartClient("demo").fetch(CODE, START, START, "original")
        connection.assert_not_called()

    @patch.dict(os.environ, {
        "KIS_APP_KEY": "synthetic-key", "KIS_APP_SECRET": "synthetic-secret",
        "KIS_ACCESS_TOKEN": "synthetic-access-token",
    }, clear=True)
    @patch("collection.http.client.HTTPSConnection")
    def test_read_only_transport_contract(self, connection):
        mock_response = connection.return_value.getresponse.return_value
        mock_response.status = 200
        mock_response.read.return_value = json.dumps(payload(row())).encode()
        client = ChartClient("demo")
        result = client.fetch(CODE, START, START, "original")
        self.assertEqual(result["rt_cd"], "0")
        args, kwargs = connection.return_value.request.call_args
        self.assertEqual(args[0], "GET")
        self.assertTrue(args[1].startswith(PATH + "?"))
        self.assertIn("FID_ORG_ADJ_PRC=1", args[1])
        self.assertEqual(kwargs["headers"]["tr_id"], TR_ID)
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer synthetic-access-token")
        connection.return_value.close.assert_called_once()
        mock_response.status = 302
        client._next_request = 0
        with self.assertRaises(CollectionError):
            client.fetch(CODE, START, START, "original")
        self.assertEqual(connection.return_value.request.call_count, 2)


if __name__ == "__main__":
    unittest.main()
