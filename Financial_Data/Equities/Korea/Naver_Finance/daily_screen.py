"""Collect the latest completed Naver domestic individual-stock snapshot."""
from __future__ import annotations

import argparse
import datetime as dt
import sys
import time

import pandas as pd
from naver_source import (
    ADJUSTED_BASIS, CHARTS, KST, PRICE_BASIS, RAW_FIELDS,
    DataError, NaverClient, ProviderError, cap_for_date, historical,
    market_anchor, market_caps, universe_codes,
)
from prices import save

SCREEN_COLUMNS = [
    "date", "code", "name", "market", "open", "high", "low", "close", "volume",
    "trading_value", "adjusted_close", "market_cap", "final_close", "price_basis",
    "adjusted_close_basis", "market_cap_basis", "market_cap_snapshot_at",
    "status", "universe_scope",
]


def screen(client, *, sample_size=None, progress=None):
    day = market_anchor(client)
    date = day.isoformat()
    codes = universe_codes(client)
    universe_count = len(codes)
    caps = market_caps(client)
    observed_at = dt.datetime.now(KST).isoformat(timespec="seconds")
    if sample_size is not None:
        if sample_size < 1:
            raise ValueError("sample_size must be positive")
        codes = codes[:sample_size]
    scope = "sample" if sample_size is not None else "naver_individual_stock_listing"
    rows = []
    start_time = time.monotonic()
    for i, code in enumerate(codes, 1):
        cap = caps.get(code)
        row = {field: None for field in SCREEN_COLUMNS}
        row.update(date=date, code=code, name=cap["name"] if cap else "",
                   market=cap["market"] if cap else "",
                   price_basis=PRICE_BASIS, adjusted_close_basis=ADJUSTED_BASIS,
                   universe_scope=scope, status="ok")
        try:
            frame, _ = historical(client, code, date, date, max_pages=1)
            if len(frame) != 1 or frame.iloc[0]["date"] != date:
                raise DataError("No unique row for screen date")
            price = frame.iloc[0]
            row.update({key: price[key] for key in [*RAW_FIELDS, "adjusted_close", "status"]})
        except DataError:
            row["status"] = "no_daily_row_or_invalid"
        if (pd.notna(row["adjusted_close"]) and pd.notna(row["final_close"])
                and row["adjusted_close"] != row["final_close"]):
            row["status"] = ("adjusted_vs_final_close_mismatch" if row["status"] == "ok"
                             else f'{row["status"]};adjusted_vs_final_close_mismatch')
        cap_value, cap_basis = cap_for_date(cap, row, day)
        row["market_cap"] = cap_value
        row["market_cap_basis"] = cap_basis
        if cap_value is not None:
            row["market_cap_snapshot_at"] = observed_at
        else:
            row["status"] = (cap_basis if row["status"] == "ok"
                             else f'{row["status"]};{cap_basis}')
        rows.append(row)
        if progress and (i == 1 or i % 100 == 0 or i == len(codes)):
            elapsed = time.monotonic() - start_time
            eta = elapsed * (len(codes) - i) / i
            progress(i, len(codes), eta)
    if market_anchor(client) != day:
        raise DataError("Market date changed during collection; no mixed-date output saved")
    frame = pd.DataFrame(rows, columns=SCREEN_COLUMNS, dtype=object)
    for field in [*RAW_FIELDS, "adjusted_close", "market_cap"]:
        frame[field] = pd.array(frame[field], dtype="Int64")
    return frame, universe_count


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", help="Local CSV output")
    p.add_argument("--authorized", action="store_true",
                   help="Confirm that your access and collection are permitted")
    p.add_argument("--delay", type=float, default=1.0)
    p.add_argument("--timeout", type=float, default=20.0)
    p.add_argument("--max-requests", type=int, default=15000)
    p.add_argument("--chart", choices=CHARTS, default="legacy")
    p.add_argument("--sample-size", type=int, help="Validate a small subset; output labeled sample")
    a = p.parse_args(argv)
    if not a.authorized:
        p.error("Network requests require --authorized and applicable permission")
    if a.sample_size is not None and a.sample_size < 1:
        p.error("--sample-size must be positive")
    try:
        client = NaverClient(authorized=a.authorized, delay=a.delay, timeout=a.timeout,
                             max_requests=a.max_requests, chart=a.chart)
        frame, universe = screen(client, sample_size=a.sample_size,
                                 progress=lambda i, n, eta: print(
                                     f"[{i}/{n}] ETA {eta/60:.1f} min", flush=True))
        save(frame, a.output)
    except (DataError, ProviderError, ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    missing = int(frame.status.ne("ok").sum())
    print(f"Date={frame.date.iloc[0]} rows={len(frame)}/{universe} "
          f"incomplete={missing} requests={client.requests} output={a.output}")
    print("Coverage is the provider's individual-stock list, not an independent exchange master.")
    return 2 if missing or a.sample_size is not None else 0


if __name__ == "__main__":
    sys.exit(main())
