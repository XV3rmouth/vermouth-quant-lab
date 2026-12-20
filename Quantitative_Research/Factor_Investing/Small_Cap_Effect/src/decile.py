from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from utils import cumulative_return, naive_mean_tstat, newey_west_mean_tstat


def assign_deciles(df: pd.DataFrame) -> pd.DataFrame:
    def one_month(g: pd.DataFrame) -> pd.DataFrame:
        g = g.sort_values(["market_cap", "code"]).copy()
        if len(g) < 10:
            g["decile"] = np.nan
            return g

        ranks = g["market_cap"].rank(method="first", pct=True)
        g["decile"] = np.ceil(ranks * 10).astype(int).clip(1, 10)
        return g

    parts = [one_month(g) for _, g in df.groupby("date", sort=False)]
    out = pd.concat(parts, axis=0, ignore_index=True) if parts else df.iloc[0:0].copy()
    out = out.dropna(subset=["decile"]).copy()
    out["decile"] = out["decile"].astype(int)
    return out


def calc_decile_monthly_returns(
    df: pd.DataFrame,
    ret_col: str = "ret_fwd_1m",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    p = df.loc[df[ret_col].notna()].copy()

    ew = (
        p.groupby(["date", "decile"], as_index=False)
        .agg(
            ret_ew=(ret_col, "mean"),
            ret_med=(ret_col, "median"),
            n_stocks=("code", "nunique"),
            avg_mcap=("market_cap", "mean"),
            med_mcap=("market_cap", "median"),
        )
        .sort_values(["date", "decile"])
        .reset_index(drop=True)
    )

    if p.empty:
        return ew, pd.DataFrame()

    vw = (
        p.groupby(["date", "decile"])
        .apply(
            lambda g: np.average(
                g[ret_col].to_numpy(dtype=float),
                weights=g["market_cap"].to_numpy(dtype=float),
            ),
            include_groups=False,
        )
        .rename("ret_vw")
        .reset_index()
    )

    monthly = ew.merge(vw, on=["date", "decile"], how="left")

    def wide(col: str, suffix: str) -> pd.DataFrame:
        w = monthly.pivot(index="date", columns="decile", values=col).reset_index()
        return w.rename(columns={d: f"D{d}_{suffix}" for d in range(1, 11)})

    spread = wide("ret_ew", "ew")
    spread = spread.merge(wide("ret_vw", "vw"), on="date", how="outer")
    spread = spread.merge(wide("ret_med", "med"), on="date", how="outer")

    for suffix in ["ew", "vw", "med"]:
        if f"D1_{suffix}" in spread.columns and f"D10_{suffix}" in spread.columns:
            spread[f"SMB_{suffix}"] = spread[f"D1_{suffix}"] - spread[f"D10_{suffix}"]

    return monthly, spread.sort_values("date").reset_index(drop=True)


def _stats(series: pd.Series, nw_lags: int) -> dict:
    s = series.dropna()
    return {
        "months": len(s),
        "mean": s.mean() if len(s) else np.nan,
        "std": s.std(ddof=1) if len(s) > 1 else np.nan,
        "tstat_naive": naive_mean_tstat(s),
        "tstat_nw": newey_west_mean_tstat(s, nw_lags),
        "cumret": cumulative_return(s),
    }


def calc_decile_summary(
    monthly: pd.DataFrame,
    spread: pd.DataFrame,
    *,
    nw_lags: int,
    label: str = "base",
) -> pd.DataFrame:
    rows: list[dict] = []

    for d in range(1, 11):
        for kind, col in [
            ("ew", "ret_ew"),
            ("vw", "ret_vw"),
            ("med", "ret_med"),
        ]:
            s = monthly.loc[monthly["decile"] == d, col]
            row = {"run_type": label, "portfolio": f"D{d}", "weighting": kind}
            row.update(_stats(s, nw_lags))
            rows.append(row)

    if not spread.empty:
        for kind in ["ew", "vw", "med"]:
            col = f"SMB_{kind}"
            if col not in spread.columns:
                continue
            row = {"run_type": label, "portfolio": "SMB", "weighting": kind}
            row.update(_stats(spread[col], nw_lags))
            rows.append(row)

    return pd.DataFrame(rows)


def calc_universe_stats(raw: pd.DataFrame, panel: pd.DataFrame) -> pd.DataFrame:
    codes_per_month = panel.groupby("date")["code"].nunique() if len(panel) else pd.Series(dtype=float)
    return pd.DataFrame(
        [{
            "raw_rows": len(raw),
            "panel_rows": len(panel),
            "months": panel["date"].nunique() if len(panel) else 0,
            "codes": panel["code"].nunique() if len(panel) else 0,
            "start_date": panel["date"].min() if len(panel) else pd.NaT,
            "end_date": panel["date"].max() if len(panel) else pd.NaT,
            "avg_codes_per_month": codes_per_month.mean() if len(codes_per_month) else np.nan,
            "true_missing_next_price_rate": (
                panel["true_missing_next_price"].mean()
                if "true_missing_next_price" in panel.columns and len(panel)
                else np.nan
            ),
            "universe_exit_with_price_rate": (
                panel["universe_exit_with_price"].mean()
                if "universe_exit_with_price" in panel.columns and len(panel)
                else np.nan
            ),
        }]
    )


def run_decile_analysis(
    panel: pd.DataFrame,
    raw_formation: pd.DataFrame,
    *,
    nw_lags: int,
    output_path: Path,
) -> dict[str, pd.DataFrame]:
    decile_panel = assign_deciles(panel)
    monthly, spread = calc_decile_monthly_returns(decile_panel)
    summary = calc_decile_summary(monthly, spread, nw_lags=nw_lags, label="base")
    universe_stats = calc_universe_stats(raw_formation, decile_panel)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        universe_stats.to_excel(writer, sheet_name="universe_stats", index=False)
        summary.to_excel(writer, sheet_name="summary", index=False)
        monthly.to_excel(writer, sheet_name="decile_monthly", index=False)
        spread.to_excel(writer, sheet_name="spread_monthly", index=False)
        decile_panel.to_excel(writer, sheet_name="panel", index=False)

    return {
        "panel": decile_panel,
        "monthly": monthly,
        "spread": spread,
        "summary": summary,
        "universe_stats": universe_stats,
    }
