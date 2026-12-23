# Reproduction and publication notes

The repository contains completed research summaries, ongoing studies, selected analytical implementations and educational software. A test passing on simulated data does not establish historical investment performance or live trading readiness.

## Data and code

- Obtain your own authorized inputs. Follow the terms of each provider and do not redistribute the input datasets or derived outputs unless permitted.
- Preserve historical universe membership, filing availability dates, amendments, price adjustment definitions, trading calendars and delisting outcomes. See [data quality guidelines](Financial_Data/DATA_QUALITY.md).
- Separate research code verification from empirical revalidation. The existing market-concentration result tables are summaries of previous work, not new experiments.
- The small-cap baseline refuses unresolved forward-return endpoints. It does not solve delisting returns, historical universe reconstruction or the older SQL pipeline's compatibility.
- The OHLCV feature code does not establish profitability or a validated model. The NCAV signals and mean–variance calculations are not portfolio recommendations.
- Collaborative research source code, original coursework, private strategy configurations and raw market data are not included. A public repository is not by itself a grant of a software license; consult applicable third-party notices and the author before reuse requiring permission.

## Offline validation of this integration

The integration was tested in Python 3.12 with the installed NumPy, pandas and SciPy packages and Node.js 24. Individual projects document dependencies and commands.

| Area | Local verification |
| --- | --- |
| Academic Notes | 8 unit tests: synthetic binary response, finite differences and PPO objective |
| Applications | 3 CSV converter tests; JavaScript replay-engine regression script passed |
| Empirical Finance | 23 tests: concentration, small-cap CSV baseline, NCAV and mean–variance allocation |
| Financial Machine Learning | 3 OHLCV feature tests |
| Financial Data | 24 tests: KIS, OpenDART and existing Naver parser, using mocked or synthetic inputs |
| Trading Systems | 16 offline workflow tests and synthetic SQLite demo |

All 77 Python tests passed. JavaScript syntax checks and the replay-engine script also passed. The browser regression did not run because the local Chromium executable was unavailable; the browser test is provided for independent execution. No fresh dependency installation was performed; installed versions were used. The legacy live SQL workflow, browser-based application acceptance, financial-provider access, true market data, GPU training, Windows/desktop scheduling, real accounts, order submission and other SQL database engines remain outside this validation scope.

Run tests from each project's documented working directory; the research folders intentionally have independent module namespaces.

## Review scope

No raw provider data, private strategy parameters, credentials, actual account snapshots or new market-performance results are required by the synthetic examples. The Trading Systems order module is simulation only. Data-collection code that can call a permitted read-only financial endpoint must be deliberately configured and invoked by the user; no automated financial requests or scheduling are enabled by default.

[Back to Vermouth Quant Lab](README.md)
