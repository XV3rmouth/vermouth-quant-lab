[한국어](README.md) | **English**

# Data Collection

Validate and store daily domestic-stock data for one explicitly requested closed trading session. Historical bulk collection belongs to [Financial Data](../../Financial_Data/README.en.md).

## Implementation — offline-tested

- [daily.py](daily.py) implements a KIS-compatible read-only request contract for the domestic daily chart endpoint, validates OHLCV and requires the returned date to match the request exactly.
- A caller-supplied closed-session check, identified data-source environment and explicit, unique symbol universe are required. No default full-market download is performed.
- The SQLite key is `(symbol, trade_date, price_type)`. Original and adjusted series are separated. A stored source label prevents mixing environment data in the same store. Exact reruns do not insert duplicates, conflicting revisions fail pending review, and any failed symbol prevents the entire requested batch from being stored.
- The schema is in the implementation; SQLite is the only tested database.

The request contract uses the daily domestic chart path, transaction ID, date parameters and price-type flag adapted from the existing implementation. Its source format was verified using synthetic response fixtures, not a live API response. A valid data entitlement, authenticated user-provided client, correct price definitions and verified exchange calendar are needed for actual collection. Automatic authentication is not implemented. The optional [Financial Data chart adapter](../../Financial_Data/Equities/Korea/KIS/README.en.md) supplies compatible read-only HTTP transport using a previously obtained token; consult its local credential and authorization instructions. Its research-store schema remains separate from this trading workflow store. Confirm current fields and requirements in the [official KIS examples](https://github.com/koreainvestment/open-trading-api). Adjusted close may be revised after corporate actions; corrections are not silently overwritten.

## Usage

```python
from Trading_Systems.Data_Collection.daily import collect_date

# Supply an authenticated read-only client implementing get(path=, tr_id=, params=),
# an explicit calendar-verified closed trading date, and entitled symbol codes.
result = collect_date(client, database_path, trade_date, symbols,
                      session_is_closed=verified_calendar_check, source=verified_environment)
```

For runnable, fully synthetic inputs, see [the offline example](../demo.py). It creates a temporary database and makes no network calls. Collection reports a failure directly; [System Monitoring](../System_Monitoring/README.en.md) is responsible for deciding whether to request a bounded retry. No live data, API credentials, production database or scheduler is included.

[Back to Trading Systems](../README.en.md)
