"""Shared Yahoo Finance research adapter; no network access on import."""
from __future__ import annotations

import datetime as dt
import math
import re
import tempfile
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

MARKETS = {
    "kr": ("Asia/Seoul", ("^KS11", "^KQ11")),
    "us": ("America/New_York", ("^GSPC",)),
    "jp": ("Asia/Tokyo", ("^N225",)),
}
PRICE_BASIS = "yahoo_daily_auto_adjust_false_split_adjustment_possible"
ADJ_BASIS = "yahoo_adj_close_splits_and_distributions_provider_reported"
HISTORY_COLUMNS = [
    "date", "ticker", "region", "open", "high", "low", "close", "volume",
    "adjusted_close", "price_basis", "adjusted_close_basis", "status",
]
FIELDS = {"Open": "open", "High": "high", "Low": "low", "Close": "close",
          "Volume": "volume", "Adj Close": "adjusted_close"}
PRICE_FIELDS = list(FIELDS.values())


class DataError(ValueError):
    pass


class ProviderError(RuntimeError):
    pass


class NoPrice(DataError):
    pass


def utc_now():
    return dt.datetime.now(dt.timezone.utc)


def eligible_day(region, now):
    if now.tzinfo is None:
        raise DataError("Clock must be timezone-aware")
    local = now.astimezone(ZoneInfo(MARKETS[region][0]))
    # Conservative local cutoff, not an exchange calendar or finality guarantee.
    return local.date() - dt.timedelta(days=int(local.hour < 20))


def date_range(start, end):
    start, end = dt.date.fromisoformat(str(start)), dt.date.fromisoformat(str(end))
    if start > end:
        raise DataError("start must not exceed end")
    return start, end


def ticker_symbol(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9^][A-Za-z0-9.^=-]{0,39}", value):
        raise DataError(f"Invalid Yahoo symbol: {value!r}")
    return value.upper()


def normalize_yahoo_prices(raw, ticker, region, start, end):
    """Adapt Noah's price normalization; preserve provider local date labels."""
    if raw is None or raw.empty:
        raise NoPrice(f"No daily prices for {ticker}")
    frame = raw.copy()
    if isinstance(frame.columns, pd.MultiIndex):
        if frame.columns.nlevels != 2 or ticker not in frame.columns.get_level_values(-1):
            raise DataError("Unexpected Yahoo ticker columns")
        frame = frame.xs(ticker, axis=1, level=-1)
    if frame.columns.duplicated().any() or not set(FIELDS).difference({"Adj Close"}).issubset(frame.columns):
        raise DataError("Missing or duplicate Yahoo OHLCV columns")
    if not isinstance(frame.index, pd.DatetimeIndex) or frame.index.hasnans:
        raise DataError("Expected valid daily DatetimeIndex")
    frame.index = frame.index.tz_localize(None)
    if not frame.index.equals(frame.index.normalize()):
        raise DataError("Expected daily date labels, not intraday timestamps")
    frame.index.name = "date"
    frame = frame.rename(columns=FIELDS).reset_index()
    frame["date"] = frame["date"].dt.date
    if frame.date.duplicated().any() or not frame.date.between(start, end).all():
        raise DataError("Duplicate or out-of-range dates")
    if "adjusted_close" not in frame:
        frame["adjusted_close"] = None
    for field in PRICE_FIELDS:
        try:
            values = pd.to_numeric(frame[field], errors="raise")
        except (ValueError, TypeError) as exc:
            raise DataError(f"Non-numeric {field}") from exc
        if values.isin([float("inf"), -float("inf")]).any() or values.lt(0).any():
            raise DataError(f"Invalid {field}")
        if field == "volume":
            if (values.dropna() % 1 != 0).any():
                raise DataError("Non-integral volume")
            values = values.astype("Int64")
        frame[field] = values
    valid = frame[["open", "high", "low", "close"]].notna().all(axis=1)
    if ((frame.loc[valid, "high"] < frame.loc[valid, ["open", "low", "close"]].max(axis=1)) |
            (frame.loc[valid, "low"] > frame.loc[valid, ["open", "high", "close"]].min(axis=1))).any():
        raise DataError("Inconsistent OHLC")
    for field in ["open", "high", "low", "close", "adjusted_close"]:
        if frame[field].eq(0).any():
            raise DataError(f"Non-positive {field}")
    frame["status"] = frame[PRICE_FIELDS].isna().apply(
        lambda row: ";".join(f"missing_{field}" for field in PRICE_FIELDS if row[field]) or "ok", axis=1)
    frame["ticker"], frame["region"] = ticker, region
    frame["price_basis"], frame["adjusted_close_basis"] = PRICE_BASIS, ADJ_BASIS
    return frame[HISTORY_COLUMNS].sort_values("date").reset_index(drop=True)


