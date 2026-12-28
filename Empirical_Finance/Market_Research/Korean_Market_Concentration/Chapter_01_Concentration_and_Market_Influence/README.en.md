**English** | [한국어](README.md)

# Chapter 1 — Concentration and Market Influence

> KOSPI concentration and risk contribution increased around Samsung Electronics and SK Hynix, but high co-movement is not evidence of market-leading predictive power.

[Research overview](../README.en.md) · [Data and design](../data_and_results/README.en.md) · [Public code and reproduction](../reproduction/README.en.md)

## 1. Data

The common candidate uses 2,871 sessions from 2015-01-02 to 2026-09-11. Long adjusted prices span available observations from 2000-01-05 to 2026-11-30 (6,631 sessions for the focal firms). Group membership is from May 2026 FTC data and the final ten firms per group were fixed ex post using November 30 KRX common-share capitalization. The candidate's daily correlation with official KOSPI is 0.999623, annualized tracking error 0.6241%, and maximum annual compounded return difference 1.0865 percentage points. It is not a fully replicated official index. Returns exclude dividends.

## 2. Experiment 1 — Market concentration and risk attribution

Compare capitalization shares, the Herfindahl–Hirschman Index (HHI, sum of squared weights), correlations and beta. Risk contribution is covariance of prior-weighted firm returns with candidate market returns divided by market variance. Decompose the change from 2015–2019 to 2023 onward into average size, market sensitivity and covariance associated with variations in weights.

| Period | Combined average weight | Candidate HHI |
|---|---:|---:|
| 2015 | 17.55% | 0.0308 |
| 2020 | 27.06% | 0.0609 |
| 2022 | 23.03% | 0.0476 |
| 2025 | 24.80% | 0.0414 |
| 2026 through September 11 | 44.53% | 0.1081 |

![Combined capitalization weights](figures/01_concentration.svg)

| Change (pp) | Samsung Electronics | SK Hynix |
|---|---:|---:|
| Risk contribution | +5.96 | +20.94 |
| Size | +2.61 | +8.33 |
| Sensitivity | −1.42 | +0.68 |
| Weight variation | +4.77 | +11.93 |
| 95% block interval, risk change | +1.26 to +9.42 | +13.91 to +25.58 |

![Risk contribution](figures/02_risk_contribution.svg)

Samsung's candidate correlation rose 0.652→0.884 while relative volatility fell 2.055→1.432 and beta fell 1.340→1.266. The 95% intervals from 499 resamples of 20-session moving blocks include zero for both sensitivity effects (−4.44 to +1.12 pp; −0.46 to +1.83 pp); the size and weight-variation intervals are positive. This is accounting attribution, not causal identification. The market-share denominator comes from source market totals; HHI and risk contribution use the candidate.

| Period | Samsung–KOSPI | Hynix–KOSPI | Between firms |
|---|---:|---:|---:|
| 2000–2009 | 0.798 | 0.553 | 0.506 |
| 2010–2014 | 0.705 | 0.531 | 0.460 |
| 2015–2019 | 0.635 | 0.503 | 0.475 |
| 2020–2022 | 0.827 | 0.697 | 0.719 |
| 2023–2026-11-30 | 0.882 | 0.830 | 0.757 |

## 3. Experiment 2 — Weight caps and risk

Cap each focal firm's prior-close weight at 5% daily and redistribute excess proportionally to other firms; compare individual and joint exclusions and alternative caps/start dates.

| Candidate | Cumulative price return | Annual volatility | Max drawdown | Daily worst 5% average loss |
|---|---:|---:|---:|---:|
| Official KOSPI | +260.72% | 22.68% | −43.90% | 3.42% |
| Unrestricted | +257.62% | 22.71% | −43.59% | 3.42% |
| Samsung excluded | +175.43% | 21.73% | −49.59% | 3.34% |
| Hynix excluded | +179.36% | 21.24% | −44.77% | 3.23% |
| Both excluded | +91.77% | 19.75% | −51.26% | 3.04% |
| Individual 5% cap | +147.47% | 20.20% | −48.39% | 3.10% |

![Aggregate cumulative return](figures/03_counterfactual_returns.svg)

The cap bound on 99.65% of sessions; average excess was 15.79 pp; tracking error against unrestricted was 6.52% annualized. A 20% cap returned +263.45% but is not selected as optimal. Drawdown rankings depend on start date:

