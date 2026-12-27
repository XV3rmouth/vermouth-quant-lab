[한국어](README.md) | **English**

# Small-Cap Effect in the Korean Equity Market

**Status — research design approved; data validation pending.** No implementation of the new specification or verified empirical results is published yet.

Does firm size relate to subsequent equity returns in Korea? Does the relationship survive alternative specifications, and is there economic value after costs and liquidity constraints? This study revalidates earlier analysis using improved data to address historical adjusted-price and capitalization limitations. It does not assume the existence of a small-cap effect.

## Research Design

| Item | Planned baseline |
|---|---|
| Market | Point-in-time KOSPI/KOSDAQ common stocks, including financials and subsequently delisted stocks while listed |
| Sample | Feb 2011–Nov 2026 (up to 190 months); sensitivity ending Dec 2025 (up to 179 months) |
| Sort and weights | Monthly capitalization deciles; value-weighted (by market capitalization) primary, equal-weighted supplementary |
| Confirmation | C1 pooled breakpoints, C2 KOSPI breakpoints, C3 Fama–MacBeth size coefficient; Holm correction |
| Risk and costs | Risk adjustment, robustness, liquidity and transaction-cost assessment |

### Experiments

| Experiment | Question |
|---|---|
| Experiment 1. Data Validation | Are adjusted prices, capitalization, delistings and point-in-time data reliable? |
| Experiment 2. Decile Analysis | Are there return differences and monotonicity across size bins? |
| Experiment 3. Holding Period Analysis | How does the effect vary by holding horizon and reclassification frequency? |
| Experiment 4. Distribution Analysis | Are average returns driven by extreme observations or a few stocks? |
| Experiment 5. Robustness Analysis | Does the relation survive microcap, illiquidity and measurement changes? |
| Experiment 6. Temporal & Market Analysis | Does it differ across markets, periods, seasons and market conditions? |
| Experiment 7. Fama–MacBeth Regression | Does the firm-level size association survive characteristic controls? |
| Experiment 8. Strategy Backtest | Does economic value survive costs and execution constraints? |

**[Detailed methodology](METHODOLOGY.en.md)** · [한국어 방법론](METHODOLOGY.md) · [Data requirements](DATA.md)

Clustering, machine learning, Quality controls and combined factor strategies are outside this study. Existence, robustness and implementability are interpreted separately.

## Scope of existing code

The previous SQL and local CSV implementations remain available for historical reference. **They are not implementations of the new specification or new-database validation results.** Reproduction instructions for the new specification will be updated after implementation and verification.

<details>
<summary>Earlier (legacy) analysis code and execution instructions</summary>

### Earlier implementation

The [source directory](src/) contains the existing research implementation, adapted only to remove private database defaults. The original full workflow requires a compatible local MariaDB schema. A portable baseline decile workflow also accepts validated CSV inputs; it does not download market data.

```bash
pip install -r requirements.txt
cd src
python run_all.py
```

For legacy runs only, configure the environment variables described in the [legacy interface](DATA.md#legacy-interface). Do not point this implementation at the new database without validation.

### Earlier local CSV baseline

Use [the local data specification](DATA.md#portable-baseline) to prepare formation membership, all endpoint prices and a consecutive month-end calendar. The standalone baseline provides the original decile sorts and return statistics; the legacy SQL workflow still contains additional robustness and Fama–MacBeth analyses.

```bash
python -m unittest discover -s tests -v
python src/run_csv.py --formation /path/to/formation.csv --prices /path/to/prices.csv --calendar /path/to/calendar.csv --out /path/to/new-results
```

</details>

## Results

[Results](results/README.en.md) contains no verified results for the new design. The author previously reported an apparent small-cap effect, but the underlying results are not available for independent verification and are not assumed by this research. Numerical results will be published only after data validation, confirmation and code review.

[Back to Factor Investing](../README.en.md)
