"""Read KRX stock observations from the official FSC public-data API."""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

ENDPOINT = "https://apis.data.go.kr/1160100/GetStockSecuritiesInfoService_V3/getStockPriceInfo_V3"
KST = dt.timezone(dt.timedelta(hours=9), "KST")
FIRST_DATE = dt.date(2020, 1, 2)
SOURCE = "fsc_public_data_krx_stock_v3"
NUMERIC_FIELDS = {
    "open": "mkp", "high": "hipr", "low": "lopr", "close": "clpr",
    "volume": "trqu", "trading_value": "trPrc", "market_cap": "mrktTotAmt",
    "listed_shares": "lstgStCnt",
}
COLUMNS = [
    "date", "code", "isin", "name", "market", "open", "high", "low", "close",
    "volume", "trading_value", "market_cap", "listed_shares", "adjusted_close",
    "source", "price_basis", "volume_value_basis", "adjusted_close_basis",
    "observed_at", "universe_scope", "status",
]


class ProviderError(RuntimeError):
    pass


class DataError(ValueError):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ProviderError("Unexpected redirect from official API; stopped")


class KRXClient:
    def __init__(self, *, authorized, delay=1.0, timeout=30.0, max_requests=300,
                 api_key=None):
        if not authorized:
            raise DataError("Confirm your authorized API access with --authorized")
        if not (1 <= delay <= 3600 and 1 <= timeout <= 120 and max_requests >= 1):
            raise DataError("Invalid request limits (min delay = 1 second)")
        raw = api_key if api_key is not None else os.environ.get("DATA_GO_KR_API_KEY", "")
        if not raw or any(c.isspace() for c in raw):
            raise DataError("Set DATA_GO_KR_API_KEY locally")
        self.key = unquote(raw)
        if not self.key or any(c.isspace() for c in self.key):
            raise DataError("Invalid API key format")
        self.delay, self.timeout, self.max_requests = delay, timeout, max_requests
        self.requests = 0
        self.last_request = None
        self.opener = build_opener(NoRedirect())

    def json(self, params):
        if self.requests >= self.max_requests:
            raise ProviderError("Request budget exhausted")
        if self.last_request is not None:
            time.sleep(max(0.0, self.delay - (time.monotonic() - self.last_request)))
        self.last_request = time.monotonic()
        self.requests += 1
        if "serviceKey" in params:
            raise DataError("Do not pass credentials through request parameters")
        query = urlencode({**params, "serviceKey": self.key, "resultType": "json"})
        request = Request(ENDPOINT + "?" + query, headers={
            "User-Agent": "VermouthQuantLab/1.0", "Accept": "application/json",
        })
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                raw = response.read(8 * 1024 * 1024 + 1)
                if len(raw) > 8 * 1024 * 1024:
                    raise ProviderError("Response exceeds size limit")
                data = json.loads(raw.decode("utf-8-sig"))
        except HTTPError as exc:
            raise ProviderError(f"API HTTP {exc.code}; stopped without retrying") from None
        except (URLError, OSError, UnicodeError, json.JSONDecodeError):
            raise ProviderError("Official API request or JSON decoding failed; stopped") from None
        if not isinstance(data, dict):
            raise ProviderError("Expected a JSON object")
        return data


def security_code(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9A-Z]{6}", value):
        raise DataError("Expected a six-character uppercase security code")
    return value


def isin_code(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Z]{2}[0-9A-Z]{9}[0-9]", value):
        raise DataError("Invalid ISIN format")
    return value


def date_arg(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise DataError("Use dates in YYYY-MM-DD format")
    try:
        result = dt.date.fromisoformat(value)
    except ValueError:
        raise DataError("Invalid date") from None
    if result < FIRST_DATE:
        raise DataError("Official stock-price coverage begins 2020-01-02")
    return result


def observation_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{8}", value):
        raise DataError("Invalid provider reference date")
    return date_arg(f"{value[:4]}-{value[4:6]}-{value[6:]}")


def integer(value, field):
    if type(value) is int:
        number = value
    elif isinstance(value, str) and re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)", value):
        number = int(value.replace(",", ""))
    else:
        raise DataError(f"Invalid integer: {field}")
    if not 0 <= number <= 2**63 - 1:
        raise DataError(f"Out-of-range integer: {field}")
    return number


