"""Research reference: one Yahoo region's latest benchmark-dated daily bars."""
from __future__ import annotations

import argparse
import datetime as dt
import sys
import time

import pandas as pd

from yahoo_source import (
    ADJ_BASIS, MARKETS, PRICE_BASIS, PRICE_FIELDS,
    DataError, NoPrice, ProviderError, YahooClient, historical, market_anchor,
    save, ticker_symbol, utc_now,
)

SCREEN_COLUMNS = [
    "date", "ticker", "region", "exchange", "name", *PRICE_FIELDS,
    "market_cap", "currency", "market_cap_basis", "market_cap_snapshot_at",
    "quote_time_utc", "price_basis", "adjusted_close_basis", "status", "universe_scope",
]


def universe(client, region, *, page_size=250, max_pages=100, now=utc_now):
    if not 1 <= page_size <= 250 or max_pages < 1:
        raise DataError("Invalid page size or page budget")
    rows, seen, total = [], set(), None
    for _ in range(max_pages):
        page = client.screen_page(region, len(rows), page_size)
        observed = now().astimezone(dt.timezone.utc).isoformat(timespec="seconds")
        if not isinstance(page, dict) or type(page.get("total")) is not int:
            raise DataError("Screener did not report an integer total")
        if total is None:
            total = page["total"]
        if page["total"] != total or total <= 0:
            raise DataError("Empty or changing provider universe")
        quotes = page.get("quotes")
        if not isinstance(quotes, list) or not 1 <= len(quotes) <= min(page_size, total - len(rows)):
            raise DataError("Empty, oversized or truncated screener page")
        for quote in quotes:
            if not isinstance(quote, dict):
                raise DataError("Invalid screener quote")
            ticker = ticker_symbol(quote.get("symbol"))
            if ticker in seen or quote.get("quoteType", "EQUITY") != "EQUITY":
                raise DataError("Duplicate symbol or non-equity in screener")
            seen.add(ticker)
            rows.append((ticker, quote, observed))
        if len(rows) == total:
            return rows
    raise DataError("Screener page budget exhausted before reported total")


def cap_fields(quote, observed):
    cap = quote.get("marketCap")
    # Never infer market cap from price or current shares. Keep exact integers.
    if type(cap) is not int or not 0 < cap < 2**63:
        cap = None
    currency = quote.get("currency")
    currency = currency if isinstance(currency, str) and currency else None
    timestamp = quote.get("regularMarketTime")
    quote_time = None
    if type(timestamp) is int and timestamp > 0:
        try:
            quote_time = dt.datetime.fromtimestamp(timestamp, tz=dt.timezone.utc).isoformat()
        except (ValueError, OSError, OverflowError):
            pass
    return {
        "market_cap": cap,
        "currency": currency,
        "market_cap_basis": "provider_screener_current_snapshot_not_historical" if cap is not None else "unavailable",
        "market_cap_snapshot_at": observed if cap is not None else None,
        "quote_time_utc": quote_time,
    }


def screen(client, region, *, sample_size=None, max_pages=100, now=utc_now, progress=None):
    if sample_size is not None and sample_size < 1:
        raise DataError("sample_size must be positive")
    day = market_anchor(client, region, now=now)
    items = universe(client, region, max_pages=max_pages, now=now)
    total = len(items)
    if sample_size is not None:
        items = items[:sample_size]
    scope = "sample" if sample_size is not None else "yahoo_region_equity_screener"
    rows, started = [], time.monotonic()
    for i, (ticker, quote, observed) in enumerate(items, 1):
        row = dict.fromkeys(SCREEN_COLUMNS)
        row.update(date=day, ticker=ticker, region=region, exchange=quote.get("exchange"),
                   name=quote.get("shortName") or quote.get("longName"), universe_scope=scope,
                   price_basis=PRICE_BASIS, adjusted_close_basis=ADJ_BASIS)
        try:
            frame = historical(client, ticker, region, day, day, now=now)
            if len(frame) != 1 or frame.iloc[0].date != day:
                raise DataError("Expected exactly one row on benchmark date")
            row.update({field: frame.iloc[0][field] for field in [*PRICE_FIELDS, "status"]})
        except NoPrice:
            row["status"] = "missing_daily_row"
        row.update(cap_fields(quote, observed))
        issues = [] if row["status"] == "ok" else [row["status"]]
        if row["market_cap"] is None:
            issues.append("missing_market_cap")
        if row["currency"] is None:
            issues.append("missing_currency")
        row["status"] = ";".join(issues) or "ok"
        rows.append(row)
        if progress and (i == 1 or i % 100 == 0 or i == len(items)):
            progress(i, len(items), (time.monotonic() - started) * (len(items) - i) / i)
    if market_anchor(client, region, now=now) != day:
        raise DataError("Benchmark date changed during screen; refusing mixed-date output")
    frame = pd.DataFrame(rows, columns=SCREEN_COLUMNS, dtype=object)
    for field in ["volume", "market_cap"]:
        frame[field] = pd.array([row[field] for row in rows], dtype="Int64")
    return frame, total


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("region", choices=MARKETS)
    p.add_argument("output", help="Local CSV output")
    p.add_argument("--authorized", action="store_true",
                   help="Confirm separate applicable access and data-use permission, including request volume")
    p.add_argument("--delay", type=float, default=1.0)
    p.add_argument("--timeout", type=float, default=20.0)
    p.add_argument("--max-calls", type=int, default=20000)
    p.add_argument("--max-pages", type=int, default=100)
    p.add_argument("--sample-size", type=int, help="Limit price lookups; output labeled sample")
    a = p.parse_args(argv)
    if not a.authorized:
        p.error("Do not make network calls without separate applicable permission")
    try:
        client = YahooClient(authorized=a.authorized, delay=a.delay, timeout=a.timeout, max_calls=a.max_calls)
        frame, total = screen(client, a.region, sample_size=a.sample_size, max_pages=a.max_pages,
                              progress=lambda i, n, eta: print(f"[{i}/{n}] ETA {eta/60:.1f} min", flush=True))
        save(frame, a.output)
    except (DataError, ProviderError, ImportError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    incomplete = int(frame.status.ne("ok").sum())
    print(f"Date={frame.date.iloc[0]} rows={len(frame)}/{total} incomplete={incomplete} "
          f"library_calls={client.calls} output={a.output}")
    print("Provider screener only; not an official exchange universe, session or daily market cap.")
    return 2 if incomplete or a.sample_size is not None else 0


if __name__ == "__main__":
    sys.exit(main())
