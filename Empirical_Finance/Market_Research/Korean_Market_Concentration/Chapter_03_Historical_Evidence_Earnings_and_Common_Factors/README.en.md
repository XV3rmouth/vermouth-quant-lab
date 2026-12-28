**English** | [한국어](README.md)

# Chapter 3 — Historical Evidence, Earnings and Common Factors

> The KOSPI gap remained historically unusual after excluding the top two. Realized earnings gains did not always coincide with price gains, and the new-versus-enlarged factor question remains indistinguishable.

[Research overview](../README.en.md) · [Data and design](../data_and_results/README.en.md) · [Public code and reproduction](../reproduction/README.en.md)

## 1. Data

The 252-session evaluation is 2025-08-29–2026-09-11. P1/P3 start-date buy-and-hold samples contain 821 KOSPI and 1,723 KOSDAQ firms (79 SPACs excluded). P2 has 759 firms with both endpoint financials (757 for operating income). P4 estimates and evaluates on adjacent 252-session windows with a start-date eligible 500-firm sample excluding Samsung and Hynix, not selected using evaluation-period trading. Returns exclude dividends; transferred listings remain in the start market (none during this episode); actual terminal settlements are incompletely known.

## 2. Experiment 1 — Historical gap after exclusion (P1)

Remove the start-date top two in every historical and evaluation window, compute weighted return and median on the same remaining sample. Compare absolute log gap to the overlapping historical 95th percentile and maximum of ten backward-anchored nonoverlapping windows ending by 2025-08-29. Standardized gap supplements it.

| 252-session metric | Evaluation | Overlap 95th | Disjoint max |
|---|---:|---:|---:|
| Full log gap | +0.825 | 0.220 | 0.248 |
| Top-two-excluded log gap | +0.375 | 0.197 | 0.233 |
| Excluded standardized gap | +0.859 | 0.504 | 0.667 |

![Historical comparison](figures/01_historical_gap.svg)

Without top two: weighted return +39.2%, median −4.3%. The immediately preceding disjoint window produced 0.233. Historical top two vary. Full simple gap 122.7 pp splits into 109.5 pp (89%) weighted minus equal-weight and 13.2 pp (11%) equal-weight minus median: arithmetic weighting/return association and mean–median difference, not size premium or skewness.

| Combined start weight | Adjusted portfolio return | Log gap |
|---|---:|---:|
| Equal-weight level 0.24% | +40.0% | 0.380 |
| 2015–2019 mean 22.1% | +112.0% | 0.795 |
| Actual 24.0% | +118.5% | 0.825 |

![Starting weights](figures/02_weight_sensitivity.svg)

Within-group weights are held relative; the first row is not the fully equal-weight market. This rechecks Chapter 2's fixed-pair residual 0.370 using date-specific ranks, adjusted prices and aligned samples (0.375). Ten disjoint observations and overlap preclude a conventional significance-level interpretation. Weight and relative returns are jointly necessary arithmetic components, not separately identified causes.

## 3. Experiment 2 — Earnings of typical firms (P2)

Compare trailing four-quarter realized earnings at both endpoints. Earnings change divided by starting capitalization supports negative earnings but is not an earnings growth rate. Fraction increasing and median sign are not independent evidence; no threshold classification.

| Net income | All 759 | Excluding two (757) |
|---|---:|---:|
| Increased | 493 (65.0%) | 491 (64.9%) |
| Earnings change/start cap median | +2.1% | +2.1% |
| Earnings change/start cap weighted | +12.5% | +3.5% |
| Price median | −4.0% | −4.1% |
| Price weighted | +123.2% | +40.6% |

Operating earnings increased in 64.3% of the sample. Flat price returns have absolute value no more than 0.000001.

| Earnings direction | Price up | Flat | Down | Up fraction | Price median |
|---|---:|---:|---:|---:|---:|
| Increased (493) | 244 | 5 | 244 | 49.5% | 0.0% |
| Decreased (266) | 80 | 3 | 183 | 30.1% | −14.0% |

![Earnings and price direction](figures/03_earnings_stock.svg)

Gross net-income increases KRW 348 trillion, decreases KRW 29 trillion, net increase KRW 319 trillion. The two firms' KRW 252 trillion is 79% of net increase and 72% of gross increases. Most firms' earnings improved; those firms had better relative price outcomes, but about half did not rise. No inference on why or historical unusualness. Expected earnings absent; filings can include later corrections (point-in-time grade B), and net-income fields mix consolidated attributable to owners (591), total consolidated (61) and separate (107). Do not compare gap magnitudes directly or attribute the difference to valuation multiples.