def parse_page(payload, page_no, page_size):
    response = payload.get("response")
    if not isinstance(response, dict) or not isinstance(response.get("header"), dict):
        raise ProviderError("Unexpected API response envelope")
    result = response["header"].get("resultCode")
    if result not in ("00", "0000", 0) or type(result) is bool:
        safe_code = str(result) if re.fullmatch(r"[0-9]{1,6}", str(result)) else "unknown"
        raise ProviderError(f"API returned non-success result code {safe_code}")
    body = response.get("body")
    if not isinstance(body, dict):
        raise DataError("Missing API response body")
    total = integer(body.get("totalCount"), "totalCount")
    if integer(body.get("pageNo"), "pageNo") != page_no:
        raise DataError("Page number mismatch")
    if integer(body.get("numOfRows"), "numOfRows") != page_size:
        raise DataError("Page size mismatch; choose a supported --page-size")
    items = body.get("items")
    if isinstance(items, dict):
        items = items.get("item", [])
    if total == 0 and (items is None or items == "" or items == []):
        items = []
    if not isinstance(items, list) or any(not isinstance(x, dict) for x in items):
        raise DataError("Unexpected API item structure")
    expected = max(0, min(page_size, total - (page_no - 1) * page_size))
    if len(items) != expected:
        raise DataError("Page row count does not reconcile with totalCount")
    return items, total


def fetch_page(client, params, page_no, page_size):
    return parse_page(client.json({**params, "pageNo": page_no, "numOfRows": page_size}),
                      page_no, page_size)


def pages(client, params, *, page_size=100, max_pages=500, first=None,
          sample=False, progress=None):
    if not 1 <= page_size <= 1000 or max_pages < 1:
        raise DataError("Invalid page size or page limit")
    first_rows, total = first if first is not None else fetch_page(client, params, 1, page_size)
    count = (total + page_size - 1) // page_size
    if not sample and count > max_pages:
        raise DataError("Page limit would truncate results; no output saved")
    rows = list(first_rows)
    start = time.monotonic()
    if progress and count:
        progress(1, 1 if sample else count, 0.0)
    if not sample:
        for page_no in range(2, count + 1):
            items, current_total = fetch_page(client, params, page_no, page_size)
            if current_total != total:
                raise DataError("Provider total changed during collection")
            rows.extend(items)
            if progress:
                progress(page_no, count, (time.monotonic() - start) * (count - page_no) / (page_no - 1))
        if len(rows) != total:
            raise DataError("Result count does not match provider total")
    if total:
        check_rows, check_total = fetch_page(client, params, 1, page_size)
        if check_total != total or check_rows != first_rows:
            raise DataError("First page changed during collection")
    return rows, total


def normalize(item, observed_at, scope):
    day = observation_date(item.get("basDt"))
    code = security_code(item.get("srtnCd"))
    isin = isin_code(item.get("isinCd"))
    market = item.get("mrktCtg", item.get("mrktCls"))
    if not isinstance(market, str) or not market.strip():
        raise DataError("Missing market classification")
    if "mrktCtg" in item and "mrktCls" in item and item["mrktCtg"] != item["mrktCls"]:
        raise DataError("Conflicting market classification")
    name = item.get("itmsNm")
    if not isinstance(name, str) or not name.strip():
        raise DataError("Missing security name")
    row = {
        "date": day.isoformat(), "code": code, "isin": isin,
        "name": name, "market": market, "adjusted_close": None,
        "source": SOURCE, "price_basis": "krx_regular_session_unadjusted",
        "volume_value_basis": "krx_all_sessions",
        "adjusted_close_basis": "not_provided", "observed_at": observed_at,
        "universe_scope": scope,
    }
    flags = []
    for column, field in NUMERIC_FIELDS.items():
        value = item.get(field)
        if value is None or value in ("", "-"):
            row[column] = None
            flags.append("missing_" + column)
        else:
            row[column] = integer(value, field)
    o, h, l, c = (row[k] for k in ("open", "high", "low", "close"))
    if all(v is not None for v in (o, h, l, c)):
        if min(o, h, l, c) == 0:
            flags.append("zero_ohlc_unverified")
        elif not (l <= o <= h and l <= c <= h):
            raise DataError("Inconsistent OHLC prices")
    if all(row[k] is not None for k in ("close", "listed_shares", "market_cap")):
        if row["close"] * row["listed_shares"] != row["market_cap"]:
            flags.append("market_cap_share_price_mismatch")
    row["status"] = ";".join(flags) or "ok"
    return row


