# Offline calculations on user-supplied candidate data

**Status: Pending Revalidation.** Selected original methods, adapted to local files; not an official index reconstruction or a full rerun of the integrated study.

## Input contract

Prepare two CSV files from data you are authorized to use. Neither is supplied here.

- `members.csv`: `date,security,prior_market_cap,price_return`; one row per security and return session. The capitalization and membership must be determined at the **prior** close (not the current close); the subsequent close-to-close decimal price return must be verified for corporate actions, trading halts and terminal events. Security codes retain leading zeros. The focal codes are 005930 and 000660.
- `calendar.csv`: `date`; sorted unique expected return sessions. Reconcile to the exchange calendar independently, including unusual sessions and missing constituents. The program verifies exact observed date alignment, unique date-security keys, positive capitalizations, finite returns, and availability of both focal and residual members. It cannot prove that every historical constituent from the intended universe is present.

Do not infer adjusted prices by filling missing quotes, remove incomplete holdings to improve results, or use a contemporary stock list for old dates. Audit and explicitly reconcile the input panel before calculating returns.

## Run locally

From this directory:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python analyze.py --members /path/to/members.csv --calendar /path/to/calendar.csv --out /path/to/new-output
```

The new output directory contains daily unrestricted, capped and exclusion return series, HHI, focal weights, annual average concentration, daily expected-shortfall/tracking/return statistics and aggregate risk decomposition. The cap is 5% **for each focal company**; excess is redistributed proportionally among non-focal constituents. The exclusion benchmarks renormalize the remaining candidate universe. No transaction-cost or dividend-inclusive total-return series is implied.

`allocation.py`, `performance.py` and selected functions in `diagnostics.py` come from the author's market-concentration research. `analyze.py` is the portable local-file interface. The standalone comparison does not rebuild missing historical memberships, reconcile vendor prices, reproduce official index divisors, evaluate the full fixed-group sample, or rerun HAC/multiple-test/forecast inference. The original report must be read in light of those distinctions.

The tests include the original return-statistics regression cases and synthetic cap/exclusion arithmetic, invalid panel rejection, variance decomposition and causal temporal alignment checks. A synthetic pass verifies numerical behavior, not the published historical values.

[Back to research](README.md)
