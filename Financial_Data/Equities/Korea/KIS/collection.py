"""Read-only KIS domestic daily chart collection into a local SQLite research store."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import http.client
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
import time
from urllib.parse import urlencode

PATH = "/uapi/domestic-stock/v1/quotations/inquire-daily-itemchartprice"
TR_ID = "FHKST03010100"
HOSTS = {
    "demo": ("openapivts.koreainvestment.com", 29443),
    "real": ("openapi.koreainvestment.com", 9443),
}
BASES = {"original": "1", "adjusted": "0"}


class CollectionError(RuntimeError):
    pass


def validate_request(symbol, start, end, basis):
    if not re.fullmatch(r"[0-9]{6}", symbol):
        raise ValueError("symbol must be a six-digit Korean stock code")
    if start > end or start < date(1900, 1, 1) or end > date(9998, 12, 31):
        raise ValueError("invalid date range")
    if basis not in BASES:
        raise ValueError("invalid price basis")


def date_windows(start, end, window_days=90):
    if start > end or not 1 <= window_days <= 90:
        raise ValueError("invalid date window")
    current = start
    while current <= end:
        stop = min(end, current + timedelta(days=window_days - 1))
        yield current, stop
        current = stop + timedelta(days=1)


def request_parameters(symbol, start, end, basis):
    validate_request(symbol, start, end, basis)
    if (end - start).days >= 90:
        raise ValueError("use at most 90 calendar days per request")
    return {
        "FID_COND_MRKT_DIV_CODE": "J",
        "FID_INPUT_ISCD": symbol,
        "FID_INPUT_DATE_1": start.strftime("%Y%m%d"),
        "FID_INPUT_DATE_2": end.strftime("%Y%m%d"),
        "FID_PERIOD_DIV_CODE": "D",
        "FID_ORG_ADJ_PRC": BASES[basis],
    }


class ChartClient:
    """GET chart data only; use an existing locally acquired access token."""

    def __init__(self, environment, interval_seconds=1.0):
        if environment not in HOSTS:
            raise ValueError("choose demo or real")
        if not math.isfinite(interval_seconds) or interval_seconds < 1:
            raise ValueError("interval must be at least one second")
        self.environment = environment
        self.interval_seconds = interval_seconds
        self._next_request = 0.0

    def get(self, *, path, tr_id, params):
        """Strict chart-only adapter for callers using the read-only GET interface."""
        if path != PATH or tr_id != TR_ID:
            raise CollectionError("unsupported read-only endpoint")
        try:
            start = datetime.strptime(params["FID_INPUT_DATE_1"], "%Y%m%d").date()
            end = datetime.strptime(params["FID_INPUT_DATE_2"], "%Y%m%d").date()
            symbol = params["FID_INPUT_ISCD"]
            basis = next(key for key, value in BASES.items() if value == params["FID_ORG_ADJ_PRC"])
            valid = request_parameters(symbol, start, end, basis)
        except (TypeError, KeyError, ValueError, StopIteration):
            raise CollectionError("invalid chart parameters") from None
        if params != valid:
            raise CollectionError("unsupported chart parameters")
        return self.fetch(symbol, start, end, basis)

    def fetch(self, symbol, start, end, basis):
        params = request_parameters(symbol, start, end, basis)
        keys = ("KIS_APP_KEY", "KIS_APP_SECRET", "KIS_ACCESS_TOKEN")
        app_key, app_secret, access_token = (os.environ.get(k, "").strip() for k in keys)
        if not all((app_key, app_secret, access_token)):
            raise CollectionError("set KIS_APP_KEY, KIS_APP_SECRET and KIS_ACCESS_TOKEN locally")
        if any(not re.fullmatch(r"[\x21-\x7e]+", v) for v in (app_key, app_secret, access_token)):
            raise CollectionError("invalid credential format")
        delay = self._next_request - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        self._next_request = time.monotonic() + self.interval_seconds
        host, port = HOSTS[self.environment]
        connection = http.client.HTTPSConnection(host, port, timeout=30)
        try:
            connection.request("GET", PATH + "?" + urlencode(params), headers={
                "Authorization": "Bearer " + access_token,
                "appkey": app_key,
                "appsecret": app_secret,
                "tr_id": TR_ID,
                "custtype": "P",
                "Accept": "application/json",
            })
            response = connection.getresponse()
            if response.status != 200:
                raise CollectionError(f"KIS HTTP {response.status}; no automatic retry")
            payload = response.read(2_000_001)
            if len(payload) > 2_000_000:
                raise CollectionError("KIS response exceeded safety limit")
            data = json.loads(payload)
        except (OSError, http.client.HTTPException, UnicodeError, ValueError):
            raise CollectionError("KIS request or JSON decoding failed; no automatic retry") from None
        finally:
            connection.close()
        return data


@dataclass(frozen=True)
class Price:
    trade_date: date
    open_price: str
    high_price: str
    low_price: str
    close_price: str
    volume: int
    trading_value: str | None

    def values(self):
        return (self.open_price, self.high_price, self.low_price, self.close_price,
                self.volume, self.trading_value)


def decimal_text(value, *, positive):
    raw = str(value).strip()
    if not re.fullmatch(r"[0-9]{1,20}(?:\.[0-9]{1,8})?", raw):
        raise CollectionError("missing or invalid numeric value")
    try:
        parsed = Decimal(raw)
    except InvalidOperation:
        raise CollectionError("invalid numeric value") from None
    if parsed < 0 or (positive and parsed == 0):
        raise CollectionError("nonpositive price")
    result = format(parsed, "f")
    return result.rstrip("0").rstrip(".") if "." in result else result


def parse_prices(data, start, end, symbol=None):
    if not isinstance(data, dict) or data.get("rt_cd") != "0":
        raise CollectionError("KIS response does not indicate success")
    summary = data.get("output1")
    if isinstance(summary, dict) and symbol is not None:
        observed_symbol = str(summary.get("stck_shrn_iscd", "")).strip()
        if observed_symbol and observed_symbol != symbol:
            raise CollectionError("response symbol does not match request")
    raw_rows = data.get("output2")
    if not isinstance(raw_rows, list) or len(raw_rows) > 100:
        raise CollectionError("invalid or oversized output2")
    result = {}
    for raw in raw_rows:
        if not isinstance(raw, dict):
            raise CollectionError("invalid chart row")
        if not any(str(v).strip() for v in raw.values() if v is not None):
            continue
        try:
            key = str(raw["stck_bsop_date"]).strip()
            if not re.fullmatch(r"[0-9]{8}", key):
                raise ValueError
            trade_date = datetime.strptime(key, "%Y%m%d").date()
        except (KeyError, ValueError):
            raise CollectionError("missing or malformed trading date") from None
        if not start <= trade_date <= end:
            raise CollectionError("provider returned a date outside the requested window")
        fields = [decimal_text(raw.get(k), positive=True) for k in
                  ("stck_oprc", "stck_hgpr", "stck_lwpr", "stck_clpr")]
        op, hi, lo, close = map(Decimal, fields)
        if lo > min(op, close) or hi < max(op, close):
            raise CollectionError("inconsistent OHLC values")
        volume_text = str(raw.get("acml_vol")).strip()
        if not re.fullmatch(r"[0-9]{1,19}", volume_text) or int(volume_text) > 2**63 - 1:
            raise CollectionError("invalid volume")
        turnover_raw = raw.get("acml_tr_pbmn")
        turnover = None if turnover_raw is None or not str(turnover_raw).strip() else decimal_text(
            turnover_raw, positive=False)
        price = Price(trade_date, *fields, int(volume_text), turnover)
        if trade_date in result and result[trade_date] != price:
            raise CollectionError("conflicting duplicate dates")
        result[trade_date] = price
    return [result[key] for key in sorted(result)]


def initialize(connection):
    connection.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))


def store_prices(connection, environment, symbol, basis, rows):
    """One transaction per window; identical observations are no-ops."""
    recorded = datetime.now(timezone.utc).isoformat()
    inserted = unchanged = 0
    with connection:
        connection.execute("BEGIN IMMEDIATE")
        for row in rows:
            key = (environment, "J", symbol, row.trade_date.isoformat(), basis)
            existing = connection.execute(
                """SELECT open_price, high_price, low_price, close_price, volume, trading_value
                   FROM kis_daily_prices WHERE environment=? AND market=? AND symbol=?
                   AND trade_date=? AND price_basis=?""", key).fetchone()
            if existing is not None:
                if existing != row.values():
                    raise CollectionError("existing observation conflicts; preserve the current store and review revisions")
                unchanged += 1
                continue
            connection.execute(
                """INSERT INTO kis_daily_prices VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                key + row.values() + (recorded,))
            inserted += 1
    return inserted, unchanged


