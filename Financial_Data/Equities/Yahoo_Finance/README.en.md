[한국어](README.md) | **English**

# Yahoo Finance — yfinance (Korean, US and Japanese Equities)

> [!WARNING]
> **Research Reference Implementation — no established automated-collection authorization; not an operational data source.**
> yfinance is an independent open-source library, not an official program developed or endorsed by Yahoo. Yahoo's Terms of Service restrict automated access and collection without express prior permission. Publishing this code or licensing the library does not grant rights to access, store, process or redistribute market data. Personal or non-commercial research is not automatically exempt. Do not make network requests or use the data before securing the applicable separate permission.

> [!IMPORTANT]
> **Individual US and Japanese equity history is implemented, but daily prices and universe screens may differ from actual exchange data and listings.** The same limitation applies to Korea. Complete market coverage, final regular-session prices, volume, adjusted prices, trading dates, new listings and delisted securities have not been live-validated. Official US and Japanese sources are researched separately.

## Usage restrictions and sources (reviewed 2026-12-27)

- [Yahoo Terms of Service](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html): restricts automated data access and collection for any purpose without express prior permission.
- [yfinance project](https://github.com/ranaroussi/yfinance): independent, unaffiliated tool intended for research and education, with a personal-use notice for Yahoo data. Library licensing and data rights held by Yahoo and content providers are separate.
- [Yahoo Finance Screener](https://finance.yahoo.com/research-hub/screener/equity/), [yfinance EquityQuery](https://ranaroussi.github.io/yfinance/reference/api/yfinance.EquityQuery.html), [screen](https://ranaroussi.github.io/yfinance/reference/api/yfinance.screen.html), [PriceHistory](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html): evidence of documented functionality, not of permission or accuracy.

The implementation is intended for research, design review and synthetic offline testing. No live command is provided for users without separate applicable permission. The `--authorized` flag is an operator's assertion that permission (including request volume) has already been established; it neither verifies nor grants permission. No raw data, private configuration, trading accounts, databases or operational schedulers are included.

## 1. Historical — a single equity over a date range

`historical.py` accepts a region (`kr`, `us`, `jp`), exact Yahoo symbol, inclusive start/end dates and a local CSV path. Example symbols: `005930.KS`, `000660.KQ`, `AAPL`, `7203.T`. Region determines the local date cutoff; users must verify that it matches the security's actual exchange.

The adapter reuses Noah's Yahoo price normalization and requests `auto_adjust=False`, `prepost=False`, `repair=False`, and `actions=False`, keeping provider-reported OHLCV and Adj Close separately. **Even with auto-adjust disabled, Yahoo Close/OHLC may incorporate split adjustments; they are not necessarily original exchange prices.** Adj Close is the provider's split/distribution-adjusted series; original exchange prices, point-in-time adjustment history and accuracy around corporate actions require independent verification.

Historical market capitalization and actual trading value are not supplied. Neither current shares multiplied by historical price nor close multiplied by volume is used as a substitute. Provider-local daily date labels are retained. Only dates returned within the requested range are output; missing exchange sessions are not independently identified.

## 2. Daily Screen — recent trading-date candidate by region

`daily_screen.py` accepts a region and a local CSV path. It enumerates the regional equity results from `EquityQuery` in pages of at most 250, checking the reported total, duplicates and incomplete or changing pages. The provider's region, exchanges, instrument classifications, symbols and listing status may differ from official market definitions. In particular, this does not claim complete US or Japanese exchange coverage.

The latest valid benchmark close date is a date candidate (KOSPI and KOSDAQ must agree for Korea; S&P 500 for the US; Nikkei 225 for Japan). Current-day bars are excluded before 20:00 local time. Stale benchmark dates (more than seven days old) and disagreement are rejected, and the anchor is checked again before saving. This is a conservative provider-based heuristic, not an official exchange calendar or proof of final regular-session prices.

All price observations must match the same selected date. Missing bars or adjusted closes remain missing with status flags; stale prices or after-hours quotes are not substituted. Market cap is **the provider's screener snapshot at retrieval**, not historical or end-of-day market cap for the bar date. Observation time is separate from any reported regular-market quote time. `--sample-size` limits individual price lookups, not universe enumeration, and the output is labeled as a sample.

### CSV fields

| Field | Meaning |
|---|---|
| `date`, `ticker`, `region` | Bar date, Yahoo symbol, requested region |
| `open`, `high`, `low`, `close`, `volume` | Yahoo daily bars, not certified actual exchange or regular-session data |
| `adjusted_close` | Provider Adj Close, missing if unavailable |
| `price_basis`, `adjusted_close_basis` | Explicit price and adjustment definitions |
| `exchange`, `name` | Screener-reported exchange and name (screen only) |
| `market_cap`, `currency` | Provider current integer cap and reported currency, missing if unavailable (screen only) |
| `market_cap_basis`, `market_cap_snapshot_at`, `quote_time_utc` | Snapshot basis, observation time and reported quote time (screen only; separate concepts) |
| `status`, `universe_scope` | Expected-field status and screen scope; `ok` does not certify accuracy |

Exit 0 means expected fields were received and saved; 1 means failure without replacing an existing CSV; 2 means saved incomplete observations or an explicit sample (command-line errors such as a missing permission flag also return 2 without collection). Calls are sequential with at least one second between library calls, bounded screen pages and library calls, and atomic output. The adapter does not bypass access restrictions or retry rejected calls. The `--timeout` option applies to price lookups; the screener does not expose this option. Actual underlying HTTP behavior and request count depend on yfinance and are not the same as library-call counts. Full screens can require substantial request volume even in an authorized environment.

## Coverage and validation

### Korean Market — Security Count Comparison (2026-12-27)

| Universe | Securities |
|---|---:|
| Yahoo Finance South Korea screener (public display) | 2,668 |
| [KRX previous-business-day listing overview](https://data.krx.co.kr/contents/MDC/EASY/visualController/MDCEASY201.cmd) — KOSPI | 934 |
| KRX — KOSDAQ | 1,841 |
| KRX — KOSPI and KOSDAQ combined | 2,775 |
| KRX — KONEX (separate) | 108 |

The raw count ratio is 96.14%. Market definitions, security identifiers and dates were not reconciled, and the Yahoo count was not obtained by running yfinance. **This is not an estimate of collection coverage.** See the [Korean equity source comparison](../Korea/README.en.md) for source-specific capabilities.

### Common Validation Limitations

- US and Japanese total-universe and price coverage were not audited. Accessible daily securities and prices may differ from the real exchange.
- A current screener is not a historical point-in-time universe. Delisted history and complete coverage remain unverified; survivorship bias is not eliminated.
- **Offline validation used only mock library responses and synthetic bars.** All 19 offline tests passed. Actual installed-yfinance integration, live Yahoo quote requests and full-market screens were not tested.

Python 3.10+ recommended (offline tests run on Python 3.12 and pandas 2.2.3). From this folder:
```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```
Tests do not contact Yahoo. Installing dependencies does not confer permission to collect data.

[Equities](../README.en.md) · [Korea](../Korea/README.en.md) · [United States](../US/README.en.md) · [Japan](../Japan/README.en.md)
