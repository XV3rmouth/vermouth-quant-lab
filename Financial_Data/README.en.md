[한국어](README.md) | **English**

# Financial Data

Research on financial data sources, collection methods, coverage, and data quality, organized by data type and market.

## Arthur collection scope

See the [agreed Arthur collection scope](ARTHUR_COLLECTION_SCOPE.md) for ETF exclusions, sovereign-only individual bonds, and the on-demand Phase 4 intraday boundary. The broader categories below describe source research, not automatic ingestion authorization.

| Data Category | Markets / Coverage | Data Types |
|---|---|---|
| [Equities](Equities/README.en.md) | [South Korea](Equities/Korea/README.en.md), [United States](Equities/US/README.en.md), [Japan](Equities/Japan/README.en.md) | Daily OHLCV, adjusted prices, trading value, market capitalization, shares outstanding, listing and delisting records, corporate actions |
| [Fundamentals](Fundamentals/README.en.md) | [South Korea](Fundamentals/Korea/README.en.md), [United States](Fundamentals/US/README.en.md), [Japan](Fundamentals/Japan/README.en.md) | Balance sheets, income statements, cash flow statements, filing dates, amended filings, point-in-time availability |
| [Market Indices](Market_Indices/README.en.md) | [South Korea](Market_Indices/Korea/README.en.md), [United States](Market_Indices/US/README.en.md), [Japan](Market_Indices/Japan/README.en.md) | Index levels, returns, constituent information, index methodology |
| [Exchange Rates](Exchange_Rates/README.en.md) | Major currencies, including KRW, USD and JPY | Historical exchange rates, currency pairs, observation dates |
| [Interest Rates](Interest_Rates/README.en.md) | Domestic and international rate markets | Policy rates, government bond yields, yield curves |
| [Bonds](Bonds/README.en.md) | Government and corporate bonds | Bond prices, yields, coupons, maturities, reference information |
| [ETFs](ETFs/README.en.md) | Domestic and international ETF markets | OHLCV, net asset value (NAV), distributions, fund reference information |

Each category documents relevant data providers, historical coverage, collection methods, validation findings, and limitations as evidence becomes available. Offline-tested local workflows include [KIS domestic equity backfill and daily update](Equities/Korea/KIS/README.en.md), [OpenDART receipt history](Fundamentals/Korea/OpenDART/README.en.md), and [FSC historical and daily-screen collectors](Equities/Korea/FSC/README.en.md). [Naver Historical and Daily Screen](Equities/Korea/Naver_Finance/README.en.md) is separately classified as a **Research Reference Implementation** without established automated-collection authorization. For reproducing datasets without publishing raw observations, see [Data quality and point-in-time guidelines](DATA_QUALITY.md).

**Status:** Under development. The table describes the intended scope, not confirmed availability or completed live validation. The KIS price collector, OpenDART receipt-metadata collector and FSC collectors are designed for local use. The FSC API supplies unadjusted prices from 2020 onward; live validation is pending. [Direct KRX access](Equities/Korea/KRX/README.en.md) is excluded from automated collection and documented only as a manual-download reference. Under Naver's official usage restrictions, do not automate collection or use the data without separate applicable permission; the preserved research code is not an operational data source. No raw datasets are published.

The shared [Yahoo Finance (yfinance)](Equities/Yahoo_Finance/README.en.md) Historical and Daily Screen for Korea, the US and Japan are also **Research Reference Implementations**. Yahoo restricts automated collection without express prior permission; live authorization, complete coverage, prices and session definitions remain unverified. In particular, US and Japanese individual-equity access and daily screens are not guaranteed to match or represent actual exchange data.

[Back to Vermouth Quant Lab](../README.en.md)