class YahooClient:
    """Explicit permission gate. Sequential library calls; no adapter retries."""

    def __init__(self, *, authorized=False, delay=1.0, timeout=20.0, max_calls=400, yf=None):
        if not authorized:
            raise DataError("Applicable permission and explicit authorization are required")
        if not math.isfinite(delay) or delay < 1 or not math.isfinite(timeout) or timeout <= 0:
            raise DataError("delay >= 1 second and positive finite timeout required")
        if max_calls < 1:
            raise DataError("max_calls must be positive")
        if yf is None:
            import yfinance as yf
        self.yf, self.delay, self.timeout, self.max_calls = yf, delay, timeout, max_calls
        self.calls, self.last_call = 0, None

    def _take_call(self):
        if self.calls >= self.max_calls:
            raise ProviderError("Library-call budget exhausted")
        if self.last_call is not None:
            time.sleep(max(0, self.delay - (time.monotonic() - self.last_call)))
        self.calls += 1
        self.last_call = time.monotonic()

    def history(self, ticker, start, end):
        self._take_call()
        try:
            return self.yf.Ticker(ticker).history(
                start=start.isoformat(), end=(end + dt.timedelta(days=1)).isoformat(),
                interval="1d", prepost=False, actions=False, auto_adjust=False,
                back_adjust=False, repair=False, keepna=True, rounding=False,
                timeout=self.timeout, raise_errors=True,
            )
        except Exception as exc:
            # Missing observations are not proof of delisting; abort on other errors.
            message = str(exc).lower()
            blocked = any(x in message for x in (
                "429", "403", "401", "rate limit", "too many requests", "unauthorized",
                "forbidden", "access denied", "timeout", "connection", "captcha",
                "server error", "502", "503", "500", "invalid crumb"))
            if type(exc).__name__ in {"YFPricesMissingError", "YFTzMissingError"} and not blocked:
                raise NoPrice(f"Provider did not return prices or timezone for {ticker}") from exc
            raise ProviderError(f"Yahoo history failed for {ticker}: {exc}") from exc

    def screen_page(self, region, offset, size):
        self._take_call()
        try:
            query = self.yf.EquityQuery("eq", ["region", region])
            return self.yf.screen(query, offset=offset, size=size,
                                  sortField="ticker", sortAsc=True)
        except Exception as exc:
            raise ProviderError(f"Yahoo screener failed at offset {offset}: {exc}") from exc


def historical(client, ticker, region, start, end, *, now=utc_now):
    ticker = ticker_symbol(ticker)
    start, end = date_range(start, end)
    if end > eligible_day(region, now()):
        raise DataError("end exceeds conservative local completed-day cutoff")
    frame = normalize_yahoo_prices(client.history(ticker, start, end), ticker, region, start, end)
    return frame


def market_anchor(client, region, *, now=utc_now):
    cutoff = eligible_day(region, now())
    start = cutoff - dt.timedelta(days=14)
    dates = []
    for ticker in MARKETS[region][1]:
        frame = historical(client, ticker, region, start, cutoff, now=now)
        valid = frame[frame["close"].notna()]
        if valid.empty:
            raise DataError(f"No valid benchmark close: {ticker}")
        day = valid.date.max()
        if (cutoff - day).days > 7:
            raise DataError(f"Benchmark date is stale: {ticker} {day}")
        dates.append(day)
    if len(set(dates)) != 1:
        raise DataError("Benchmark dates disagree")
    return dates[0]


def save(frame, output):
    """Atomic local CSV writer, adapted from the existing VQL Naver helper."""
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         dir=path.parent, suffix=".tmp", delete=False) as handle:
            tmp = Path(handle.name)
            frame.to_csv(handle, index=False)
        tmp.replace(path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
