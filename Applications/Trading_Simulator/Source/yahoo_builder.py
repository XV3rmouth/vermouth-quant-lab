"""Local Yahoo data builder; no database connection or default network calls."""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
import re
from pathlib import Path
from collections.abc import Mapping
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from export import write_snapshot

PRICE_MODEL = "yahoo-total-return-adjusted"
MARKETS = {
    "KR": ("KRW", "Asia/Seoul", "XKRX"),
    "US": ("USD", "America/New_York", "XNYS"),
    "JP": ("JPY", "Asia/Tokyo", "XTKS"),
}
# Yahoo exchange identifiers -> reference exchange calendars. Unmapped exchanges
# use provider-observed dates, explicitly marked as not calendar-verified.
US_EXCHANGES = frozenset(("NMS", "NGM", "NCM", "NYQ", "ASE", "PCX", "BATS", "BTS", "PNK", "OQB", "OQX", "OTC"))
EXCHANGE_CALENDARS = {
    "LSE": "XLON", "PAR": "XPAR", "AMS": "XAMS", "BRU": "XBRU",
    "GER": "XETR", "FRA": "XFRA", "MIL": "XMIL", "MCE": "XMAD",
    "EBS": "XSWX", "VIE": "XWBO", "STO": "XSTO", "CPH": "XCSE",
    "HEL": "XHEL", "OSL": "XOSL", "HKG": "XHKG", "SHH": "XSHG",
    "ASX": "XASX", "NZE": "XNZE", "TOR": "XTSE", "VAN": "XTSX",
    "SAO": "BVMF", "MEX": "XMEX", "JNB": "XJSE", "SES": "XSES",
    "TAI": "XTAI", "BKK": "XBKK", "JKT": "XIDX", "KLS": "XKLS",
    "IST": "XIST", "TLV": "XTAE", "SAU": "XSAU", "WSE": "XWAR",
    "BSE": "XBOM",
}
CURRENCY_RE = re.compile(r"[A-Za-z]{3}")
TICKER_RE = re.compile(r"[A-Z0-9]+(?:[.-][A-Z0-9]+)*")
EXCHANGE_RE = re.compile(r"[A-Z0-9]{1,12}")
MAX_TICKERS = 50
MIN_BARS = 62
REQUIRED = ("Open", "High", "Low", "Close", "Adj Close", "Volume", "Dividends", "Stock Splits")
NOTICE = ("yfinance is not an official Yahoo Finance product. Retrieve data only with applicable "
          "permission. Local personal practice only; do not redistribute downloaded data. "
          "Search and selected ticker/date requests go to Yahoo; no Dune server receives data.")


def parse_tickers(text):
    tokens = re.split(r"[,;\s]+", text.strip())
    if not tokens or not tokens[0]:
        raise ValueError("Enter at least one ticker.")
    result = []
    for token in tokens:
        ticker = token.upper()
        if len(ticker) > 48 or not TICKER_RE.fullmatch(ticker):
            raise ValueError(f"Invalid ticker {ticker!r}. Enter an exact Yahoo stock or ETF symbol.")
        # The hint is only for pre-fetch checks; the provider identity decides the market.
        market = ("KR" if ticker.endswith((".KS", ".KQ")) else
                  "JP" if ticker.endswith(".T") else
                  "US" if "." not in ticker and ticker[0].isalpha() else None)
        if any(t == ticker for t, _ in result):
            raise ValueError(f"Duplicate ticker: {ticker}")
        result.append((ticker, market))
    if len(result) > MAX_TICKERS:
        raise ValueError(f"At most {MAX_TICKERS} tickers per build.")
    return result


def date_range(start, end, today=None):
    today = today or dt.datetime.now(dt.UTC).date()
    try:
        first, last = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
        if first.isoformat() != start or last.isoformat() != end:
            raise ValueError
    except (TypeError, ValueError):
        raise ValueError("Dates must be YYYY-MM-DD.") from None
    if first < dt.date(2010, 1, 1) or first > last or last >= today:
        raise ValueError("Use dates from 2010-01-01 through yesterday (UTC), start <= end.")
    return first, last


