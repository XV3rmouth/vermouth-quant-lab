"""Validated single-currency account snapshot and marked-value reporting."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Mapping

from ..common import aware, number, quantity, symbol_code


@dataclass(frozen=True)
class Position:
    symbol: str
    held: int
    sellable: int

    def __post_init__(self):
        symbol_code(self.symbol)
        object.__setattr__(self, "held", quantity(self.held))
        object.__setattr__(self, "sellable", quantity(self.sellable))
        if self.sellable > self.held:
            raise ValueError("Sellable shares cannot exceed holdings")


@dataclass(frozen=True)
class AccountSnapshot:
    observed_at: datetime
    cash: Decimal
    buying_power: Decimal
    positions: tuple[Position, ...]

    def __post_init__(self):
        aware(self.observed_at)
        object.__setattr__(self, "cash", number(self.cash))
        object.__setattr__(self, "buying_power", number(self.buying_power))
        object.__setattr__(self, "positions", tuple(self.positions))
        if len({p.symbol for p in self.positions}) != len(self.positions):
            raise ValueError("Duplicate holdings")


@dataclass(frozen=True)
class Quote:
    price: Decimal
    observed_at: datetime

    def __post_init__(self):
        object.__setattr__(self, "price", number(self.price, positive=True))
        aware(self.observed_at)


def validate_fresh(timestamp: datetime, now: datetime, maximum_age_seconds: int) -> None:
    if maximum_age_seconds <= 0 or not 0 <= (aware(now) - aware(timestamp)).total_seconds() <= maximum_age_seconds:
        raise ValueError("Snapshot or quote is stale or future-dated")


def marked_value(account: AccountSnapshot, quotes: Mapping[str, Quote], *,
                 now: datetime, maximum_age_seconds: int) -> dict:
    validate_fresh(account.observed_at, now, maximum_age_seconds)
    values = {}
    for position in account.positions:
        quote = quotes.get(position.symbol)
        if quote is None:
            raise ValueError("Missing holding quote")
        validate_fresh(quote.observed_at, now, maximum_age_seconds)
        values[position.symbol] = quote.price * position.held
    total = account.cash + sum(values.values(), Decimal(0))
    return {"cash": account.cash, "holdings_value": sum(values.values(), Decimal(0)),
            "marked_value": total, "position_values": values,
            "observed_at": account.observed_at.isoformat(), "currency": "KRW"}
