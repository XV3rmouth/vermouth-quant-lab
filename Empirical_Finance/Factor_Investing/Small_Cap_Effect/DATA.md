# Data Requirements

## Planned research (G1 pending)

The new database has not been inspected. Database name, table/column mapping, source lineage, actual coverage and adjustment definitions remain to be verified. No private dataset, database credentials or new data extraction code is published. The planned return period is Feb 2011 through Nov 2026 (first formation at Jan 2011 month-end, subject to actual coverage), with a sample ending Dec 2025 for policy-period sensitivity.

| Required data | Purpose |
|---|---|
| Security/date identifiers and historical market, industry, listing status and security type | Point-in-time eligible common-stock universe; preserve delisted records |
| Raw close and adjusted close (with corporate-action and dividend documentation) | Separate returns and original-price screens |
| Open, volume, trading value; volume-weighted average price if available | Execution and liquidity constraints |
| Contemporaneous capitalization and listed shares | Reported and verified Research Market Cap, size sorts and weighting |
| Listing/delisting dates and types, final liquidation-trading prices, merger/exchange/recovery claims | Delisting-return measurement, missing-return scenarios and execution constraints |
| Corporate-action dates and details | Validate price/share-count timing and prevent double adjustments |
| Historical price-to-book ratio or book value per share plus disclosure dates | Value control without look-ahead |
| Exchange trading calendar, benchmark return and risk-free series | Aligned formation, forward endpoints and capital asset pricing model |
| Historically effective taxes and commission assumptions | Cost simulation, fixed before backtest |

### Data-quality gate

G1 requires read-only metadata and data inspection, versioning, coverage reports and documented treatment of unresolved gaps. Test unique security/date keys, calendar continuity, delisted-security inclusion, raw-price × contemporaneous-share reconciliation, corporate-action samples, daily price-limit exceptions, extreme monthly returns at the security level, identifier changes, point-in-time availability and missingness by size bin/market/period. Provisional numeric thresholds are documented in the [research methodology](METHODOLOGY.en.md#3-exp-1--data-validation-and-return-measurement).

Do not view aggregate decile returns, size spreads or size coefficients until G1 is approved and measurement settings are frozen. Unresolved survivorship, raw/adjusted-price or contemporaneous-cap problems block confirmatory analysis. Missing optional control fields may hold affected controlled models separately only if C1–C3 are unaffected. No source or coverage is asserted complete before inspection.

## Legacy interface

The following data contract belongs to the *earlier* implementation. It does not establish the availability of these database objects in the new research dataset or compatibility with the new research design.

The previous code expects these local MariaDB objects:

| Object | Required role |
|---|---|
| stock_price_trading | Date, security code, name, close, market capitalization, trading value, volume, listed shares |
| stock_indicator | Date, code, name, PER, PBR, dividend yield |
| v_month_end_trading_date | Month-end trading calendar |
| v_stock_non_financial | Date-specific eligible security membership |

Set RESEARCH_DB_USER, RESEARCH_DB_PASSWORD, RESEARCH_DB_HOST, RESEARCH_DB_PORT and RESEARCH_DB_NAME locally. No credentials or raw datasets are supplied. The legacy default analysis window is 2010-01-01 through 2025-12-31; this is a configuration, not verified coverage or the planned research period.

Before running, verify the actual source, adjustment definition, delisting treatment, calendar continuity, point-in-time availability and field units. The code has not been verified against the improved dataset for the planned research. An earlier KIS-based rerun was planned; the new data source and mapping remain to be confirmed.

## Portable baseline

The portable baseline is also a legacy workflow; it does not implement the updated research universe or delisting policy. Supply local CSVs, not the database:

| File | Required columns |
|---|---|
| Formation | `date,code,close,market_cap` |
| Full month-end prices | `date,code,close` |
| Calendar | `date` |

The formation file must contain the historically eligible non-financial universe at each exact month-end, not today's universe. The full prices file contains **all** available verified endpoint prices, including securities that subsequently leave the eligible universe. Use the same auditable, corporate-action-consistent price definition in both files. Market capitalizations must represent information available at formation. The calendar must span consecutive months and include the exact following month-end for every evaluated formation month. Final-month formation is not evaluated.

Decile assignments use only contemporaneous market cap (D1 = smallest, D10 = largest). Missing exit prices are retained in coverage, and performance metrics are withheld until all evaluated endpoint returns are resolved. The CSV format does not yet encode terminal settlement proceeds or total-loss events; obtain a verified compatible return series or keep the affected study blocked, rather than filling missing prices. No actual trading, cost or liquidity simulation is performed in the baseline. All generated outputs stay local.

[Back to research](README.md)