def collect(client, connection, symbol, start, end, basis, *, expected_sessions=None):
    """Yield committed-window reports; unknown coverage is never marked complete."""
    validate_request(symbol, start, end, basis)
    if client.environment not in HOSTS:
        raise ValueError("invalid environment")
    expected = None if expected_sessions is None else set(expected_sessions)
    if expected is not None and not all(start <= day <= end for day in expected):
        raise ValueError("expected sessions must be within the selected range")
    for left, right in date_windows(start, end):
        rows = parse_prices(client.fetch(symbol, left, right, basis), left, right, symbol)
        found = {row.trade_date for row in rows}
        wanted = None if expected is None else {day for day in expected if left <= day <= right}
        if wanted is not None and found - wanted:
            raise CollectionError("response contains dates not in the supplied eligible-session calendar")
        inserted, unchanged = store_prices(connection, client.environment, symbol, basis, rows)
        missing = None if wanted is None else sorted(wanted - found)
        if missing is None:
            status = "COVERAGE_UNKNOWN" if found else "EMPTY_UNVERIFIED"
        else:
            status = "MATCHED_EXPECTED_SESSIONS" if not missing else "MISSING_EXPECTED_SESSIONS"
        yield {
            "window_start": left.isoformat(), "window_end": right.isoformat(),
            "received": len(rows), "inserted": inserted, "unchanged": unchanged,
            "coverage": status, "missing_expected_dates": None if missing is None else
            [day.isoformat() for day in missing],
        }


