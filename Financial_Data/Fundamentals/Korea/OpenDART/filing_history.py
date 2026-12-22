"""Collect a receipt-level OpenDART regular-filing metadata history; not financial facts."""
from __future__ import annotations

import argparse
from bisect import bisect_right
from dataclasses import dataclass
from datetime import date, datetime, timezone
import http.client
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import time
from urllib.parse import urlencode


class FilingError(RuntimeError):
    pass


def parsed_day(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{8}", value):
        raise FilingError("invalid filing date")
    try:
        return datetime.strptime(value, "%Y%m%d").date()
    except ValueError:
        raise FilingError("invalid filing date") from None


class ListClient:
    """Authorized list.json access only. No archive download or financial facts."""

    def __init__(self, interval_seconds=1.0):
        if not 1 <= interval_seconds <= 3600:
            raise ValueError("interval must be between 1 and 3600 seconds")
        self._interval = interval_seconds
        self._next_call = 0.0

    def __call__(self, params):
        key = os.environ.get("DART_API_KEY", "").strip()
        if not re.fullmatch(r"[A-Za-z0-9]{40}", key):
            raise FilingError("set a valid DART_API_KEY locally")
        delay = self._next_call - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        self._next_call = time.monotonic() + self._interval
        conn = http.client.HTTPSConnection("opendart.fss.or.kr", timeout=30)
        try:
            conn.request("GET", "/api/list.json?" + urlencode({**params, "crtfc_key": key}),
                         headers={"Accept": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise FilingError(f"OpenDART HTTP {response.status}; no automatic retry")
            raw = response.read(2_000_001)
            if len(raw) > 2_000_000:
                raise FilingError("OpenDART response exceeded safety limit")
            return json.loads(raw)
        except (OSError, http.client.HTTPException, UnicodeError, ValueError):
            raise FilingError("OpenDART request or JSON decoding failed") from None
        finally:
            conn.close()


@dataclass(frozen=True)
class Filing:
    receipt: str
    corporation: str
    stock_code: str | None
    report_name: str
    reported_period_month: str | None
    filing_date: date
    available_from: date
    remark: str

    def values(self):
        return (self.corporation, self.stock_code, self.report_name, self.reported_period_month,
                self.filing_date.isoformat(), self.available_from.isoformat(), self.remark)


def filing_record(item, corp, start, end, sessions):
    if not isinstance(item, dict) or item.get("corp_code") != corp:
        raise FilingError("unexpected corporation or filing record")
    receipt = item.get("rcept_no")
    if not isinstance(receipt, str) or not re.fullmatch(r"[0-9]{14}", receipt):
        raise FilingError("invalid receipt number")
    day = parsed_day(item.get("rcept_dt"))
    if not start <= day <= end:
        raise FilingError("receipt date outside the requested window")
    index = bisect_right(sessions, day)
    if index >= len(sessions):
        raise FilingError("supplied calendar misses a following session")
    name = item.get("report_nm")
    if not isinstance(name, str) or not name.strip():
        raise FilingError("missing report name")
    match = re.search(r"\(([0-9]{4})\.([0-9]{2})\)", name)
    period = f"{match[1]}-{match[2]}" if match and 1 <= int(match[2]) <= 12 else None
    code = item.get("stock_code") or None
    if code is not None and (not isinstance(code, str) or not re.fullmatch(r"[0-9A-Z]{6}", code)):
        raise FilingError("invalid stock identifier")
    remark = item.get("rm", "")
    if not isinstance(remark, str):
        raise FilingError("invalid remark")
    return Filing(receipt, corp, code, name, period, day, sessions[index], remark)


def pagination_int(payload, field, minimum=0):
    raw = payload.get(field)
    if not re.fullmatch(r"[0-9]{1,9}", str(raw)) or int(raw) < minimum:
        raise FilingError("invalid pagination metadata")
    return int(raw)


def gather(fetch_page, corporation, start, end, sessions):
    """Require consistent pagination and preserve every distinct returned receipt."""
    if not re.fullmatch(r"[0-9]{8}", corporation) or start > end or start.year < 1900 or end.year > 9998:
        raise ValueError("invalid corporation or date range")
    sessions = sorted(set(sessions))
    if not sessions or sessions[0] > start or sessions[-1] <= end:
        raise ValueError("calendar needs coverage at/before start and after end")

    merged = {}
    for year in range(start.year, end.year + 1):
        first, last = max(start, date(year, 1, 1)), min(end, date(year, 12, 31))
        page = 1
        totals = None
        yearly = set()
        while True:
            payload = fetch_page({
                "corp_code": corporation, "bgn_de": first.strftime("%Y%m%d"),
                "end_de": last.strftime("%Y%m%d"), "last_reprt_at": "N",
                "pblntf_ty": "A", "sort": "date", "sort_mth": "asc",
                "page_no": str(page), "page_count": "100",
            })
            if not isinstance(payload, dict):
                raise FilingError("unexpected list response")
            if payload.get("status") == "013" and page == 1 and not payload.get("list"):
                break
            if payload.get("status") != "000":
                raise FilingError("OpenDART list request was not successful")
            actual_page = pagination_int(payload, "page_no", 1)
            count = pagination_int(payload, "total_count", 1)
            pages = pagination_int(payload, "total_page", 1)
            if actual_page != page or pages != (count + 99) // 100 or pages > 1000:
                raise FilingError("inconsistent or excessive pagination")
            if totals is not None and totals != (count, pages):
                raise FilingError("pagination changed during collection")
            totals = count, pages
            items = payload.get("list")
            expected_count = 100 if page < pages else count - (pages - 1) * 100
            if not isinstance(items, list) or len(items) != expected_count:
                raise FilingError("incomplete list page")
            for item in items:
                record = filing_record(item, corporation, first, last, sessions)
                if record.receipt in yearly or record.receipt in merged:
                    raise FilingError("duplicate receipt; list may have changed during collection")
                yearly.add(record.receipt)
                merged[record.receipt] = record
            if page >= pages:
                break
            page += 1
    return sorted(merged.values(), key=lambda filing: (filing.filing_date, filing.receipt))


def save(connection, records):
    connection.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
    observed = datetime.now(timezone.utc).isoformat()
    inserted = 0
    with connection:
        connection.execute("BEGIN IMMEDIATE")
        for record in records:
            existing = connection.execute(
                """SELECT corp_code, stock_code, report_name, reported_period_month, filing_date,
                          available_from, remark FROM dart_filing_history WHERE receipt_no=?""",
                (record.receipt,)).fetchone()
            if existing is not None and existing != record.values():
                raise FilingError("receipt metadata changed; review or use a new versioned store")
            if existing is None:
                connection.execute("INSERT INTO dart_filing_history VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                                   (record.receipt,) + record.values() + (observed,))
                inserted += 1
    return inserted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corp-code", required=True)
    parser.add_argument("--start", required=True, type=date.fromisoformat)
    parser.add_argument("--end", required=True, type=date.fromisoformat)
    parser.add_argument("--calendar", required=True, type=Path)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--interval-seconds", type=float, default=1.0)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    if not args.execute:
        parser.error("no requests sent; review authorized access before using --execute")
    try:
        sessions = [date.fromisoformat(line.strip()) for line in
                    args.calendar.read_text(encoding="utf-8").splitlines() if line.strip()]
        records = gather(ListClient(args.interval_seconds), args.corp_code, args.start, args.end, sessions)
        with sqlite3.connect(args.db) as connection:
            inserted = save(connection, records)
        print(json.dumps({"received_receipts": len(records), "inserted": inserted,
                          "unchanged": len(records) - inserted,
                          "status": "RECEIPT_METADATA_ONLY" if records else "NO_RECEIPTS_REPORTED"}))
        return 0
    except (FilingError, ValueError, OSError, sqlite3.Error) as exc:
        print(str(exc) if isinstance(exc, FilingError) else type(exc).__name__, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
