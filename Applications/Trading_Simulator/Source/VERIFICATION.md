# Release candidate 0.2.0-rc.12

**GLOBAL_LIVE_ENGINE_PASS / DESKTOP_PENDING.** Removed the fixed country allowlist for Yahoo equities and ETFs. Provider identity and daily price validation remain mandatory. Unmapped exchanges use provider-observed dates with explicit missing-session limitations; universal coverage is not guaranteed. New exchange fees are illustrative and adjustable.

- Reconstructed the earlier rc.12 candidate from rc.11 and the recorded implementation changes after loss of the execution workspace. Repeated the automated and actual-data checks on the restored source.
- Actual 2024 dataset: VOD.L, 0700.HK, BHP.AX, SHOP.TO, AIR.PA, RELIANCE.NS, 2330.TW, VALE3.SA, SIE.DE, AAPL, 005930.KS, 7203.T, SPY, VUSA.L. All 14 passed, including London-listed ETF VUSA.L. Thirteen used reference calendars; RELIANCE.NS used observed dates. Search for Vodafone returned international listings.
- All 14 individual accounting, indicators and 54 shared portfolio advances (the full reported common window) passed. A newly generated rc.11 six-instrument Yahoo snapshot also passed 129 shared advances on rc.12. Actual prices and coverage reports remain local.
- Python: 26 core tests passed, one optional browser smoke skipped. JavaScript: 16 regression groups passed. Independent indicator comparisons: 13 passed. Public repository additionally retains three CSV-converter tests.
- Windows GUI, launcher and browser acceptance remain pending; this is not empirical price accuracy or actual trade execution verification.

---

# Release candidate 0.2.0-rc.11 · 2026-12-27

**LIVE_SEARCH_AND_ENGINE_PASS / DESKTOP_PENDING.** Based on rc.10. Added explicit company/ETF name search, selectable result table, exact identity preview and confirmation, and bounded date picker. Engine, replay UI, stored format and prior DB removal unchanged. No automatic search, external uploads or raw data included.

| Verification | Result |
| --- | --- |
| Actual yfinance 1.9.0 search | Apple -> AAPL, Samsung Electronics -> 005930.KS and 005935.KS (distinct share classes), Toyota -> 7203.T (also US listings), SPY -> SPY. Unsupported result types/exchanges filtered. |
| Native language search | 삼성전자, 에코프로비엠 and トヨタ自動車 returned no results, including fuzzy Search/Lookup diagnostic attempts. Do not promise Korean/Japanese language coverage; use English name or exact symbol. |
| Actual identity preview + confirmed data generation, 2024 full year | AAPL, 005930.KS, 7203.T, 247540.KQ, SPY, 1306.T: exact metadata confirmed and unchanged on fetch. 1,482 returned bars, 1,417 retained; all six READY. |
| Node test_live_snapshot.js on actual 6-symbol .dune | PASS, each individual accounting/indicators, 129-step shared portfolio window. |
| Final code retest (2024 Jan–Jun) | Samsung Electronics search, three exact previews, 365 retained bars, confirmed build and 60-step portfolio PASS. |
| Python unittest test_yahoo_lookup test_yahoo_dates test_yahoo test_export test_release | 25 PASS, 1 optional browser test skipped by default. Includes permissions, query contract, deduplication/exchange filters, share-class display, exact metadata mismatch, confirmation drift and no partial file, date bounds, leap years, year navigation, impossible interval/reference calendar rejection before fetch, package integrity. |
| node test.js; python test_reference.py | 15 regression suites / 13 independent indicator comparisons PASS. |
| Python syntax / package CRC / exact bytes / extracted builder & GUI imports | PASS (14 expected archive members). |
| Tk GUI visual/click smoke, Windows browser | BLOCKED: no DISPLAY or Xvfb; Chromium binary absent as in rc.10. Windows date picker rendering/interaction remains unverified. |

Actual search and metadata requests were user-directed. Search filters cannot guarantee completeness; no permission from Yahoo for general redistribution or automated access is implied. The previous direct CLI remains compatible; GUI adds explicit review. Retained windows may be shorter than requested. Actual provider data and reports were kept local.

