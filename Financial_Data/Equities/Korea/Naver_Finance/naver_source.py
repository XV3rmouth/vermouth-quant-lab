from __future__ import annotations

import datetime as dt
import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

import pandas as pd
from backfill import parse_chart

KST = ZoneInfo("Asia/Seoul")
PAGED = "https://stock.naver.com/api/stockSecurity/items/v2/domestic/{code}/daily-prices/paged"
CHARTS = {
    "legacy": "https://fchart.stock.naver.com/siseJson.nhn",
    "finance": "https://api.finance.naver.com/siseJson.naver",
}
UNIVERSE = "https://stock.naver.com/api/stockSecurity/individual-stocks/v3/domestic"
CAPS = "https://m.stock.naver.com/api/stocks/marketValue/{market}"
INDEX = "https://m.stock.naver.com/api/index/{market}/basic"
HOSTS = {urlsplit(u).hostname for u in [PAGED, *CHARTS.values(), UNIVERSE, CAPS, INDEX]}
HIST_COLUMNS = [
    "date", "code", "open", "high", "low", "close", "volume", "trading_value",
    "adjusted_close", "final_close", "price_basis", "adjusted_close_basis", "status",
]
RAW_FIELDS = {
    "open": "openingPrice", "high": "highPrice", "low": "lowPrice",
    "close": "regularMarketClosingPrice", "volume": "tradingVolume",
    "trading_value": "tradingValue", "final_close": "closingPrice",
}
PRICE_BASIS = "naver_daily_reported_ohlv_regular_close"
ADJUSTED_BASIS = "naver_legacy_chart_adjusted_final_close"


class ProviderError(RuntimeError):
    pass


class DataError(ValueError):
    pass


class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlsplit(newurl)
        if parsed.scheme != "https" or parsed.hostname not in HOSTS:
            raise ProviderError("Unexpected redirect outside Naver data hosts")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class NaverClient:
    def __init__(self, *, authorized, delay=1.0, timeout=20.0, max_requests=10000,
                 chart="legacy"):
        if not authorized:
            raise ValueError("Network collection requires explicit authorization")
        if not (1 <= delay <= 3600 and 1 <= timeout <= 120 and max_requests >= 1):
            raise ValueError("Invalid request limits (minimum interval: 1 second)")
        self.delay, self.timeout, self.max_requests = delay, timeout, max_requests
        self.chart_url = CHARTS[chart]
        self.requests = 0
        self.last_request = None
        self.opener = build_opener(SafeRedirect())

    def text(self, url, params):
        if urlsplit(url).scheme != "https" or urlsplit(url).hostname not in HOSTS:
            raise ProviderError("Unexpected Naver endpoint")
        if self.requests >= self.max_requests:
            raise ProviderError("Request budget exhausted; no further requests made")
        if self.last_request is not None:
            time.sleep(max(0.0, self.delay - (time.monotonic() - self.last_request)))
        self.last_request = time.monotonic()
        self.requests += 1
        request = Request(url + "?" + urlencode(params), headers={
            "User-Agent": "VermouthQuantLab/1.0",
            "Accept": "application/json, text/plain, */*",
        })
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                raw = response.read(8 * 1024 * 1024 + 1)
                if len(raw) > 8 * 1024 * 1024:
                    raise ProviderError("Response exceeds size limit")
                return raw.decode(response.headers.get_content_charset() or "utf-8-sig")
        except HTTPError as exc:
            raise ProviderError(
                f"Naver HTTP {exc.code}; stopped without retrying or bypassing access limits"
            ) from exc
        except (URLError, TimeoutError, UnicodeError) as exc:
            raise ProviderError(f"Naver request failed: {exc}") from exc

    def json(self, url, params):
        try:
            data = json.loads(self.text(url, params))
        except json.JSONDecodeError as exc:
            raise ProviderError("Expected JSON response; provider format may have changed") from exc
        if not isinstance(data, dict):
            raise ProviderError("Expected JSON object")
        return data


def security_code(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9A-Z]{6}", value):
        raise DataError("Expected a six-character uppercase ASCII security code")
    return value


def integer(value, field):
    if isinstance(value, bool):
        raise DataError(f"Invalid integer: {field}")
    if isinstance(value, int):
        number = value
    elif isinstance(value, str) and re.fullmatch(r"(?:\d+|\d{1,3}(?:,\d{3})+)", value, re.ASCII):
        number = int(value.replace(",", ""))
    else:
        raise DataError(f"Missing or invalid integer: {field}")
    if not 0 <= number <= 2**63-1:
        raise DataError(f"Out-of-range value: {field}")
    return number


def dates(start, end):
    a, b = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    if a > b:
        raise DataError("Start date must not exceed end date")
    return a, b


