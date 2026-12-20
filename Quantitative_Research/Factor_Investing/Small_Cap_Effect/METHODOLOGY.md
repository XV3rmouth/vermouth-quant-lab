# Methodology

Formation occurs at month-end t using the eligible non-financial equity universe. The existing implementation computes the return using the exact next month-end price, independently of eligibility at t+1. D1 is the smallest capitalization decile and D10 the largest. The D1 minus D10 spread is a size-sort spread, not the canonical Fama–French SMB factor.

The analysis compares equal-weighted, capitalization-weighted and median returns, then diagnoses missing prices, universe exits and extreme observations. Robustness scenarios include 1/99 percentile winsorization, exclusion of the bottom 1%, 3% or 5% by capitalization, KRW 1,000 and 2,000 price thresholds, combined filters, and preferred-share name heuristics.

Monthly cross-sectional regressions examine log market capitalization alone and with inverse PBR, 12–1 momentum, log trading value, prior monthly return and three-month volatility. The implementation uses cross-sectional winsorization and standardization for controlled specifications and a default Newey–West lag of three.

## Limitations requiring validation

The existing implementation uses a single close field for returns and price filters. Corporate-action adjustments and raw-price eligibility must be separated or reconciled before interpreting results. Missing delisting returns are not resolved merely by diagnosing missing prices. Row-based momentum lags require calendar-continuity checks. The final formation month has no forward return within the configured calendar. Point-in-time universe membership, valuation availability, duplicate keys, transaction costs and liquidity constraints require review. These are research associations, not evidence of a tradable net-return strategy.

[Back to research](README.md)
