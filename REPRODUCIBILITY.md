# Reproduction and publication notes

The repository contains completed research summaries, ongoing studies, selected analytical implementations and educational software. A test passing on simulated data does not establish historical investment performance or live trading readiness.

## Data and code

- Obtain your own authorized inputs. Follow the terms of each provider and do not redistribute the input datasets or derived outputs unless permitted.
- Preserve historical universe membership, filing availability dates, amendments, price adjustment definitions, trading calendars and delisting outcomes. See [data quality guidelines](Financial_Data/DATA_QUALITY.md).
- Separate research code verification from empirical revalidation. The existing market-concentration result tables are summaries of previous work, not new experiments.
- The small-cap baseline refuses unresolved forward-return endpoints. It does not solve delisting returns, historical universe reconstruction or the older SQL pipeline's compatibility.
- The OHLCV feature code does not establish profitability or a validated model. The NCAV signals and mean–variance calculations are not portfolio recommendations.
- Collaborative research source code, original coursework, private strategy configurations and raw market data are not included. A public repository is not by itself a grant of a software license; consult applicable third-party notices and the author before reuse requiring permission.

## Historical offline integration validation

The integration was tested in Python 3.12 with the installed NumPy, pandas and SciPy packages and Node.js 24. Individual projects document dependencies and commands.

| Area | Local verification |
| --- | --- |
| Academic Implementations (formerly Academic Notes) | 8 unit tests: synthetic binary response, finite differences and PPO objective |
| Applications | 3 CSV converter tests; JavaScript replay-engine regression script passed |
| Empirical Finance | 23 tests: concentration, small-cap CSV baseline, NCAV and mean–variance allocation |
| Financial Machine Learning | 3 OHLCV feature tests |
| Financial Data | 24 tests: KIS, OpenDART and existing Naver parser, using mocked or synthetic inputs |
| Trading Systems | 16 offline workflow tests and synthetic SQLite demo |

All 77 Python tests passed. JavaScript syntax checks and the replay-engine script also passed. The browser regression did not run because the local Chromium executable was unavailable; the browser test is provided for independent execution. No fresh dependency installation was performed; installed versions were used. The legacy live SQL workflow, browser-based application acceptance, financial-provider access, true market data, GPU training, Windows/desktop scheduling, real accounts, order submission and other SQL database engines remain outside this validation scope.

Run tests from each project's documented working directory; the research folders intentionally have independent module namespaces.

## Academic Implementations: textbook notebooks

The restructured academic area retains the existing independent exercises and paper algorithm implementations. Seven revised finance-machine-learning notebooks and two condensed textbook workflow notebooks were added. All nine passed code compilation and cleared-output checks; seven selected numerical checks passed. Full notebook execution passed twice in a clean Ubuntu environment with the pinned dependencies. All nine notebooks also passed schema validation and actual Jupyter kernel execution (57 code cells, no cell errors). See [notebook verification](Academic_Implementations/Textbook_Studies/VERIFICATION.md). These tests are distinct from the historical integration tests above.

Fifteen independently written supervised-learning, ensemble-learning and dimensionality-reduction exercises accompanying *선형대수와 통계학으로 배우는 머신러닝 with 파이썬* were subsequently added. The combined 24 notebooks passed compilation, cleared-output checks, independent Python-process execution, schema validation and Jupyter kernel execution (102 code cells, no cell errors); the seven existing numerical checks also passed. The new exercises use synthetic data and link the corresponding official source files without redistributing them. See the [updated verification record](Academic_Implementations/Textbook_Studies/VERIFICATION.md).

The seven finance-machine-learning notebooks were subsequently replaced with independently designed concept-based exercises, not adaptations of the book's snippets or the earlier study revisions. The current 24-notebook regression passed compilation, cleared-output checks, independent Python-process execution, schema validation and actual Jupyter kernel execution (74 code cells; no cell errors). The updated seven analytical checks, numerical methods script and its three unit tests also passed. The earlier verification records apply only to their respective versions. See [current verification evidence](Academic_Implementations/Textbook_Studies/VERIFICATION.md). Source licensing and data attributions are recorded separately in each book's bilingual README.

## Academic Implementations: paper-study exercises (2026-12-27)

Paper-study and reproduction-learning materials are grouped in Academic Implementations, while Financial Machine Learning describes direct financial ML research. Six new independent standard-library exercises accompany published papers; the existing PPO exercise is unchanged. All seven passed compilation and independent execution on Ubuntu with Python 3.12.16, with 21 unit tests (18 new, three existing PPO) and publication-layout and relative-link checks. The [verification workflow](https://github.com/XV3rmouth/vermouth-quant-lab/actions/runs/52088789450) ran on a dedicated branch rather than being installed in main. These checks establish toy-example execution, not agent training or empirical paper replication. See [source and publication review](Academic_Implementations/Paper_Studies/PUBLICATION_REVIEW.en.md) for the source-specific rights review and excluded materials. Earlier reproduction code, source paper files, third-party market data, checkpoints, collaborative materials and unpublished results were not migrated. The Decode and UROP additions are research descriptions, not new empirical experiments.

## Trading Simulator 0.2.0-rc.12

The current builder accepts user-selected Yahoo Finance stock and ETF tickers without a fixed country allowlist, subject to provider identity and data checks. After restoration of the interrupted workspace, actual 2024 data retrieval and individual replay passed for 14 instruments, including nine additional markets, with 54 shared portfolio steps. A newly generated rc.11 six-instrument snapshot also passed 129 steps in rc.12. Core Python tests: 26 passed, one optional browser test skipped; the public CSV converter adds three passing tests. JavaScript: 16 regression groups; independent indicator comparisons: 13. Unmapped exchanges use provider-observed dates, and missing sessions cannot be independently verified. ZIP integrity was checked; no prices are bundled. Windows desktop acceptance remains pending. See [verification](Applications/Trading_Simulator/Source/VERIFICATION.md).

## Trading Simulator 0.2.0-rc.11 (2026-12-27)

The public source and Windows ZIP contain no market prices, credentials or account data. Users choose their instruments and date range; the current builder supported validated stocks and ETFs in South Korea, the United States and Japan in rc.11. The optional user-triggered yfinance builder and company/ticker confirmation were tested against actual provider responses for six KR/US/JP instruments; replay validation passed 129 shared steps and a separate three-instrument 60-step check. The public source was rechecked against these local snapshots without new requests. 28 Python tests passed (one optional browser test skipped), all 15 JavaScript regression suites and 13 independent indicator comparisons passed, and the portable ZIP checksum and member integrity passed. Windows GUI, launcher and browser acceptance are pending. Provider data access and reuse remain subject to applicable terms. These checks are application verification, not empirical price validation or investment performance evidence. See [verification](Applications/Trading_Simulator/Source/VERIFICATION.md).

## Review scope

No raw provider data, private strategy parameters, credentials, actual account snapshots or new market-performance results are required by the synthetic examples. The Trading Systems order module is simulation only. Data-collection code that can call a permitted read-only financial endpoint must be deliberately configured and invoked by the user; no automated financial requests or scheduling are enabled by default.

[Back to Vermouth Quant Lab](README.md)
