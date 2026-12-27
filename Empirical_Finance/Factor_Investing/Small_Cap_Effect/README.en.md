[한국어](README.md) | **English**

# Small-Cap Effect in the Korean Equity Market

Do smaller firms earn higher subsequent stock returns than larger firms? This study examines whether that relationship exists in the Korean equity market, whether it survives alternative research specifications, and whether it has economic value after transaction costs and liquidity constraints.

The study revisits earlier research using newly obtained data intended to address limitations in adjusted closing prices and historical market capitalization. The sample overlaps with the earlier analysis, so this is not an independent out-of-sample test. The quality of the new data has not yet been verified, and the existence of a small-cap effect is not assumed.

**Status:** Research design complete · Data validation pending · No new empirical results published

## Research Design

| Item | Research specification |
|---|---|
| Eligible stocks | KOSPI and KOSDAQ common stocks, including financial firms. Preferred shares, special purpose acquisition companies and real estate investment trusts are excluded |
| Delisted stocks | Stocks listed at the relevant observation date are included irrespective of subsequent delisting |
| Sample period | Planned return period: February 2011–November 2026 (190 months). A sample ending in December 2025 (179 months) is also examined for sensitivity to the 2026 delisting-rule changes |
| Sorting and weights | Monthly market-capitalization deciles. Value weighting, proportional to market capitalization, is primary; equal weighting is supplementary |
| Returns | Adjusted closing prices; distinguish price returns from total returns according to the treatment of cash dividends |
| Main tests | Small-minus-large return differences using pooled-market and KOSPI-only breakpoints, each applied to the full eligible universe, and the size coefficient in a Fama–MacBeth regression. Apply the Holm multiple-testing correction |

The difference in returns between the smallest and largest capitalization groups is the primary measure. Actual sample coverage and data definitions will be finalized after data validation.

## Experiments

| Experiment | Research question |
|---|---|
| 1. Data Validation | Are adjusted prices, capitalization, delisting histories and point-in-time data availability reliable? |
| 2. Decile Analysis | Do smaller firms earn higher subsequent returns across the capitalization groups, and do differences survive risk adjustment? |
| 3. Holding Period and Reclassification Analysis | How does the relationship vary with holding periods and portfolio reclassification frequency? |
| 4. Return Distribution Analysis | Are average returns driven by extreme observations or a few stocks? |
| 5. Robustness Analysis | Does the relationship survive changes such as excluding microcap, low-priced or illiquid stocks? |
| 6. Temporal and Market Analysis | Does the relationship differ across markets, periods, seasons or market conditions? |
| 7. Fama–MacBeth Regression | Does the relationship between firm size and subsequent returns survive characteristic controls? |
| 8. Strategy Backtest | Does the relationship retain economic value after transaction costs and execution constraints? |

[Detailed methodology](METHODOLOGY.en.md) · [Data requirements](DATA.md)

The focus is a single-factor assessment of the size effect. Clustering, machine learning, quality-related controls such as profitability and financial soundness, combined factor strategies, and post-result optimization are outside the scope. Existence, robustness and practical implementability are evaluated separately.

## Scope of Public Code

The currently published code is the implementation used for the earlier study. **It does not implement the new research design and has not been validated against the new database.** Reproduction instructions will be updated after development and verification.

<details>
<summary>Earlier analysis code and execution instructions</summary>

### Full analysis

The [source code](src/) preserves the earlier research implementation with private database defaults removed. The full analysis requires a compatible local MariaDB database.

```bash
pip install -r requirements.txt
cd src
python run_all.py
```

For earlier runs only, configure the environment variables described in the [previous database specification](DATA.md#legacy-interface). Do not connect this code directly to the new database.

### Decile analysis using local CSV files

Following the [local data specification](DATA.md#portable-baseline), prepare stock membership at portfolio formation, endpoint prices and a consecutive month-end trading calendar. The local CSV workflow provides the earlier decile sorts and return statistics without downloading market data. The earlier database workflow includes the additional robustness and Fama–MacBeth analyses.

```bash
python -m unittest discover -s tests -v
python src/run_csv.py --formation /path/to/formation.csv --prices /path/to/prices.csv --calendar /path/to/calendar.csv --out /path/to/new-results
```

</details>

## Results

No verified results from the new research design are available in [Research Results](results/README.en.md). The earlier findings have not been independently verified and are not treated as conclusions of this study. Numerical results and limitations will be published after the data, implementation and empirical results have been reviewed.

[Back to Factor Investing](../README.en.md)