def observation_date(value):
    if not isinstance(value, str):
        raise DataError("Missing provider date")
    if re.fullmatch(r"\d{8}", value):
        return dt.datetime.strptime(value, "%Y%m%d").date()
    try:
        return dt.date.fromisoformat(value[:10])
    except ValueError as exc:
        raise DataError("Invalid provider date") from exc


def page_items(payload, *, index, size):
    items = payload.get("items")
    if not isinstance(items, list) or type(payload.get("hasNext")) is not bool:
        raise DataError("Invalid Naver page envelope")
    total = integer(payload.get("totalCount"), "totalCount")
    if len(items) > size or len(items) > total:
        raise DataError("Page exceeds reported bounds")
    for key, expected in (("index", index), ("size", size)):
        if key in payload and integer(payload[key], key) != expected:
            raise DataError(f"Provider returned unexpected page {key}")
    if not items and payload["hasNext"]:
        raise DataError("Nonterminal page is empty")
    return items, total, payload["hasNext"]


def raw_prices(client, code, start, end, *, max_pages=160, progress=None):
    security_code(code)
    start, end = dates(start, end)
    if max_pages < 1:
        raise ValueError("max_pages must be positive")
    rows, expected, previous = [], None, None
    size = 100
    for index in range(max_pages):
        payload = client.json(PAGED.format(code=code), {"index": index, "size": size})
        items, total, more = page_items(payload, index=index, size=size)
        if expected is not None and total != expected:
            raise DataError("Daily-price total changed during pagination")
        expected = total
        if more and len(items) != size:
            raise DataError("Incomplete nonterminal daily-price page")
        for item in items:
            if not isinstance(item, dict):
                raise DataError("Invalid daily-price row")
            date = observation_date(item.get("tradingDateKst"))
            if previous is not None and date >= previous:
                raise DataError("Daily-price dates overlap or are not descending")
            previous = date
            if start <= date <= end:
                row = {"date": date.isoformat(), "code": code}
                for col, field in RAW_FIELDS.items():
                    try:
                        row[col] = integer(item.get(field), field)
                    except DataError:
                        row[col] = None
                if all(row[col] is not None for col in ("open", "high", "low")):
                    if row["low"] > row["high"] or not row["low"] <= row["open"] <= row["high"]:
                        raise DataError("Reported opening price is outside high/low")
                rows.append(row)
        seen = index * size + len(items)
        if seen > total or (not more and seen != total) or (more and seen >= total):
            raise DataError("Daily-price page count does not reconcile")
        if progress and (index == 0 or (index + 1) % 10 == 0 or not more or previous is not None and previous <= start):
            progress(index + 1, (total + size - 1) // size)
        if not more or previous is not None and previous <= start:
            return pd.DataFrame(rows, columns=["date", "code", *RAW_FIELDS], dtype=object)
    raise DataError("Page limit reached before requested interval was covered")


def adjusted_prices(client, code, start, end):
    security_code(code)
    start_date, end_date = dates(start, end)
    # The existing Noah chart contract uses a date range and an independent price series.
    text = client.text(client.chart_url, {
        "symbol": code, "requestType": "1",
        "startTime": start_date.strftime("%Y%m%d"),
        "endTime": end_date.strftime("%Y%m%d"), "timeframe": "day",
    })
    try:
        frame = parse_chart(text, code, start, end)
    except (ValueError, TypeError, SyntaxError, KeyError) as exc:
        raise DataError("Legacy chart unavailable or invalid") from exc
    frame = frame[["date", "code", "close"]].rename(columns={"close": "adjusted_close"})
    frame["adjusted_close"] = frame.adjusted_close.map(
        lambda value: integer(str(value), "adjusted_close"))
    return frame


def historical(client, code, start, end, *, max_pages=160, progress=None):
    security_code(code)
    _, end_date = dates(start, end)
    now = dt.datetime.now(KST)
    if end_date > now.date():
        raise DataError("Historical end date must not be in the future")
    raw = raw_prices(client, code, start, end, max_pages=max_pages, progress=progress)
    if not raw.empty and raw.date.max() == now.date().isoformat() and now.time() < dt.time(20, 15):
        raise DataError("Today's daily bar is not eligible before 20:15 KST")
    if raw.empty:
        raise DataError("No reported daily prices in requested interval")
    chart_error = None
    try:
        adjusted = adjusted_prices(client, code, start, end)
    except DataError as exc:
        chart_error = str(exc)
        adjusted = pd.DataFrame(columns=["date", "code", "adjusted_close"])
    frame = raw.merge(adjusted, on=["date", "code"], how="outer",
                      validate="one_to_one", indicator=True)
    frame["price_basis"] = PRICE_BASIS
    frame["adjusted_close_basis"] = ADJUSTED_BASIS
    raw_missing = frame[list(RAW_FIELDS)].isna().any(axis=1)
    chart_missing = frame["adjusted_close"].isna()
    frame["status"] = "ok"
    frame.loc[raw_missing, "status"] = "missing_daily_fields"
    frame.loc[chart_missing, "status"] = "missing_adjusted_close"
    frame.loc[raw_missing & chart_missing, "status"] = "missing_daily_and_adjusted"
    frame.loc[frame["_merge"] == "right_only", "status"] = "chart_only"
    for field in [*RAW_FIELDS, "adjusted_close"]:
        frame[field] = pd.array(frame[field], dtype="Int64")
    return frame[HIST_COLUMNS].sort_values("date").reset_index(drop=True), chart_error


def market_anchor(client, *, now=None):
    now = now or dt.datetime.now(KST)
    if now.tzinfo is None:
        raise ValueError("now must be time-zone aware")
    now = now.astimezone(KST)
    observed = []
    for market in ("KOSPI", "KOSDAQ"):
        data = client.json(INDEX.format(market=market), {})
        if data.get("marketStatus") != "CLOSE":
            raise DataError(f"{market} index not confirmed closed; run after final session")
        day = observation_date(data.get("localTradedAt"))
        if day > now.date() or day == now.date() and now.time() < dt.time(20, 15):
            raise DataError("Latest day not eligible before 20:15 KST")
        observed.append(day)
    if len(set(observed)) != 1:
        raise DataError("Index trading dates disagree")
    return observed[0]


def universe_codes(client, *, max_pages=100):
    size = 100
    seen = set()
    expected = None
    for index in range(max_pages):
        payload = client.json(UNIVERSE, {
            "listingType": "tradingValueDesc", "exchangeType": "consolidated",
            "index": index, "size": size,
        })
        items, total, more = page_items(payload, index=index, size=size)
        if expected is not None and total != expected:
            raise DataError("Individual-stock universe count changed")
        expected = total
        for item in items:
            if not isinstance(item, dict):
                raise DataError("Invalid universe item")
            code = security_code(item.get("itemCode"))
            if code in seen:
                raise DataError("Duplicate security across universe pages")
            seen.add(code)
        if len(seen) > total or (more and len(seen) >= total):
            raise DataError("Invalid universe count")
        if not more:
            if not seen or len(seen) != total:
                raise DataError("Individual-stock universe is empty or incomplete")
            return sorted(seen)
    raise DataError("Individual-stock universe page limit exceeded")


def market_caps(client, *, max_pages=100):
    result = {}
    size = 100
    for market in ("KOSPI", "KOSDAQ"):
        seen = set()
        expected = None
        for page in range(1, max_pages + 1):
            payload = client.json(CAPS.format(market=market), {"page": page, "pageSize": size})
            items = payload.get("stocks")
            total = integer(payload.get("totalCount"), "totalCount")
            if not isinstance(items, list) or len(items) > size or not items:
                raise DataError(f"Malformed or empty {market} listing page")
            if expected is not None and total != expected:
                raise DataError(f"{market} listing total changed")
            expected = total
            for item in items:
                if not isinstance(item, dict):
                    raise DataError("Invalid market listing item")
                code = security_code(item.get("itemCode"))
                if code in result:
                    raise DataError("Duplicate code across market listing pages")
                seen.add(code)
                cap, quote = None, None
                try:
                    cap = integer(item.get("marketValueRaw"), "marketValueRaw")
                    quote = integer(item.get("closePrice"), "closePrice")
                    if cap == 0 or quote == 0:
                        cap = None
                except DataError:
                    cap = None
                raw_date = item.get("localTradedAt")
                date = observation_date(raw_date) if raw_date is not None else None
                result[code] = {"market": market, "market_cap": cap,
                                "quote": quote, "date": date,
                                "name": item.get("stockName", "")}
            if len(seen) > expected:
                raise DataError("Market listing exceeds total")
            if len(seen) == expected:
                break
            if len(items) < size:
                raise DataError("Market listing ended before reported total")
        else:
            raise DataError(f"{market} market listing page limit exceeded")
    return result


def cap_for_date(cap, row, day):
    if cap is None or cap["market_cap"] is None:
        return None, "missing_market_cap"
    if cap["date"] is not None and cap["date"] != day:
        return None, "stale_market_cap"
    if pd.notna(row["close"]) and cap["quote"] == row["close"]:
        basis = "quote_matches_regular_close"
    elif pd.notna(row["final_close"]) and cap["quote"] == row["final_close"]:
        basis = "quote_matches_final_close"
    else:
        return None, "market_cap_quote_mismatch"
    return cap["market_cap"], basis + ("_dated" if cap["date"] is not None else "_snapshot")
