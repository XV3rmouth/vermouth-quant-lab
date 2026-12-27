[한국어](METHODOLOGY.md) | **English**

# Methodology — Small-Cap Effect in the Korean Equity Market

> [!IMPORTANT]
> **Research design approved; data validation pending.**
> This document specifies the planned Mark 1 revalidation using improved data. The new database schema and data quality have not been verified. No implementation of the new specification, backtest or verified empirical result is published. The [existing source](src/) is an earlier implementation, not an implementation of this specification.

## 1. Research questions and scope

The study does not assume that a size effect exists. It evaluates three distinct questions.

| Stage | Question | Analysis |
|---|---|---|
| Existence | Do smaller firms earn higher subsequent returns? Is the association monotonic? | Experiment 2, Experiment 7 |
| Robustness | Does the association survive changes in microcap and illiquidity exposure, extreme returns, period, market and measurement? How does it vary with holding horizon and risk adjustment? | Experiment 1–7 |
| Implementability | Does economic value survive transaction costs and execution constraints? | Experiment 8 |

This is a **revalidation using improved data** of earlier decile and Fama–MacBeth analyses with overlapping sample periods, not a new out-of-sample test. Clustering, machine learning, Quality (profitability and financial health) controls, combined factor strategies and optimization after seeing results are outside the scope. Other characteristics are used as controls only in Experiment 7.

## 2. Sample and common settings

| Item | Baseline design |
|---|---|
| Market and universe | Point-in-time KOSPI and KOSDAQ common stocks, including financials; exclude preferred shares, SPACs and REITs. |
| Planned return period | Feb 2011–Nov 2026, up to 190 months. First formation assumed at Jan 2011 month-end. |
| Period sensitivity | Feb 2011–Dec 2025, up to 179 months. Jan–Nov 2026 reported separately and descriptively. |
| Size | Formation-date Research Market Cap (verified adjustments only); preserve Reported Market Cap separately. |
| Sort | Security-count market-cap deciles on the last trading day of each month. D1 is smallest; D10 largest. |
| Weighting | Value-weighted (by market capitalization) primary; equal-weighted supplementary. |
| Returns | Subsequent adjusted-close returns; label as price returns if cash dividends are not included. Use unadjusted close for low-price filters. |
| Baseline screens | No minimum capitalization, price or trading value; retain valid extreme returns. |
| Benchmark | Pooled value-weighted market; pooled equal-weighted market, KOSPI and KOSDAQ indices as comparisons. |

Include delisted stocks while listed. Use historical market, industry and security classification at formation. Include suspended stocks that are still listed in statistical analysis and report their weights. Use official classification fields, not name-based preferred-share heuristics. Assign tied capitalizations to the same bin (linear interpolation of the 10th–90th percentiles, boundary values in the lower bin, no artificial filling of empty bins). The actual start date and availability are confirmed in Experiment 1.

Following the tighter Korean listing criteria in 2026, compare a sample ending December 2025. This does not eliminate potential anticipation of changes announced earlier, and the study does not estimate a causal policy effect.

## 3. Experiment 1 — Data Validation and return measurement

Identify suitable sources using the [data requirements](DATA.md). Validate unique keys, exchange trading calendars, listing and delisting histories, point-in-time shares and capitalization, corporate-action and dividend adjustments, suspensions, price limits, identifier changes and availability dates. Assess missingness by size bin, market and period using both security counts and formation weights. Inspect individual price errors and extreme observations, but do not inspect decile means, size spreads or size-regression coefficients at this stage.

### Corporate actions and capitalization

- Preserve historical Reported Market Cap. Check consistency with unadjusted close multiplied by contemporaneous listed shares.
- Research Market Cap corrects only verified differences in price and share-count recognition around events such as bonus issues, splits and reverse splits. If an adjustment is unverified, retain reported capitalization and flag the observation.
- Distinguish ex-rights, payment, issuance and listing dates for paid-in capital increases. Do not mechanically add subscription-right values. Freeze adjustment rules after data inspection but before viewing size-effect results.

### Delisting and missing returns

Distinguish the following intervals for each security:

| Interval | Measurement |
|---|---|
| P1 | Formation to the last close before liquidation trading |
| P2 | Pre-liquidation close to the final liquidation-trading close |
| P3 | Final liquidation close to verifiable recovery value |

