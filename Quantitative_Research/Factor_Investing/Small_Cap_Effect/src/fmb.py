from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from data import apply_universe_filters
from utils import (
    newey_west_mean_tstat,
    naive_mean_tstat,
    ols_fit,
    standardize_by_date,
    winsorize_by_date,
)


def run_monthly_fmb(
    df: pd.DataFrame,
    *,
    spec_name: str,
    x_cols: list[str],
    min_obs_per_month: int,
    nw_lags: int,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    monthly_rows: list[dict] = []
    z_cols = [f"z_{c}" for c in x_cols]

    for dt, g in df.groupby("date", sort=True):
        g = g.dropna(subset=["ret_fwd_1m"] + z_cols).copy()
        n = len(g)
        k = 1 + len(z_cols)

        if n < max(min_obs_per_month, k + 5):
            continue

        y = g["ret_fwd_1m"].to_numpy(dtype=float)
        x = np.column_stack(
            [np.ones(n)] + [g[c].to_numpy(dtype=float) for c in z_cols]
        )

        beta, se, r2 = ols_fit(y, x)

        row = {
            "spec": spec_name,
            "date": dt,
            "n_obs": n,
            "alpha": beta[0],
            "alpha_se_cs": se[0],
            "alpha_t_cs": beta[0] / se[0] if np.isfinite(se[0]) and se[0] > 0 else np.nan,
            "r2_cs": r2,
        }

        for i, col in enumerate(x_cols, start=1):
            row[f"beta_{col}"] = beta[i]
            row[f"se_{col}_cs"] = se[i]
            row[f"t_{col}_cs"] = (
                beta[i] / se[i]
                if np.isfinite(se[i]) and se[i] > 0
                else np.nan
            )

        monthly_rows.append(row)

    monthly = pd.DataFrame(monthly_rows)
    if monthly.empty:
        return monthly, pd.DataFrame([{"spec": spec_name, "months": 0}])

    summary = {
        "spec": spec_name,
        "months": int(monthly["date"].nunique()),
        "avg_n_obs": monthly["n_obs"].mean(),
        "avg_r2_cs": monthly["r2_cs"].mean(),
    }

    alpha = monthly["alpha"]
    summary["alpha_mean"] = alpha.mean()
    summary["alpha_std"] = alpha.std(ddof=1)
    summary["alpha_tstat_naive"] = naive_mean_tstat(alpha)
    summary["alpha_tstat_nw"] = newey_west_mean_tstat(alpha, nw_lags)

    for col in x_cols:
        s = monthly[f"beta_{col}"]
        summary[f"{col}_mean"] = s.mean()
        summary[f"{col}_std"] = s.std(ddof=1)
        summary[f"{col}_tstat_naive"] = naive_mean_tstat(s)
        summary[f"{col}_tstat_nw"] = newey_west_mean_tstat(s, nw_lags)
        summary[f"{col}_pos_share"] = (s > 0).mean()
        summary[f"{col}_neg_share"] = (s < 0).mean()

    return monthly, pd.DataFrame([summary])


def prepare_fmb_working(
    df: pd.DataFrame,
    *,
    x_cols: list[str],
    winsor_lower: float,
    winsor_upper: float,
) -> pd.DataFrame:
    need = ["ret_fwd_1m"] + x_cols
    working = df.dropna(subset=need).copy()
    working = winsorize_by_date(
        working,
        ["ret_fwd_1m"] + x_cols,
        winsor_lower,
        winsor_upper,
    )
    return standardize_by_date(working, x_cols)


BASIC_FMB_SCENARIOS = [
    ("winsor_only", None, None, "none"),
    ("microcap_ex_3pct", None, 0.03, "none"),
    ("price_ge_1000", 1000, None, "none"),
    ("price_ge_2000", 2000, None, "none"),
    ("preferred_name_heuristic", None, None, "name_heuristic"),
]


def run_basic_fmb(
    base_panel: pd.DataFrame,
    *,
    winsor_lower: float,
    winsor_upper: float,
    min_obs_per_month: int,
    nw_lags: int,
    output_path: Path,
) -> dict[str, pd.DataFrame]:
    monthly_list = []
    summary_list = []
    stats_list = []

    for scenario_name, min_price, microcap_pct, pref_mode in BASIC_FMB_SCENARIOS:
        filtered = apply_universe_filters(
            base_panel,
            min_price=min_price,
            microcap_exclude_pct=microcap_pct,
            preferred_filter_mode=pref_mode,
        )

        working = prepare_fmb_working(
            filtered,
            x_cols=["log_mcap"],
            winsor_lower=winsor_lower,
            winsor_upper=winsor_upper,
        )

        monthly, summary = run_monthly_fmb(
            working,
            spec_name=scenario_name,
            x_cols=["log_mcap"],
            min_obs_per_month=min_obs_per_month,
            nw_lags=nw_lags,
        )

        if not monthly.empty:
            monthly["scenario"] = scenario_name
        summary["scenario"] = scenario_name

        stats_list.append(
            pd.DataFrame(
                [{
                    "scenario": scenario_name,
                    "rows": len(filtered),
                    "months": filtered["date"].nunique(),
                    "codes": filtered["code"].nunique(),
                    "true_missing_next_price_rate": filtered["true_missing_next_price"].mean(),
                    "universe_exit_with_price_rate": filtered["universe_exit_with_price"].mean(),
                }]
            )
        )
        monthly_list.append(monthly)
        summary_list.append(summary)

    monthly_all = pd.concat(monthly_list, ignore_index=True)
    summary_all = pd.concat(summary_list, ignore_index=True)
    scenario_stats = pd.concat(stats_list, ignore_index=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        scenario_stats.to_excel(writer, sheet_name="scenario_stats", index=False)
        summary_all.to_excel(writer, sheet_name="fmb_summary", index=False)
        monthly_all.to_excel(writer, sheet_name="fmb_monthly", index=False)

    return {
        "scenario_stats": scenario_stats,
        "summary": summary_all,
        "monthly": monthly_all,
    }


CONTROLLED_SPECS = [
    ("size_only", ["log_mcap"]),
    ("size_value", ["log_mcap", "inv_pbr"]),
    ("size_value_mom_liq", ["log_mcap", "inv_pbr", "mom_12_1", "log_trading_value"]),
    (
        "full",
        [
            "log_mcap",
            "inv_pbr",
            "mom_12_1",
            "log_trading_value",
            "ret_1m_lag",
            "vol_3m",
        ],
    ),
]


def run_controlled_fmb(
    control_panel: pd.DataFrame,
    *,
    microcap_exclude_pct: float,
    min_price: float | None,
    preferred_filter_mode: str,
    winsor_lower: float,
    winsor_upper: float,
    min_obs_per_month: int,
    nw_lags: int,
    output_path: Path,
) -> dict[str, pd.DataFrame]:
    filtered = apply_universe_filters(
        control_panel,
        min_price=min_price,
        microcap_exclude_pct=microcap_exclude_pct,
        preferred_filter_mode=preferred_filter_mode,
    )

    monthly_list = []
    summary_list = []

    for spec_name, x_cols in CONTROLLED_SPECS:
        working = prepare_fmb_working(
            filtered,
            x_cols=x_cols,
            winsor_lower=winsor_lower,
            winsor_upper=winsor_upper,
        )
        monthly, summary = run_monthly_fmb(
            working,
            spec_name=spec_name,
            x_cols=x_cols,
            min_obs_per_month=min_obs_per_month,
            nw_lags=nw_lags,
        )
        monthly_list.append(monthly)
        summary_list.append(summary)

    monthly_all = pd.concat(monthly_list, ignore_index=True)
    summary_all = pd.concat(summary_list, ignore_index=True)

    dataset_stats = pd.DataFrame(
        [{
            "rows": len(filtered),
            "months": filtered["date"].nunique(),
            "codes": filtered["code"].nunique(),
            "avg_codes_per_month": filtered.groupby("date")["code"].nunique().mean(),
            "true_missing_next_price_rate": filtered["true_missing_next_price"].mean(),
            "universe_exit_with_price_rate": filtered["universe_exit_with_price"].mean(),
            "pbr_nonnull_share": filtered["pbr"].notna().mean(),
            "mom_12_1_nonnull_share": filtered["mom_12_1"].notna().mean(),
            "log_trading_value_nonnull_share": filtered["log_trading_value"].notna().mean(),
            "ret_1m_lag_nonnull_share": filtered["ret_1m_lag"].notna().mean(),
            "vol_3m_nonnull_share": filtered["vol_3m"].notna().mean(),
        }]
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        dataset_stats.to_excel(writer, sheet_name="dataset_stats", index=False)
        summary_all.to_excel(writer, sheet_name="fmb_summary", index=False)
        monthly_all.to_excel(writer, sheet_name="fmb_monthly", index=False)
        filtered.to_excel(writer, sheet_name="panel", index=False)

    return {
        "dataset_stats": dataset_stats,
        "summary": summary_all,
        "monthly": monthly_all,
    }
