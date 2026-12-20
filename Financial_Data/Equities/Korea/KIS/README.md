# KIS — Korean Equities

## Data Coverage and Research Experience

The official brokerage API supports domestic daily and intraday price queries. The documented domestic historical chart endpoint supports original and adjusted prices and up to 100 observations per request. These parameters apply to that endpoint, not necessarily every KIS service.

Prior research found KIS useful for Korean small-cap coverage and historical price collection. Historical universe reconstruction combined KIS with KRX delisting information; KIS alone was not established as sufficient to eliminate survivorship bias. Adjustment factors, dividend treatment and session-specific coverage require separate validation.

## Python Usage

Use the official Python examples linked below. Configure credentials locally, authenticate, select the domestic historical chart endpoint, and request original or adjusted prices explicitly. Keep credentials out of source control. A standalone collection example and pagination checks will be added after review and testing.

No standalone example has been published or tested for this page yet.

## References

- [KIS developer portal](https://apiportal.koreainvestment.com/intro)
- [Official Python examples](https://github.com/koreainvestment/open-trading-api)

[Back to Korean Equities](../README.md)
