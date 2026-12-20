from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from decile import (
    calc_decile_monthly_returns,
    calc_decile_summary,
)
from utils import winsorize_by_date


def calc_missing_by_decile(panel: pd.DataFrame) -> pd.DataFrame:
    out = (
        panel.groupby(["date", "decile"], as_index=False)
        .agg(
            n_base=("code", "count"),
            n_next_price=("has_next_price", "sum"),
            n_next_eligible=("has_next_eligible", "sum"),
            n_true_missing=("true_missing_next_price", "sum"),
            n_universe_exit_with_price=("universe_exit_with_price", "sum"),
        )
        .sort_values(["date", "decile"])
        .reset_index(drop=True)
    )

    out["true_missing_rate"] = np.where(
        out["n_base"] > 0, out["n_true_missing"] / out["n_base"], np.nan
    )
    out["universe_exit_with_price_rate"] = np.where(
        out["n_base"] > 0,
        out["n_universe_exit_with_price"] / out["n_base"],
        np.nan,
    )
    return out


def calc_missing_summary(missing_monthly: pd.DataFrame) -> pd.DataFrame:
    return (
        missing_monthly.groupby("decile", as_index=False)
        .agg(
            months=("date", "nunique"),
            avg_n_base=("n_base", "mean"),
            avg_n_next_price=("n_next_price", "mean"),
            avg_true_missing_rate=("true_missing_rate", "mean"),
            max_true_missing_rate=("true_missing_rate", "max"),
            avg_universe_exit_with_price_rate=("universe_exit_with_price_rate", "mean"),
            max_universe_exit_with_price_rate=("universe_exit_with_price_rate", "max"),
        )
        .sort_values("decile")
        .reset_index(drop=True)
    )


def calc_extreme_summary(panel: pd.DataFrame) -> pd.DataFrame:
    p = panel.loc[panel["ret_fwd_1m"].notna()].copy()

    out = (
        p.groupby("decile", as_index=False)
        .agg(
            n_obs=("ret_fwd_1m", "size"),
            mean_ret=("ret_fwd_1m", "mean"),
            median_ret=("ret_fwd_1m", "median"),
            std_ret=("ret_fwd_1m", "std"),
        )
        .sort_values("decile")
        .reset_index(drop=True)
    )

    thresholds = [1.0, 2.0, 3.0, -0.5, -0.8]
    for th in thresholds:
        if th >= 0:
            s = (
                p.assign(flag=(p["ret_fwd_1m"] > th).astype(int))
                .groupby("decile")["flag"]
                .mean()
                .rename(f"share_ret_gt_{str(th).replace('.', '_')}")
                .reset_index()
            )
        else:
            s = (
                p.assign(flag=(p["ret_fwd_1m"] < th).astype(int))
                .groupby("decile")["flag"]
                .mean()
                .rename(f"share_ret_lt_{str(th).replace('-', 'm').replace('.', '_')}")
                .reset_index()
            )
        out = out.merge(s, on="decile", how="left")

    q = (
        p.groupby("decile")["ret_fwd_1m"]
        .quantile([0.01, 0.05, 0.50, 0.95, 0.99])
        .unstack()
        .reset_index()
        .rename(columns={0.01: "q01", 0.05: "q05", 0.50: "q50", 0.95: "q95", 0.99: "q99"})
    )
    return out.merge(q, on="decile", how="left")


def calc_d1_mean_median(panel: pd.DataFrame) -> pd.DataFrame:
    d1 = panel.loc[
        (panel["decile"] == 1) & panel["ret_fwd_1m"].notna()
    ].copy()

    out = (
        d1.groupby("date", as_index=False)
        .agg(
            n_obs=("ret_fwd_1m", "size"),
            mean_ret=("ret_fwd_1m", "mean"),
            median_ret=("ret_fwd_1m", "median"),
            q90=("ret_fwd_1m", lambda x: x.quantile(0.90)),
            q95=("ret_fwd_1m", lambda x: x.quantile(0.95)),
            max_ret=("ret_fwd_1m", "max"),
        )
        .sort_values("date")
        .reset_index(drop=True)
    )
    out["mean_minus_median"] = out["mean_ret"] - out["median_ret"]
    return out


def get_top_winners(panel: pd.DataFrame, top_n: int) -> pd.DataFrame:
    cols = [
        "date",
        "next_month_end",
        "code",
        "name_kr",
        "decile",
        "close",
        "next_close",
        "market_cap",
        "ret_fwd_1m",
    ]
    return (
        panel.loc[
            (panel["decile"] == 1) & panel["ret_fwd_1m"].notna(),
            cols,
        ]
        .sort_values(["ret_fwd_1m", "date", "code"], ascending=[False, True, True])
        .head(top_n)
        .reset_index(drop=True)
    )


def run_diagnosis(
    decile_panel: pd.DataFrame,
    *,
    winsor_lower: float,
    winsor_upper: float,
    nw_lags: int,
    top_n_winners: int,
    output_path: Path,
) -> dict[str, pd.DataFrame]:
    missing_monthly = calc_missing_by_decile(decile_panel)
    missing_summary = calc_missing_summary(missing_monthly)
    extreme_summary = calc_extreme_summary(decile_panel)
    d1_mean_median = calc_d1_mean_median(decile_panel)
    top_winners = get_top_winners(decile_panel, top_n_winners)

    raw_input = decile_panel.loc[decile_panel["ret_fwd_1m"].notna()].copy()
    monthly_raw, spread_raw = calc_decile_monthly_returns(raw_input)
    summary_raw = calc_decile_summary(
        monthly_raw, spread_raw, nw_lags=nw_lags, label="raw"
    )

    winsor_input = winsorize_by_date(
        raw_input.copy(),
        ["ret_fwd_1m"],
        winsor_lower,
        winsor_upper,
    )
    monthly_winsor, spread_winsor = calc_decile_monthly_returns(winsor_input)
    summary_winsor = calc_decile_summary(
        monthly_winsor,
        spread_winsor,
        nw_lags=nw_lags,
        label="winsor",
    )

    compare = pd.concat([summary_raw, summary_winsor], ignore_index=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        missing_summary.to_excel(writer, sheet_name="missing_summary", index=False)
        missing_monthly.to_excel(writer, sheet_name="missing_monthly", index=False)
        extreme_summary.to_excel(writer, sheet_name="extreme_summary", index=False)
        d1_mean_median.to_excel(writer, sheet_name="d1_mean_vs_median", index=False)
        top_winners.to_excel(writer, sheet_name="top_winners", index=False)
        compare.to_excel(writer, sheet_name="decile_compare", index=False)
        monthly_raw.to_excel(writer, sheet_name="monthly_raw", index=False)
        monthly_winsor.to_excel(writer, sheet_name="monthly_winsor", index=False)
        spread_raw.to_excel(writer, sheet_name="spread_raw", index=False)
        spread_winsor.to_excel(writer, sheet_name="spread_winsor", index=False)

    return {
        "missing_summary": missing_summary,
        "extreme_summary": extreme_summary,
        "d1_mean_median": d1_mean_median,
        "top_winners": top_winners,
        "decile_compare": compare,
    }
