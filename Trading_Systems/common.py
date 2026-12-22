"""Validation and SQLite helpers shared by the reference workflow."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zoneinfo import ZoneInfo

KST = ZoneInfo("Asia/Seoul")


def number(value: object, *, positive: bool = False) -> Decimal:
    try:
        parsed = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError("Invalid numeric value") from exc
    if not parsed.is_finite() or parsed < 0 or (positive and parsed == 0):
        raise ValueError("Expected a finite nonnegative numeric value")
    return parsed


def quantity(value: object, *, positive: bool = False) -> int:
    n = number(value, positive=positive)
    if n != n.to_integral_value() or n > 2**63 - 1:
        raise ValueError("Expected an integral quantity within SQLite integer range")
    return int(n)


def symbol_code(value: object) -> str:
    if not isinstance(value, str) or len(value) != 6 or not value.isascii() or not value.isdigit():
        raise ValueError("Expected a six-digit domestic security code")
    return value


def aware(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("Timezone-aware datetime required")
    return value


@contextmanager
def transaction(path: str | Path):
    """Open the user-specified local SQLite database; roll back on failure."""
    db = sqlite3.connect(path, timeout=10, isolation_level=None)
    try:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()