def selection_request(text, start, end, today=None):
    tickers = parse_tickers(text)
    first, last = date_range(start, end, today)
    if (last - first).days + 1 < MIN_BARS:
        raise ValueError(f"Select a range with at least {MIN_BARS} calendar days; {MIN_BARS} valid trading bars are required.")
    return ", ".join(t for t, _ in tickers), first.isoformat(), last.isoformat()


def market_key(exchange):
    if not isinstance(exchange, str) or not EXCHANGE_RE.fullmatch(exchange):
        raise ValueError("Invalid or missing Yahoo exchange identifier.")
    if exchange in ("KSC", "KOE"):
        return "KR"
    if exchange == "JPX":
        return "JP"
    if exchange in US_EXCHANGES:
        return "US"
    return "X-" + exchange


def calendar_name(market):
    if market in MARKETS:
        return MARKETS[market][2]
    return EXCHANGE_CALENDARS.get(market.removeprefix("X-"))


def expected_days(market, first, last):
    name = calendar_name(market)
    if name is None:
        return None
    import exchange_calendars as xc
    cal = xc.get_calendar(name, start=first.isoformat(), end=last.isoformat())
    return [stamp.date().isoformat() for stamp in cal.sessions
            if first <= stamp.date() <= last]


def fetch_history(ticker, first, last):
    import yfinance as yf
    obj = yf.Ticker(ticker)
    frame = obj.history(
        start=first.isoformat(), end=(last + dt.timedelta(days=1)).isoformat(),
        interval="1d", prepost=False, actions=True, auto_adjust=False,
        back_adjust=False, repair=False, keepna=True, rounding=False,
        timeout=20, raise_errors=True,
    )
    return frame, obj.get_history_metadata()


def verify_identity(meta, ticker, market=None):
    if not isinstance(meta, Mapping) or (
        meta.get("instrumentType") not in ("EQUITY", "ETF")
        or str(meta.get("symbol", "")).upper() != ticker
    ):
        raise ValueError("Ticker identity or stock/ETF instrument type not verified.")
    exchange = str(meta.get("exchangeName") or "").strip().upper()
    resolved = market_key(exchange)
    currency = meta.get("currency")
    zone = meta.get("exchangeTimezoneName")
    if not isinstance(currency, str) or not CURRENCY_RE.fullmatch(currency):
        raise ValueError("Missing or invalid trading currency.")
    try:
        ZoneInfo(zone)
    except (TypeError, ValueError, ZoneInfoNotFoundError):
        raise ValueError("Missing or invalid exchange timezone.") from None
    if market is not None and resolved != market:
        raise ValueError("Exchange identity mismatch.")
    if resolved in MARKETS and (currency, zone) != MARKETS[resolved][:2]:
        raise ValueError("Trading currency or exchange timezone mismatch.")
    expected = "KSC" if ticker.endswith(".KS") else "KOE" if ticker.endswith(".KQ") else "JPX" if ticker.endswith(".T") else None
    if expected and exchange != expected:
        raise ValueError(f"Exchange mismatch for {ticker}: {exchange}.")
    return resolved


def confirmed_identity(meta, ticker, market=None):
    market = verify_identity(meta, ticker, market)
    name = str(meta.get("longName") or meta.get("shortName") or "").strip()
    short = str(meta.get("shortName") or "").strip()
    exchange = str(meta.get("exchangeName") or "").strip().upper()
    label = str(meta.get("fullExchangeName") or exchange).strip()
    if not name or not label:
        raise ValueError(f"Company name or exchange could not be confirmed for {ticker}.")
    return {"ticker": ticker, "market": market, "name": name, "short_name": short,
            "exchange": exchange, "exchange_name": label,
            "currency": meta["currency"], "timezone": meta["exchangeTimezoneName"],
            "instrument_type": meta["instrumentType"]}


