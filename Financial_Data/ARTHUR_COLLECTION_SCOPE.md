# Arthur — Collection Scope

**Scope decision: 2026-12-23.** This is the agreed development boundary, not a claim of live availability or production acceptance. Do not expand it without an explicit scope decision.

| Data | Daily | Historical | Scope |
|---|---|---|---|
| Equities | Target | Target | Existing supported markets; domestic Stock follows the [Phase 1 specification](Equities/Korea/KIS/PHASE_1_STOCK_DATA_COVERAGE.md). |
| Fundamentals | Target | Target | Existing Financial scope unchanged. |
| ETFs | Target | Target | Korea, US and Japan; exclude leveraged and inverse products. |
| Individual bonds | Pending source validation | Pending source validation | Sovereign government bonds of Korea, US and Japan only, including inflation-linked sovereign bonds. |
| Market indices | Target | Target | Major market indices. |
| FX | Target | Target | Major currency pairs. |
| Policy rates | Target | Target | Major countries. |
| Sovereign yields | Target | Target | Major maturities; distinguish benchmark yield series from individual bond prices. |
| Intraday data | On demand only | On demand only | Dataset generation and validation, not continuous ingestion. |

## Phase 2 — Overseas Stock and FX

Reuse the Phase 1 Stock contract for the existing nine venues (NAS, NYS, AMS, TSE, HKS, SHS, SZS, HSX, HNX). Daily and Historical target the same eleven groups: OHLCV, adjusted close, turnover, indices, investor flows, market capitalization, issued/listed shares, security master, industry classification, dividends and dividend yield. Dividends remain lower priority. Add daily/historical FX for USD, JPY, HKD, CNY and VND against KRW; validated synchronized cross rates are acceptable. Preserve native currency and local trading date. Equivalent overseas investor flows are unverified; any acceptance exemption requires explicit approval.

