import json
import os
import sqlite3
import unittest
from datetime import date, timedelta
from unittest.mock import MagicMock, patch

from filing_history import FilingError, ListClient, gather, save

CORP = "00000001"
START = date(2020, 1, 1)
END = date(2020, 1, 3)
SESSIONS = [START, END, END + timedelta(days=3)]


def entry(number=1, name="사업보고서 (2019.12)", day="20200102", **updates):
    return {"rcept_no": f"20200102{number:06d}", "corp_code": CORP, "stock_code": "000001",
            "report_nm": name, "rcept_dt": day, "rm": "", **updates}


def page(items, *, number=1, total=None):
    count = len(items) if total is None else total
    return {"status": "000", "page_no": number, "total_count": count,
            "total_page": (count + 99) // 100, "list": items}


class FilingTests(unittest.TestCase):
    def test_original_and_amended_receipts_kept(self):
        fetch = MagicMock(return_value=page([
            entry(), entry(2, "[기재정정]사업보고서 (2019.12)", "20200103")
        ]))
        records = gather(fetch, CORP, START, END, SESSIONS)
        self.assertEqual(fetch.call_args[0][0]["last_reprt_at"], "N")
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0].reported_period_month, "2019-12")
        self.assertEqual(records[0].available_from, END)
        self.assertEqual(records[1].available_from, END + timedelta(days=3))
        self.assertIn("[기재정정]", records[1].report_name)

    def test_pagination_complete(self):
        items = [entry(i) for i in range(101)]
        fetch = MagicMock(side_effect=[page(items[:100], total=101), page(items[100:], number=2, total=101)])
        records = gather(fetch, CORP, START, END, SESSIONS)
        self.assertEqual(len(records), 101)
        self.assertEqual(fetch.call_args_list[1][0][0]["page_no"], "2")

    def test_missing_or_changed_page_fails(self):
        items = [entry(i) for i in range(100)]
        for second in ({"status": "013"}, page([entry(101)], number=2, total=102),
                       page([entry(1)], number=2, total=101)):
            fetch = MagicMock(side_effect=[page(items, total=101), second])
            with self.assertRaises(FilingError):
                gather(fetch, CORP, START, END, SESSIONS)

    def test_error_not_no_data(self):
        self.assertEqual(gather(MagicMock(return_value={"status": "013"}), CORP, START, END, SESSIONS), [])
        with self.assertRaises(FilingError):
            gather(MagicMock(return_value={"status": "020"}), CORP, START, END, SESSIONS)

    def test_invalid_input_and_calendar(self):
        fetch = MagicMock()
        with self.assertRaises(ValueError):
            gather(fetch, CORP, START, END, [START, END])
        fetch.assert_not_called()
        with self.assertRaises(FilingError):
            gather(MagicMock(return_value=page([entry(corp_code="99999999")])), CORP, START, END, SESSIONS)
        with self.assertRaises(FilingError):
            gather(MagicMock(return_value=page([entry(day="20200104")])), CORP, START, END, SESSIONS)

    def test_persistence_idempotence_and_conflict_rollback(self):
        conn = sqlite3.connect(":memory:")
        self.addCleanup(conn.close)
        def get(items):
            return gather(MagicMock(return_value=page(items)), CORP, START, END, SESSIONS)
        existing = get([entry(2)])
        self.assertEqual(save(conn, existing), 1)
        self.assertEqual(save(conn, existing), 0)
        with self.assertRaises(FilingError):
            save(conn, get([entry(1), entry(2, "different report")]))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM dart_filing_history").fetchone()[0], 1)

    @patch.dict(os.environ, {}, clear=True)
    @patch("filing_history.http.client.HTTPSConnection")
    def test_missing_key_no_request(self, connection):
        with self.assertRaises(FilingError):
            ListClient()({})
        connection.assert_not_called()

    @patch.dict(os.environ, {"DART_API_KEY": "0" * 40}, clear=True)
    @patch("filing_history.http.client.HTTPSConnection")
    def test_transport_is_list_only(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = json.dumps(page([entry()])).encode()
        result = ListClient()({"corp_code": CORP})
        self.assertEqual(result["status"], "000")
        args, _ = connection.return_value.request.call_args
        self.assertEqual(args[0], "GET")
        self.assertTrue(args[1].startswith("/api/list.json?"))
        connection.return_value.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
