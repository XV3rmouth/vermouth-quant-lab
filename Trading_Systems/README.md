# Trading Systems

Trading infrastructure and investment automation built around the Korea Investment & Securities (KIS) Open API. Complementary authorized data sources may be used where necessary.

## Modules

### [Data Collection](Data_Collection/)

Collection and validation of market data through KIS and complementary authorized sources.

### [Market Analytics](Market_Analytics/)

Market indicators, research signals and scheduled analytical workflows.

### [Order Execution](Order_Execution/)

Order preparation, validation, submission and reconciliation.

### [Portfolio Monitoring](Portfolio_Monitoring/)

Holdings, account balances and portfolio performance monitoring.

### [System Monitoring](System_Monitoring/)

Operational health checks, failure detection and recovery workflows.

### [Portfolio Rebalancing](Portfolio_Rebalancing/)

Rebalancing existing portfolios under allocation, cash and execution constraints.

## API Configuration

KIS access requires user-provided application credentials (App Key and App Secret), authentication tokens and, for account or order functions, appropriate account configuration. Live and paper-trading environments must be kept separate. Never commit actual credentials, tokens, account identifiers or local configuration files. Public examples will use placeholders and documented environment variables after interface review.

## Publication Status

These pages describe the intended public module structure. Production code, credentials, private strategies and operational settings are not published. Public examples and validation evidence will be added after review. No live order functionality is provided here yet.

[Official KIS Open API examples](https://github.com/koreainvestment/open-trading-api)

[Back to Vermouth Quant Lab](../README.md)