The cumulative return across those intervals is `(1+P1)(1+P2)(1+P3)−1`. Do not apply losses twice across intervals. Use confirmed merger, exchange and liquidation consideration first. For missing P2 returns, consider the preceding 60-month mean for the same market and delisting type, then the same type pooled across markets, then an explicit provisional estimate. For early observations with insufficient history, the observed full-sample mean of the same type is a candidate; exclude 2026 observations when estimating it for the sample ending in 2025. The minimum sample size (30 as a provisional threshold) and rule are fixed at G1. Neither the US NASDAQ −55% estimate nor the −90% suggested by Korean liquidation-trading news samples is an established baseline.

Apply estimates only to the intended interval, and do not use hindsight estimates in historical investment decisions. Carry the last observed price as a **provisional valuation** for suspensions or unresolved price gaps, recording missing counts and weights. Do not assume an unconfirmed residual claim is cash. Attribute actual recovery to the relevant holding period, without backdating proceeds established after it ends. Report conditional missing-return bounds under stated assumptions (proposed defaults −100% to +100%).

Quality thresholds are provisional. Examples include zero duplicate keys, exchange-calendar agreement, at least 99% delisting coverage with all omissions documented, 99.9% or more of reported capitalizations within 0.1% of the raw-price/share-count check, and unexplained missing security counts and weights no greater than 1% per bin-month. Passing an aggregate threshold is insufficient if missingness is concentrated in a particular size bin. See [DATA.md](DATA.md) for inputs and hold conditions.

## 4. Experiment 2 — Decile Analysis

| Test or comparison | Definition |
|---|---|
| C1 (confirmatory) | Pooled KOSPI/KOSDAQ breakpoints and monthly value-weighted D1−D10 |
| C2 (confirmatory) | Breakpoints calculated from KOSPI stocks, applied to the pooled universe; monthly value-weighted D1−D10 |
| L1 (literature comparison) | KOSPI breakpoints; membership formed each June and held through the following June; separately specified monthly weighting using prior month-end capitalization |

Only size available at formation is used in sorts. Measure subsequent-period returns. Report value-weighted and equal-weighted bin returns, mean and median capitalization, standard deviation, confidence intervals, constituent counts, market composition, and suspended, delisted and missing weights.

**Size Spread = D1 − D10.** This is not the canonical Fama–French Small Minus Big factor, and compounding this difference directly is not interpreted as an investable wealth series. Examine D2−D10 and D3−D10 to assess dependence on D1. Use the Patton–Timmermann monotonicity test and bin mean returns to examine the shape of the relation. Report capital asset pricing model alpha and beta, with a sum-beta capital asset pricing model using current and lagged market excess returns. The three-factor alpha including Small Minus Big is not a primary outcome for this size study.

L1 adapts the formation timing and reference-exchange breakpoints described in the French Data Library. Its monthly weighting is a separately specified Stark implementation, not a claim of exact reproduction.

## 5. Experiment 3 — Holding Period Analysis

Separate three questions rather than replacing one analysis with another.

| Analysis | Conditions | Question |
|---|---|---|
| Fixed formation cohort | A single month-end sort; cumulative returns after 5 trading days and 1, 3, 6 and 12 months; segment returns for first 5 days, first month, months 2–3, 4–6 and 7–12 | How long does the effect persist? |
| Reclassification frequency | Last trading day of week, month-end, quarter-end (Mar/Jun/Sep/Dec), annual June | Does reclassification frequency matter? |
| Calendar-time portfolios | Form a new cohort each month, hold 3, 6 or 12 months and equally average monthly returns across active cohorts | What are the monthly returns of a staggered long-holding strategy? |

Fixed cohorts are buy-and-hold after their initial weights; do not rebalance them when measuring segments. Keep actual recovered cash separately. For reclassification-frequency comparisons, convert daily portfolio values to calendar-month returns. heteroskedasticity- and autocorrelation-consistent lags for overlapping h-month returns are at least h−1; report non-overlapping observations across starting-month offsets. Do not treat overlapping returns as independent observations or compound them into a compound annual growth rate. Calendar-time portfolios are evaluated from the first fully populated month.

## 6. Experiment 4 — Distribution Analysis

Report decile mean, median, standard deviation, skewness, kurtosis, quantiles, positive-return share and extreme gains/loss shares. Examine the D1 mean–median difference, contribution of the top 1% and 5% return observations, monthly winsorization sensitivity, delisting, universe exit and missing-return rates, and the distribution around the 2015 price-limit change. Removing stocks selected by realized future returns is a descriptive concentration diagnostic, not a trading rule.

