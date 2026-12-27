[한국어](README.md) | **English**

# Portfolio Rebalancing

Translate explicitly user-defined allocation weights into reviewable order quantities.

## Implementation — offline-tested

[planner.py](planner.py) calculates whole-share target quantities from a fresh KRW account snapshot and fresh quotes. It requires explicit weights for every held security (including zero-weight exits), rejects allocations over 100%, and checks sellable shares, cash, buying-power limits and a configurable cost buffer.

Expected sale proceeds are not counted as available buy funding; the caller needs a new snapshot after any real sale. Buy limits must be explicitly supplied or the plan is blocked. A successful calculation returns `READY_FOR_REVIEW`, not an order authorization. Even a ready plan always sets `submission_allowed` to false.

The implementation covers a single KRW account and whole-share plan only. It does not decide the investment universe, optimize weights, submit orders, handle settlement, or explicitly model all exchange fees and slippage.

See [the offline example](../demo.py).

[Back to Trading Systems](../README.en.md)
