[한국어](README.md) | **English**

# OHLCV-Based Stock Selection

**Status: Pending Revalidation — exploratory feature code available; original performance invalid.**

## Description

Can price and volume features rank Korean equities by next-month returns better than simple baselines? The original exploratory study implemented ten causal technical features and compared Random Forest, LightGBM and XGBoost with rolling 36-month model fitting. It also designed Rank IC, permutation importance, ablations and MA63 decile diagnostics.

## Conclusion

The initial raw-price backtest produced implausible return paths and is invalid. Corporate actions, historical universe membership and delisting/missing-label selection were not resolved. No ranking of models or investable performance can be inferred from those runs. Validated features are a prerequisite for a new model comparison, not evidence of predictive value.

## Public implementation

[`features.py`](features.py) retains the original ten feature equations: 21/63/126-session momentum, 5-session reversal, 21-session volatility, 21/63-session distance from moving averages, 21-session mean intraday range, log 21-session average price times volume, and 63-session drawdown. The portable extraction separates past features from future returns. Missing sessions invalidate the required 127-observation history; month-end output uses the supplied market calendar and does not silently substitute earlier closes. The final month is withheld unless a later month is present in the calendar.

Supply local, authorized files:

- `prices.csv`: `date,symbol,open,high,low,close,volume` with unique date/security keys and consistent corporate-action treatment across OHLC. Volume and price adjustment conventions must be reconciled before interpreting the price-times-volume feature.
- `calendar.csv`: `date` on sorted unique exchange trading sessions, including the full lookback, and at least the following month to identify a complete signal month.

The script checks finite prices, OHLC consistency, duplicate keys, nonnegative volume and extreme close-to-close discontinuities (greater than 80% in absolute value). The extreme-return guard is only an audit trigger; it cannot resolve splits or real price jumps. It may reject valid but extreme events and miss smaller errors.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python features.py --prices /path/to/prices.csv --calendar /path/to/calendar.csv --out /path/to/new-output
```

The output `monthly_features.csv` contains month-end features and a completeness flag, not predictions or realized future returns.

## Pending analysis

Before implementing a fair rerun, verify historical eligibility at each signal, define open-to-open returns using exact trading sessions and terminal proceeds, avoid dropping test candidates based on the availability of future returns, enforce the label-availability embargo, model fees and executable turnover, and compare against momentum/equal-weight benchmarks with out-of-sample Rank IC and uncertainty. Earlier price-only prototypes did not establish these conditions; the performance/backtest code is not distributed as a validated system.

The new research design building on this earlier exploration is managed in [Decode 1](../Decode_1/README.en.md). Legacy performance is not evidence for the new study.

[Back to Alpha Research](../README.en.md)
