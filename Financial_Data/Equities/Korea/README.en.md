[한국어](README.md) | **English**

# South Korea — Equities

Research on Korean equity prices, historical security universes, trading activity, and corporate actions.

## Primary Data Sources

### [Financial Services Commission (FSC)](FSC/README.en.md)

Official Public Data Portal daily-screen and historical collectors for reported unadjusted prices, trading activity, capitalization and listed shares from 2020 onward, with offline tests. Adjusted prices are unavailable, publication is next business day, and live response and delisting coverage remain unverified. The underlying source is KRX, but the access route is FSC rather than direct KRX collection.

### [KIS](KIS/README.en.md)

Authenticated brokerage API for daily and intraday equity prices, including original and adjusted price options on supported endpoints. The local SQLite [historical backfill and daily update implementation](KIS/README.en.md) has offline tests; live validation is pending. Historical universe construction requires complementary listing and delisting records.

## Research Reference Implementations (No Automated-Collection Authorization Established)

### [Naver Finance](Naver_Finance/README.en.md)

The existing Historical and Daily Screen code is preserved as a **Research Reference Implementation**. The [official help center](https://help.pay.naver.com/faq/content.help?faqId=17106) prohibits processing data for use in personal programs or websites beyond directly viewing the service; general crawler access is also restricted. Do not automate collection or use the data without separate applicable permission. This is neither an official public API nor an operational data source. Historical market capitalization is excluded; complete historical universe, live responses and session coverage remain unverified.

### [Yahoo Finance (yfinance)](../Yahoo_Finance/README.en.md)
Shared research reference for Korean individual-equity Historical and regional Daily Screen. Exact KOSPI/KOSDAQ universe agreement, exchange daily prices and delisted coverage remain unverified. Under [Yahoo's Terms of Service](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html), do not automate collection or use the results without applicable separate prior permission.

## Supplementary Sources and Manual Downloads

[KRX](KRX/README.en.md) is excluded from direct automated collection as of December 27, 2026. Its website prohibits automated collection and the legacy Open API is scheduled to close; free direct access is documented as manual viewing and official file downloads.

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
