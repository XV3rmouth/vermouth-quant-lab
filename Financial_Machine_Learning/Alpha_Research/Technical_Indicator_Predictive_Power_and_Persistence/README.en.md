[한국어](README.md) | **English**

# Predictive Power and Persistence of Technical Indicators

**Status: research design finalized; dataset construction pending; new empirical validation not run.**

## Research question

Do technical indicators derived from daily price and volume provide predictive information about subsequent cross-sectional stock returns in Korea? How persistent and reliable is that information out of sample?

## Research design

| Stage | Purpose |
| --- | --- |
| 1 | Predictive power of individual indicators |
| 2 | Compare representations of inputs and targets and model choices |
| 3 | Persistence across future return measurement horizons |
| 4 | Out-of-sample reliability and reproducibility |

The current design compares 61 daily input variables, future returns over 3, 5, 10, 20, 60, 120 and 250 trading days, and raw and cross-sectional rank representations. Candidate models are linear regression, Ridge, Random Forest, LightGBM and XGBoost. The plan uses expanding walk-forward evaluation, at least five initial years of completed training samples, monthly retraining and daily prediction. The detailed research specification is finalized; experiments await verification of dataset eligibility and implementation conditions.

## Validation and limitations

Historical eligible universes, corporate actions, delisting returns, adjusted prices, forward-label availability and leakage across splits must be verified. Actual data-quality checks, model training and performance analysis have not yet been performed.

Earlier exploratory raw-price results are invalid and are not evidence for this study. This study asks about predictive information, not trading profitability or weight optimization.

The publication scope is limited to the research question and design summary. Raw data, private settings and results are not included.

[Back to Alpha Research](../README.en.md)
