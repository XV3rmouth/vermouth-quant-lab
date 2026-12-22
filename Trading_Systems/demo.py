"""Run the complete workflow on invented prices and an offline broker."""
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from .common import KST
from .Data_Collection.daily import PRICE_PATH, PRICE_TR_ID, collect_date, read_bars
from .Market_Analytics.features import price_features
from .Order_Execution.orders import Journal, SimulatedBroker, Ticket
from .Portfolio_Monitoring.account import AccountSnapshot, Position, Quote, marked_value
from .Portfolio_Rebalancing.planner import build_plan
from .System_Monitoring.health import assess


class SyntheticQuotes:
    environment = "synthetic"

    def get(self, *, path, tr_id, params):
        if path != PRICE_PATH or tr_id != PRICE_TR_ID:
            raise ValueError("Unexpected fixture request")
        day = params["FID_INPUT_DATE_1"]
        if day != params["FID_INPUT_DATE_2"]:
            raise ValueError("Fixture supports one date per request")
        # Deliberately fictional symbols and price history.
        price = 100 + int(day[-2:])
        return {"rt_cd": "0", "output2": [{
            "stck_bsop_date": day, "stck_oprc": str(price), "stck_hgpr": str(price + 1),
            "stck_lwpr": str(price - 1), "stck_clpr": str(price), "acml_vol": "200",
        }]}


def main():
    sessions = [date(2024, 1, 8) + timedelta(days=i) for i in range(5)]
    symbol = "000001"
    now = datetime(2024, 1, 15, 8, 30, tzinfo=KST)
    with TemporaryDirectory() as temporary:
        database = Path(temporary) / "simulation.sqlite"
        for day in sessions:
            result = collect_date(SyntheticQuotes(), database, day, [symbol],
                                  session_is_closed=lambda d: d in sessions)
        features = price_features(read_bars(database, symbol), expected_sessions=sessions,
                                  as_of=sessions[-1])
        account = AccountSnapshot(now, Decimal("1000"), Decimal("1000"), (Position(symbol, 2, 2),))
        quotes = {symbol: Quote(Decimal("112"), now)}
        plan = build_plan(account, quotes, {symbol: Decimal("0.5")}, now=now,
                          buy_limits={symbol: 20})
        print("Daily collection:", result["status"], "| Analytics:", features)
        print("Account marked value:", marked_value(account, quotes, now=now, maximum_age_seconds=300)["marked_value"])
        print("Allocation review:", plan["status"], "| submission_allowed:", plan["submission_allowed"])

        # This is an explicit simulated ticket approval, not a plan-to-broker trigger.
        journal, broker = Journal(database), SimulatedBroker()
        ticket = Ticket("fixture-ticket", symbol, "BUY", 1, Decimal("112"))
        state = journal.submit_once(ticket, broker, approved=True, simulate_lost_receipt=True)
        stages = dict.fromkeys(("collection", "analytics", "account_snapshot", "rebalance_review"), "COMPLETE")
        health = assess(expected_dates=sessions, completed_dates=sessions, stages=stages,
                        ticket_states=journal.states(), retry_count=0)
        print("Lost simulated receipt:", state, "| Monitor:", health["status"])
        journal.reconcile(ticket.ticket_id, broker)
        broker.fill(ticket.ticket_id, 1)
        print("Reconciled simulation:", journal.reconcile(ticket.ticket_id, broker))
        print("Complete. No data or trading API was contacted.")


if __name__ == "__main__":
    main()
