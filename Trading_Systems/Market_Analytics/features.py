"""Pure daily price indicators; no built-in portfolio-selection strategy."""
from __future__ import annotations

from datetime import date
from math import sqrt
from statistics import pstdev
from typing import Iterable, Sequence

from ..Data_Collection.daily import DailyBar

LOOKBACKS = {"return_1m": 21, "return_3m": 63, "return_6m": 126, "return_12m": 252}


def price_features(history: Iterable[DailyBar], *, expected_sessions: Sequence[date],
                   as_of: date) -> dict[str, float]:
    """Expect a single symbol/price definition and contiguous caller-validated sessions."""
    if not expected_sessions or list(expected_sessions) != sorted(set(expected_sessions)):
        raise ValueError("Expected sessions must be strictly ordered and unique")
    if expected_sessions[-1] != as_of:
        raise ValueError("Expected sessions must end at the as-of date")
    bars = list(history)
    if not bars or len({(bar.symbol, bar.price_type) for bar in bars}) != 1:
        raise ValueError("History must belong to one symbol and price type")
    if [bar.trade_date for bar in bars] != list(expected_sessions):
        raise ValueError("History does not match expected sessions; do not silently drop gaps or duplicates")
    closes = [float(bar.close) for bar in bars]
    from math import isfinite
    if any(not isfinite(x) or x <= 0 for x in closes):
        raise ValueError("Close outside supported numeric scale")
    latest = closes[-1]
    result = {name: latest / closes[-1 - days] - 1
              for name, days in LOOKBACKS.items() if len(closes) > days}
    for n in (5, 20, 60):
        if len(closes) >= n:
            result[f"sma_{n}"] = sum(closes[-n:]) / n
    if len(closes) >= 253:
        sample = closes[-253:]
        returns = [b / a - 1 for a, b in zip(sample[:-1], sample[1:])]
        result["volatility_12m"] = pstdev(returns) * sqrt(252)
        result["positive_lookback_fraction_12m"] = (
            sum(latest > closes[-1 - i * 21] for i in range(1, 13)) / 12
        )
    if any(not isfinite(x) for x in result.values()):
        raise ValueError("Non-finite feature")
    return result
