# Data Requirements

The planned rerun will use KIS-based price data with independently validated historical universe and valuation information. The existing code expects these local MariaDB objects:

| Object | Required role |
|---|---|
| stock_price_trading | Date, security code, name, close, market capitalization, trading value, volume, listed shares |
| stock_indicator | Date, code, name, PER, PBR, dividend yield |
| v_month_end_trading_date | Month-end trading calendar |
| v_stock_non_financial | Date-specific eligible security membership |

Set RESEARCH_DB_USER, RESEARCH_DB_PASSWORD, RESEARCH_DB_HOST, RESEARCH_DB_PORT and RESEARCH_DB_NAME locally. No credentials or raw datasets are supplied. The default analysis window is 2010-01-01 through 2025-12-31; this is a configuration, not verified coverage.

Before running, verify the actual source, adjustment definition, delisting treatment, calendar continuity, point-in-time availability and field units. The code has not been executed against the planned KIS dataset in this publication.

## Portable baseline

Supply local CSVs, not the database:

| File | Required columns |
|---|---|
| Formation | `date,code,close,market_cap` |
| Full month-end prices | `date,code,close` |
| Calendar | `date` |

The formation file must contain the historically eligible non-financial universe at each exact month-end, not today's universe. The full prices file contains **all** available verified endpoint prices, including securities that subsequently leave the eligible universe. Use the same auditable, corporate-action-consistent price definition in both files. Market capitalizations must represent information available at formation. The calendar must span consecutive months and include the exact following month-end for every evaluated formation month. Final-month formation is not evaluated.

Decile assignments use only contemporaneous market cap (D1 = smallest, D10 = largest). Missing exit prices are retained in coverage, and performance metrics are withheld until all evaluated endpoint returns are resolved. The CSV format does not yet encode terminal settlement proceeds or total-loss events; obtain a verified compatible return series or keep the affected study blocked, rather than filling missing prices. No actual trading, cost or liquidity simulation is performed in the baseline. All generated outputs stay local.

[Back to research](README.md)
