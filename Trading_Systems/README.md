# Trading Systems

A modular investment automation system built around the Korea Investment & Securities (KIS) Open API. Each module can be used independently or combined into a scheduled trading workflow.

## Modules

| Module | Responsibility | Supports |
|---|---|---|
| [Data Collection](Data_Collection/) | Collect and validate daily financial data; update a SQL database for a specified trading date. | Market Analytics |
| [Market Analytics](Market_Analytics/) | Calculate market indicators and screen securities using available data. | Portfolio Rebalancing |
| [Order Execution](Order_Execution/) | Validate, submit, amend, cancel and reconcile orders. | Portfolio Rebalancing, Portfolio Monitoring |
| [Portfolio Rebalancing](Portfolio_Rebalancing/) | Compare current holdings with user-defined target allocations and prepare order quantities. | Order Execution |
| [Portfolio Monitoring](Portfolio_Monitoring/) | Retrieve holdings, balances, fills and portfolio performance. | Portfolio Rebalancing, System Monitoring |
| [System Monitoring](System_Monitoring/) | Monitor scheduled jobs, detect missing updates and failures, and coordinate bounded recovery. | All modules |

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

Portfolio targets are defined by the user. Analytics does not automatically authorize a trade. Rebalancing prepares orders, while Order Execution applies execution checks. Portfolio Monitoring reconciles actual holdings and fills.

Data Collection handles one trading date per invocation, with validation and duplicate prevention. Historical bulk collection belongs to [Financial Data](../Financial_Data/). System Monitoring owns missing-date detection and recovery orchestration; it can request a date-specific rerun. Orders with uncertain submission status must be reconciled before any retry.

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

Use user-provided KIS App Key and App Secret, authentication tokens and account configuration where required. Keep live and paper environments separate; public examples should default to dry-run or paper trading. Never commit credentials, tokens or account identifiers.

Daily storage is SQL-based. The proposed lightweight default is SQLite, with a shared database interface and optional support for MariaDB or PostgreSQL after compatibility testing. Historical bulk ingestion is outside this module's scope.

## Publication Status

This is the intended public architecture and recommended scheduling design. Production code, credentials, private strategies and operational settings are not published. Implementation, database compatibility and scheduling behavior remain to be validated. No live order functionality is provided here yet.

[Official KIS Open API examples](https://github.com/koreainvestment/open-trading-api)

[Back to Vermouth Quant Lab](../README.md)
