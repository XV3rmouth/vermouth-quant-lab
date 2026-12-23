# Data Quality and Reproducibility

Data-source support is separate from a tested implementation, observed historical coverage and permission to redistribute. Each of these requires its own evidence.

## Historical data construction

1. Record the provider, product/API, collection scope and applicable terms. Distinguish personal access, research use, derived output and redistribution rights.
2. Define the market, security identifier, currency, trading session, timezone, and price/volume conventions before collecting. Do not combine regular and extended sessions or original and adjusted prices silently.
3. Preserve listing, delisting, suspension, merger, and code-change history. A snapshot of currently listed companies is not a point-in-time universe.
4. Distinguish observation dates, publication dates, amendment receipts, effective dates and collection timestamps. A past observation date alone does not indicate when an investor could have known the value.
5. Validate keys, row counts, duplicates, missing sessions, outliers, corporate actions and other provider-specific definitions. Missing observations and unavailable prices are not zero returns.
6. Reconcile original prices with appropriately dated outstanding shares for market capitalization. Do not compute market cap from adjusted historical prices. Verify whether dividends enter the series before labeling returns as total returns.
7. Document annual and quarterly financial statement definitions, consolidated versus separate accounts, currency/units, year-to-date versus standalone-quarter amounts, and account mappings.
8. Freeze research inputs and record version, file hashes, collection scope, transformation commands and quality checks. Keep source data and cache files local unless redistribution is separately permitted.

## A local study manifest

Record, at minimum, the dataset identifier and version; source and access route; policy URL and review date; universe and inclusion rule; identifier and corporate-action mapping; requested and observed time ranges; market/session/timezone; schema, units, missing/duplicate handling; input hashes; collection timestamp and code version; and unresolved coverage or bias concerns.

A test with synthetic data verifies only the implemented behavior it exercises. It cannot establish live provider accuracy or historical completeness. Store observed limitations alongside results so downstream backtests do not treat pending checks as verified.

[Back to Financial Data](README.md)
