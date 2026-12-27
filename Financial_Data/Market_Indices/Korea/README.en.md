[한국어](README.md) | **English**

# South Korea — Market Indices

## Index Coverage

| Index | Index Provider | Base Date | Base Value | Launch Date | Earliest Available Data | Weighting Method |
|---|---|---|---:|---|---|---|
| KOSPI | Korea Exchange (KRX) | 1980-01-04 | 100 | 1983-01-04 | Not yet verified | Market-capitalization weighted |
| KOSDAQ | Korea Exchange (KRX) | 1996-07-01 | 1,000 | January 1997 | Not yet verified | Market-capitalization weighted |
| KRX 300 | Korea Exchange (KRX) | 2010-01-04 | 1,000 | 2018-02-05 | Not yet verified | Pending methodology verification |

KOSPI represents the main equity market, while KOSDAQ represents the KOSDAQ market. KRX 300 is a cross-market benchmark covering selected securities from both markets.

The KOSDAQ base value was originally 100 and was rescaled to 1,000 on January 26, 2004. Historical levels were adjusted accordingly. The KOSDAQ market opening date is distinct from the index publication date.

Base dates are not necessarily the earliest downloadable observations. Pre-launch historical values must not be treated as contemporaneously published index observations.

## Data Sources

The [direct KRX automated-collection exclusion](../../Equities/Korea/KRX/README.en.md) applies here. The web statistics and legacy Open API below are research references; the long-term free direct route is manual viewing and official file downloads.

| Source | Coverage / fields | Verification status |
|---|---|---|
| [KRX Data Marketplace](https://data.krx.co.kr/contents/MDC/STAT/standard/MDCSTAT001.jsp) | Index OHLC, changes, trading volume, trading value and market capitalization are listed in the official interface. | Manual download reference; historical coverage not yet tested. |
| [KRX OPEN API](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd) | KRX, KOSPI and KOSDAQ index series daily data; catalog coverage starts 2010-01-04. | Scheduled to close (Q1 2027); individual index history and live access not tested. |

## External Datasets

Third-party historical index dataset candidates.

| Dataset | Index | Reported Historical Coverage | Reported Sources |
|---|---|---|---|
| [FinanceData KRX Data Cache](https://github.com/FinanceData/fdr_krx_data_cache) | KOSPI, KOSDAQ (candidate coverage) | Not independently verified | KRX (reported) |

The repository is listed as a candidate, not a validated dataset. Actual index files, earliest observations, continuity, provenance and licensing require review. No verified external KRX 300 dataset has been identified. No third-party data has been redistributed here.

## Data Validation

Historical coverage, missing trading sessions, cross-source agreement and price versus total-return definitions remain to be verified. No historical series has been downloaded or published for this page.

## References

- [KRX OPEN API — Service catalog](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd) — published daily index series coverage. The catalog start date is not necessarily the first observation for every index or the coverage of the separate KRX web interface.

- [KRX — KOSPI Market](https://global.krx.co.kr/contents/GLB/02/0201/0201010100/GLB0201010100.jsp)
- [KRX — Corporate brochure, historical timeline](https://global.krx.co.kr/contents/GLB/01/0107/0107010000/20170630_eng_brochure.pdf#page=15)
- [KRX — Investor education guide](https://main.krxverse.co.kr/_contents/ACA/02/02010200/file/220104_beginner.pdf#page=68)
- [KDI — KOSPI and KOSDAQ markets](https://eiec.kdi.re.kr/material/clickView.do?cidx=2029&click_yymm=201512)
- Bank of Korea, *Guide to Economic Indicators* (알기쉬운 경제지표해설), securities market statistics, p. 181 — KOSDAQ publication and rebasing history.
- [KRX — KRX 300 launch information](https://www.krx.co.kr/contents/OPN/01/01040211/KRX300Future.pdf#page=1)

[Back to Market Indices](../README.en.md)
