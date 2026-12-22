from __future__ import annotations

import numpy as np
import pandas as pd

def attach_forward_returns(
    formation: pd.DataFrame,
    calendar: pd.DataFrame,
    full_prices: pd.DataFrame,
    eligible_panel: pd.DataFrame,
) -> pd.DataFrame:
    """Attach exact t+1 month-end return without using a filtered t+1 universe.

    Also records whether the security remains in the eligible non-financial
    universe at t+1, allowing diagnosis to separate:
      1) genuine missing next price
      2) research-universe exit with a valid next price
    """
    out = formation.merge(calendar, on="date", how="left")

    next_price = full_prices[["date", "code", "close"]].rename(
        columns={"date": "next_month_end", "close": "next_close"}
    )
    out = out.merge(next_price, on=["next_month_end", "code"], how="left")

    eligible_next = (
        eligible_panel[["date", "code"]]
        .drop_duplicates()
        .rename(columns={"date": "next_month_end"})
        .assign(has_next_eligible=1)
    )
    out = out.merge(eligible_next, on=["next_month_end", "code"], how="left")
    out["has_next_eligible"] = out["has_next_eligible"].fillna(0).astype(int)

    out["has_next_price"] = out["next_close"].notna().astype(int)
    out["ret_fwd_1m"] = out["next_close"] / out["close"] - 1.0
    out["log_mcap"] = np.log(out["market_cap"])

    out["true_missing_next_price"] = (
        (out["next_month_end"].notna()) & (out["has_next_price"] == 0)
    ).astype(int)
    out["universe_exit_with_price"] = (
        (out["has_next_price"] == 1) & (out["has_next_eligible"] == 0)
    ).astype(int)

    return out.sort_values(["date", "code"]).reset_index(drop=True)
