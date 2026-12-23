"""Conservative order status classification and durable offline ticket journal."""
from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Mapping

from ..common import number, quantity, symbol_code, transaction

TERMINAL = frozenset({"FILLED", "REJECTED", "PARTIALLY_REJECTED", "CANCELLED_OR_PARTIALLY_CANCELLED"})
SCHEMA = """
CREATE TABLE IF NOT EXISTS simulation_ticket (
    ticket_id TEXT PRIMARY KEY, specification TEXT NOT NULL, state TEXT NOT NULL
)
"""


def classify_kis_order(row: Mapping) -> dict:
    """Do not infer a fill or cancellation from zero remaining quantity alone."""
    requested = quantity(row["ord_qty"], positive=True)
    filled = quantity(row["tot_ccld_qty"])
    remaining = quantity(row["rmn_qty"])
    rejected_raw = row.get("rjct_qty")
    rejected = quantity(rejected_raw) if rejected_raw not in (None, "") else 0
    if filled + remaining + rejected > requested:
        raise ValueError("Broker quantities exceed requested quantity")
    cancelled = str(row.get("cncl_yn", "")).strip().upper() == "Y"
    if remaining:
        state = "OPEN_WITH_REJECTION" if rejected else "OPEN"
    elif filled == requested:
        state = "FILLED"
    elif rejected == requested and filled == 0:
        state = "REJECTED"
    elif rejected and filled + rejected == requested:
        state = "PARTIALLY_REJECTED"
    elif cancelled:
        state = "CANCELLED_OR_PARTIALLY_CANCELLED"
    else:
        state = "NEEDS_BROKER_CONFIRMATION"
    return {"state": state, "ordered": requested, "filled": filled,
            "remaining": remaining, "rejected": rejected, "rejection_reason_verified": False}


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    symbol: str
    side: str
    quantity: int
    limit_price: Decimal

    def __post_init__(self):
        if not isinstance(self.ticket_id, str) or not self.ticket_id.strip():
            raise ValueError("Explicit nonempty ticket ID required")
        symbol_code(self.symbol)
        if self.side not in {"BUY", "SELL"}:
            raise ValueError("Only BUY or SELL orders are supported")
        object.__setattr__(self, "quantity", quantity(self.quantity, positive=True))
        object.__setattr__(self, "limit_price", number(self.limit_price, positive=True))

    def specification(self) -> str:
        return json.dumps({"symbol": self.symbol, "side": self.side,
                           "quantity": self.quantity, "limit_price": str(self.limit_price)},
                          sort_keys=True)


class SimulatedBroker:
    """In-memory simulation; no network, credentials, account endpoint or real sell/buy."""

    def __init__(self):
        self._orders: dict[str, dict] = {}
        self.submissions = 0

    def submit(self, ticket: Ticket, *, simulate_lost_receipt: bool = False):
        if ticket.ticket_id in self._orders:
            raise ValueError("Duplicate simulated broker ticket")
        self.submissions += 1
        self._orders[ticket.ticket_id] = {
            "ord_qty": ticket.quantity, "tot_ccld_qty": 0, "rmn_qty": ticket.quantity,
            "rjct_qty": 0, "cncl_yn": "N", "specification": ticket.specification(),
        }
        if simulate_lost_receipt:
            raise TimeoutError("Simulated lost response after acceptance")

    def fill(self, ticket_id: str, amount: int) -> None:
        row = self._orders[ticket_id]
        amount = quantity(amount, positive=True)
        if amount > row["rmn_qty"]:
            raise ValueError("Simulated fill exceeds remaining amount")
        row["tot_ccld_qty"] += amount
        row["rmn_qty"] -= amount

    def cancel(self, ticket_id: str) -> None:
        row = self._orders[ticket_id]
        if row["rmn_qty"] == 0:
            raise ValueError("No remaining amount to cancel")
        row["rmn_qty"] = 0
        row["cncl_yn"] = "Y"

    def status(self, ticket_id: str) -> dict | None:
        row = self._orders.get(ticket_id)
        return dict(row) if row is not None else None


