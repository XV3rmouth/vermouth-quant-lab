**English** | [한국어](README.md)

# Chapter 2 — Market Representativeness and Risk Structure

> The gap between capitalization-weighted and typical stock returns was large and partly reversed. The scale of market risk and the focal firms' risk share are distinct; a change in residual risk structure is unresolved.

[Research overview](../README.en.md) · [Data and design](../data_and_results/README.en.md) · [Public code and reproduction](../reproduction/README.en.md)

## 1. Data

KRX common-share panel 2014-12-30–2026-09-11; KIS adjusted-price follow-up through 2026-12-24 (70 sessions). The main episode is 2025-08-29–2026-09-11. OpenDART trailing four quarters at the two dates and December 24; strict earnings sample 759 firms. Risk windows use 252 sessions before and after the start, plus the follow-up, main residual sample 500. B's reconstructed daily correlation with KOSPI and annual tracking error were 0.99998 and 0.156%; B2's 0.99999 and 0.12%. There is no dividend-inclusive return claim. Earnings capitalization denominators include preferred shares and eligible firms, unlike B/B2. Post-September 15 share counts are unavailable.

## 2. Experiment 1 — Representativeness (B)

Compare start-capitalization-weighted buy-and-hold returns, equal-weight buy-and-hold and stock median. The log gap is log(1+weighted return) minus log(1+median); the standardized gap divides it by the interquartile range of individual log returns. Main 126-session windows, with 63 and 252 as supplementary; compare absolute gaps to overlapping historical windows.

| 126 sessions | Weighted return | Median | Log gap | Standardized gap |
|---|---:|---:|---:|---:|
| 2025-08-29–2026-03-11 | +75.9% | +5.0% | 0.516 | 1.60 |
| 2026-03-11–2026-09-11 | +23.0% | −11.9% | 0.334 | 1.12 |
| Historical 95th percentile | — | — | 0.141 | 0.58 |
| Historical maximum | — | — | 0.257 | 0.84 |

Full 252 sessions, 837 stocks in S0 (main sample of start-date listed KOSPI common shares, excluding unresolved jumps and retaining last prices for delisted stocks): +117.5% weighted, +7.8% equal-weight, −4.4% median. Only 5.1% beat the weighted portfolio; historical 252-session median share was 36.5%, minimum 15.7% (post hoc).

![Return comparisons](figures/01_representativeness.svg)

| Episode | Simple gap (pp) | Focal firms | Others in top 50 | 51–200 | 201+ |
|---|---:|---:|---:|---:|---:|
| Full | +121.9 | 73.3% | 19.2% | 7.1% | 0.4% |
| 2026-01-02–06-22 | +120.9 | 73.7% | 20.7% | 5.3% | 0.3% |
| 2026-06-22–07-30 | −31.3 | 74.8% | 22.4% | 2.6% | 0.2% |

![Arithmetic attribution](figures/02_gap_contribution.svg)

Contribution is start weight times excess return over the median. Reducing the combined start weight 23.9%→22.0% (2015–2019 average) leaves a 115.5 pp gap. Removing both firms and recomputing weights and median reduces the log gap 0.822→0.370 (~55%); this is not the 73.3% contribution measure.

| Opposite daily directions | Before | Episode | 95% block interval of change |
|---|---:|---:|---:|
| Full portfolio vs median | 13.0% | 27.8% | +9.2 to +22.9 pp |
| Both excluded | 10.5% | 14.7% | −0.3 to +10.9 pp |

The predeclared robustness requirement was **not met** in B; S3 (sensitivity variant retaining only surviving stocks with unchanged share counts) removed many stocks, including the two focal firms. Start-weight arithmetic does not establish unique causal shares. Raw-price corporate actions, unresolved changes conditioned on later data, and terminal returns limit interpretation.

## 3. Experiment 2 — Adjusted-price and reversal checks (B2)

Use KIS adjusted prices with fallback rules, missing/delisting treatments, preferred-share alternatives and extreme return assumptions. Examine the 70-session September–December follow-up.

| Window | Weighted | Median | Log gap | Standardized gap |
|---|---:|---:|---:|---:|
| First 126 | +76.0% | +5.4% | 0.513 | 1.55 |
| Second 126 | +23.2% | −11.8% | 0.334 | 1.11 |
| Historical 126-session 95th percentile | — | — | 0.141 | 0.57 |
| Later 70 | −24.1% | −7.5% | −0.197 | −0.92 |
| Historical 70-session 95th percentile (absolute) | — | — | 0.108 | 0.55 |

![Reversal](figures/03_reversal.svg)

In the follow-up the excluded portfolio returned −15.7%, and 76.0% of the simple gap was attributable to the two firms. Cumulative log gap shrank 0.822→0.611 (~26%); daily direction mismatch fell 28.2%→17.1%, but the difference from 13.4% before the episode included zero.

| Window | Log gap: base → worst (reference) | Standardized: base → worst (reference) |
|---|---:|---:|
| First 126 | 0.513→0.476 (0.141) | 1.55→1.12 (0.572) |
| Second 126 | 0.334→0.252 (0.141) | 1.11→0.38 (0.572) |
| Full 252 | 0.822→0.672 (0.220) | 1.89→0.07 (0.593) |
| Follow-up 70 | −0.197→−0.195 (0.108) | −0.92→−0.89 (0.548) |

Additional upper/lower allocations yield standardized gaps 1.112, 0.376, 0.049, −0.893; 0.049 is not a strict bound. Unexplained jumps fell 140→12. The initial six specified variants passed, but a later direction definition error in the new window was found for V5 (worst-case assumption assigning the highest return to suspicious and terminal stocks). The audit assigned the highest or lowest return toward a zero gap and used the largest interquartile range across the base, high and low allocations. Broadened worst assumptions failed standardized comparisons in two windows. **Strong log-gap evidence is not robustness to all treatments.** The follow-up was known to contain a decline and is not a separate independent event.

