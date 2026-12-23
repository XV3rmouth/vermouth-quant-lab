"""Inspect workflow dependencies; never automatically resend an order."""
from __future__ import annotations

from datetime import date
from typing import Mapping, Sequence

from ..Order_Execution.orders import TERMINAL


def assess(*, expected_dates: Sequence[date], completed_dates: Sequence[date],
           stages: Mapping[str, str], ticket_states: Mapping[str, str],
           retry_count: int, retry_limit: int = 2) -> dict:
    """Return advisory actions rather than executing a scheduler or broker calls."""
    if type(retry_count) is not int or type(retry_limit) is not int or min(retry_count, retry_limit) < 0:
        raise ValueError("Invalid retry policy")
    if not expected_dates or any(type(d) is not date for d in (*expected_dates, *completed_dates)):
        raise ValueError("Explicit audited date sets required")
    missing = sorted(set(expected_dates) - set(completed_dates))
    active = sorted(ticket for ticket, state in ticket_states.items() if state not in TERMINAL)
    stage_names = ("collection", "analytics", "account_snapshot", "rebalance_review")
    not_ready = [stage for stage in stage_names if stages.get(stage) != "COMPLETE"]
    recovery = []
    if missing or stages.get("collection") != "COMPLETE":
        if retry_count < retry_limit:
            recovery.append({"action": "REQUEST_DATA_RETRY", "dates": [d.isoformat() for d in missing]})
        else:
            recovery.append({"action": "ESCALATE_DATA_FAILURE", "dates": [d.isoformat() for d in missing]})
    elif stages.get("analytics") != "COMPLETE":
        recovery.append({"action": "REVIEW_ANALYTICS_FAILURE"})
    if active:
        recovery.append({"action": "RECONCILE_OR_REVIEW_ORDERS", "ticket_ids": active})
    return {"status": "BLOCKED" if missing or active or not_ready else "READY_FOR_REVIEW",
            "missing_dates": [d.isoformat() for d in missing], "stages_not_ready": not_ready,
            "active_or_uncertain_tickets": active, "recovery_requests": recovery,
            "order_submission_allowed": False}