Public package recheck: 28 Python tests passed (including the three retained offline CSV converter tests), one optional browser smoke skipped; all 15 Node regression suites and 13 independent indicator comparisons passed. Both prior local actual-data snapshots were rechecked (129 and 60 shared steps); no new provider requests. At that recheck, the public ZIP differed from the internal archive only in documentation; all executable members matched.

---

# Release candidate 0.2.0-rc.10 · 2026-12-27

**LIVE_DATA_ENGINE_PASS / DESKTOP_PENDING.** Based on rc.9. The earlier database-dependent preparation route was removed; the portable snapshot serialiser remains. Existing legacy snapshot import and session/engine/UI code are unchanged. No external databases or credentials are needed for current dataset generation.

## Actual yfinance verification

Python 3.12.16, yfinance 1.9.0, exchange_calendars 4.11.3, pandas 2.3.3, Node 24.24.0, isolated Linux environment. Direct builder retrieval with the pinned provider library produced two local .dune snapshots. No prices or source extracts included in Git or ZIP. Counts are observed in these runs, not guarantees of coverage or accuracy.

| Ticker | Requested interval | Returned rows | Retained rows | Retained interval | Ignored non-session rows | Internal missing/invalid |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| AAPL | 2010–2024 | 3774 | 3774 | 2010-01-04–2024-12-31 | 0 | 0 |
| 005930.KS | 2010–2024 | 3694 | 1913 | 2010-01-04–2017-09-21 | 1 | 22 |
| 7203.T | 2010–2024 | 3691 | 2071 | 2016-07-12–2024-12-30 | 22 | 4 |
| 247540.KQ | 2024 | 244 | 234 | 2024-01-16–2024-12-30 | 0 | 1 |
| SPY | 2024 | 252 | 252 | 2024-01-02–2024-12-31 | 0 | 0 |
| BRK-B | 2024 | 252 | 252 | 2024-01-02–2024-12-31 | 0 | 0 |
| 1306.T | 2024 | 245 | 245 | 2024-01-04–2024-12-30 | 0 | 0 |

Full calendar year endpoints (Jan 1–Dec 31 inclusive). Total 12,152 returned rows; 8,741 retained. Missing/invalid includes invalid expected-session volume/OHLC, not necessarily confirmed source omissions. No interpolation; no false claim of complete 2010–2024 coverage for KR/JP. Common playable windows: 247 and 185 union-calendar advances after warm-up respectively. Exact source prices were not independently reconciled. Local reports retain per-symbol dates and every run range.

Rc.9 rejected all live metadata because HistoryMetadata implements Mapping, not dict. Rc.10 reads only the required mapping keys and retains strict identity/currency/timezone/type checks. It also ignores only non-reference dates with exactly zero volume and zero corporate actions; 23 such rows observed. Expected-session missing/invalid bars still break runs; nonzero/uncertain non-session rows fail closed. The pinned library currently emits a deprecation warning for raise_errors, but calls succeeded; a future upgrade requires retest.

| Test | Result |
| --- | --- |
| python -m unittest -v test_yahoo test_export test_release | 14 PASS, 1 optional browser test skipped |
| node test.js | 15 suites PASS |
| python test_reference.py | 13 indicator comparisons PASS |
| node test_live_snapshot.js <local snapshot> 247 / 185 | Both PASS; 7 instruments individually: actual snapshot shape, virtual pricing, buy/advance/sell, FIFO P/L against arithmetic, B&H, D/W/M studies; both mixed portfolios through full reported common length. |
| SMOKE=1 python -m unittest -v test_release.LocalPackage.test_portable | BLOCKED: /usr/bin/chromium wrapper cannot find /usr/lib/chromium/chromium (exit 127). |
| ZIP CRC, SHA-256, exact member bytes, extracted CLI help | PASS (12 members; code/docs only). |

Windows Tkinter/Edge, file-origin persistence and DPI/clipboard are not verified. First installation and collection require internet; replay is offline. Data access remains subject to provider terms; no legal approval or redistribution is claimed.