def normalize_all(items, observed_at, scope):
    rows, keys, identities = [], set(), set()
    for item in items:
        row = normalize(item, observed_at, scope)
        key = (row["date"], row["code"])
        identity = (row["date"], row["isin"])
        if key in keys or identity in identities:
            raise DataError("Duplicate date/security row; pagination not reliable")
        keys.add(key)
        identities.add(identity)
        rows.append(row)
    return sorted(rows, key=lambda row: (row["date"], row["code"]))


def historical(client, code, start, end, *, isin=None, page_size=100,
               max_pages=500, progress=None, now=None):
    code = security_code(code)
    if isin is not None:
        isin = isin_code(isin)
    start, end = date_arg(start), date_arg(end)
    now = now or dt.datetime.now(KST)
    today = now.astimezone(KST).date()
    if start > end or end > today:
        raise DataError("Invalid historical interval (end cannot be future)")
    # Provider docs describe endBasDt as exclusive; request one extra day,
    # then explicitly discard only the possible inclusive-end extra date.
    boundary = end + dt.timedelta(days=1)
    params = {"srtnCd": code, "beginBasDt": start.strftime("%Y%m%d"),
              "endBasDt": boundary.strftime("%Y%m%d")}
    if isin:
        params["isinCd"] = isin
    items, _ = pages(client, params, page_size=page_size, max_pages=max_pages, progress=progress)
    rows = normalize_all(items, now.astimezone(KST).isoformat(timespec="seconds"), "single_security")
    output = []
    for row in rows:
        day = dt.date.fromisoformat(row["date"])
        if row["code"] != code or (isin is not None and row["isin"] != isin):
            raise DataError("API returned a different security")
        if day < start or day > boundary or day >= today:
            raise DataError("API returned an out-of-range or not-yet-eligible date")
        if day <= end:
            output.append(row)
    if not output:
        raise DataError("No observations in requested interval; no output saved")
    if len({r["isin"] for r in output}) != 1:
        raise DataError("Code maps to multiple ISINs; use --isin and review lifecycle")
    return output


def daily_screen(client, *, date=None, lookback_days=10, page_size=100,
                 max_pages=500, sample_size=None, progress=None, now=None):
    now = now or dt.datetime.now(KST)
    today = now.astimezone(KST).date()
    if not 1 <= lookback_days <= 31:
        raise DataError("Lookback must be 1..31 calendar days")
    if not 1 <= page_size <= 1000 or max_pages < 1:
        raise DataError("Invalid page size or page limit")
    if sample_size is not None and not 1 <= sample_size <= 1000:
        raise DataError("Sample size must be 1..1000")
    size = sample_size if sample_size is not None else page_size
    if date is not None:
        day = date_arg(date)
        if day >= today:
            raise DataError("Daily data is published on a later business day")
        candidates = [day]
    else:
        candidates = [today - dt.timedelta(days=i) for i in range(1, lookback_days + 1)]
    for day in candidates:
        if day < FIRST_DATE:
            break
        params = {"basDt": day.strftime("%Y%m%d")}
        first = fetch_page(client, params, 1, size)
        if first[1] > 0:
            break
    else:
        raise DataError("No observations on requested date or within lookback; no output saved")
    if day < FIRST_DATE or not first[1]:
        raise DataError("No observations in source coverage; no output saved")
    items, total = pages(client, params, page_size=size, max_pages=max_pages,
                         first=first, sample=sample_size is not None, progress=progress)
    scope = "sample" if sample_size is not None else "fsc_krx_stock_api_reported_rows"
    rows = normalize_all(items, now.astimezone(KST).isoformat(timespec="seconds"), scope)
    if not rows or any(row["date"] != day.isoformat() for row in rows):
        raise DataError("Screen contains observations outside selected date")
    return rows, total


def save(rows, output):
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         dir=path.parent, suffix=".tmp", delete=False) as handle:
            tmp = Path(handle.name)
            writer = csv.DictWriter(handle, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
        tmp.replace(path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def add_common_args(parser):
    parser.add_argument("--authorized", action="store_true", help="Confirm authorized use of the API")
    parser.add_argument("--delay", type=float, default=1.0)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--max-requests", type=int, default=300)
    parser.add_argument("--page-size", type=int, default=100)
    parser.add_argument("--max-pages", type=int, default=500)


def make_client(args):
    return KRXClient(authorized=args.authorized, delay=args.delay,
                     timeout=args.timeout, max_requests=args.max_requests)


def print_progress(page, total, eta):
    print(f"[page {page}/{total}] ETA {eta:.1f}s", flush=True)