def normalize(frame, meta, ticker, market, first, last, days):
    verify_identity(meta, ticker, market)
    currency, zone = meta["currency"], meta["exchangeTimezoneName"]
    if frame.empty:
        raise ValueError("No daily history returned.")
    if not frame.columns.is_unique or any(c not in frame.columns for c in REQUIRED):
        raise ValueError("Missing or duplicate OHLCV, adjusted close or action columns.")
    if not getattr(frame.index, "tz", None):
        raise ValueError("Daily index has no exchange timezone.")
    index = frame.index.tz_convert(zone)
    if any(t != t.normalize() for t in index):
        raise ValueError("Expected exchange-local midnight daily labels.")
    labels = [stamp.date().isoformat() for stamp in index]
    if len(set(labels)) != len(labels) or labels != sorted(labels):
        raise ValueError("Duplicate or non-monotone trading dates.")
    reference_calendar = days is not None
    if not reference_calendar:
        # Without an independent calendar, absent rows cannot be classified as holidays.
        # Keep only observed rows, split invalid rows and extended gaps, and record the limitation.
        days = labels
    if not days or days != sorted(set(days)):
        raise ValueError("Invalid or empty reference calendar.")
    day_set = set(days)
    if any(d < first.isoformat() or d > last.isoformat() for d in labels):
        raise ValueError("Returned date outside requested range.")
    # Some providers emit zero-volume, no-action placeholders on holidays.
    # Never infer a holiday from a zero-volume row on an expected session.
    ignored_non_sessions = []
    positions = {d: i for i, d in enumerate(days)}
    for d, (_, row) in zip(labels, frame.iterrows()):
        if d not in day_set:
            try:
                safe_placeholder = all(float(row[k]) == 0 for k in
                                       ("Volume", "Dividends", "Stock Splits"))
            except (TypeError, ValueError, OverflowError):
                safe_placeholder = False
            if not safe_placeholder:
                raise ValueError(f"Non-reference session {d} has nonzero or uncertain volume/actions.")
            ignored_non_sessions.append(d)
    rows = {}
    invalid = []
    action_days = []
    flags = {}
    prior = None
    for d, (_, row) in zip(labels, frame.iterrows()):
        if d not in day_set:
            continue
        try:
            o, h, l, c, adj, v, div, split = (float(row[k]) for k in REQUIRED)
            if not (
                0 < l <= min(o, c) <= max(o, c) <= h < math.inf
                and 0 < adj < math.inf and 0 < v < 2**53 and v.is_integer()
                and 0 <= div < math.inf and 0 <= split < math.inf
            ):
                raise ValueError
            factor = adj / c
            prices = [o * factor, max(h * factor, adj), min(l * factor, adj), adj]
            if not all(math.isfinite(p) and p > 0 for p in prices):
                raise ValueError
        except (TypeError, ValueError, OverflowError):
            invalid.append(d)
            prior = None
            continue
        if div or split:
            action_days.append({"date": d, "dividend": div, "split": split})
        if prior is not None:
            prev_day, prev_adj, prev_close, prev_factor = prior
            if positions[d] != positions[prev_day] + 1:
                prior = None
        if prior is not None:
            prev_day, prev_adj, prev_close, prev_factor = prior
            ratio = adj / prev_adj
            if ratio <= 0.5 or ratio >= 2:
                flags[d] = "large adjusted-price discontinuity (may be genuine)"
            if split and split != 1 and (ratio <= 0.75 or ratio >= 1.35):
                flags[d] = "large adjusted-price discontinuity on split date"
            if div / prev_close >= 0.0005 and math.isclose(factor, prev_factor, rel_tol=1e-5):
                flags[d] = "reported cash dividend without detectable adjustment"
        prior = (d, adj, c, factor)
        rows[d] = dict(d=d, o=prices[0], h=prices[1], l=prices[2], c=prices[3], v=int(v))

    calendar_missing = [d for d in days if labels[0] <= d <= labels[-1] and d not in rows]
    runs, current = [], []
    unverified_long_gaps = []
    for d in days:
        if not reference_calendar and current and (
            dt.date.fromisoformat(d) - dt.date.fromisoformat(current[-1]["d"])
        ).days > 7:
            unverified_long_gaps.append(d)
            runs.append(current)
            current = []
        if d not in rows or d in flags:
            if current:
                runs.append(current)
                current = []
        if d in rows:
            current.append(rows[d])
    if current:
        runs.append(current)
    bars = max(runs, key=lambda r: (len(r), r[-1]["d"]), default=[])
    # Also protect virtual prices and share-cap calculations from extreme dynamic ranges.
    if bars:
        high = max(b["h"] for b in bars)
        low = min(b["l"] for b in bars)
        if not math.isfinite(high / low) or low / high < 1e-6:
            raise ValueError("Adjusted price range is too extreme for the replay engine.")
    quality = {
        "requested_first": first.isoformat(), "requested_last": last.isoformat(),
        "provider_first": labels[0], "provider_last": labels[-1],
        "provider_rows": len(labels), "invalid_dates": invalid,
        "ignored_zero_volume_non_sessions": ignored_non_sessions,
        "missing_or_invalid_internal_sessions": calendar_missing,
        "flagged_boundaries": flags, "reported_actions": action_days,
        "reference_calendar": calendar_name(market) if reference_calendar else None,
        "calendar_quality": "reference" if reference_calendar else "provider-observed",
        "unverified_long_gap_boundaries": unverified_long_gaps,
        "usable_runs": len(runs),
        "run_ranges": [{"first": r[0]["d"], "last": r[-1]["d"], "rows": len(r)} for r in runs],
        "selected_rows": len(bars), "selected_first": bars[0]["d"] if bars else None,
        "selected_last": bars[-1]["d"] if bars else None,
        "excluded_returned_rows": len(labels) - len(bars),
        "leading_reference_sessions": sum(d < labels[0] for d in days),
        "trailing_reference_sessions": sum(d > labels[-1] for d in days),
        "currency": currency, "instrument_type": meta["instrumentType"],
        "status": "READY" if len(bars) >= MIN_BARS else "INSUFFICIENT_HISTORY",
    }
    if len(bars) < MIN_BARS:
        return None, quality
    return {
        "market": market, "code": ticker, "name": ticker,
        "price_model": PRICE_MODEL, "currency": currency, "bars": bars,
        "exchange": str(meta["exchangeName"]).strip().upper(), "timezone": zone,
        "calendar_quality": quality["calendar_quality"],
    }, quality


