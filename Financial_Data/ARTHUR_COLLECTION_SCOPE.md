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
