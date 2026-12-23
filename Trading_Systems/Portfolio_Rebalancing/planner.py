"""Read-only allocation review based on explicit user-provided target weights."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal, ROUND_FLOOR
from typing import Mapping

from ..common import number, quantity, symbol_code
from ..Portfolio_Monitoring.account import AccountSnapshot, Quote, marked_value, validate_fresh


def build_plan(account: AccountSnapshot, quotes: Mapping[str, Quote],
               target_weights: Mapping[str, Decimal], *,
               now: datetime, maximum_age_seconds: int = 300,
               cost_buffer: Decimal = Decimal("0.005"),
               buy_limits: Mapping[str, int] | None = None) -> dict:
    """No submissions, automatic stock selection or assumed proceeds from future sells."""
    weights = {symbol_code(s): number(w) for s, w in target_weights.items()}
    current = {p.symbol: p for p in account.positions}
    if not weights or set(current) - set(weights):
        raise ValueError("Specify every held security's target, including explicit zero-weight exits")
    if sum(weights.values(), Decimal(0)) > 1:
        raise ValueError("Target weights exceed total capital")
    cost_buffer = number(cost_buffer)
    if cost_buffer > Decimal("0.1"):
        raise ValueError("Cost buffer outside supported range")
    value = marked_value(account, quotes, now=now, maximum_age_seconds=maximum_age_seconds)["marked_value"]
    if value <= 0:
        raise ValueError("Marked account value must be positive")
    limits = {symbol_code(s): quantity(n) for s, n in (buy_limits or {}).items()}
    required = Decimal(0)
    intents, issues = [], []
    for symbol in sorted(weights):
        quote = quotes.get(symbol)
        if quote is None:
            raise ValueError("Missing target quote")
        validate_fresh(quote.observed_at, now, maximum_age_seconds)
        position = current.get(symbol)
        held = position.held if position else 0
        desired = quantity(
            (value * weights[symbol] / quote.price).to_integral_value(rounding=ROUND_FLOOR)
        )
        delta = desired - held
        side = "BUY" if delta > 0 else "SELL" if delta < 0 else "HOLD"
        notional = abs(delta) * quote.price
        if side == "BUY":
            required += notional * (1 + cost_buffer)
            if symbol not in limits:
                issues.append(f"missing_buy_limit:{symbol}")
            elif delta > limits[symbol]:
                issues.append(f"buy_limit:{symbol}")
        if side == "SELL" and -delta > position.sellable:
            issues.append(f"sellable_quantity:{symbol}")
        intents.append({"symbol": symbol, "side": side, "quantity": abs(delta),
                        "current_quantity": held, "target_quantity": desired,
                        "reference_price": quote.price, "estimated_notional": notional,
                        "target_weight": weights[symbol]})
    available = min(account.cash, account.buying_power)
    if required > available:
        issues.append("insufficient_cash_or_buying_power")
    return {"status": "BLOCKED" if issues else "READY_FOR_REVIEW",
            "mode": "READ_ONLY", "submission_allowed": False, "issues": issues,
            "portfolio_value": value, "required_with_buffer": required,
            "available": available, "intents": intents}