## 7. Experiment 5 — Robustness Analysis

Change one condition at a time relative to C1. R07 uses C2 as its matched comparison. Value weighting is primary.

| ID | Specification |
|---|---|
| R01 | Separate KOSPI and KOSDAQ decile sorts |
| R02 | Exclude financials and re-sort |
| R03 | Equal weighting |
| R04–R05 | Reclassification frequencies and holding periods (Experiment 3) |
| R06 | Exclude bottom 1%, 3%, 5%, 10% by count and re-sort. Fixed-boundary diagnostics at 1%, 3%, 5%; D2−D10 is a substitute diagnostic at 10%, not an equivalent measure. Decompose the D1 and D10 changes. |
| R07 | Exclude at or below the KOSPI bottom-20% breakpoint, then recompute KOSPI breakpoints |
| R08 | Exclude unadjusted prices below KRW 1,000 and 2,000 separately |
| R09 | Exclude bottom 5%, 10%, 20% by 20-trading-day average trading value across the universe and re-sort; exclude bottom 20% within existing size bins without re-sorting |
| R10 | Monthly cross-sectional 1st/99th percentile return winsorization (diagnostic) |
| N01 | Missing P2 scenarios of −75%, −90%, −100%; remaining P3 value scenarios of −55%, −100%; separate all-distressed-delisting −100% stress; merger/voluntary-delisting and suspension-at-formation exclusion diagnostics |
| N02 | Start return measurement at the close one trading day after formation, through the next month-end |
| N03 | Weight the equal-weighted portfolio by preceding monthly gross return (1+R) as a price-noise diagnostic; weight 1 if prior return unavailable |
| N04 | Cap weighting capitalization at KOSPI's 80th percentile; separately exclude D10's two largest stocks |
| N05 | Recompute using Reported Market Cap; separately diagnose exclusion of observations flagged for paid-in issues |

N01 and N02 are not mandatory pass conditions for the baseline. Report means, confidence intervals, differences from matched baseline spreads, exclusion counts and excluded capitalization weights. Significance in one specification and insignificance in another is not itself evidence that the effects differ.

## 8. Experiment 6 — Temporal & Market Analysis

Compare 2011–2015, 2016–2020 and 2021–2025, report 2026 descriptively, compare the periods on either side of the 2015 price-limit change (exclude June 2015), January versus other months, monthly seasonality, annual results, 36-month rolling means, and separate KOSPI/KOSDAQ versus pooled results. Bull/bear conditions use the sign of the contemporaneous market return and are descriptive ex-post classifications, not a market-timing strategy. No causal interpretation of the policy change is claimed.

## 9. Experiment 7 — Fama–MacBeth Regression

Run monthly cross-sectional regressions of next-month un-winsorized returns on characteristics available at formation, then infer the time-series means of coefficients.

| Model | Characteristics |
|---|---|
| M1 = C3 (confirmatory) | Size |
| M2 | Size + Value |
| M3 | Size + Value + Momentum + Liquidity |
| M4 | Size + Value + Momentum + Liquidity + Reversal + Volatility |

| Characteristic | Definition |
|---|---|
| Size | log(Research Market Cap), original units; no standardization or winsorization |
| Value | 1/price-to-book ratio (positive price-to-book ratio; book value per share only after disclosure) |
| Momentum | Calendar-based 12–1 month adjusted-price return |
| Liquidity | log(previous 20-trading-day mean trading value) |
| Reversal | Previous one-month return |
| Volatility | Standard deviation of daily returns over the past 60 trading days (minimum 40 observations) |

ordinary least squares is primary; capitalization-weighted regression is a robustness check. Only control variables receive monthly 1st/99th percentile winsorization and standardization. Compare all available observations and common model samples; report correlations/variance inflation factors, turnover-based liquidity sensitivity, monthly coefficient series, observation counts, conventional and Newey–West t-statistics and confidence intervals. No Quality controls. The portfolio size spread and a linear firm-level association measure different quantities.

## 10. Experiment 8 — Strategy Backtest

Test pooled-universe long-only D1 using value weighting (equal weighting as a supplementary analysis), with a reclassification-date closing signal and next trading-day opening execution. Volume-weighted average price is a sensitivity. Model suspensions, unfilled and partial orders, carryover, historical taxes and commissions, and liquidity limits. A 10% order limit based on 20-day average trading value and a five-trading-day buy carryover are provisional, subject to G3. Do not use same-day closing information to decide if an opening order can fill. Do not convert unresolved delisting claims into cash available for purchases.

