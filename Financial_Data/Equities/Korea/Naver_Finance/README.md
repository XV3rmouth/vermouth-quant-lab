# Naver Finance — Korean Equities

## Overview

Naver Finance is useful for historical daily OHLCV and individual listed-company research. Prior research used historical chart responses and daily price tables. These interfaces may differ in adjustment and trading-session definitions.

**Survivorship bias is a major limitation.** Naver Finance alone has not been established as a complete source of historical listed and delisted securities. A dataset constructed from currently listed companies cannot eliminate survivorship bias. Use independent historical universe and delisting records for market-wide backtests.

## Backfill

[backfill.py](backfill.py) converts a lawfully obtained historical chart response into a local CSV for a specified security and date range.

```bash
pip install -r requirements.txt
python backfill.py chart.txt 005930 2020-01-01 2025-12-31 chart_prices.csv
```

## Daily Update

[daily_update.py](daily_update.py) processes a lawfully obtained daily-price HTML snapshot and updates a separate local daily-price CSV. It can be invoked by a local scheduler after an authorized snapshot is available.

```bash
python daily_update.py daily.html 005930 daily_prices.csv
```

The two output series must remain separate until their adjustment and session definitions have been reconciled. Conflicting observations are rejected rather than silently overwritten. The scripts do not make network requests, schedule jobs, or certify that a requested date range is complete.

Automated acquisition is not included because authorization for the historical web interfaces has not been established. Obtain inputs through permitted means and comply with applicable terms. No source data is redistributed.

## Verification

Run `python -m unittest discover -s tests -v` from this directory. Synthetic tests are supplied; live provider access and current response formats have not been verified.

## References

- [Naver Finance](https://stock.naver.com/)
- [Naver service disclaimer](https://policy.naver.com/policy/disclaimer.html)

[Back to Korean Equities](../README.md)
