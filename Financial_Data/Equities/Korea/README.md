# South Korea — Equities

Research on Korean equity prices, historical security universes, trading activity, and corporate actions.

## Data Sources

| Source | Main coverage | Access | Research limitations |
|---|---|---|---|
| [KRX](https://data.krx.co.kr/) | Daily prices, market capitalization, shares outstanding, trading activity, historical security information | Web statistics, API and licensed products | Historical adjusted-price coverage, session definitions, access and redistribution restrictions |
| [Korea Investment & Securities (KIS)](https://apiportal.koreainvestment.com/intro) | Daily and intraday prices, trading activity, security reference information | Authenticated brokerage API | Historical universe completeness, adjustment definitions, account-specific limits |
| [Naver Finance](https://stock.naver.com/) | Individual equity prices, charts and company information | Public web interface | Delisted securities, historical universe coverage, adjustment definitions |
| [KIND](https://kind.krx.co.kr/) | Listing and delisting information, disclosures, corporate actions and market notices | Public web interface | Historical completeness and bulk access not verified; not an OHLCV provider |
| [Yahoo Finance](https://finance.yahoo.com/) | Global equity prices, adjusted prices, dividends and splits | Web interface; unofficial libraries also exist | Korean small-cap and delisted security coverage not established |

## Source Notes

### KRX

Official exchange statistics are useful for reconstructing historical equity universes and cross-checking prices and trading activity. The legacy Open API catalog lists Korean daily equity trading data from January 4, 2010; this is not necessarily the coverage of the separate web or licensed products.

Prior research used date-specific security snapshots and historical delisting information. A current security master alone cannot establish a survivorship-bias-free historical universe. Historical adjusted-price coverage and market-status flags remain important unresolved issues. Regular-session prices and trading activity that includes after-hours sessions must be distinguished.

A provider notice reviewed on December 15, 2026 described planned changes to web login requirements on December 25, 2026 and termination of the legacy Open API on January 29, 2027. These were scheduled changes at the review date, not verified implementation outcomes. Check current notices before relying on either access route.

### KIS

The official brokerage API supports domestic daily and intraday price queries. The documented domestic historical chart endpoint supports original and adjusted prices and up to 100 observations per request. These parameters apply to that endpoint, not necessarily every KIS service.

Prior research found KIS useful for Korean small-cap coverage and historical price collection. Historical universe reconstruction combined KIS with KRX delisting information; KIS alone was not established as sufficient to eliminate survivorship bias. Adjustment factors, dividend treatment and session-specific coverage require separate validation.

### Naver Finance

Useful for individual listed-company analysis and price cross-checks. Earlier research used historical chart and daily price interfaces, including adjusted closing prices. This experience does not establish that every current interface returns adjusted prices.

A prior Samsung Electronics price audit distinguished unadjusted regular-session closing prices, final prices including after-hours trading, and legacy adjusted prices. These series should not be mixed without checking their definitions. Delisted-security coverage and historical universe completeness remain limitations.

### KIND

A complementary reference for listing dates, delisting reasons, trading suspensions and corporate-action disclosures. It can help validate security life cycles and event dates. Complete historical coverage and automated bulk access have not been established.

### Yahoo Finance

A useful global comparison source. Historical adjusted close generally reflects splits and distributions, while close may itself be split-adjusted. Prior research encountered gaps in Korean small-cap coverage; the extent of those gaps has not been quantified. It should not be assumed to provide a complete historical Korean equity universe.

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

## References

- [KRX Open API service catalog](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd)
- [KRX Open API notices](https://openapi.krx.co.kr/contents/OPP/MAIN/main/index.cmd)
- [KRX all-security prices](https://data.krx.co.kr/contents/MDC/MDI/outerLoader/index.cmd?screenId=MDCSTAT015)
- [KRX web terms](https://data.krx.co.kr/contents/MDC/INFO/informationController/MDCINFO003.cmd)
- [KIS official API examples](https://github.com/koreainvestment/open-trading-api)
- [KIND listed companies](https://kind.krx.co.kr/corpgeneral/corpList.do?method=loadInitPage)
- [KIND delisting information](https://kind.krx.co.kr/investwarn/delcompany.do?method=searchDelCompanyMain)
- [Naver service disclaimer](https://policy.naver.com/policy/disclaimer.html)
- [Yahoo Finance terms](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html)
- [yfinance documentation](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)

[Back to Equities](../README.md)
