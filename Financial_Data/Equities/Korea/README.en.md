[한국어](README.md) | **English**

# South Korea — Equities

Research on Korean equity prices, historical security universes, trading activity, and corporate actions.

## Primary Data Sources

### [KRX](KRX/README.en.md)

Official exchange statistics for historical market prices, trading activity, market capitalization, listed shares and security universe reconstruction. [Official FSC API daily-screen and historical collectors](KRX/README.en.md) implement collection of reported unadjusted prices, activity, capitalization and listed shares from 2020 onward, with offline tests. Adjusted prices are unavailable, publication is next business day, and live response and delisting-coverage validation are pending. No KRX web scraping is used.

### [KIS](KIS/README.en.md)

Authenticated brokerage API for daily and intraday equity prices, including original and adjusted price options on supported endpoints. The local SQLite [historical backfill and daily update implementation](KIS/README.en.md) has offline tests; live validation is pending. Historical universe construction requires complementary listing and delisting records.

### [Naver Finance](Naver_Finance/README.en.md)

Historical price charts and individual listed-company analysis. The [historical and daily-screen collectors](Naver_Finance/README.en.md) provide a single-security range and latest provider-listed market snapshot, with offline tests and explicit source/authorization limitations. Historical market capitalization is excluded. Not established as a complete historical market universe; live access and cross-source session coverage require validation.

## Supplementary Data Sources

[KIND](https://kind.krx.co.kr/) provides listing and delisting information, corporate-action disclosures and market notices. It is a complementary reference rather than a primary equity price source.

## Data Validation

| Research issue | Required check |
|---|---|
| Survivorship bias | Reconstruct date-specific universes and reconcile delisted securities |
| Price adjustments | Compare original and adjusted prices around corporate actions |
| Trading sessions | Distinguish regular-session and after-hours prices, volume and turnover |
| Historical coverage | Measure first and last valid observations, missing sessions and security-level gaps |
| Corporate actions | Reconcile event dates and adjustment definitions with disclosures |
| Data rights | Check access terms and redistribution permissions for each source |

These notes summarize prior source research reviewed on December 15, 2026. They distinguish documented features from research experience and unresolved questions. No new live collection, complete coverage audit or independent cross-source validation was performed for this publication. No raw datasets are distributed here.

[Back to Equities](../README.en.md)
