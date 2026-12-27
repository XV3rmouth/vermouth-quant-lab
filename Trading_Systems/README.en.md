[한국어](README.md) | **English**

# Trading Systems

A lightweight reference workflow designed around Korea Investment & Securities (KIS) Open API conventions. The current release uses read-only data-client injection, explicit user-defined targets and simulated orders. It is not a deployable live trading system.

## Modules

| Module | Responsibility | Supports |
|---|---|---|
| [Data Collection](Data_Collection/README.en.md) | Collect and validate daily financial data; update a SQL database for a specified trading date. | Market Analytics |
| [Market Analytics](Market_Analytics/README.en.md) | Calculate market indicators and screen securities using available data. | Portfolio Rebalancing |
| [Order Execution](Order_Execution/README.en.md) | Validate and journal simulated orders; classify broker status, cancel and reconcile. | Portfolio Rebalancing, Portfolio Monitoring |
| [Portfolio Rebalancing](Portfolio_Rebalancing/README.en.md) | Compare current holdings with user-defined target allocations and prepare order quantities. | Order Execution |
| [Portfolio Monitoring](Portfolio_Monitoring/README.en.md) | Validate supplied holdings, cash and quotes; calculate marked portfolio value. | Portfolio Rebalancing, System Monitoring |
| [System Monitoring](System_Monitoring/README.en.md) | Detect missing dates and stage failures; recommend bounded recovery. | All modules |

## How the Modules Work Together

```mermaid
flowchart TD
    D[Data Collection] -->|Validated daily data| M[Market Analytics]
    M -->|Indicators and screening| P[Portfolio Rebalancing]
    A[Portfolio Monitoring] -->|Holdings and cash| P
    P -->|Validated order plan| T[Order Execution]
    T -->|Orders and fills| A
    S[System Monitoring] -.->|Monitor and recover| D
    S -.-> M
    S -.-> P
    S -.-> T
    S -.-> A
```

Portfolio targets are defined by the user. Analytics does not automatically authorize a trade. Rebalancing prepares orders, while Order Execution applies execution checks. Portfolio Monitoring is intended to reconcile holdings and fills; the current implementation only validates supplied snapshots and prices.

Data Collection handles one trading date per invocation, with validation and duplicate prevention. Historical bulk collection belongs to [Financial Data](../Financial_Data/README.en.md). System Monitoring owns missing-date detection and recovery orchestration; it can request a date-specific rerun. Orders with uncertain submission status must be reconciled before any retry.

## Suggested Schedule (KST, UTC+9)

The following is an illustrative schedule for Korean regular-session equities, not an installed scheduler or a verified KIS data-availability guarantee.

| Module | Suggested time (KST) | Condition |
|---|---|---|
| Data Collection | 18:00 | Trading days; only after required daily data is finalized and available. |
| Market Analytics | 18:30 | After successful data validation; otherwise defer. |
| Order Execution | 09:10 onward | Next trading session; only for approved plans and valid market conditions. |
| Portfolio Rebalancing | 08:40 | Rebalancing dates only; use the latest validated analytics and refreshed holdings; prepare orders before execution. |
| Portfolio Monitoring | 08:30, after fills, 18:45 | Refresh before planning, reconcile after execution, and record end-of-day state. |
| System Monitoring | Every 5 minutes while scheduled workflows are active | Check job status, dependencies and bounded recovery; alert on persistent failures. |

The operational sequence is evening data collection and analytics, followed by next-session holdings refresh, rebalancing and order execution. Completion checks take precedence over clock times. Overseas markets require separate exchange calendars, session-close times and daylight-saving handling, expressed in KST. Holidays, delayed data and API limits must be respected.

## API and Storage Configuration

The data-collection interface accepts a caller-supplied authenticated read-only KIS client. The optional [Financial Data chart adapter](../Financial_Data/Equities/Korea/KIS/README.en.md) provides this interface for the chart endpoint only. Users acquire their own App Key, App Secret and access token using authorized KIS procedures, and must respect request limits and API errors in the chosen environment. No credentials, token cache, or automatic authentication service are bundled. Never commit credentials, tokens or account identifiers. Live and paper environments must remain separate. The order module deliberately accepts only its built-in offline simulator; it cannot submit KIS orders.

Daily storage uses Python's SQLite interface. Choose a separate local database path. Historical bulk ingestion is outside the scope of this module; MariaDB and PostgreSQL support have not been implemented or tested.

## Publication Status

An offline reference implementation is provided for all six modules. The data and analytics modules adapt daily-price handling and indicator calculations; the rebalance module adapts a read-only quantity-plan approach; order handling adapts conservative status and durable journal principles. Portfolio reporting and recovery checks are intentionally small independent reference implementations.

| Available now | Pending validation or implementation |
|---|---|
| One-date domestic OHLCV validation, immutable-price conflict checks and SQLite persistence | KIS authentication, live response and data availability checks, corporate-action reconciliation |
| Session-validated price indicators | Broader market/fundamentals analytics and screening workflows |
| User-defined target-weight quantity plan and freshness/funding checks | Account readback, exchange-specific tick rules, multi-currency execution |
| Offline ticket submission, partial simulated fill, cancellation and status classification | KIS paper/live broker adapter, amendments, settlement and real execution gates |
| Snapshot marked valuation and advisory monitoring | Broker-account data retrieval, performance accounting, scheduler installation, restart orchestration |

Production code, credentials, private portfolio strategies, account data and operational settings are not published. No real KIS data or account API was called during validation. SQLite was tested; other databases, external client behavior and operating-system scheduling remain unverified.

## Run the offline example

From the repository root, using Python 3.11 or newer (with IANA timezone data available):

```bash
python -m Trading_Systems.demo
python -m unittest discover -s Trading_Systems/tests -v
```

The example uses fictional prices and a temporary SQLite file, exercises a read-only allocation review, simulates a lost order receipt, blocks on the uncertain ticket, then reconciles a simulated fill. No third-party packages, broker credentials or network access are required for the tested offline workflow. The example uses a synthetic session calendar, not a production exchange calendar.

[Official KIS Open API examples](https://github.com/koreainvestment/open-trading-api)

[Back to Vermouth Quant Lab](../README.en.md)
