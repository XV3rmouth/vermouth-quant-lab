[한국어](README.md) | **English**

# South Korea — Equities

Research on Korean equity prices, historical security universes, trading activity, and corporate actions.

## Current Implementation Scope (2026-12-27)

For now, Korean equity price collection code is limited to **KIS, FSC, Naver Finance and Yahoo Finance (yfinance)**. KIS and FSC are official API routes subject to applicable terms; Naver and Yahoo remain research references with no established automated-collection authorization, not approved operational sources. Other brokerage APIs are outside the current implementation scope due to overlapping functionality, separate accounts and permissions, and independent validation needs.

## Source Coverage and Research Suitability (2026-12-27)

Use these tables to compare data sources before selecting a collector. **Daily Screen** means a universe of securities for the latest available trading date; **Historical** means a single security's time series over a specified start/end date range. Date-range support alone does not establish coverage of every historical security or trading session.

| Source | Development/publication status | Daily Screen | Historical | Adjusted close | Survivorship-bias elimination |
|---|---|---|---|---|---|
| [KIS](KIS/README.en.md) | **Development in progress** (Arthur); public price example offline-tested | Price and capitalization collection paths exist; full universe and closing-session basis under review | Original/adjusted daily bars supported; full historical coverage under review | Supported (separate adjusted request); adjustment definition and accuracy under review | Under review — KIS-only historical universe and delisted coverage unverified |
| [Financial Services Commission (FSC)](FSC/README.en.md) | Official API; offline-tested, live validation pending | API-returned date-specific universe (published after 13:00 next business day) | Supported (from 2020-01-02, security-specific range) | Not provided | Under review — candidate for dated universes, but full delisted, suspended and newly listed coverage unverified |
| [Naver Finance](Naver_Finance/README.en.md) | Research reference; permission and live validation pending | Currently listed KOSPI/KOSDAQ securities; full official universe agreement under review | Supported (individual security, specified range); actual available history under review | Provider adjusted-close collection implemented; adjustment scope and accuracy under review | Cannot eliminate from current lists alone; historical access to delisted securities under review |
| [Yahoo Finance (yfinance)](../Yahoo_Finance/README.en.md) | Research reference; permission and live validation pending | Current regional screener universe; full exchange universe agreement under review | Supported (individual security, specified range); actual available history under review | Adj Close collection implemented; adjustment accuracy under review | Cannot eliminate from current screener alone; historical access to delisted securities under review |

| Source | Daily turnover | Historical turnover | Daily market capitalization | Historical market capitalization |
|---|---|---|---|---|
| KIS | Supported | Supported | Supported (current reported value/snapshot; closing-session basis under review) | **Direct dated values not established; development in progress** |
| Financial Services Commission (FSC) | Supported | Supported | Supported (reported as-of date) | Supported (reported as-of-date values from 2020-01-02; live validation pending) |
| Naver Finance | Collection implemented | Collection implemented | Collection implemented (current list's capitalization; as-of-date reconciliation under review) | Not implemented (excluded from Historical); provider availability under review |
| Yahoo Finance (yfinance) | Not provided (price response in current implementation) | Not provided (price response in current implementation) | Screener retrieval-time snapshot (not the daily bar date's closing capitalization) | Not provided (price response in current implementation); alternative source under review |

- **Supported** denotes a documented official function or an established collection path; **collection implemented** denotes a capability present in the code. Neither means live responses, full coverage, accuracy or permissions have been verified. **Under review** or related pending labels mean insufficient evidence, including planned validation; **not provided/not implemented** refers to the API/code scope specified in the table.
- Eliminating survivorship bias requires verification of the eligible universe on each trading date, historical observations for subsequently delisted securities, security lifecycles and any necessary delisting returns. Date filters or complete collection of today's universe do not establish this.
- Adjusted-close availability, dividend-inclusive total returns, corporate-action adjustment accuracy and point-in-time information availability are distinct. A currently adjusted historical series is not necessarily the series available at the original observation date.
- Naver and Yahoo are research references subject to the restrictions below. Technical support does not imply authorization to automate collection or use the data. This comparison is not operational approval for any provider or a guarantee of exact exchange regular-session prices.

### Historical Market Capitalization: KIS vs. FSC

- **KIS:** The [official current-quote response fields](https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_stock/inquire_price/chk_inquire_price.py) include market capitalization (`hts_avls`) and listed shares (`lstn_stcn`), useful for daily capture. The [official historical chart example](https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_stock/inquire_daily_itemchartprice/inquire_daily_itemchartprice.py) and [response fields](https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_stock/inquire_daily_itemchartprice/chk_inquire_daily_itemchartprice.py) include dated OHLCV and turnover in `output2`, but capitalization and listed shares only in summary `output1`. The summary's as-of date also requires verification; it must not be treated as a dated capitalization series. The limit of 100 observations per request is a retrieval limit, not the total historical retention period.
- Under the [Arthur Phase 1 specification](KIS/PHASE_1_STOCK_DATA_COVERAGE.md), exact-date replay of retained capitalization differs from collecting new historical data. Reconstruction using verified historical listed-share balances and original closing prices is a development candidate; do not substitute today's shares multiplied by old closes or adjusted closes. The standalone public KIS example currently focuses on prices (single-security daily updates and historical backfill), not a full-market or capitalization collector.
- **FSC:** The [official Public Data Portal API](https://www.data.go.kr/data/15094808/openapi.do) supports date/range queries from 2020-01-02 and includes capitalization (`mrktTotAmt`) and listed shares (`lstgStCnt`), making it a candidate for historical capitalization. Actual observations and delisted coverage still require authorized live validation.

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