## 4. Experiment 3 — Realized earnings and capitalization shares (A)

Accounting decomposition of log capitalization-share changes into earnings-share and relative price/earnings changes using positive aggregate earnings; also compare log odds relative to the rest of the market.

A0 is the initial main analysis comparing trailing four-quarter net income for firms with data at both dates. Combined results for the focal firms:

| Initial combined A0 | 2025-08-29 | 2026-09-11 |
|---|---:|---:|
| Capitalization share | 25.7% | 53.2% |
| Earnings share | 33.1% | 62.6% |
| Trailing P/E | 11.1 | 9.6 |
| Rest-of-market P/E | 15.9 | 14.2 |

Strict accounting audit: fraction of log capitalization share change corresponding to earnings (log odds for relative-to-rest).

| Sample | Firms | Combined vs whole | Combined vs rest | Hynix vs whole |
|---|---:|---:|---:|---:|
| Strict net income | 759 | 87% | 102% | 62% |
| Exclude subsequent corrections | 673 | 78% | 96% | 56% |
| Strict operating income | 757 | 111% | 107% | 50% |

Above 100% means relative P/E fell. Endpoints support earnings-centered interpretation for combined and Samsung; Hynix remains mixed.

| Month-end | Log cap odds change | Earnings share, filing timing | Quarter-end timing |
|---|---:|---:|---:|
| 2025-10 | 0.38 | 0% | 18% |
| 2025-12 | 0.53 | 13% | 60% |
| 2026-02 | 0.76 | 9% | 42% |
| 2026-04 | 0.82 | 39% | 97% |
| 2026-06 | 1.41 | 56% | 86% |
| 2026-09-11 | 1.19 | 102% | 102% |

![Earnings timing path](figures/04_earnings_path.svg)

This is a reconstructed path on a fixed 759-firm sample, not a real-time forecast. In the initial A December follow-up sample, earnings share rose 62.4%→67.1% while capitalization share fell 53.0%→47.6%. There were 35 firms with audited value changes, and 15.0% of 3,795 reports were corrections. Realized earnings trailed capitalization's rise; neither expectations nor other valuation effects are identified. Earnings are not normalized earnings or cash flow; Hynix non-operating profits further limit inference.

## 5. Experiment 4 — Risk size, risk share and common movement (D)

Three assets: Samsung, Hynix and rest. Shapley accounting splits variance change into average weights, volatilities and correlations; also compare fixed weights and order. M0 is the main residual analysis: equal-weight market-factor removal for the 500 largest eligible firms by start-date capitalization, excluding the focal pair and requiring trading in both windows. S1 is one minus the correlation of loadings across windows; S2 is leading residual-correlation eigenvalue divided by firm count. Both had to be high to signal structural change.

| Metric | Prior 252 | Episode 252 | Later 70 |
|---|---:|---:|---:|
| Official annual volatility | 19.4% | 53.4% | 49.3% |
| Rest | 18.6% | 38.2% | 35.2% |
| Samsung | 32.1% | 74.8% | 62.6% |
| Hynix | 50.9% | 90.5% | 79.2% |
| Combined average weight | 23.7% | 40.6% | 49.5% |
| Combined risk share | 30.9% | 59.6% | 67.2% |

![Volatility](figures/05_volatility.svg)

Variance-increase shares: rest volatility 37%, Samsung volatility 23%, weight 14%, Hynix volatility 13%, correlation 13%. Weight accounts for 85% of focal risk-share increase. Joint block resampling gives 90% intervals 10–19% and 72–103%, respectively. Fixing pre-episode weights retains 72% of average-weight variance increase. Ordering matters after the volatility rise; average-weight modeling understates actual daily-weight episode variance by about 9%.

| M0 | Episode | Historical median | 95th percentile | 2020 | 2022 |
|---|---:|---:|---:|---:|---:|
| Mean correlation | 0.317 | 0.179 | 0.360 | 0.334 | 0.299 |
| S1 exposure rearrangement | 0.265 | 0.382 | 0.534 | 0.466 | 0.339 |
| S2 residual commonality | 0.073 | 0.045 | 0.059 | 0.048 | 0.039 |

![Residual structure](figures/06_residual_commonality.svg)

S2 exceeded the reference in all four variants for the full and latter half; M3 (equal-weight factor variant excluding the 50 firms with the highest correlations between their M0 baseline residuals and the focal pair's average return; an imperfect proxy for semiconductor industry control) full-period excess was only ~0.0007. First half only M2 (capitalization-weighted market-factor removal for the same 500 firms) exceeded; later 70 sessions three variants did. Post hoc focal residual-return correlation with common movement was 0.64 (historical 95th percentile 0.30). Removing both returns reduced S2 to 0.055; later half 0.096→0.072 and follow-up 0.113→0.082 moved inside their own reference ranges. A stronger existing weak factor could also explain the result. Common high-volatility comparisons and removal of the evaluation-period trading condition left the structural verdict unresolved. No industry or ownership control; attribution is noncausal.

## 6. Conclusion and verification

B/B2: unusual gap and partial reversal; robustness to all treatments not established. A: endpoint evidence is earnings-centered for the combined pair; capitalization led realized earnings on the path; Hynix is mixed. D: weights explain risk-share change, volatility/correlation mainly explain risk size; structural change unresolved.

This single observed episode is exploratory; no causal or predictive claim. The original record reports 43 Chapter 2 unit tests and some independent numerical checks, not reproduction from raw inputs. Illustrations reuse recorded aggregate values. See [Chapter 3](../Chapter_03_Historical_Evidence_Earnings_and_Common_Factors/README.en.md).
