"""Offline feature extraction from the price-based ML research prototype."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

FEATURES = ["mom21", "mom63", "mom126", "reversal5", "vol21", "ma21", "ma63",
            "range21", "dollarvolume21", "drawdown63"]


def daily_features(frame, sessions):
    required = ["date", "symbol", "open", "high", "low", "close", "volume"]
    if set(required)-set(frame):
        raise ValueError(f"expected columns: {required}")
    q=frame[required].copy()
    q["date"]=pd.to_datetime(q.date,errors="raise")
    cal=pd.DatetimeIndex(pd.to_datetime(sessions,errors="raise"))
    if (cal.hasnans or cal.has_duplicates or not cal.is_monotonic_increasing
            or not len(cal) or q.empty or q.symbol.isna().any() or q.date.isna().any()
            or q.duplicated(["date","symbol"]).any() or not q.date.isin(cal).all()):
        raise ValueError("invalid dates/security keys or input calendar")
    prices=["open","high","low","close"]
    q[prices+["volume"]]=q[prices+["volume"]].apply(pd.to_numeric,errors="raise")
    if (not np.isfinite(q[prices+["volume"]]).all().all() or q[prices].le(0).any().any()
            or q.volume.lt(0).any() or q.high.lt(q[["open","close","low"]].max(axis=1)).any()
            or q.low.gt(q[["open","close","high"]].min(axis=1)).any()):
        raise ValueError("invalid OHLCV rows")
    chunks=[]
    for symbol, observed in q.groupby("symbol",sort=True):
        d=observed.set_index("date").reindex(cal)
        d.index.name="date"
        c=d.close
        returns=c.pct_change(fill_method=None)
        if returns.abs().gt(.8).any():
            raise ValueError(f"unresolved price discontinuity in {symbol}; audit corporate actions")
        d["mom21"] = c.pct_change(21, fill_method=None)
        d["mom63"] = c.pct_change(63, fill_method=None)
        d["mom126"] = c.pct_change(126, fill_method=None)
        d["reversal5"] = c.pct_change(5, fill_method=None)
        d["vol21"] = returns.rolling(21).std()
        d["ma21"] = c / c.rolling(21).mean() - 1
        d["ma63"] = c / c.rolling(63).mean() - 1
        d["range21"] = ((d["high"] - d["low"]) / c).rolling(21).mean()
        d["dollarvolume21"] = np.log1p((c * d["volume"]).rolling(21).mean())
        d["drawdown63"] = c / c.rolling(63).max() - 1
        # A missing session invalidates the lookback, even if endpoints exist.
        complete=c.notna().rolling(127).sum().eq(127)
        d.loc[~complete, FEATURES]=np.nan
        d["symbol"]=symbol
        chunks.append(d.loc[d.close.notna(), ["symbol"]+FEATURES].reset_index())
    return pd.concat(chunks,ignore_index=True)


def monthly_signals(features, sessions):
    cal=pd.DatetimeIndex(pd.to_datetime(sessions,errors="raise"))
    # Caller supplies full calendar; the final month is not assumed complete.
    end=cal.to_series().groupby(cal.to_period("M")).last().iloc[:-1]
    out=features.loc[features.date.isin(end)].copy()
    out["features_complete"]=np.isfinite(out[FEATURES]).all(axis=1)
    return out.sort_values(["date","symbol"]).reset_index(drop=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prices",type=Path,required=True)
    p.add_argument("--calendar",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    calendar=pd.read_csv(a.calendar)["date"]
    signals=monthly_signals(daily_features(pd.read_csv(a.prices,dtype={"symbol":str}),calendar),calendar)
    a.out.mkdir(parents=True,exist_ok=False)
    signals.to_csv(a.out/"monthly_features.csv",index=False)


if __name__=="__main__":
    main()