def cli(daily=False):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True, help="local SQLite file, outside repository")
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--environment", choices=HOSTS, required=True)
    parser.add_argument("--basis", choices=BASES, required=True)
    parser.add_argument("--interval-seconds", type=float, default=1)
    parser.add_argument("--execute", action="store_true", help="explicitly allow authorized KIS GET requests")
    if daily:
        parser.add_argument("--date", type=date.fromisoformat, required=True, help="eligible trading date (KST)")
    else:
        parser.add_argument("--start", type=date.fromisoformat, required=True)
        parser.add_argument("--end", type=date.fromisoformat, required=True)
        parser.add_argument("--expected-sessions", type=Path,
                            help="optional symbol-specific eligible-date file, one YYYY-MM-DD per line")
    args = parser.parse_args()
    if not args.execute:
        parser.error("no requests sent; review provider terms and add --execute when authorized")
    start, end = (args.date, args.date) if daily else (args.start, args.end)
    code = 0
    try:
        validate_request(args.symbol, start, end, args.basis)
        expected = {args.date} if daily else None
        if not daily and args.expected_sessions:
            expected = {date.fromisoformat(line.strip())
                        for line in args.expected_sessions.read_text(encoding="utf-8").splitlines()
                        if line.strip()}
            if not expected:
                raise ValueError("expected-session file is empty")
        if expected is not None and not all(start <= day <= end for day in expected):
            raise ValueError("expected sessions must be within the selected range")
        client = ChartClient(args.environment, args.interval_seconds)
        with sqlite3.connect(args.db) as connection:
            initialize(connection)
            for report in collect(client, connection, args.symbol, start, end, args.basis,
                                  expected_sessions=expected):
                print(json.dumps(report, sort_keys=True), flush=True)
                if report["coverage"] in {"MISSING_EXPECTED_SESSIONS", "EMPTY_UNVERIFIED"}:
                    code = 2
    except (CollectionError, OSError, sqlite3.Error, ValueError) as exc:
        # Unknown transport / storage errors can contain private paths. Do not print them.
        print(str(exc) if isinstance(exc, (CollectionError, ValueError)) else type(exc).__name__,
              file=sys.stderr)
        code = 1
    return code
