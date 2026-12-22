"""Reproduce baseline monthly size deciles on verified local files."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from forward_returns import attach_forward_returns
from decile import assign_deciles, calc_decile_monthly_returns, calc_decile_summary


def checked_rows(frame, required, numeric):
    if set(required) - set(frame):
        raise ValueError(f"required columns: {required}")
    result = frame[required].copy()
    result["date"] = pd.to_datetime(result.date, errors="raise")
    if result.date.isna().any() or result.code.isna().any() or result.duplicated(["date", "code"]).any():
        raise ValueError("missing or duplicate date/security key")
    for col in numeric:
        result[col] = pd.to_numeric(result[col], errors="raise")
        if not np.isfinite(result[col]).all() or result[col].le(0).any():
            raise ValueError(f"{col} must be positive and finite")
    return result


def prepare(formation, prices, calendar):
    formation = checked_rows(formation, ["date", "code", "close", "market_cap"], ["close", "market_cap"])
    prices = checked_rows(prices, ["date", "code", "close"], ["close"])
    dates = pd.DatetimeIndex(pd.to_datetime(calendar, errors="raise"))
    months = dates.to_period("M")
    if (len(dates) < 2 or dates.hasnans or dates.has_duplicates or not dates.is_monotonic_increasing
            or months.has_duplicates or not months.equals(pd.period_range(months[0], months[-1], freq="M"))):
        raise ValueError("calendar must contain one exact month end for each consecutive month")
    if not formation.date.isin(dates).all() or not prices.date.isin(dates).all():
        raise ValueError("observations outside the supplied month-end calendar")
    # Keep the full formation history for universe-exit diagnostics. Drop the
    # last formation month from evaluation because its endpoint is unknown.
    prior = formation.loc[formation.date < dates[-1]]
    counts = prior.groupby("date").code.nunique().reindex(dates[:-1], fill_value=0)
    if not counts.ge(10).all():
        raise ValueError("each evaluated formation month requires at least ten securities")
    check = formation.merge(prices, on=["date", "code"], suffixes=("_formation", "_full"), how="left")
    if not np.isclose(check.close_formation, check.close_full, atol=1e-12, rtol=1e-10).all():
        raise ValueError("formation close must match the full month-end price panel")
    cal = pd.DataFrame({"date": dates, "next_month_end": pd.Series(dates).shift(-1)})
    attached = attach_forward_returns(prior, cal, prices, formation)
    ranked = assign_deciles(attached)
    audit = ranked.groupby(["date", "decile"], as_index=False).agg(
        formed=("code", "size"), price_available=("has_next_price", "sum"),
        universe_exit_with_price=("universe_exit_with_price", "sum"))
    audit["missing_endpoint"] = audit.formed-audit.price_available
    return ranked, audit


def calculate(ranked, nw_lags=3):
    if ranked.empty or ranked.ret_fwd_1m.isna().any() or not np.isfinite(ranked.ret_fwd_1m).all():
        raise ValueError("unresolved endpoint: baseline results withheld; reconcile missing and terminal returns")
    monthly, spread = calc_decile_monthly_returns(ranked)
    summary = calc_decile_summary(monthly, spread, nw_lags=nw_lags)
    return monthly, spread, summary


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--formation", type=Path, required=True)
    cli.add_argument("--prices", type=Path, required=True)
    cli.add_argument("--calendar", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--nw-lags", type=int, default=3)
    args = cli.parse_args()
    if args.nw_lags < 0:
        cli.error("--nw-lags must be nonnegative")
    ranked, audit = prepare(pd.read_csv(args.formation, dtype={"code": str}),
                            pd.read_csv(args.prices, dtype={"code": str}),
                            pd.read_csv(args.calendar)["date"])
    args.out.mkdir(parents=True, exist_ok=False)
    audit.to_csv(args.out / "coverage.csv", index=False)
    monthly, spread, summary = calculate(ranked, args.nw_lags)
    for name, table in [("decile_monthly", monthly), ("spread_monthly", spread), ("summary", summary)]:
        table.to_csv(args.out / (name+".csv"), index=False)


if __name__ == "__main__":
    main()
