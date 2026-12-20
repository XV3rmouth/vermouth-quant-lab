from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from data import apply_universe_filters
from decile import assign_deciles, calc_decile_monthly_returns, calc_decile_summary
from utils import winsorize_by_date


DEFAULT_SCENARIOS = [
    {
        "scenario_name": "base",
        "min_price": None,
        "microcap_exclude_pct": None,
        "preferred_filter_mode": "none",
        "winsorize_ret": False,
    },
    {
        "scenario_name": "winsor_only",
        "min_price": None,
        "microcap_exclude_pct": None,
        "preferred_filter_mode": "none",
        "winsorize_ret": True,
    },
    {
        "scenario_name": "microcap_ex_1pct",
        "min_price": None,
        "microcap_exclude_pct": 0.01,
        "preferred_filter_mode": "none",
        "winsorize_ret": True,
    },
    {
        "scenario_name": "microcap_ex_3pct",
        "min_price": None,
        "microcap_exclude_pct": 0.03,
        "preferred_filter_mode": "none",
        "winsorize_ret": True,
    },
    {
        "scenario_name": "microcap_ex_5pct",
        "min_price": None,
        "microcap_exclude_pct": 0.05,
        "preferred_filter_mode": "none",
        "winsorize_ret": True,
    },
    {
        "scenario_name": "price_ge_1000",
        "min_price": 1000,
        "microcap_exclude_pct": None,
        "preferred_filter_mode": "none",
        "winsorize_ret": True,
    },
    {
        "scenario_name": "price_ge_2000",
        "min_price": 2000,
        "microcap_exclude_pct": None,
        "preferred_filter_mode": "none",
        "winsorize_ret": True,
    },
    {
        "scenario_name": "microcap3_price1000",
        "min_price": 1000,
        "microcap_exclude_pct": 0.03,
        "preferred_filter_mode": "none",
        "winsorize_ret": True,
    },
    {
        "scenario_name": "preferred_name_heuristic",
        "min_price": None,
        "microcap_exclude_pct": None,
        "preferred_filter_mode": "name_heuristic",
        "winsorize_ret": True,
    },
    {
        "scenario_name": "preferred_name_heuristic_microcap3",
        "min_price": None,
        "microcap_exclude_pct": 0.03,
        "preferred_filter_mode": "name_heuristic",
        "winsorize_ret": True,
    },
]


def scenario_stats(df: pd.DataFrame, scenario_name: str) -> pd.DataFrame:
    codes_per_month = df.groupby("date")["code"].nunique() if len(df) else pd.Series(dtype=float)
    return pd.DataFrame(
        [{
            "scenario": scenario_name,
            "rows": len(df),
            "months": df["date"].nunique() if len(df) else 0,
            "codes": df["code"].nunique() if len(df) else 0,
            "avg_codes_per_month": codes_per_month.mean() if len(codes_per_month) else np.nan,
            "true_missing_next_price_rate": (
                df["true_missing_next_price"].mean() if len(df) else np.nan
            ),
            "universe_exit_with_price_rate": (
                df["universe_exit_with_price"].mean() if len(df) else np.nan
            ),
        }]
    )


def run_robustness(
    base_panel: pd.DataFrame,
    *,
    winsor_lower: float,
    winsor_upper: float,
    nw_lags: int,
    output_path: Path,
    scenarios: list[dict] | None = None,
) -> dict[str, pd.DataFrame]:
    scenarios = scenarios or DEFAULT_SCENARIOS

    summary_list = []
    stats_list = []
    monthly_list = []
    spread_list = []

    for i, sc in enumerate(scenarios, start=1):
        print(f"[ROBUSTNESS] {i}/{len(scenarios)} {sc['scenario_name']}")

        filtered = apply_universe_filters(
            base_panel,
            min_price=sc["min_price"],
            microcap_exclude_pct=sc["microcap_exclude_pct"],
            preferred_filter_mode=sc["preferred_filter_mode"],
        )

        decile_panel = assign_deciles(filtered)
        working = decile_panel.copy()

        if sc["winsorize_ret"]:
            working = winsorize_by_date(
                working,
                ["ret_fwd_1m"],
                winsor_lower,
                winsor_upper,
            )

        monthly, spread = calc_decile_monthly_returns(working)
        summary = calc_decile_summary(
            monthly,
            spread,
            nw_lags=nw_lags,
            label=sc["scenario_name"],
        )
        stats = scenario_stats(decile_panel, sc["scenario_name"])

        monthly["scenario"] = sc["scenario_name"]
        spread["scenario"] = sc["scenario_name"]

        summary_list.append(summary)
        stats_list.append(stats)
        monthly_list.append(monthly)
        spread_list.append(spread)

    summary_all = pd.concat(summary_list, ignore_index=True)
    scenario_stats_all = pd.concat(stats_list, ignore_index=True)
    monthly_all = pd.concat(monthly_list, ignore_index=True)
    spread_all = pd.concat(spread_list, ignore_index=True)

    smb_compare = summary_all.loc[summary_all["portfolio"] == "SMB"].copy()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        scenario_stats_all.to_excel(writer, sheet_name="scenario_stats", index=False)
        summary_all.to_excel(writer, sheet_name="summary_all", index=False)
        smb_compare.to_excel(writer, sheet_name="smb_compare", index=False)
        monthly_all.to_excel(writer, sheet_name="monthly_all", index=False)
        spread_all.to_excel(writer, sheet_name="spread_all", index=False)

    return {
        "scenario_stats": scenario_stats_all,
        "summary": summary_all,
        "smb_compare": smb_compare,
        "monthly": monthly_all,
        "spread": spread_all,
    }
