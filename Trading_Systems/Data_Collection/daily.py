"""Collect and validate one explicit KRX trading day; no historical backfill."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
import sqlite3
from typing import Callable, Mapping, Protocol, Sequence

from ..common import number, quantity, symbol_code, transaction

PRICE_PATH = "/uapi/domestic-stock/v1/quotations/inquire-daily-itemchartprice"
PRICE_TR_ID = "FHKST03010100"
SCHEMA = """
CREATE TABLE IF NOT EXISTS daily_bar (
    symbol TEXT NOT NULL,
    trade_date TEXT NOT NULL,
    price_type TEXT NOT NULL CHECK (price_type IN ('original', 'adjusted')),
    open TEXT NOT NULL, high TEXT NOT NULL, low TEXT NOT NULL, close TEXT NOT NULL,
    volume INTEGER NOT NULL,
    PRIMARY KEY (symbol, trade_date, price_type)
)
"""


class ReadOnlyClient(Protocol):
    def get(self, *, path: str, tr_id: str, params: Mapping[str, str]) -> Mapping: ...


@dataclass(frozen=True)
class DailyBar:
    symbol: str
    trade_date: date
    price_type: str
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int

    def __post_init__(self):
        symbol_code(self.symbol)
        if type(self.trade_date) is not date or self.price_type not in {"original", "adjusted"}:
            raise ValueError("Invalid date or price type")
        for field in ("open", "high", "low", "close"):
            object.__setattr__(self, field, number(getattr(self, field), positive=True))
        object.__setattr__(self, "volume", quantity(self.volume))
        if self.low > min(self.open, self.close) or self.high < max(self.open, self.close):
            raise ValueError("Inconsistent OHLC bounds")

    def sql_row(self) -> tuple:
        return (self.symbol, self.trade_date.isoformat(), self.price_type,
                *(str(x) for x in (self.open, self.high, self.low, self.close)), self.volume)


def parse_daily_response(payload: Mapping, symbol: str, trade_date: date, price_type: str) -> DailyBar:
    """Require a success envelope and unambiguous row for exactly the requested date."""
    symbol_code(symbol)
    if type(trade_date) is not date:
        raise ValueError("Expected an explicit trading date")
    if not isinstance(payload, Mapping) or str(payload.get("rt_cd")) != "0":
        raise ValueError("Source did not confirm success")
    summary = payload.get("output1")
    if isinstance(summary, Mapping):
        observed_symbol = str(summary.get("stck_shrn_iscd", "")).strip()
        if observed_symbol and observed_symbol != symbol:
            raise ValueError("Response symbol does not match request")
    rows = payload.get("output2")
    if not isinstance(rows, list) or not rows or len(rows) > 100:
        raise ValueError("Missing or oversized price rows")
    date_text = trade_date.strftime("%Y%m%d")
    normalized = set()
    for row in rows:
        if not isinstance(row, Mapping):
            raise ValueError("Malformed price row")
        if not any(str(v).strip() for v in row.values() if v is not None):
            continue
        if str(row.get("stck_bsop_date", "")).strip() != date_text:
            raise ValueError("Price row date does not match the requested date")
        try:
            normalized.add(DailyBar(symbol, trade_date, price_type, row["stck_oprc"],
                                    row["stck_hgpr"], row["stck_lwpr"], row["stck_clpr"],
                                    row["acml_vol"]))
        except KeyError as exc:
            raise ValueError("Missing required price field") from exc
    if len(normalized) != 1:
        raise ValueError("Conflicting duplicate price rows")
    return normalized.pop()


def collect_date(
    client: ReadOnlyClient, database: str | Path, trade_date: date, symbols: Sequence[str],
    *, session_is_closed: Callable[[date], bool], adjusted: bool = False, source: str | None = None,
) -> dict:
    """Fetch all requested symbols before committing; count exact reruns, refuse revisions."""
    if type(trade_date) is not date or session_is_closed(trade_date) is not True:
        raise ValueError("Caller must verify a closed trading session")
    if not symbols or len(set(symbols)) != len(symbols):
        raise ValueError("Explicit nonempty unique symbol universe required")
    for symbol in symbols:
        symbol_code(symbol)
    declared_source = getattr(client, "environment", None)
    if source is None:
        source = declared_source
    if not isinstance(source, str) or not source.strip():
        raise ValueError("Specify the data-source environment explicitly")
    if declared_source is not None and source != declared_source:
        raise ValueError("Data-source label does not match client environment")
    price_type = "adjusted" if adjusted else "original"
    day = trade_date.strftime("%Y%m%d")
    bars = []
    for symbol in symbols:
        payload = client.get(path=PRICE_PATH, tr_id=PRICE_TR_ID, params={
            "FID_COND_MRKT_DIV_CODE": "J", "FID_INPUT_ISCD": symbol,
            "FID_INPUT_DATE_1": day, "FID_INPUT_DATE_2": day,
            "FID_PERIOD_DIV_CODE": "D", "FID_ORG_ADJ_PRC": "0" if adjusted else "1",
        })
        bars.append(parse_daily_response(payload, symbol, trade_date, price_type))
    inserted = unchanged = 0
    with transaction(database) as db:
        metadata_table = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='daily_store_source'"
        ).fetchone()
        prior_table = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='daily_bar'"
        ).fetchone()
        if prior_table and metadata_table is None:
            raise ValueError("Existing daily table lacks a verified source label; use a new store")
        db.execute("CREATE TABLE IF NOT EXISTS daily_store_source (id INTEGER PRIMARY KEY CHECK(id=1), source TEXT NOT NULL)")
        existing_source = db.execute("SELECT source FROM daily_store_source WHERE id=1").fetchone()
        if existing_source is None:
            if prior_table:
                raise ValueError("Missing source metadata for existing daily table")
            db.execute("INSERT INTO daily_store_source VALUES (1,?)", (source,))
        elif existing_source[0] != source:
            raise ValueError("Store source differs from the request; use a separate database")
        db.execute(SCHEMA)
        for bar in bars:
            row = bar.sql_row()
            existing = db.execute(
                "SELECT * FROM daily_bar WHERE symbol=? AND trade_date=? AND price_type=?", row[:3],
            ).fetchone()
            if existing is None:
                db.execute("INSERT INTO daily_bar VALUES (?, ?, ?, ?, ?, ?, ?, ?)", row)
                inserted += 1
            elif all(Decimal(a) == Decimal(b) for a, b in zip(existing[3:7], row[3:7])) and existing[7] == row[7]:
                unchanged += 1
            else:
                raise ValueError("Existing price differs; inspect correction before changing stored data")
    return {"trade_date": trade_date.isoformat(), "price_type": price_type, "source": source,
            "requested": len(symbols), "inserted": inserted, "unchanged": unchanged,
            "status": "COMPLETE"}


def read_bars(database: str | Path, symbol: str, *, price_type: str = "original") -> list[DailyBar]:
    symbol_code(symbol)
    if price_type not in {"original", "adjusted"}:
        raise ValueError("Unsupported price type")
    db = sqlite3.connect(Path(database).resolve().as_uri() + "?mode=ro", uri=True)
    try:
        rows = db.execute(
            "SELECT * FROM daily_bar WHERE symbol=? AND price_type=? ORDER BY trade_date",
            (symbol, price_type),
        ).fetchall()
    finally:
        db.close()
    return [DailyBar(s, date.fromisoformat(day), kind, o, h, l, c, v)
            for s, day, kind, o, h, l, c, v in rows]
