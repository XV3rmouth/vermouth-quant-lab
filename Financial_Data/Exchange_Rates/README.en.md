[한국어](README.md) | **English**

# Exchange Rates

Currency exchange rate time series. Record the numerator and denominator currency, observation convention, session timestamp, units and publication date.

## Candidate Sources

- [FRED](https://fred.stlouisfed.org/docs/api/fred/): official statistical series including [DEXKOUS](https://fred.stlouisfed.org/series/DEXKOUS), Korean won per U.S. dollar. Series-specific date coverage, provider and terms require verification before use.
- [Bank of Korea ECOS](https://ecos.bok.or.kr/): Korean official economic statistics; the appropriate exchange-rate series and authorized collection interface require verification.

A currency quote, fixing, spot market close and return-conversion series are not automatically equivalent. Align FX observations and equity market sessions before combining datasets. Historical vintage or release timing matters where later revisions are possible. Collection code and live validation remain pending; no datasets are distributed.

[Back to Financial Data](../README.en.md)
