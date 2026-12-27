# Financial Data

Research on financial data sources, collection methods, coverage, and data quality, organized by data type and market.

## Arthur collection scope

See the [agreed Arthur collection scope](ARTHUR_COLLECTION_SCOPE.md) for ETF exclusions, sovereign-only individual bonds, and the on-demand Phase 4 intraday boundary. The broader categories below describe source research, not automatic ingestion authorization.

| Data Category | Markets / Coverage | Data Types |
|---|---|---|
| [Equities](Equities/) | [South Korea](Equities/Korea/), [United States](Equities/US/), [Japan](Equities/Japan/) | Daily OHLCV, adjusted prices, trading value, market capitalization, shares outstanding, listing and delisting records, corporate actions |
| [Fundamentals](Fundamentals/) | [South Korea](Fundamentals/Korea/), [United States](Fundamentals/US/), [Japan](Fundamentals/Japan/) | Balance sheets, income statements, cash flow statements, filing dates, amended filings, point-in-time availability |
| [Market Indices](Market_Indices/) | [South Korea](Market_Indices/Korea/), [United States](Market_Indices/US/), [Japan](Market_Indices/Japan/) | Index levels, returns, constituent information, index methodology |
| [Exchange Rates](Exchange_Rates/) | Major currencies, including KRW, USD and JPY | Historical exchange rates, currency pairs, observation dates |
| [Interest Rates](Interest_Rates/) | Domestic and international rate markets | Policy rates, government bond yields, yield curves |
| [Bonds](Bonds/) | Government and corporate bonds | Bond prices, yields, coupons, maturities, reference information |
| [ETFs](ETFs/) | Domestic and international ETF markets | OHLCV, net asset value (NAV), distributions, fund reference information |

Each category documents relevant data providers, historical coverage, collection methods, validation findings, and limitations as evidence becomes available. Offline-tested local workflows include [KIS domestic equity backfill and daily update](Equities/Korea/KIS/), [OpenDART receipt history](Fundamentals/Korea/OpenDART/), and [Naver historical and daily-screen collectors](Equities/Korea/Naver_Finance/). For reproducing datasets without publishing raw observations, see [Data quality and point-in-time guidelines](DATA_QUALITY.md).

**Status:** Under development. The table describes the intended scope, not confirmed availability or completed live validation. The KIS price collector, OpenDART receipt-metadata collector and Naver collectors are designed for local use; live Naver collection requires applicable permission and verification, and no raw datasets are published.

[Back to Vermouth Quant Lab](../README.md)
