[한국어](README.md) | **English**

# South Korea — Equities

Collection code and source references for Korean daily equity prices, historical security universes, trading activity, and corporate actions.

## Data Source Comparison

As of 2026-12-27, this repository limits Korean equity price collection to four sources: **KIS, the Financial Services Commission (FSC), Naver Finance, and Yahoo Finance (yfinance).**

- **Daily Screen:** collect security-level observations for the latest available trading date.
- **Historical:** collect a single security’s daily time series over a specified date range.

### Collection Capabilities

| Feature | [KIS](KIS/README.en.md) | [FSC](FSC/README.en.md) | [Naver Finance](Naver_Finance/README.en.md) | [yfinance](../Yahoo_Finance/README.en.md) |
|---|---|---|---|---|
| Access route | Official API | Official API | Unofficial web interface | Unofficial library |
| Implementation status | **Development in progress** | Offline tests completed | Research reference | Research reference |
| Daily Screen | Supported¹ | Supported² | Implemented³ | Implemented³ |
| Historical | Supported | Supported (from 2020-01-02) | Implemented | Implemented |
| Adjusted close | Supported | Not provided | Implemented | Implemented (Adj Close) |
| Survivorship-bias elimination | Under review | Under review | Not from current lists alone⁴ | Not from current lists alone⁴ |
| Live data validation | Pending | Pending | Pending | Pending |

### Data Field Coverage

| Field | KIS | FSC | Naver Finance | yfinance |
|---|---|---|---|---|
| Daily OHLCV | Supported | Supported | Implemented | Implemented |
| Historical OHLCV | Supported | Supported | Implemented | Implemented |
| Daily trading value | Supported | Supported | Implemented | Not provided⁵ |
| Historical trading value | Supported | Supported | Implemented | Not provided⁵ |
| Daily market cap | Supported (current value) | Supported (as-of date) | Implemented (current list) | Retrieval-time snapshot |
| Historical market cap | **Development in progress** | Supported (as-of date)² | Not implemented; under review | Not provided⁵ |

**Reading the tables**

- **Supported:** a documented official feature or established collection path, not proof of actual response or accuracy.
- **Implemented:** the public code includes the feature; this does not establish data-use rights or complete market coverage.
- **Under review / pending:** insufficient evidence or outstanding validation.
- **Not provided / not implemented:** a limitation of the specified API, response, or current public implementation.

¹ Arthur’s full-market KIS daily collection is under development. The standalone public example is limited to individual-security prices and daily updates, with offline tests completed. The capitalization reference date and closing-session basis remain under review.

² FSC updates after 13:00 KST on the next business day. Date-specific universes and historical capitalization/listed-share fields are documented, but actual responses from 2020-01-02 onward and coverage of delisted, suspended and newly listed securities remain under review.

³ Naver and yfinance daily screens use the provider’s current listings. Agreement with the entire exchange universe and final regular-session prices remains under review. Naver's capitalization lookup covers KOSPI and KOSDAQ; reconciliation to the selected trading date is required.

⁴ Current security lists alone cannot eliminate survivorship bias. Historical access to subsequently delisted securities remains under review. For KIS and FSC, the ability to eliminate survivorship bias is also unconfirmed until the complete historical universe is validated. Prior KIS research combined KIS data with separate KRX delisting records.

⁵ The price response used by the current yfinance implementation does not supply actual trading value or dated capitalization. Screener capitalization is a retrieval-time snapshot, not closing capitalization for the daily bar date. Alternative sources for historical capitalization remain under review.

### Research Considerations

- Date-range support is distinct from actual earliest availability, missing sessions and coverage of delisted securities.
- Adjusted-close availability does not establish corporate-action accuracy, inclusion of cash dividends, or point-in-time availability. Yahoo's unadjusted option also does not guarantee original exchange prices.
- Eliminating survivorship bias requires reconciling the then-eligible universe, historical observations of subsequently delisted securities, security lifecycles and any necessary delisting returns.

## Source Code and Documentation

### Official APIs

| Source | Main features |
|---|---|
| [KIS — Korea Investment & Securities](KIS/README.en.md) | Authenticated daily and intraday price API, with separate original and adjusted price requests. Includes the standalone price collector and Arthur Phase 1 specification. |
| [FSC — Financial Services Commission](FSC/README.en.md) | Accesses KRX-supplied data through the Public Data Portal. Daily and historical collectors are implemented, and dated capitalization is documented. |

### Research Reference Implementations

> [!WARNING]
> Naver Finance and Yahoo Finance are **research reference implementations** with no established automated-collection authorization. They are neither official public APIs nor operational sources. Do not automate collection or use the data before securing separate applicable permission.