| KIS endpoint | TR ID | Capability and limitation |
|---|---|---|
| [dailyprice](https://github.com/koreainvestment/open-trading-api/tree/main/examples_llm/overseas_stock/dailyprice) | HHDFS76240000 | xymd, OHLC, tvol, tamt, MODP adjustment; session scope unverified |
| price_detail | HHDFS76200200 | tomv, shar, curr, e_icod, t_rate; current snapshot |
| search_info | CTPF1702R | listing/delisting dates, listed shares, product classification, ETP multiplier |
| inquire_daily_chartprice | FHKST03030100 | index N, FX X, bond I; symbols and historical depth require validation |
| market_cap | HHDFS76350100 | current capitalization and listed shares |
| industry_theme | HHDFS76370000 | current industry membership candidate |
| period_rights | CTRGT011R | dated corporate actions and dividend candidates |
| rights_by_ice | HHDFS78330900 | announcement, ex-date, payment and effective dates |

Do not project current shares, capitalization or industry into history. Validate delisted coverage, corporate actions, adjustment semantics and historical depth. Distinguish issued, listed and outstanding shares.

## Common daily-bar session contract (Phase 1 and Phase 2)

Target official regular-session OHLCV and turnover, including official closing auctions where applicable. Exclude extended-hours and alternate-venue trading from canonical bars. Distinguish venue from session scope, including KRX/NXT/consolidated feeds. US ordinary codes NYS/NAS/AMS differ from daytime codes BAY/BAQ/BAA documented in the [KIS intraday sample](https://github.com/koreainvestment/open-trading-api/tree/main/examples_llm/overseas_stock/inquire_time_itemchartprice). Ordinary codes do not prove regular-session-only coverage. The reviewed dailyprice sample exposes no explicit session selector. Delayed collection cannot remove extended trades already aggregated by the vendor.

Record or associate local trade_date, exchange, session_type (regular/extended/consolidated/unknown), currency, timezone, session close, observed availability, collection timestamp, source and price basis. Use official calendars, DST, holidays, early closes and auctions. Unknown session scope must not be labeled verified regular-session data.

### Proposed mandatory Phase 2 session acceptance gates

| ID | Required evidence |
|---|---|
| P2-SESSION-01 | Verify daily bar scope against independent official regular-session references per venue. |
| P2-SESSION-02 | Compare same-date OHLCV at regular close, during extended trading, after extended close and next session. |
| P2-SESSION-03 | Reconcile volume and turnover independently; establish extended-hours inclusion and units. |
| P2-SESSION-04 | Measure vendor finalization/revision latency before choosing collection times. |
| P2-SESSION-05 | Verify local dates, DST, holidays, early closes and auctions. |
| P2-SESSION-06 | Audit existing historical rows for semantic consistency; quarantine unknown/mixed scope and plan bounded repair if needed. |
| P2-SESSION-07 | Compare actual Desktop triggers and runner arguments against venue calendars and measured availability. |

Initial scheduling candidates only (KST): Korea/Japan 18:30, China/Hong Kong/Vietnam 19:00, US next day 10:30 DST or 11:00 standard time. Not measured vendor finalization times or authorization to change schedules.

### Evidence status (2026-12-23)

Read-only review of [main tree](https://github.com/XV3rmouth/Vermouth/tree/511c755515489d87bcfcdf0208d36e908a92f1ce/Project_Shelby/Project_Arthur), [8042be2 readiness code](https://github.com/XV3rmouth/Vermouth/blob/8042be2/Project_Shelby/Project_Arthur/global_campaign_readiness.py) and [US/JP acceptance notes](https://github.com/XV3rmouth/Vermouth/blob/8042be2/Project_Shelby/Project_Arthur/diagnostics/GLOBAL_US_JP_READONLY_ACCEPTANCE.md) establishes nine market identifiers, price-basis separation and local-calendar/close validation requirements, not actual collector session filtering, deployed triggers or vendor regular-session semantics. All seven gates remain open. No live API, DB or scheduler checks were performed. Existing data is not proven wrong; session scope is unverified.

## ETF policy

Include ordinary index, sector, thematic, factor, bond, commodity, dividend, active and asset-allocation ETFs, subject to verified product classification and source support. Exclude leveraged and inverse ETFs from time-series ingestion; retaining their master metadata for filtering is permitted. Ordinary corporate-bond ETFs are not excluded merely because individual corporate bonds are excluded. Covered-call and crypto ETFs remain undecided; do not assume inclusion. ETNs are not part of the ETF collection target. Apply dated product classifications to historical universes, including delisted products where supported.

## Bond policy

Exclude individual corporate, municipal, financial, special-purpose, convertible and exchangeable bonds. Sovereign yield curves are a separate daily/historical target. Individual sovereign bond collection frequency and historical coverage remain conditional on KIS capability validation; on-demand retrieval is the fallback. Distinguish issue identifiers, maturity, coupon, price and yield conventions. Do not treat benchmark yields as tradable bond returns.

Planning estimates only: approximately 6,000 eligible ETFs and 1,700 sovereign issues across the three markets. These are neither verified counts nor caps, and historical universes may differ substantially.

## Phase boundary

Continue formal development through Phase 3 under existing phase definitions. For Phase 4, limit high-frequency work to on-demand dataset generation functions with symbol, date range and bar interval selection, original/adjusted price handling and quality validation. No continuous tick/order-book collection, persistent WebSocket ingestion or scheduled high-frequency backfill. Historical intraday retention and adjustment semantics must be verified; do not promise unavailable history. Preserve existing non-intraday commitments and prior validation evidence.

## Source and acceptance policy

Prefer KIS; use verified supplementary sources only when KIS cannot establish coverage, correctness or historical semantics. Separate documented capability, implementation, isolated tests, live evidence and operational acceptance. Preserve point-in-time availability, source provenance, security lifecycle and missingness. This scope decision does not authorize live requests, operational writes or deployment changes.

[Back to Financial Data](README.md)
