[한국어](README.md) | **English**

# United States — Market Indices

## Index Coverage

| Index | Index Provider | Base Date | Base Value | Launch Date | Official First Value Date | Weighting Method |
|---|---|---|---:|---|---|---|
| S&P 500 | S&P Dow Jones Indices | 1941–1943 | 10 | 1957-03-04 | 1928-01-03 | Float-adjusted market capitalization |
| Dow Jones Industrial Average (DJIA) | S&P Dow Jones Indices | 1896-05-26 | 40.94 | 1896-05-26 | 1896-05-26 | Price weighted |

The S&P 500 represents US large-cap equities; the DJIA tracks 30 leading US companies. The weighting methods shown are current methodologies. S&P 500 history before its launch is retrospective according to the index provider. Official first value dates do not establish downloadable data coverage.

## Data Sources

| Data Source | Index / Series | Frequency | Earliest Available Data | Available Fields | Verification Status |
|---|---|---|---|---|---|
| [FRED](https://fred.stlouisfed.org/) | SP500 / DJIA | Daily | Pending | Pending | Not tested |
| [Yahoo Finance](https://finance.yahoo.com/) | ^GSPC / ^DJI | Pending | Pending | Pending | Not tested |
| Korea Investment & Securities (KIS) | Pending | Pending | Pending | Pending | Not tested |

Candidate sources are listed for subsequent review. Historical coverage, access conditions, fields and redistribution rights are not yet verified.

## External Datasets

| Dataset | Index | Reported Historical Coverage | Reported Sources |
|---|---|---|---|
| [dow-sp500-100-years](https://github.com/fja05680/dow-sp500-100-years) | S&P 500, Dow | S&P 500: 1927-12-30 onward; Dow: 1885-05-02 onward | Yahoo Finance, MeasuringWorth |
| [historical-index-api](https://github.com/jingerzz/historical-index-api) | S&P 500, DJIA | S&P 500: 1928-01-03 onward; DJIA: 1896-05-27 onward | Stooq, Yahoo Finance |

Third-party dataset candidates only. Coverage and provenance are reported by the repositories and have not been independently validated. The pre-1896 Dow history may include predecessor averages. Check source definitions, continuity, licensing and redistribution rights before use.

## Data Validation

No historical data collection or cross-source validation has been performed for this page.

## References

- [S&P U.S. Indices Methodology](https://www.spglobal.com/spdji/en/documents/methodologies/methodology-sp-us-indices.pdf) — Base Dates and History Availability.
- [Dow Jones Averages Methodology](https://www.spglobal.com/spdji/en/documents/methodologies/methodology-dj-averages.pdf) — Base Dates and History Availability.
- [S&P DJI — The S&P 500 and The Dow](https://www.spglobal.com/spdji/en/research-insights/index-literacy/the-sp-500-and-the-dow/) — composition and weighting.

[Back to Market Indices](../README.en.md)