## 4. Experiment 3 — KOSPI vs KOSDAQ (P3)

Match combined top-two start weights to KOSPI 24.0% and KOSDAQ 8.4% preserving within-group relative weights, compare actual and excluded results.

| Metric | KOSPI | KOSDAQ |
|---|---:|---:|
| Firms | 821 | 1,723 |
| Weighted price return | +118.5% | +5.0% |
| Median | −4.3% | −21.1% |
| Top two | Samsung, Hynix | Alteogen, EcoPro BM |

| Log gap | KOSPI | KOSDAQ |
|---|---:|---:|
| Actual | 0.825 | 0.286 |
| Combined 24.0% | 0.825 | 0.251 |
| Combined 8.4% | 0.557 | 0.286 |
| Top two removed | 0.375 | 0.305 |

![Matched weights](figures/04_market_comparison.svg)

Removal reduces the between-market difference 0.539→0.070 (~87%); standardized gaps remain 0.859 versus 0.492. Representativeness is not established as equal. KOSDAQ historical unusualness was not evaluated. KOSDAQ capitalization missing on 2026-08-19 and annual tracking error 2.2%; terminal −100% sensitivity gives actual-weight gap 0.284. Descriptive one-event comparison only.

## 5. Experiment 4 — Identification of a second common movement (P4)

Estimate the first residual principal-component direction on previous 252 sessions, measure the proportion of next 252 standardized residual variance explained. K=1. The 5.29% simulation reference fixed before evaluation is not a real-data significance level.

| Normal simulation (1,000 each) | Mean explained | Classified enlarged |
|---|---:|---:|
| Unchanged | 4.5% | 6% |
| Prior leading factor enlarged | 6.3% | 94% |
| Prior weak factor enlarged | 4.6% | 8% |
| New factor | 4.5% | 5% |

The normal/fixed-loading power passes the 80% criterion. Split validation powers 94.6%, 93.8%; new-factor false classifications 8.8%, 3.8%. Weak existing and new factors remain hard to separate.

| Real-data metric | Value |
|---|---:|
| Past direction variance explained | **2.86%** |
| Fixed simulation reference | 5.29% |
| Leading eigenvalue share, past / later | 5.24% / 7.20% |
| Direction cosine | 0.35 |
| First / latter 126 explained | 3.47% / 2.41% |

| Sensitivity | Explained | Reference | Verdict |
|---|---:|---:|---|
| Higher reference | 2.86% | 5.31% | Indistinguishable |
| Heavy tails | 2.86% | 4.67% | Indistinguishable |
| Standardized scores clipped ±3 | 3.11% | 5.29% | Indistinguishable |

![Historical and fixed simulation reference](figures/05_factor_explanation.svg)

423 overlapping historical windows: median 2.48%, 95th percentile 3.30%, maximum 4.58%; none exceeded 5.29%. 29% had a cosine below 0.35.

| Assumption/reference | Leading expansion detected | New factor falsely enlarged |
|---|---:|---:|
| Normal 5.29% | 94% | 5% |
| Heavy tails 5.29% | 23.9% | 1.1% |
| Heavy tails 4.67% | 36.4% | 5% |

![Power limitation](figures/06_detection_power.svg)

The heavy-tailed simulation uses daily common scaling with multivariate t, four degrees of freedom (assumed, not fitted). **Indistinguishable:** failing the reference rejects neither old-factor amplification nor supports emergence. Nine terminated series kept the last price; historical listing/delisting availability not independently checked. The actual criterion is not changed after observing results.

## 6. Conclusion and verification

P1: recheck of unusual gap excluding the two largest. P2: most firms' earnings increased; price performance is better in that group, yet about half did not rise. P3: both markets have positive gaps; KOSDAQ unusualness unknown. P4: indistinguishable; structural change unresolved.

KOSDAQ corporate-action corrections revised the initial log gap 0.3062→0.2860 (reverse splits and debt conversion require adjustment rather than treating market-cap changes as shareholder returns). Original closeout reports 14 Chapter 3 tests (including actual-data P4) and 43 Chapter 2 tests plus some independent formula checks. No third-party raw-data replication or new experiment for public release. The findings are exploratory and do not establish causal change or predictive performance.
