[한국어](README.md) | **English**

# Trading Simulator

Practice discretionary trading against historical daily charts, without a broker connection or trade recommendations. Trading Simulator is the public name of Project Dune; the internal Dune filenames, launchers and local storage paths remain unchanged.

**0.2.0-rc.11 — release candidate; Windows desktop acceptance pending.** Source code and the portable package include no actual market prices. [Design](DESIGN.md) · [Verification and limitations](VERIFICATION.md)

## Getting started on Windows

1. Download [Dune-Windows.zip](Dune-Windows.zip) and check its [SHA-256](Dune-Windows.zip.sha256). Extract the Dune folder to a fixed location.
2. Run **Yahoo-Dataset.cmd** with Python 3.12 (3.11+) and Tkinter installed. The first run installs pinned dependencies into a dedicated virtual environment (yfinance 1.9.0, exchange_calendars 4.11.3, pandas 2.3.3). Internet access is needed for installation and collection only.
3. If you are authorized to access the data, search by company or ETF name (English recommended) or enter the exact ticker. Select the intended listing and add it to the list. Examples: 005930.KS, AAPL, 7203.T. Supported markets are KR, US and JP, with stocks and supported ETFs. Select dates using the calendar or YYYY-MM-DD (inclusive, 2010-01-01 to the previous UTC day).
4. Select **Review & build**, check the exact ticker, identity, exchange, type, currency and date range, then **Confirm & build**. The builder rejects identity changes, invalid inputs and failed instruments; up to 50 tickers and at least 62 continuous valid bars per instrument are required. No partial snapshot is published on failure. Check coverage.report.json for retained ranges and excluded rows.
5. Use Open Folder to find the generated .dune file. Run **Dune.cmd** or open the packaged index.html in a compatible browser, and import the file. Replay works offline thereafter; an existing compatible dataset can also be imported without Python or internet.

Search depends on Yahoo results: a Korean or Japanese company name may yield no results, so use the English name or ticker and verify the specific share class and exchange. Data are stored under the local Dune directory (Windows: %LOCALAPPDATA%\Dune\Yahoo\Runs); existing snapshots and browser records are not overwritten. When updating an old installation, remove obsolete Prepare.cmd, prepare.py and arthur.py manually while preserving your data and browser profile.

## Simulation

- Individual and portfolio modes, random starting windows, optional date and name concealment, virtual starting price 100 (P), configurable capital and fees, and adjustable session duration.
- Daily, weekly and monthly charts, indicators, drawing, zoom, chart explorer and keyboard shortcuts.
- Long-only simulated orders: current close, next open and supported limit orders, quantity and Max, edits and cancellations.
- Equity curve, cycle win rates, optional Buy & Hold comparison, trade replay, CSV and screenshot export.

See the [Korean quick-start checklist](START_KO.txt) and [design](DESIGN.md). Keep the same browser profile and path for access to IndexedDB records; CSV export is not a full backup. Avoid editing one session in multiple tabs.

## Data and limitations

The optional Yahoo retrieval is explicitly user-triggered; there is no automatic background collection or broker integration. The software is not a Yahoo product. yfinance's software license does not grant rights to the provider's data. Consult the [yfinance project](https://github.com/ranaroussi/yfinance) and [Yahoo terms](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html) and obtain authorized inputs. No redistribution rights or blanket permission for data use are implied, including noncommercial use. Do not redistribute retrieved data unless permitted.

For practice, OHLC is rescaled using Adj Close/Close; splits and dividends are not applied again, volume is as provided and FX is not modeled. Missing and invalid sessions and suspicious boundaries split continuous runs; the longest valid segment per instrument is retained. Out-of-calendar rows are discarded only if volume and corporate actions are all zero. Requested coverage is not guaranteed. The simulator does not establish actual historical execution prices, point-in-time universe membership or investment returns.

The previously published standalone offline CSV converter remains available for authorized inputs (market, code, name, date, open, high, low, close, volume); run python make_snapshot.py --help. It emits a legacy price-only format and does not independently validate trading sessions or corporate actions.

## Development and checks

From this directory, run:

```sh
python build.py
python -m unittest -v test_yahoo_lookup test_yahoo_dates test_yahoo test_export test_release test_snapshot
node test.js
python test_reference.py
```

For local actual-data engine validation: node test_live_snapshot.js PATH STEPS. Browser tests require Playwright and Chromium. The current verification records actual provider search, confirmed retrieval, replay-engine checks and separate synthetic regressions; Windows launchers, Tk calendar interaction, browser file-origin storage, DPI and clipboard are still pending. No actual prices are included in this repository or ZIP.

Third-party html-to-image 1.11.13 notice: [vendor/LICENSE.txt](vendor/LICENSE.txt). Public source availability does not by itself grant a software license; see [repository publication notes](../../REPRODUCIBILITY.md).
