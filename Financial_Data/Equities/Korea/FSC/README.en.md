[한국어](README.md) | **English**

# FSC — Korean Equity Prices

Two standalone Python workflows export KRX daily equity data to CSV through the Financial Services Commission (FSC) official Public Data Portal API. **Offline tests are complete; actual API responses and delisted-security coverage remain under review.**

| Script | Scope |
|---|---|
| [daily_screen.py](daily_screen.py) | Daily Screen — API-returned universe for the latest available or specified date |
| [historical.py](historical.py) | Historical — single-security daily observations over a specified date range |

KRX supplies the underlying observations; FSC is the access route, separate from [direct KRX access](../KRX/README.en.md). The workflows do not use KRX web scraping or pykrx. No production database, scheduler, account information or raw data is included.

## Data Coverage

As reviewed on December 27, 2026, KRX statistical screens became accessible without login on December 25, but automated collection and unauthorized copying/distribution are prohibited. The legacy KRX Open API is being consolidated into the Public Data Portal and is scheduled to close in Q1 2027 (check current notices for the precise date). Its advertised 2010-onward coverage is distinct from the FSC API below.

| Item | FSC stock price API |
|---|---|
| API product | [Public Data Portal 15094808](https://www.data.go.kr/data/15094808/openapi.do) |
| Endpoint | `https://apis.data.go.kr/1160100/GetStockSecuritiesInfoService_V3/getStockPriceInfo_V3` |
| Earliest trading date | 2020-01-02 (earlier requests rejected) |
| Price | Unadjusted regular-session OHLC, KRW |
| Volume / trading value | All KRX transactions, shares / KRW (excludes NXT) |
| Market cap / listed shares | Reported observation-date values; missing values not imputed |
| Adjusted close | Not provided; blank with `not_provided` basis |
| Publication | Updated after 13:00 on the next business day; not same-day data |
| Universe | Stock-price rows returned by the API; complete delisting, suspension and recent listing coverage unverified |

Historical capitalization is not reconstructed using current shares. Prices and activity have different session definitions. Unadjusted prices are not adjusted or total-return values. Earlier research used date-specific security snapshots and delisting records; this API alone has not been established as sufficient for a survivorship-bias-free historical universe.

## Setup and Usage

Python 3.10+ (offline-tested on 3.12), standard library only. Apply for access to this API product and set your authorized personal key in the local `DATA_GO_KR_API_KEY` environment variable. For example, in PowerShell:

```powershell
$env:DATA_GO_KR_API_KEY = "YOUR_KEY"
```

Replace the placeholder privately; never commit or share your key. The scripts do not load .env files automatically. The `--authorized` switch is an acknowledgment of permission, not a grant. Check the applicable product license, request allowances and third-party rights; do not redistribute raw observations without permission. Keep local CSV outputs outside the repository.

### 1. Daily Screen — API-returned universe

First try a small, authorized sample:

```bash
python daily_screen.py sample.csv --sample-size 3 --authorized
```

Full provider-reported snapshot:

```bash
python daily_screen.py daily_screen.csv --authorized
```

An explicit observation date is also supported (example date availability has not been live-tested):

```bash
python daily_screen.py daily_screen.csv --date 2026-12-24 --authorized
```

By default, the script checks up to ten calendar days backwards, excluding today in KST, and selects the first successful nonempty day. It requests all stock-price pages for that one date without using a present-day security master. An explicit date never silently falls back. The selected date is the **latest discovered available API date**, not an independent certification of the last exchange session or full KRX universe. Verify holidays, delays and missing securities against independent calendars and security records. `--sample-size` requests only a first-page sample and labels it accordingly.

### 2. Historical — individual security

```bash
python historical.py 005930 2020-01-02 2025-12-31 samsung_history.csv --authorized
```

Both bounds are inclusive. The request filters on date and security code. Historical identity and code reuse require lifecycle checks; a code mapping to multiple ISINs fails. If known, supply a specific ISIN using `--isin`. Only received observation dates are retained; missing sessions or delisting returns are not fabricated.

## CSV Output and Data Validation

| Field | Definition |
|---|---|
| `date`, `code`, `isin`, `name`, `market` | Reference date and security identifiers, name, market |
| `open`, `high`, `low`, `close` | Unadjusted regular-session API prices |
| `volume`, `trading_value` | All KRX transactions |
| `market_cap`, `listed_shares` | Reported values on the observation date |
| `adjusted_close` | Blank, not substituted with original close |
| `source`, `price_basis`, `volume_value_basis`, `adjusted_close_basis` | Source and basis metadata |
| `observed_at`, `universe_scope`, `status` | KST run-start timestamp, scope and row flags |

Integer fields retain exact KRW/share units. Read security codes as strings to preserve leading zeros. Missing fields remain blank; zero OHLC and capitalization/share/close discrepancies are flagged for review. Inconsistent OHLC, invalid codes/dates, duplicate keys, page-count discrepancies, and changes detected by re-fetching the first page fail collection. Actual V3 response structure including the candidate capitalization/share fields (`mrktTotAmt`, `lstgStCnt`) and correctness remain unverified until a live response is checked.

Common options: `--page-size` (default 100), `--max-pages`, `--max-requests`, `--delay` (minimum one second), `--timeout`. Verify the provider's actual page limit and your account's request allowance. Page progress and ETA are printed. The client stops on denial, throttling or errors without retries or access-route fallback. Atomic CSV output preserves an existing file on failure. Rechecking the first page cannot guarantee that all provider pages remained unchanged.

| Exit code | Meaning |
|---|---|
| 0 | Provider counts and expected fields passed; not a certification of coverage, accuracy or adjusted-price data |
| 1 | Data/request error or empty results; existing CSV not replaced |
| 2 | Flagged rows or an explicit sample saved; review required |

## Offline Validation

```bash
python -m unittest discover -s tests -v
```

25 offline tests passed using synthetic responses and mocked network operations, covering pagination reconciliation, dates and security identity, duplicates, empty responses, exact capitalization integers, secret encoding/redaction, request budget and atomic CSV output. **No live authorized request, delisted-security availability, actual response schema or full-market reconciliation has been verified.** Start with a permitted small sample and compare daily observations with an independent source.

## References

- [FSC stock-price API documentation](https://www.data.go.kr/data/15094808/openapi.do) · [English API endpoint documentation](https://www.data.go.kr/en/data/15094808/openapi.do)
- [KRX Data Marketplace](https://data.krx.co.kr/) · [Legacy KRX Open API notices](https://openapi.krx.co.kr/)
- [KRX web terms](https://data.krx.co.kr/contents/MDC/INFO/informationController/MDCINFO003.cmd) · [Legacy Open API catalog](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd)

[Back to Korean Equities](../README.en.md)
