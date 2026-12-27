[한국어](README.md) | **English**

# Market Analytics

Calculate daily price indicators to assist analysis. Analytics does not select an investment strategy or authorize trades.

## Implementation — offline-tested

[features.py](features.py) calculates price returns using 21, 63, 126 and 252 session lags, moving averages over 5, 20 and 60 sessions, 252-return annualized population volatility and the positive fraction of twelve monthly-spaced cumulative lookbacks. These are price-based indicators, not dividend-inclusive total returns.

The caller provides a verified session calendar, an as-of date, and a chronological single-security series using one price definition. The module rejects gaps, duplicate dates, future inputs and mixed price definitions rather than silently dropping rows. It omits indicators with insufficient lookback history. The caller chooses ordinary or adjusted data intentionally; ordinary prices preserve the original price-indicator convention but can be distorted by corporate actions. Adjusted prices require separate definition and revision checks.

A fundamentals pipeline, automatic stock screening and market-wide snapshots are pending implementation. No proprietary selection rule is included.

Run [the offline example](../demo.py) from the repository root with `python -m Trading_Systems.demo`.

[Back to Trading Systems](../README.en.md)
