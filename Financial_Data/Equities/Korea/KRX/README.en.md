[한국어](README.md) | **English**

# KRX — Korean Equities (Manual Download Reference)

**Status: excluded from direct automated collection in Vermouth Quant Lab as of December 27, 2026.**

Official KRX statistics remain useful for date-specific historical security universes, prices, capitalization, listed shares and delisting records. Following the membership changes effective December 25, 2026, free statistical screens can be accessed without login. KRX explicitly prohibits automated collection (including crawling) of its web screens and data, and unauthorized copying and distribution. Removing the login requirement does not grant scraping permission.

## Access options

- **Free direct access:** manually view the official website and use its built-in download feature for CSV or other offered files. This repository does not provide a web crawler.
- **Legacy KRX Open API:** new key issuance has stopped and the official homepage announces closure in Q1 2027. Existing key holders should check their access terms before closure; it is not a long-term automated collection source.
- **Paid data products:** period-based purchases and subscriptions are available subject to product and contractual terms.
- **Public Data Portal:** separate automated collectors through the Financial Services Commission API are retained under [FSC](../FSC/README.en.md). The underlying exchange data originates from KRX but the access route is not direct KRX collection.

The legacy KRX API catalog reports daily domestic equity data from January 4, 2010; the FSC stock-price API starts January 2, 2020. The maximum historical span of manual downloads requires separate verification. Delisted-stock screens support universe research but do not independently establish complete historical coverage, suspension records, delisting proceeds or point-in-time accuracy.

## Official references

- [KRX Data Marketplace](https://data.krx.co.kr/) — usage notices and manual downloads
- [All-stock daily prices](https://data.krx.co.kr/contents/MDC/STAT/standard/MDCSTAT015.jsp)
- [Delisted securities](https://data.krx.co.kr/contents/MDC/STAT/issue/MDCSTAT238.jsp)
- [Delisted-security price history](https://data.krx.co.kr/contents/MDC/STAT/issue/MDCSTAT239.jsp)
- [KRX Open API notices](https://openapi.krx.co.kr/) · [legacy service catalog](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd)
- [KRX historical data products](https://data.krx.co.kr/contents/RDC/DATAINFO/sub/historical.jsp)

No raw observations are distributed. Check the applicable rights and terms for use, processing and redistribution of previously obtained or newly downloaded data.

[Back to Korean Equities](../README.en.md)
