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

The [source directory](src/) contains the existing research implementation, adapted only to remove private database defaults. It requires a compatible local MariaDB schema; it is not a standalone KIS downloader or a verified CSV pipeline.

```bash
pip install -r requirements.txt
cd src
python run_all.py
```

Configure the database environment variables described in DATA.md before running.

## Results

[Results](results/) will be populated after the planned KIS-based rerun and validation. No empirical findings or performance claims are made at this stage.

[Back to Factor Investing](../README.md)