| Source | Main features |
|---|---|
| [Naver Finance](Naver_Finance/README.en.md) | Reference code for daily and historical collection and existing chart parsers. Historical capitalization is excluded. The [official help center](https://help.pay.naver.com/faq/content.help?faqId=17106) prohibits processing data for use in personal programs or websites beyond direct viewing; general crawler access is also restricted. |
| [Yahoo Finance (yfinance)](../Yahoo_Finance/README.en.md) | Shared reference code for individual-security history and regional daily screening. Separate applicable prior permission under [Yahoo's Terms of Service](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html) is required. |

### Historical Market Capitalization: KIS vs. FSC

KIS has a daily capitalization collection path, but historical capitalization remains under development. FSC is a complementary candidate because its API documents reported as-of-date capitalization.

- **KIS:** The [current-quote response fields](https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_stock/inquire_price/chk_inquire_price.py), `hts_avls` (market cap) and `lstn_stcn` (listed shares), can support daily capture. The [historical chart example](https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_stock/inquire_daily_itemchartprice/inquire_daily_itemchartprice.py) and [response fields](https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_stock/inquire_daily_itemchartprice/chk_inquire_daily_itemchartprice.py) contain dated OHLCV and trading value in `output2`, but capitalization and listed shares only in summary `output1`. Its as-of date requires verification; the summary is not used as a historical daily capitalization series. The 100-observation limit is per request, not the total historical retention period.
- **Arthur:** The [Phase 1 specification](KIS/PHASE_1_STOCK_DATA_COVERAGE.md) distinguishes replay of previously retained as-of-date capitalization from collecting new historical data. Reconstruction using verified historical listed shares and original close is a development candidate. Do not multiply old closing prices by today's shares or use adjusted close.
- **FSC:** The [official Public Data Portal API](https://www.data.go.kr/data/15094808/openapi.do) documents `mrktTotAmt` (market cap) and `lstgStCnt` (listed shares) as candidate fields for date/range queries from 2020-01-02. Actual responses and historical universe coverage require additional authorized live validation.

## Supplementary and Excluded Sources

| Source | Scope |
|---|---|
| [KRX](KRX/README.en.md) | Excluded from direct automated collection (2026-12-27). Website rules prohibit automated collection, and the legacy Open API is scheduled to close. Free direct access is documented as manual viewing and official CSV or other file downloads. |
| [KIND](https://kind.krx.co.kr/) | Complementary reference for listings, delistings, corporate-action disclosures, and market notices. |
| [FnGuide/CompanyGuide](https://comp.fnguide.com/) | Free manual-reading reference; excluded from new collector implementation and publication. |

[FnGuide's 2026-12-08 terms revision notice](https://help-fnguide.fnguide.com/ko/articles/%EC%A0%95%EC%B1%85-%EC%9D%B4%EC%9A%A9%EC%95%BD%EA%B4%80-%EA%B0%9C%EC%A0%95-%EC%95%88%EB%82%B4-20261208-d8700b51) specifies restrictions on unauthorized extraction, database construction, and AI training. The applicable free CompanyGuide terms and technical blocking status remain under review; do not automate collection without applicable permission. FnSpace is an official paid financials and consensus API but states that individual equity prices are unavailable. This decision does not delete existing Noah code.

Other brokerage APIs are outside the current scope because of overlapping functionality, separate accounts and permissions, and independent validation requirements.

### FinanceDataReader and pykrx

These two libraries access existing providers rather than independent price sources. This repository does not add them as separate collectors or dependencies.

| Library | Underlying sources | Reason for exclusion |
|---|---|---|
| [FinanceDataReader](https://github.com/FinanceData/FinanceDataReader) | [Source-selection code](https://github.com/FinanceData/FinanceDataReader/blob/master/src/FinanceDataReader/data.py): Naver by default for Korean individual equities, also Yahoo. Listings, cap and selected indices use a [KRX CSV cache](https://github.com/FinanceData/fdr_krx_data_cache). | Overlapping sources. Limited access to individual KRX and delisted prices absent from the cache; cache-data use and redistribution permission unconfirmed. |
| [pykrx](https://github.com/sharebook-kr/pykrx) | [Daily-bar implementation](https://github.com/sharebook-kr/pykrx/blob/master/pykrx/stock/stock_api.py): Naver for default adjusted prices, KRX for unadjusted prices and major market-level queries. | Overlapping sources. [Login and session-management changes](https://github.com/sharebook-kr/pykrx/releases) concern technical access, not automated-collection permission. |

Restrictions in the [KRX 2026-12-25 usage notice](https://data.krx.co.kr/), [Naver's official guidance](https://help.pay.naver.com/faq/content.help?faqId=17106), and [Yahoo's Terms of Service](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html) are not superseded by libraries. Open-source licensing, technical access, and data-use or redistribution rights are distinct. This is a decision about the scope of this repository, not a finding that every use of either library is unlawful. Based on documentation, source code and repository metadata reviewed on 2026-12-27; no live collection or verification of cache-data rights or actual availability was performed.

## Data Validation Criteria

| Check | Required verification |
|---|---|
| Survivorship bias | Reconstruct date-specific universes and reconcile delistings |
| Price adjustments | Compare original and adjusted prices around corporate actions |
| Trading sessions | Distinguish regular and after-hours prices, volume, and trading value |
| Historical coverage | Measure first/last valid observations, missing days and security-level gaps |
| Corporate actions | Reconcile event dates and adjustment definitions with disclosures |
| Data rights | Confirm access terms and redistribution permissions |

These notes reflect the 2026-12-15 source research and the 2026-12-27 review of public documentation and code. No new live collection, full coverage audit, or independent cross-source validation was performed. This comparison is not operational approval or a guarantee of accuracy. No raw datasets are distributed.

[Back to Equities](../README.en.md)
