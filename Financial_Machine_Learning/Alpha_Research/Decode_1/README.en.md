[한국어](README.md) | **English**

# Decode 1 — Predictive Power and Persistence of Technical Indicators

**Status: research design; new empirical validation not run.**

## Research question

Do technical indicators derived from daily price and volume provide predictive information about subsequent cross-sectional stock returns in Korea? How persistent and reliable is that information out of sample?

## Research design

| Stage | Purpose |
| --- | --- |
| Decode 1-1 | Predictive power of individual indicators |
| Decode 1-2 | Compare representations of inputs and targets and model choices |
| Decode 1-3 | Persistence across future return measurement horizons |
| Decode 1-4 | Out-of-sample reliability and reproducibility |

The current design compares 61 daily input variables, future returns over 3, 5, 10, 20, 60, 120 and 250 trading days, and raw and cross-sectional rank representations. Candidate models are linear regression, Ridge, Random Forest, LightGBM and XGBoost. The plan uses expanding walk-forward evaluation, at least five initial years of completed training samples, monthly retraining and daily prediction. Preprocessing and inference details are subject to independent review.

## Validation and limitations

Historical eligible universes, corporate actions, delisting returns, adjusted prices, forward-label availability and leakage across splits must be verified. Actual data-quality checks, model training and performance analysis have not yet been performed.

Legacy raw-price results of [OHLCV-Based Stock Selection](../OHLCV_Based_Stock_Selection/README.en.md) are invalid. This study asks about predictive information, not trading profitability or weight optimization.

The publication scope is limited to the research question and design summary. Raw data, private settings and results are not included.

[Back to Alpha Research](../README.en.md)
