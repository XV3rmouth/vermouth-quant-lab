[한국어](README.md) | **English**

# KRX — Korean Equities

## Data Coverage and Research Experience

Official exchange statistics are useful for reconstructing historical equity universes and cross-checking prices and trading activity. The legacy Open API catalog lists Korean daily equity trading data from January 4, 2010; this is not necessarily the coverage of the separate web or licensed products.

Prior research used date-specific security snapshots and historical delisting information. A current security master alone cannot establish a survivorship-bias-free historical universe. Historical adjusted-price coverage and market-status flags remain important unresolved issues. Regular-session prices and trading activity that includes after-hours sessions must be distinguished.

A provider notice reviewed on December 15, 2026 described planned changes to web login requirements on December 25, 2026 and termination of the legacy Open API on January 29, 2027. These were scheduled changes at the review date, not verified implementation outcomes. Check current notices before relying on either access route.

## Python Usage

Start with the official statistics interface and check the current authorized download or API options. Select the market, observation date and fields. Preserve security identifiers and trading-session definitions. Direct automated access is not implemented because the current permitted access route and associated rights must first be confirmed. A separate [Financial Services Commission stock price API](https://www.data.go.kr/data/15094808/openapi.do) was identified in prior source research as a candidate; check its product-specific coverage, update timing and license before use. A change to login requirements does not grant permission for bulk collection or redistribution.

No standalone example has been published or tested for this page yet.

## References

- [KRX Data Marketplace](https://data.krx.co.kr/)
- [KRX Open API catalog](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd)
- [KRX notices](https://openapi.krx.co.kr/contents/OPP/MAIN/main/index.cmd)
- [KRX web terms](https://data.krx.co.kr/contents/MDC/INFO/informationController/MDCINFO003.cmd)

[Back to Korean Equities](../README.en.md)