| Start | Unrestricted | 5% cap |
|---|---:|---:|
| 2015 | −43.59% | −48.39% |
| 2020 | −38.42% | −36.95% |
| 2023 | −38.42% | −30.86% |

![Drawdown comparison](figures/04_drawdown.svg)

Lower daily volatility and tail loss did not ensure better cumulative performance or drawdown. Trading costs, dividends and implementation were not validated.

## 4. Experiment 3 — Corporate-group co-movement

Compare conditional Top 10 group weights, risk and correlations. Compare the same observable pairs (Samsung-related 9 firms, SK 7) across 2015–2019 (1,227 sessions) and 2023 onward (954 sessions), with market-adjusted residuals and 499 moving-block resamples.

| Metric, 2015 to September 2026 | Samsung-related | SK |
|---|---:|---:|
| Mean capitalization share, KOSPI+KOSDAQ | 19.98%→29.34% | 5.34%→20.96% |
| Excluding largest | 6.69%→6.24% | 3.30%→3.59% |
| Within-group HHI | 0.463→0.626 | 0.275→0.692 |
| Candidate risk contribution change | +3.46 pp | +22.35 pp |

| Same-pair mean correlation | Samsung-related | SK |
|---|---:|---:|
| Raw 2015–2019 | 0.181 | 0.138 |
| Raw 2023–2026-11-30 | 0.349 | 0.295 |
| Change (95% interval) | +0.168 [0.095, 0.230] | +0.157 [0.073, 0.222] |
| Residual 2015–2019 | 0.017 | 0.016 |
| Residual 2023–2026-11-30 | 0.031 | 0.029 |
| Change (95% interval) | +0.014 [−0.015, 0.040] | +0.013 [−0.021, 0.032] |

![Group correlation change](figures/05_group_comovement.svg)

For 20 firms over 1,223 common sessions (2021-11-30–2026-11-30), the first principal component explains 35.54% before and 14.75% after market removal. Average-linkage clustering on correlation distance was also evaluated. Net of the market, the growth of group-specific dependence is unresolved; a broader 38-firm intermediate sample differed. Historical industry factors and complete November membership were unavailable. Ex-post selection precludes historical investability claims.

## 5. Experiment 4 — Leading/lagging and sequential forecasting

Compare ±5-session lag correlations, HAC standard errors (5 lags), Benjamini–Hochberg adjustment, market-excluded counterparts and sequential forecasts. Select lags using BIC in 2015–2021, validate in 2022–2023, and evaluate 657 sessions in 2024–2026-09-11, updating only after observation. The benchmark uses the target's past returns.

| Firm → market | Same-day correlation | Next-day correlation | Relative out-of-sample R² |
|---|---:|---:|---:|
| Samsung → official | 0.814 | −0.016 | +0.27% |
| Hynix → official | 0.726 | −0.026 | −0.17% |
| Samsung → both excluded | 0.597 | +0.025 | −0.15% |
| Hynix → both excluded | 0.546 | +0.015 | −0.12% |

![Relative R²](figures/06_forecasts.svg)

| Group | Included → excluded correlation | Group → excluded market R² | Reverse R² |
|---|---:|---:|---:|
| Samsung-related | 0.890→0.760 | −0.14% | +1.40% |
| SK | 0.837→0.753 | −0.59% | +0.04% |

Reverse relative R² from both-excluded market to Samsung and SK Hynix is +1.16% and +0.77%. Official KOSPI→Samsung and Samsung-excluded market→Samsung show +1.74% and +1.71% with exploratory unadjusted loss p-values 0.041 and 0.048. Broad multiple comparisons prevent a stable improvement claim. Market-leading one-day correlation is roughly −0.10; two reverse SK Hynix correlations have adjusted q=0.036. Correlation and forecast-loss tests are separate. The evaluation period had already been observed in background work, so is not a wholly untouched holdout.

## 6. Conclusion

H1: higher size and risk contributions, sensitivity directions uncertain. H2: some daily risk reductions, not uniform risk improvement. H3: raw group co-movement rose, market-adjusted increase unresolved. H4: stable market-leading prediction not established. These are exploratory observations, not a causal or trading claim.

The public figures redraw reported aggregates, not new experiments. Full daily weights, prices and candidate index paths are withheld. Samsung's 2018 split and Hynix's 2003 capital reduction illustrate why unadjusted long returns cannot be used without corporate-action checks. See [Chapter 2](../Chapter_02_Market_Representativeness_and_Risk_Structure/README.en.md) for market representativeness.