class Journal:
    """Persist submission intent before touching the simulator. Unknown is blocking."""

    def __init__(self, database: str | Path):
        self.database = database
        with transaction(database) as db:
            db.execute(SCHEMA)

    def state(self, ticket_id: str) -> str:
        with transaction(self.database) as db:
            row = db.execute("SELECT state FROM simulation_ticket WHERE ticket_id=?", (ticket_id,)).fetchone()
        if row is None:
            raise ValueError("Unknown journal ticket")
        return row[0]

    def states(self) -> dict[str, str]:
        with transaction(self.database) as db:
            return dict(db.execute("SELECT ticket_id,state FROM simulation_ticket"))

    def _reserve(self, ticket: Ticket) -> None:
        with transaction(self.database) as db:
            rows = db.execute("SELECT ticket_id,state FROM simulation_ticket").fetchall()
            if any(tid == ticket.ticket_id for tid, _ in rows):
                raise ValueError("Ticket ID already recorded; never resubmit")
            if any(state not in TERMINAL for _, state in rows):
                raise ValueError("Resolve every active/uncertain ticket before any new order")
            db.execute("INSERT INTO simulation_ticket VALUES (?,?,?)",
                       (ticket.ticket_id, ticket.specification(), "SUBMITTING"))

    def _transition(self, ticket_id: str, expected: set[str], state: str) -> None:
        with transaction(self.database) as db:
            marks = ",".join("?" for _ in expected)
            changed = db.execute(
                f"UPDATE simulation_ticket SET state=? WHERE ticket_id=? AND state IN ({marks})",
                (state, ticket_id, *sorted(expected)),
            )
            if changed.rowcount != 1:
                raise ValueError("Journal state changed; inspect and reconcile")

    @staticmethod
    def _require_simulator(broker: SimulatedBroker) -> None:
        if type(broker) is not SimulatedBroker:
            raise ValueError("Only the built-in offline broker is supported")

    def submit_once(self, ticket: Ticket, broker: SimulatedBroker, *, approved: bool = False,
                    simulate_lost_receipt: bool = False) -> str:
        self._require_simulator(broker)
        if approved is not True:
            raise ValueError("Explicit simulation approval is required")
        self._reserve(ticket)
        try:
            broker.submit(ticket, simulate_lost_receipt=simulate_lost_receipt)
        except Exception:
            self._transition(ticket.ticket_id, {"SUBMITTING"}, "UNKNOWN")
            return "UNKNOWN"
        self._transition(ticket.ticket_id, {"SUBMITTING"}, "OPEN")
        return "OPEN"

    def reconcile(self, ticket_id: str, broker: SimulatedBroker) -> str:
        self._require_simulator(broker)
        current = self.state(ticket_id)
        if current in TERMINAL:
            return current
        # An in-process call owns these transient states. After a process loss,
        # lack of durable broker evidence is not a basis for clearing the lock.
        if current in {"SUBMITTING", "CANCEL_REQUESTED"}:
            raise ValueError("In-flight or interrupted transition; requires manual review")
        row = broker.status(ticket_id)
        if row is None:
            return current
        with transaction(self.database) as db:
            specification = json.loads(db.execute(
                "SELECT specification FROM simulation_ticket WHERE ticket_id=?", (ticket_id,),
            ).fetchone()[0])
        result = classify_kis_order(row)
        if row.get("specification") != json.dumps(specification, sort_keys=True):
            raise ValueError("Broker ticket specification does not match reviewed ticket")
        if result["ordered"] != specification["quantity"]:
            raise ValueError("Broker quantity does not match reviewed ticket")
        self._transition(ticket_id, {current}, result["state"])
        return result["state"]

    def cancel(self, ticket_id: str, broker: SimulatedBroker, *, approved: bool = False) -> str:
        self._require_simulator(broker)
        if approved is not True or self.state(ticket_id) not in {"OPEN", "OPEN_WITH_REJECTION"}:
            raise ValueError("Explicitly approve cancellation of a confirmed open ticket only")
        self._transition(ticket_id, {"OPEN", "OPEN_WITH_REJECTION"}, "CANCEL_REQUESTED")
        try:
            broker.cancel(ticket_id)
        except Exception:
            self._transition(ticket_id, {"CANCEL_REQUESTED"}, "UNKNOWN")
            return "UNKNOWN"
        self._transition(ticket_id, {"CANCEL_REQUESTED"}, "UNKNOWN")
        return self.reconcile(ticket_id, broker)
