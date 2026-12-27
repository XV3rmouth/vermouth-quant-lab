[한국어](README.md) | **English**

# KIS — Korean Equities

**Status: Arthur development in progress; standalone example offline-tested, live API validation pending.**

The official KIS API is used in two distinct scopes.

| Scope | Content |
|---|---|
| Standalone public example | Single-security historical backfill and daily updates (prices, volume, trading value), local SQLite |
| Arthur Phase 1 | Development specification covering full-market daily collection and additional fields such as historical capitalization |

## Arthur Phase 1 — Stock Data Collection Specification

The [Phase 1 Stock Data Coverage & Collection Specification](PHASE_1_STOCK_DATA_COVERAGE.md) records the broader Arthur research pipeline's eleven Daily/Historical data groups, KIS API/TR and field mapping, current implementation versus collection targets, priority historical reconstruction gaps, KRX supplementation, PIT and delisted-security validation, and deferred dividends. It is a development specification dated December 23, 2026, not evidence of live collection or production acceptance. The standalone public example below focuses on prices; it does not include full-market or capitalization collection.

## Data Coverage and Research Experience

The official brokerage API supports domestic daily and intraday price queries. The [domestic historical chart example](https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_stock/inquire_daily_itemchartprice/inquire_daily_itemchartprice.py) documents original and adjusted prices and a maximum of 100 observations per request for both real and demo environments. Those parameters apply to this endpoint only.

Prior research found KIS useful for Korean small-cap coverage and historical price collection. Historical universe reconstruction combined KIS with KRX delisting information; KIS alone was not established as sufficient to eliminate survivorship bias. Adjustment factors, cash dividends, delisting returns, session-specific coverage and earliest available dates require separate validation.

## Standalone Example

This standalone implementation adapts the request parameters, price field mapping and separate adjustment handling used in earlier research. It does not depend on an operational trading system or database.

- [collection.py](collection.py): read-only domestic chart GET, response validation, price normalization and windowed collection.
- [backfill.py](backfill.py): a user-selected historical date range.
- [daily_update.py](daily_update.py): an explicit eligible trading date in KST.
- [schema.sql](schema.sql): a local SQLite store with a primary key by environment, market, security, date and price basis.
- [Synthetic tests](tests/test_collection.py): no network or credentials required.

Only the KRX market code `J` and six-digit stock codes are implemented. The other market/securities in the official API are outside this example. Dates are split into non-overlapping windows of up to 90 calendar days, below the chart endpoint's documented maximum. There is no assertion that all sessions or the entire historical universe are available.

## Setup and Historical Backfill

Use Python 3.10+; no third-party Python dependencies are needed. Obtain a valid access token for your authorized KIS environment using the official authentication examples. Set `KIS_APP_KEY`, `KIS_APP_SECRET` and `KIS_ACCESS_TOKEN` **locally**, outside version control. Token creation and renewal are deliberately separate from this price collector. The script does not place orders.

From this directory, first run the offline tests:

```bash
python -m unittest discover -s tests -v
```

After checking the provider's data-use terms and your account's access permissions, use a fresh local database **outside the repository**. For example, from an environment configured for the KIS demo service:

```bash
python backfill.py --db local_prices.sqlite --symbol 005930 --environment demo --basis original --start 2020-01-01 --end 2020-12-31 --execute
```

This is an example of an authorized user-run request, not a tested statement about demo availability for those dates. Use `--environment real` only with credentials for that service and when you have explicitly authorized real-service **market-data reads**. The script never calls any order endpoint.

The client starts at most one request per second within a process by default. Set `--interval-seconds` to a greater interval if required by your entitlement or when coordinating with other requests. It does not attempt to bypass restrictions, share keys, follow redirects or automatically retry after errors or throttling. On authentication failure, renew the token through the official process before manually restarting.

For adjusted prices, use a separate call with `--basis adjusted`. Provider-returned prices and trading volume/value are stored as returned for the chosen basis; the adjusted series is not a verified total-return series and its volume/value definition must not be assumed equivalent to the original series.

## Daily Update

Schedule only after the selected market session's finalized data is available, using the actual eligible trading date:

```bash
python daily_update.py --db local_prices.sqlite --symbol 005930 --environment demo --basis original --date 2020-01-02 --execute
```

The example requires that the requested date be eligible for the security. A missing row is reported as missing, not as a successful holiday or a valid zero return. The script does not schedule tasks, issue tokens, or decide the exchange calendar automatically.

## Storage and Data Validation

Prices and trading values are validated as finite nonnegative decimal text (prices must be positive), preserving decimal precision in SQLite; volume is an integer. Convert text explicitly to the appropriate numeric representation for analysis. Rows with invalid prices, unknown dates or inconsistent OHLC fail validation; zero-volume days with valid prices can be stored. Suspended securities and zero-OHLC records need separate status handling.

Identical observations are no-ops. A conflicting observation fails and rolls back the current window; earlier committed windows remain available. Re-run the same range safely after resolving errors. Corrections or changes in adjusted-price history require a separately versioned store and reconciliation rather than silent overwrites.

Provide `--expected-sessions path/to/sessions.txt` for backfill to compare observations with an independently validated, symbol-eligible calendar containing one ISO date per line within the requested range:

- `MATCHED_EXPECTED_SESSIONS`: the observed dates match the **supplied** eligible calendar, not an independent certification of data correctness.
- `MISSING_EXPECTED_SESSIONS`: valid received rows are saved, but specified dates are missing.
- `COVERAGE_UNKNOWN` / `EMPTY_UNVERIFIED`: no independent calendar is available.
- An unexpected date relative to the supplied calendar fails the window.

Per-window reports print JSON with inserted and unchanged row counts and coverage status. Exit code 0 means the workflow encountered no known failure; it does not certify coverage without a validated calendar. Exit code 2 reports a missing expected session or empty unverified response; exit code 1 reports an error. Failure handling may leave earlier committed windows in place.

The public implementation was tested with synthetic inputs and mocked HTTPS only. No new live API coverage, provider output correctness, account limits, production SQL compatibility or actual desktop operation was verified. No raw dataset, real credentials or operational configuration is supplied.

## References

- [KIS developer portal](https://apiportal.koreainvestment.com/intro)
- [Official Python examples and authentication setup](https://github.com/koreainvestment/open-trading-api)
- [Official domestic daily chart example](https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_stock/inquire_daily_itemchartprice/inquire_daily_itemchartprice.py)

[Back to Korean Equities](../README.en.md)
