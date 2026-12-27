[한국어](README.md) | **English**

# Naver Finance — Korean Equities

> [!WARNING]
> **Research Reference Implementation — no automated-collection authorization established; not an operational collection source.**
> Npay Securities states that processing its data for use in personal programs or websites beyond directly viewing its service is prohibited. Publication of source code does not grant permission to automate collection, store, process, or redistribute the data. Do not execute the network collectors before establishing separate applicable permission. Non-commercial personal research is not automatically exempt.

Two existing Python scripts are preserved as research references.

| Script | Scope | Market capitalization |
|---|---|---|
| [daily_screen.py](daily_screen.py) | Daily Screen — provider-listed individual equities for the latest trading date | Current KOSPI/KOSDAQ list; date reconciliation required |
| [historical.py](historical.py) | Historical — individual-security daily bars over a specified range | Not implemented |

Both scripts implement collection of provider-reported OHLCV, trading value and adjusted close. They reuse the existing chart parser and daily-price pagination and reconciliation approach. Full-market coverage, actual responses and adjustment accuracy remain under review. No trading system, database, scheduler, personal configuration, credentials or raw observations are included.

## Usage Restrictions and Official References (reviewed December 27, 2026)

- [Npay Securities help center — availability of securities-information APIs (Korean)](https://help.pay.naver.com/faq/content.help?faqId=17106): the service uses data under paid arrangements with content providers and prohibits redistribution to third parties and processing for use in personal programs or websites beyond direct viewing.
- [Naver terms of service](https://policy.naver.com/policy/service.html) and [service access and usage disclaimer](https://policy.naver.com/policy/disclaimer.html): review restrictions on unauthorized automation contrary to the purpose of the service, excessive traffic, and circumvention of access controls.
- Direct retrieval of the general crawler rules on the review date found `User-agent: *`, `Disallow: /` on all five relevant hosts: [legacy finance](https://finance.naver.com/robots.txt), [Npay Securities](https://stock.naver.com/robots.txt), [mobile securities](https://m.stock.naver.com/robots.txt), [legacy chart](https://fchart.stock.naver.com/robots.txt), and [finance web interface](https://api.finance.naver.com/robots.txt). These rules indicate access policy; they are not in themselves a legal determination or proof that all requests are technically blocked.

**The code is retained for research and design review, synthetic-data tests, and offline processing of lawfully obtained snapshots within their applicable usage rights.** Live automated collection and use of the resulting data require separate applicable permission from Naver and relevant content providers, and verification of the permitted scope. No live execution instructions are provided for users without that permission. For an official API route, consider [FSC](../FSC/README.en.md) or [KIS](../KIS/README.en.md) subject to their respective terms.

## Offline Tests

Python 3.10+ (tested offline with 3.12). From this directory:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The network entry points use **unofficial web-service interfaces, not a documented public market-data API**. The existing `--authorized` execution gate is retained. This flag is only an acknowledgment by an operator who has separately established permission; it neither verifies nor grants rights. A disclaimer, low request frequency, or a successful HTTP response is not authorization. There is no login simulation, access-control bypass, proxy rotation, browser impersonation, parallel request burst, or retry on access denial or throttling. The implementation uses sequential requests at least one second apart.

## 1. Historical — individual security

`historical.py` (research reference; live execution is not recommended).

Input dates are inclusive, and security codes retain their leading zeros. Output is sorted by date. Columns include raw reported OHLCV, transaction value in KRW, regular-session close, the separate Naver final close, and the legacy adjusted close. Historical market capitalization is **intentionally excluded**: Naver's current market capitalization cannot be projected backward using today's share count.

The collector follows date-descending pages with the reported count and checks for duplicate dates, unstable page order, and page-limit truncation. It joins the independent legacy chart by exact date and code, retains source-only dates and marks missing fields rather than inventing prices. A requested start before the available source history may return a shorter series; no exchange-calendar coverage guarantee is implied. Today's returned bar is rejected before 20:15 KST.

## 2. Daily Screen — latest provider trading date

`daily_screen.py` (research reference; live execution is not recommended). The code retains sample and full provider-listed individual-stock processing branches.

The script requires matching, closed KOSPI and KOSDAQ index dates; if the date is today it must be at least 20:15 KST. It enumerates Naver's individual-stock listing, checks the reported total and rejects duplicate pages. It joins Naver's current KOSPI/KOSDAQ market-cap listing and fetches the requested date for each security, including the independent adjusted chart. Before writing, it rechecks the market anchor to avoid mixing trading dates. This is a market snapshot, not a historical universe. A full run can take hours at the conservative interval; progress and ETA are printed. Do not run a full scan unless you have permission for that volume of requests.

All enumerated securities remain in the output even if they have no same-date observation or capitalization. The individual-stock endpoint is used rather than the ETF/ETN list. Its complete exchange coverage, including KONEX, suspended securities, preferred shares and recently listed securities, has not been independently established. The market-cap lookup only covers KOSPI and KOSDAQ; other listed securities are retained with missing capitalization and a status. This is **not a claim of an exhaustive KRX universe**. A sample is labeled and never reported as a complete screen.

### CSV Fields and Price Definitions

| Field | Basis |
|---|---|
| `date`, `code` | Korean trading date and Naver domestic security code |
| `open`, `high`, `low`, `volume`, `trading_value` | Reported by the daily-price interface; turnover is the raw numeric field, not an estimate from price × volume |
| `close` | `regularMarketClosingPrice`, the separately reported regular-market close |
| `final_close` | `closingPrice`, Naver's final close, potentially including after-market trades |
| `adjusted_close` | Legacy chart close, as returned; split adjustment has prior evidence, and dividend-total-return adjustment is unverified |
| `price_basis`, `adjusted_close_basis` | Explicit source/price-basis labels; adjusted close is not represented as an adjusted regular-session close |
| `market_cap` (screen only) | Raw KRW market capitalization from `marketValueRaw`; current snapshot, never multiplied from current shares and past price |
| `market_cap_basis`, `market_cap_snapshot_at` | Matching regular/final quote basis, whether quote date was reported, and KST snapshot time; absent dates rely on the closed market anchor and exact quote match |
| `status` | `ok` means expected fields were received, not certified accuracy. Non-ok rows identify missing or inconsistent values. |
| `universe_scope` (screen only) | Provider individual-stock listing or explicit sample |

The earlier corporate-action comparison established that the legacy chart adjusts for splits and that its recent close could match Naver's final (rather than regular) close. It did **not** establish total-return adjustment, PIT revision history, or regular-session-only OHLCV. A prior cross-source check also identified occasional high-price differences. These columns are not certified exchange-regular-session bars and should remain distinct from KRX/KIS data. A same-day legacy/final-close discrepancy is flagged in the daily screen. Missing regular-market close is never replaced with the final close, and market caps with mismatched/stale quotes are not filled.

The market list's reported date, when present, must match the selected date. Otherwise a close-price match is a weaker snapshot association, not independent proof of date or official regular-session capitalization. Market caps are retained as exact integer KRW values; rounded human-readable amounts are not treated as exact. Use an independently verified exchange data source when exact PIT capitalization, calendar coverage or historical market membership is required.

### Exit Codes and Controls

| Code | Meaning |
|---|---|
| 0 | Collection finished and expected fields were present; provider coverage and definitions remain uncertified |
| 1 | Provider failure, invalid structure, unstable pagination, request budget or date-anchor failure; no replacement CSV written |
| 2 | CSV saved with missing/inconsistent rows, or an explicitly requested sample |

Both entry points permit `--delay` (minimum 1 second), `--timeout`, `--max-requests`, and explicit `--chart legacy|finance` source selection. The legacy chart is the default inherited interface; the alternative is available as a separate candidate and is never silently substituted after a failure. The historical command also accepts `--max-pages`. Outputs are written atomically; a failed run does not replace an existing output. Inspect the status column and exit code before using any result.

## Existing Offline Parsers

The original commands remain available without network calls for lawfully obtained snapshots whose applicable rights also permit offline processing. Synthetic data may also be used for research and testing:

```bash
python backfill.py chart.txt 005930 2020-01-01 2025-12-31 chart_prices.csv
python daily_update.py daily.html 005930 daily_prices.csv
```

These legacy scripts retain their original OHLCV-only schema; their independent output series should not be mixed without adjustment/session reconciliation.

## Validation Status and Limitations

- Offline synthetic tests cover both legacy parsers, exact integer fields, page overlap/count/limit, source-only dates, missing fields, capitalization/date/quote matching, market-anchor rollover, request authorization and denial, and atomic CSV output.
- The daily-price paging schema, regular-vs-final close distinction and split-adjustment behavior draw on prior research. The individual-stock and capitalization listing adapters use publicly described web-response contracts; **live API responses and full-market execution have not been verified**. On December 27, 2026, direct viewing of the public service confirmed differences between regular-session and final closes and between KRX-only and combined KRX+NXT trading coverage; all 22 existing offline tests passed. Public-screen inspection is neither authorization nor live API validation. No live market collection or external data redistribution was performed for this documentation change.
- Survivorship bias remains a major limitation: historical use of currently listed companies cannot reconstruct a historical market universe or recover unavailable delisted securities.
- Web response contracts can change without notice. Do not retry a denied or rate-limited request via another endpoint or identity.

References: [Naver Finance](https://stock.naver.com/), [public description of domestic web-service endpoints](https://github.com/dd3ok/naverstock-api-skill/blob/main/references/api-domestic.md), [public report on marketValueRaw units](https://github.com/Haweee47/custom-stock-analyst/blob/main/CLAUDE.md). These community descriptions are not official authorization or a guarantee of correctness.

[Back to Korean Equities](../README.en.md)
