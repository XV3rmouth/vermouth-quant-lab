[한국어](README.md) | **English**

# Portfolio Monitoring

Validate account snapshot inputs and provide transparent marked portfolio valuation to the rebalancing module.

## Implementation — offline-tested reference

[account.py](account.py) validates timestamp freshness, finite nonnegative cash and share quantities, duplicate positions and sellable-quantity constraints. It calculates the value of supplied positions using positive, fresh KRW quotes and adds reported cash. Missing or stale quotes prevent valuation.

All inputs are caller-provided. No real KIS balance or fills are requested. The marked value is not audited NAV, does not reconcile unsettled cash or operational account books, and is not evidence of realized return. Time-series performance tracking and broker-account reconciliation remain pending implementation.

See [the offline example](../demo.py).

[Back to Trading Systems](../README.en.md)