| Dimension | Planned conditions |
|---|---|
| Reclassification | Weekly, monthly, quarterly, annual |
| Starting capital | KRW 100 million, 1 billion, 10 billion |
| One-way slippage | 0.1%, 0.3%, 0.5%, 1.0% |

Report all **48 combinations**. Primary economic outcomes are the **break-even one-way costs** for monthly D1 for all three capital levels (commission plus slippage at which average monthly excess return versus the pooled value-weighted benchmark is zero, after actual sell-side tax). Recalculate the entire portfolio path; do not choose the most favorable combination. The primary benchmark is the costless pooled value-weighted market; a benchmark with the same cost rates and taxes is supplementary. Report gross/net returns, compound annual growth rate, volatility, Sharpe, maximum drawdown, turnover, failed fills, actual versus target weights, and break-even costs. **Daily bars do not identify the true quantity executable at the opening or actual market impact.** The D1−D10 spread is not presented as implementable returns without evaluating shorting and borrowing costs.

## 11. Statistical inference and interpretation

Three confirmatory tests are fixed before viewing the new results.

| Test | Expected sign |
|---|---|
| C1 mean pooled monthly value-weighted size spread | Positive |
| C2 mean KOSPI-breakpoint monthly value-weighted size spread | Positive |
| C3 mean monthly M1 size coefficient | Negative |

Apply two-sided Holm correction at 5% and check the expected direction. These are different tests using shared data, not three independent replications. The Newey–West lag is `floor(4 × (T/100)^(2/9))` (4 at T=190) with lags 3, 6 and 12 as sensitivities. Retain missing months in their calendar positions rather than compressing time. Report minimum detectable effects at the individual 5% level and the strictest Holm step (normal approximation at 80% power: long-run standard deviation × 2.80 or 3.24 / √T, respectively).

The designated 21 value-weighted robustness spreads (two market, one financial, three frequency, four microcap, one KOSPI threshold, two low price, four illiquidity, one N02, two N04 and one N05) and their 21 paired deviations from matched baselines are separate Romano–Wolf step-down families. The planned common calendar is Jul 2011–Nov 2026 (185 months); report actual valid counts separately. A joint circular stationary bootstrap, mean block six months (three and twelve for sensitivity), fixed seed, 10,000 replications, centering and Newey–West studentization are the proposed settings to lock at G1. Different sample periods are compared with confidence intervals side-by-side.

Report six separate conclusions: portfolio-level effect; firm-level size relation; monotonicity/nonlinearity; concentration in microcaps; measurement and specification sensitivity; economic implementability. Insignificance means insufficient evidence, not proof of absence. Disclose significant opposite-direction results. Distinguish confirmatory, robustness and exploratory outcomes.

## 12. Decision gates and literature

| Gate | Status and criterion |
|---|---|
| G0 | Research design approved (complete). |
| G1 | Verify real data schema and quality and lock measurement/adjustment rules. **Pending.** No inspection of size spreads or size coefficients before passing. |
| G2 | Run and freeze C1–C3 before remaining robustness results. |
| G3 | Freeze taxes, commissions, execution and break-even computation rules before backtesting. |

Execution order: G0 → Experiment 1 → G1 → C1–C3 → G2 → remaining Experiment 2–7 → G3 → Experiment 8 → report. Compare old and new data after confirmation; do not select confirmatory settings after viewing results.

**Methodological references:** [Fama–French Data Library: portfolios formed on size](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/det_port_form_sz.html), [Hou, Xue & Zhang, Replicating Anomalies (working paper)](https://www.nber.org/papers/w23394) and Appendix B of Hou et al. (2020), *Review of Financial Studies*, [Patton & Timmermann (2010)](https://public.econ.duke.edu/~ap172/Patton_Timmermann_sorts_JFE_Dec2010.pdf), [Eom, Lee & Park (2014)](https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART001917232), [same authors (2024)](https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART003130705). The two Korean abstracts report differing conclusions; their causes are unverified pending full-text method comparison. Adaptation to Korean exchanges, pooled monthly deciles, filter thresholds, cost scenarios and data-quality thresholds are study-specific choices.

[Back to research](README.en.md) · [Data requirements](DATA.md)
