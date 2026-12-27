[한국어](README.md) | **English**

# Trading Simulator

Practice buying and selling against historical price charts, one trading day at a time. Choose the instruments and dates you want, retrieve data from Yahoo Finance, and make simulated trades without seeing future prices. Review your decisions after the session.

The application places no real orders and provides no trade recommendations. It requires neither a brokerage account nor an external database. Once a dataset is prepared, replay works offline.

**Current version: 0.2.0-rc.12 (release candidate).** Actual data retrieval and simulation-engine checks have passed; Windows desktop acceptance is pending.

[Download Windows ZIP](../Dune-Windows.zip) · [SHA-256](../Dune-Windows.zip.sha256) · [Quick-start checklist (Korean)](START_KO.txt)

## Features

- **Instrument selection:** search by company name or ticker and build a dataset for the instruments and dates you choose.
- **Blind replay:** random starting dates, optional instrument/date concealment, daily stepping and autoplay.
- **Chart analysis:** daily, weekly and monthly bars, technical indicators, drawing tools, zoom and pan.
- **Simulated orders:** individual or portfolio sessions, buy and sell orders, limit orders, edits and cancellations, maximum quantity and configurable trading costs.
- **Review:** equity curve, win rate by completed holding cycle, buy-and-hold comparison, trade replay, CSV and image export.

## Getting started

### 1. Prepare data on Windows

Extract the ZIP to a fixed folder. Data collection requires Python 3.12 (recommended; 3.11 or newer), Tkinter and an internet connection.

1. Run **Yahoo-Dataset.cmd**. On first launch it installs the required Python packages into a dedicated virtual environment.
2. Confirm that you are authorized to access the data. Enter a company name (English recommended) or ticker in **Search**, select the correct listing and click **Add selected tickers**, or enter the tickers directly.
3. Choose the start and end dates in the calendar, or type them.
4. Select **Review & build**, verify the names, tickers, exchanges, types, currencies and dates, then click **Confirm & build**.
5. When the build succeeds, select **Open Folder** to find the .dune dataset.

A dataset is generated only if all requested instruments pass validation. Check coverage.report.json for failures, excluded dates and retained ranges.

### 2. Start a practice session

1. Run **Dune.cmd** or open the packaged index.html in a compatible browser. Unlike data preparation, replay requires neither Python nor an internet connection.
2. Select **Import** and open the .dune file.
3. In **New session**, choose Individual or Portfolio, instruments, the practice period and initial capital.
4. Use **Buy / Sell** to place simulated orders and advance the date. Open **Review** for results and **Replay trades** to revisit the charts at execution.

If you already have a compatible dataset, skip the data preparation step. The application uses an English interface.

## Data coverage

| Item | Current support |
| --- | --- |
| Data source | Yahoo Finance via yfinance |
| Instruments | User-selected stocks and exchange-traded funds (ETFs), up to 50 |
| Markets | No fixed country allowlist; subject to instrument, exchange, currency, timezone and price validation |
| Ticker examples | Samsung Electronics 005930.KS, Apple AAPL, Vodafone VOD.L, Tencent 0700.HK, BHP BHP.AX |
| Frequency | Daily bars (weekly and monthly charts derived from daily data) |
| Request dates | January 1, 2010 through the previous UTC day, inclusive |
| Minimum history | At least 62 valid daily bars per instrument; longer sessions require more data |

There is no fixed country allowlist, but a stock or ETF must pass the application’s identity and data checks. Forex, futures, indices and cryptocurrencies are outside scope. Search depends on the provider; Korean or Japanese names may return no results. Use an English name or exact ticker and check the listing. Full history for the requested date range is not guaranteed.

## Data and simulation limitations

- No actual market prices are bundled with the source or ZIP. Users retrieve authorized data and store it locally. yfinance is not an official Yahoo product. Consult the [yfinance project](https://github.com/ranaroussi/yfinance) and [Yahoo terms](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html). Data access and redistribution rights are separate from the software license.
- Simulated open, high, low and close prices are rescaled by the adjusted-close/close ratio. Dividends and splits are not applied again; exchange rates are not modeled. New sessions use virtual prices normalized to 100 at the start.
- Where an independent calendar is available, missing or invalid sessions and suspicious price discontinuities break continuous runs. For unmapped exchanges, only provider-observed dates are used; missing trading sessions cannot be independently verified. Invalid observed rows and gaps longer than seven calendar days break runs. The longest valid run per instrument is retained. Genuine price jumps can also be excluded; review the coverage report.
- New exchanges default to an illustrative 0.1% each side and zero separate tax, adjustable in Settings. Daily-bar execution does not reconstruct actual intraday sequencing, fill availability, historical broker fees/taxes or a point-in-time investment universe. Practice results are not actual investment performance or statistical backtest evidence.

Data and practice records are stored locally. Keep the same browser profile and extraction path; deleting browser storage, using a private window or moving the folder can make prior records unavailable. CSV is not a complete backup.

## Development and verification

[Design and calculation rules](DESIGN.md) · [Verification record and remaining checks](VERIFICATION.md)

Full source, tests and the Windows package are available in this repository. Actual-data checks covered 14 global instruments and 54 shared portfolio steps; a newly generated legacy rc.11 six-instrument snapshot passed 129 steps on the updated engine. Automated regression checks passed. Windows first launch, calendar interaction, browser record restoration, display scaling and clipboard remain unverified.

From the full source directory (not the extracted portable package):

```sh
python build.py
python -m unittest -v test_yahoo_lookup test_yahoo_dates test_yahoo test_export test_release test_snapshot
node test.js
python test_reference.py
```

A separate offline converter for authorized CSV inputs produces the legacy price-only format; run `python make_snapshot.py --help` from the source directory. It does not independently validate sessions or corporate actions. See [third-party notices](vendor/LICENSE.txt) and [repository publication notes](../../../REPRODUCIBILITY.md).
