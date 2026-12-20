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

[Back to research](README.md)
