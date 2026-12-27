[한국어](README.md) | **English**

# Small-Cap Effect in the Korean Equity Market

**Status: Ongoing — analysis code available; empirical results pending.**

Does firm size predict subsequent equity returns in Korea, and does the relationship survive alternative weighting schemes, outlier treatments and characteristic controls?

## Research Design

- Monthly market-capitalization decile sorts with equal-weighted, value-weighted and median returns.
- Diagnosis of extreme returns, missing next-month prices and universe exits.
- Ten robustness specifications covering winsorization, microcaps, low-priced stocks and preferred-share name heuristics.
- Monthly Fama–MacBeth regressions with conventional and Newey–West statistics.
- Controlled regressions using value, momentum, trading value, reversal and volatility.

See [Methodology](METHODOLOGY.md) and [Data requirements](DATA.md).

## Code

The [source directory](src/) contains the existing research implementation, adapted only to remove private database defaults. The original full workflow requires a compatible local MariaDB schema. A portable baseline decile workflow also accepts validated CSV inputs; it does not download market data.

```bash
pip install -r requirements.txt
cd src
python run_all.py
```

Configure the database environment variables described in DATA.md before running.

## Local CSV baseline

Use [the local data specification](DATA.md#portable-baseline) to prepare formation membership, all endpoint prices and a consecutive month-end calendar. The standalone baseline provides the original decile sorts and return statistics; the legacy SQL workflow still contains additional robustness and Fama–MacBeth analyses.

```bash
python -m unittest discover -s tests -v
python src/run_csv.py --formation /path/to/formation.csv --prices /path/to/prices.csv --calendar /path/to/calendar.csv --out /path/to/new-results
```

## Results

[Results](results/README.en.md) will be populated after the planned KIS-based rerun and validation. The author reported an initial small-cap effect, but the underlying results are not currently available for independent verification. No numerical empirical result is claimed here.

[Back to Factor Investing](../README.en.md)
