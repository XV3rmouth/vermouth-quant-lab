**English** | [한국어](README.md)

# Offline calculations on user-supplied candidate data

**Scope: selected offline calculations, not a full replication.** Selected original methods, adapted to local files; not an official index reconstruction or a full rerun of the integrated study.

## Input contract

Prepare two CSV files from data you are authorized to use. Neither is supplied here.

- `members.csv`: `date,security,prior_market_cap,price_return`; one row per security and return session. The capitalization and membership must be determined at the **prior** close (not the current close); the subsequent close-to-close decimal price return must be verified for corporate actions, trading halts and terminal events. Security codes retain leading zeros. The focal codes are 005930 and 000660.
- `calendar.csv`: `date`; sorted unique expected return sessions. Reconcile to the exchange calendar independently, including unusual sessions and missing constituents. The program verifies exact observed date alignment, unique date-security keys, positive capitalizations, finite returns, and availability of both focal and residual members. It cannot prove that every historical constituent from the intended universe is present.

Do not infer adjusted prices by filling missing quotes, remove incomplete holdings to improve results, or use a contemporary stock list for old dates. Audit and explicitly reconcile the input panel before calculating returns.

## Run locally

From the directory containing this guide (`reproduction/`):

```bash
cd code
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python analyze.py --members /path/to/members.csv --calendar /path/to/calendar.csv --out /path/to/new-output
```

The new output directory contains daily unrestricted, capped and exclusion return series, HHI, focal weights, annual average concentration, daily expected-shortfall/tracking/return statistics and aggregate risk decomposition. The cap is 5% **for each focal company**; excess is redistributed proportionally among non-focal constituents. The exclusion benchmarks renormalize the remaining candidate universe. No transaction-cost or dividend-inclusive total-return series is implied.

`allocation.py`, `performance.py` and selected functions in `diagnostics.py` come from the author's market-concentration research. `analyze.py` is the portable local-file interface. The standalone comparison does not rebuild missing historical memberships, reconcile vendor prices, reproduce official index divisors, evaluate the full fixed-group sample, or rerun HAC/multiple-test/forecast inference. Read Chapter 1 in light of these distinctions.

The tests include the original return-statistics regression cases and synthetic cap/exclusion arithmetic, invalid panel rejection, variance decomposition and causal temporal alignment checks. A synthetic pass verifies numerical behavior, not the published historical values.

## Additional numerical routines (Chapters 2–3)

[market_diagnostics.py](code/market_diagnostics.py) contains selected original numerical kernels, extracted from the research implementations without proprietary project dependencies, not a complete pipeline. All inputs must be locally prepared, authorized, finite and aligned.

- `gap(cap, returns)` and `weighted_gap_statistics(weight, returns)`: one common start-date sample; positive starting caps or normalized weights; cumulative decimal price returns. A valid log gap requires a weighted return and median greater than −1, and a nonzero log-return interquartile range for the standardized metric. The original clipping at −0.9999 only applies to the dispersion term.
- `top_two(cap)`, `set_top(cap, mask, target)`: stable starting ranks and common weights, with nonempty top and remaining groups and positive starting capitalization. Target in [0,1]. Historical windows and terminal security treatments must be prepared independently.
- `compare_earnings_and_prices(table)`: columns `before, after, cap, price`, one row per eligible firm, same currency for earnings and capitalization, decimal return. `down` in output keys means not increased (flat earnings are also counted separately). No point-in-time audit or valuation inference.
- `size_split(first, second)`, `share_split(first, second, members)`: three aligned assets in order Samsung, SK Hynix, rest; states are (normalized weights, annualized volatilities, correlation matrix). Fractions require a nonzero change and positive portfolio variance.
- `structure(before, after, factor_before, factor_after)`: aligned firm-return matrices (rows sessions, columns firms) and corresponding factor series. Nonconstant, finite inputs and sufficient observations are required.
- `scores(returns, clip=None)` and `explained(before, after)`: equal-weight residual standardization and prior leading-direction projection. Align firm columns across windows; a never-moving firm is assigned zero. Nonzero leading direction and nonconstant market factor required. The original statistic divides projected squared scores by firm count; it does not rescale by realized total variance for zero-score firms. No historical threshold or simulation calibration is inferred by these functions.

The routines preserve the original formulas on their intended inputs. They are not a vendor cleaner, company mapping system or production API. The full selection, financial-report processing, resampling, simulation and historical reconstruction are not supplied. Run the same unittest command above for synthetic arithmetic checks; passing tests cannot recreate or validate the published historical data.

[Back to research](../README.en.md)
