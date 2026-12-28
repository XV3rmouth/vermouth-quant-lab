"""Offline concentration and index-counterfactual calculations.

The input is an independently audited prior-close-weighted daily candidate
panel, not raw prices or an official exchange index reconstruction.
"""
from pathlib import Path
import argparse

import numpy as np
import pandas as pd

from allocation import allocation, TARGETS
from diagnostics import risk_parts, change_parts, trailing_residual
from performance import return_statistics


def analyze_members(members, calendar):
    required = ["date", "security", "prior_market_cap", "price_return"]
    if set(required) - set(members):
        raise ValueError("missing required candidate columns")
    q = members[required].copy()
    q["date"] = pd.to_datetime(q.date, errors="raise")
    for col in ["prior_market_cap", "price_return"]:
        q[col] = pd.to_numeric(q[col], errors="raise")
    dates = pd.DatetimeIndex(pd.to_datetime(calendar, errors="raise"))
    if dates.hasnans or dates.has_duplicates or not dates.is_monotonic_increasing or len(dates) < 2:
        raise ValueError("calendar must be a sorted unique complete daily index")
    if (q.security.isna().any() or q.duplicated(["date", "security"]).any()
            or not pd.DatetimeIndex(sorted(q.date.unique())).equals(dates)
            or not np.isfinite(q[["prior_market_cap", "price_return"]]).all().all()
            or q.prior_market_cap.le(0).any() or q.price_return.lt(-1).any()):
        raise ValueError("invalid candidate rows or unmatched calendar")
    rows = []
    for day, panel in q.groupby("date", sort=True):
        snap = panel.set_index("security").rename(columns={"prior_market_cap": "market_cap"})
        if not set(TARGETS).issubset(snap.index) or len(snap) <= len(TARGETS):
            raise ValueError(f"missing focal or residual members on {day.date()}")
        weights = allocation(snap)
        returns = snap.price_return
        capped = allocation(snap, cap=.05)
        ex_a = allocation(snap, excluded=TARGETS[:1])
        ex_b = allocation(snap, excluded=TARGETS[1:])
        ex_both = allocation(snap, excluded=TARGETS)
        row = {"date": day, "candidate": weights.dot(returns),
               "cap_0.05": capped.dot(returns),
               "exclude_first": ex_a.dot(returns[ex_a.index]),
               "exclude_second": ex_b.dot(returns[ex_b.index]),
               "exclude_both": ex_both.dot(returns[ex_both.index]),
               "candidate_hhi": weights.pow(2).sum(),
               "capped_hhi": capped.pow(2).sum(),
               "cap_excess": (weights.loc[list(TARGETS)]-capped.loc[list(TARGETS)]).sum(),
               "combined_weight": weights.loc[list(TARGETS)].sum(),
               "members": len(snap)}
        for i, name in enumerate(TARGETS, 1):
            row[f"focal_{i}_weight"] = weights[name]
            row[f"focal_{i}_return"] = returns[name]
        rows.append(row)
    daily = pd.DataFrame(rows).set_index("date")
    nav_returns = daily[["candidate", "cap_0.05", "exclude_first", "exclude_second", "exclude_both"]]
    stats = return_statistics(nav_returns)
    stats["cumulative_return"] = (1+nav_returns).prod()-1
    stats["ES95_daily_loss"] = nav_returns.apply(lambda s: -s[s <= s.quantile(.05)].mean())
    stats["tracking_candidate"] = nav_returns.sub(daily.candidate, axis=0).std()*np.sqrt(252)
    annual = daily[["candidate_hhi", "capped_hhi", "combined_weight"]].groupby(daily.index.year).mean()
    annual.index.name = "year"
    risk = []
    for i in (1, 2):
        if daily.candidate.var() > 0:
            risk.append({"focal": i, **risk_parts(daily[f"focal_{i}_weight"], daily[f"focal_{i}_return"], daily.candidate)})
    return daily, stats, annual, pd.DataFrame(risk)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--members", type=Path, required=True)
    parser.add_argument("--calendar", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    members = pd.read_csv(args.members, dtype={"security": str})
    calendar = pd.read_csv(args.calendar)["date"]
    daily, stats, annual, risk = analyze_members(members, calendar)
    args.out.mkdir(parents=True, exist_ok=False)
    for name, table in [("counterfactual_daily", daily), ("counterfactual_metrics", stats),
                        ("concentration_annual", annual), ("risk_decomposition", risk)]:
        table.to_csv(args.out / (name + ".csv"), index=name != "risk_decomposition")


if __name__ == "__main__":
    main()
