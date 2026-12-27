[한국어](README.md) | **English**

# South Korea — Equities

Research on Korean equity prices, historical security universes, trading activity, and corporate actions.

## Current Implementation Scope (2026-12-27)

For now, Korean equity price collection code is limited to **KIS, FSC, Naver Finance and Yahoo Finance (yfinance)**. KIS and FSC are official API routes subject to applicable terms; Naver and Yahoo remain research references with no established automated-collection authorization, not approved operational sources. Other brokerage APIs are outside the current implementation scope due to overlapping functionality, separate accounts and permissions, and independent validation needs.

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

[FnGuide/CompanyGuide](https://comp.fnguide.com/) is classified only as a manual-reading reference and excluded from new VQL collector implementation and publication. [FnGuide's December 8, 2026 terms revision notice](https://help-fnguide.fnguide.com/ko/articles/%EC%A0%95%EC%B1%85-%EC%9D%B4%EC%9A%A9%EC%95%BD%EA%B4%80-%EA%B0%9C%EC%A0%95-%EC%95%88%EB%82%B4-20261208-d8700b51) specifies restrictions on unauthorized extraction, database construction and AI training. The free CompanyGuide's specific applicable terms and technical blocking status remain unverified; do not automate collection without applicable permission. FnSpace is an official paid financials and consensus API but currently states that individual equity prices are unavailable. This decision does not delete existing Noah code.

## Collection Libraries Excluded from Separate Implementation (2026-12-27)

[FinanceDataReader](https://github.com/FinanceData/FinanceDataReader) and [pykrx](https://github.com/sharebook-kr/pykrx) are open-source tools for accessing existing providers, not independent Korean equity price sources. VQL will not add separate collectors or dependencies for them.

| Library | Observed access method and reason for exclusion |
|---|---|
| FinanceDataReader | Its [source-selection code](https://github.com/FinanceData/FinanceDataReader/blob/master/src/FinanceDataReader/data.py) defaults to Naver for Korean individual-equity prices and also supports Yahoo. KRX listings, capitalization, and selected indices now use a [GitHub CSV cache](https://github.com/FinanceData/fdr_krx_data_cache). Individual KRX prices and delisted-security prices not present in the cache have limited support. Sources overlap with existing VQL implementations, and separate KRX data-use and redistribution authorization for the cache has not been established. |
| pykrx | Its [individual-equity daily-bar implementation](https://github.com/sharebook-kr/pykrx/blob/master/pykrx/stock/stock_api.py) uses Naver for its default adjusted-price requests, and KRX for unadjusted prices and major market-level queries. Its [login and session-management changes](https://github.com/sharebook-kr/pykrx/releases) concern technical access, not automated-collection permission. Its underlying sources overlap with existing VQL implementations. |

[KRX's December 25, 2026 usage notice](https://data.krx.co.kr/) permits viewing statistics without login but restricts automated collection and unauthorized copying or distribution. [Naver's official guidance](https://help.pay.naver.com/faq/content.help?faqId=17106) and [Yahoo's Terms of Service](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html) are not superseded by the use of a library. Open-source code licensing, technical data accessibility, and data-use or redistribution rights are distinct. This is a VQL scope decision, not a determination that every use of these libraries is unlawful. Based on public documentation, source code and repository metadata reviewed on December 27, 2026; no live collection or verification of cache-data permissions or actual availability was performed.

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