def default_root():
    return Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Dune" / "Yahoo" / "Runs"


def build_dataset(text, start, end, root, *, authorized=False,
                  fetch=fetch_history, calendar=expected_days, progress=print, today=None, confirmed=None):
    if not authorized:
        raise ValueError("Confirm that retrieval is authorized under the provider's terms.")
    text, start, end = selection_request(text, start, end, today)
    tickers = parse_tickers(text)
    first, last = date_range(start, end, today)
    if confirmed is not None:
        if not isinstance(confirmed, Mapping) or set(confirmed) != {t for t, _ in tickers}:
            raise ValueError("The confirmed ticker list changed. Confirm the selection again.")
        for t, market in tickers:
            c = confirmed[t]
            if not isinstance(c, Mapping) or c.get("ticker") != t or not c.get("market"):
                raise ValueError("The confirmed ticker list is invalid. Confirm the selection again.")
    root = Path(root)
    run = root / dt.datetime.now(dt.UTC).strftime("%Y%m%d-%H%M%S-%f")
    run.mkdir(parents=True, exist_ok=False)
    report_path = run / "coverage.report.json"
    report = {"origin": "Yahoo Finance via yfinance", "status": "INCOMPLETE",
              "price_model": PRICE_MODEL, "requested": [t for t, _ in tickers],
              "calendar": "reference where available; otherwise provider-observed (missing sessions unverified)", "assets": {},
              "limitations": "Adjusted OHLC; provider volume; no separate cash dividends/splits, FX, exchange restrictions or executed-price claims."}

    def save_report():
        report_path.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf8")

    assets, calendars = [], {}
    save_report()
    for i, (ticker, hint) in enumerate(tickers, 1):
        progress(f"[{i}/{len(tickers)}] {ticker}")
        # A confirmed exchange allows the calendar check before history retrieval.
        # For bare symbols without preview the exchange must come from metadata.
        premarket = confirmed[ticker]["market"] if confirmed is not None else (
            hint if hint in ("KR", "JP") else None)
        if premarket:
            try:
                if premarket not in calendars:
                    calendars[premarket] = calendar(premarket, first, last)
                expected = calendars[premarket]
                if expected is not None and len(expected) < MIN_BARS:
                    report["assets"][ticker] = {"status": "INSUFFICIENT_REFERENCE_SESSIONS",
                                                "reference_sessions": len(expected)}
                    save_report()
                    continue
            except Exception as exc:
                report["assets"][ticker] = {"status": "CALENDAR_ERROR", "error_type": type(exc).__name__}
                save_report()
                continue
        try:
            frame, meta = fetch(ticker, first, last)
        except Exception as exc:
            report["assets"][ticker] = {"status": "FETCH_ERROR", "error_type": type(exc).__name__}
            save_report()
            continue
        try:
            market = verify_identity(meta, ticker)
            if confirmed is not None and confirmed_identity(meta, ticker) != confirmed[ticker]:
                raise ValueError("Company or exchange identity changed after confirmation. Confirm again.")
        except ValueError as exc:
            report["assets"][ticker] = {"status": "VALIDATION_ERROR", "reason": str(exc)}
            save_report()
            continue
        try:
            if market not in calendars:
                calendars[market] = calendar(market, first, last)
            expected = calendars[market]
        except Exception as exc:
            report["assets"][ticker] = {"status": "CALENDAR_ERROR", "error_type": type(exc).__name__}
            save_report()
            continue
        if expected is not None and len(expected) < MIN_BARS:
            report["assets"][ticker] = {"status": "INSUFFICIENT_REFERENCE_SESSIONS",
                                        "reference_sessions": len(expected)}
            save_report()
            continue
        try:
            asset, quality = normalize(frame, meta, ticker, market, first, last, expected)
        except ValueError as exc:
            report["assets"][ticker] = {"status": "VALIDATION_ERROR", "reason": str(exc)}
            save_report()
            continue
        if confirmed is not None:
            quality["confirmed_identity"] = dict(confirmed[ticker])
        report["assets"][ticker] = quality
        if asset:
            assets.append(asset)
        save_report()
    if len(assets) != len(tickers):
        report["status"] = "FAILED"
        save_report()
        raise ValueError(f"Some tickers could not be validated. No dataset created. Report: {report_path}")
    # No silent omission or intersection truncation; each asset keeps its own selected range.
    common_start = max(a["bars"][60]["d"] for a in assets)
    common_end = min(a["bars"][-1]["d"] for a in assets)
    common_days = sorted({b["d"] for a in assets for b in a["bars"]
                          if common_start <= b["d"] <= common_end})
    report["common_range_after_warmup"] = {
        "first": common_start, "last": common_end,
        "maximum_combined_period": max(0, len(common_days) - 1),
    }
    (run / "source.txt").write_text(
        "Yahoo Finance via yfinance; user-selected daily symbols; adjusted OHLC (Adj Close / Close), "
        "provider volume; corporate-action columns audited, no separate events in price-only replay. "
        "Reference calendar where available, otherwise provider-observed dates with unknown missing sessions; heuristic discontinuity checks; not verified actual execution prices. "
        "See coverage.report.json. Local use only subject to applicable permission.", encoding="utf8")
    snapshot = write_snapshot(run, assets, basis="price-only")
    report.update(status="STRUCTURE_CHECKED", version=snapshot.stem,
                  sha256=hashlib.sha256(snapshot.read_bytes()).hexdigest())
    save_report()
    progress(f"Dataset: {snapshot}")
    return snapshot


def main():
    parser = argparse.ArgumentParser(description="Build a Dune dataset from authorized Yahoo data.")
    parser.add_argument("--tickers", help="Comma or space-separated Yahoo stock and ETF tickers.")
    parser.add_argument("--start", default="2010-01-01")
    parser.add_argument("--end", default=(dt.datetime.now(dt.UTC).date() - dt.timedelta(days=1)).isoformat())
    parser.add_argument("--output", type=Path, default=default_root())
    parser.add_argument("--acknowledge-provider-terms", action="store_true")
    args = parser.parse_args()
    if not args.tickers:
        from yahoo_gui import launch
        launch()
        return
    try:
        build_dataset(args.tickers, args.start, args.end, args.output,
                      authorized=args.acknowledge_provider_terms)
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
