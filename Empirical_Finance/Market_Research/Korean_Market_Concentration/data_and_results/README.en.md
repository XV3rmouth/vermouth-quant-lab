**English** | [한국어](README.md)

# Data and Experiment Design

[Research overview](../README.en.md) · [Selected aggregates](results/README.en.md)

| Source | Scope | Variables and role |
|---|---|---|
| KRX historical observations | 2014-12-30–2026-09-15; main panel through 2026-09-11 | Raw close, capitalization, shares, volume, security/delisting metadata, indices, calendar. KOSPI patch for 2026-08-19; KOSDAQ capitalization missing that day. |
| NAVER Finance | Available history from 2000 through 2026-11-30; start differs by firm | Price and volume; legacy adjusted prices and regular-session/final quote comparison. |
| KIS | Requested from 2010-12-30, availability varies by firm; later assessment ends 2026-12-24 | Adjusted/raw closes, capitalization, security metadata, indices. KRX share counts unavailable after 2026-09-15. |
| OpenDART | 2024–2026 extracts; 2025-08-29, 2026-09-11, 2026-12-24 comparisons | Net and operating earnings, filings, trailing four quarters. |
| FTC and KRX | May 2026 memberships; November 30 capitalization rank | Conditional Samsung-related and SK samples; actual November membership not fully checked. |

## Treatment

| Item | Rule and differences |
|---|---|
| Returns | Price returns only, excluding dividends. |
| Price | Chapter 1 uses legacy adjusted prices for long history; Chapter 2 B uses raw closes with share-count repairs; B2, D and Chapter 3 market analyses prioritize KIS adjusted closes with documented fallback. |
| Terminal/missing observations | B/B2 and P1/P3 retain last prices by default and evaluate a −100% sensitivity. B excludes unresolved jumps within a window; B2 retains the start sample. P4 retains ending firms at their last price. |
| Samples | B/B2 and P1/P3 generally start-date samples, but B has within-window exclusions; Chapter 1 groups are fixed ex post; D's main residual sample conditions on trading in both windows; P4 selects only using past-window conditions; A/P2 require earnings available at both dates. |
| Accounting | Filings were due by the reference date, but later corrections may be included (point-in-time grade B). |
| Benchmarks | Historical percentiles are descriptive. Overlapping windows are not independent. The P4 simulation reference is not a 5% real-market significance level. |

## Chapter 2 samples and sensitivity variants

- S0: main sample of start-date listed KOSPI common shares, excluding unresolved jumps and retaining last prices for delisted stocks. S3: sensitivity variant retaining only surviving stocks with unchanged share counts.
- V5: worst-case assumption assigning the highest return to suspicious and terminal stocks. The audit assigned the highest or lowest return toward a zero gap and used the largest interquartile range across the base, high and low allocations.
- A0: initial main analysis comparing trailing four-quarter net income for firms with data at both dates.
- M0: equal-weight market-factor removal for the 500 largest eligible firms by start-date capitalization, excluding the focal pair and requiring trading in both windows. M2: capitalization-weighted market-factor removal for the same 500 firms. M3: equal-weight factor variant excluding the 50 firms with the highest correlations between their M0 baseline residuals and the focal pair's average return (an imperfect proxy for semiconductor industry control).

## Same 252-session episode, different definitions

| Analysis | Median sample | Reconstructed return | Median | Log gap |
|---|---:|---:|---:|---:|
| Chapter 2 B (S0) | 837 | +117.5% | −4.4% | 0.822 |
| Chapter 2 B2 | 821 | +117.7% | −4.3% | 0.822 |
| Chapter 3 P1 | 821 | +118.5% | −4.3% | 0.825 |

B uses raw closes and share-count repairs with unresolved exclusions; B2 uses adjusted prices and different proxy/median sample definitions; P1 aligns both samples. These are not interchangeable official index returns.

## Experiment windows

| Chapter | Window | Sample/method |
|---|---|---|
| 1 / H1–H2 | 2015-01-02–2026-09-11 | Focal firms and candidate market; risk attribution and caps/exclusions |
| 1 / H3–H4 | Available long prices through 2026-11-30; common forecast window ends 2026-09-11 | Ten firms per group fixed ex post; co-movement and sequential forecasts |
| 2 / B, B2 | 2014-12-30–2026-09-11 and follow-up through 2026-12-24 | KOSPI common shares, start weights, mainly 126-session comparisons |
| 2 / A | 2025-08-29, 2026-09-11, 2026-12-24 | Strict 759-firm main sample, trailing earnings and relative valuation |
| 2 / D | 252 sessions before and after 2025-08-29; 70-session follow-up | Three assets and main 500-firm residual sample |
| 3 / P1 | Historical windows end before 2025-08-29; evaluation to 2026-09-11 | Remove start-date top two, overlapping percentile and ten disjoint windows |
| 3 / P2 | Same evaluation dates, trailing four quarters | 759 KOSPI firms |
| 3 / P3 | Same evaluation | 821 KOSPI and 1,723 KOSDAQ firms; exclude SPACs |
| 3 / P4 | 252 sessions ending 2025-08-29 and next 252 | Start-date top 500 excluding focal firms; leading residual direction |

## Public-release scope

Research prose, limited aggregate tables and illustrations, and selected numerical routines are supplied. No security-level raw data, vendor responses, full daily index series, internal connections, exports or repository history are supplied. No provider license is conferred. Use your own authorized inputs. The original data was not rerun for this release; full historical reconstruction is not available here.

Sources: [KRX](https://data.krx.co.kr/), [KIS](https://apiportal.koreainvestment.com/), [NAVER Finance](https://stock.naver.com/), [OpenDART](https://opendart.fss.or.kr/), [FTC](https://www.ftc.go.kr/).
