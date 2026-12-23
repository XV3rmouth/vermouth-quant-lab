"""Historical NCAV signal construction from authorized point-in-time files."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def get_latest_financial_snapshot_asof(fin_ready: pd.DataFrame, signal_date: pd.Timestamp) -> pd.DataFrame:
    snap = fin_ready[fin_ready["available_from"] <= signal_date].copy()
    if snap.empty:
        return snap
    return (
        snap.sort_values(["code", "fiscal_end_date", "available_from"])
        .drop_duplicates("code", keep="last")
        .reset_index(drop=True)
    )

def apply_weighting(selected: pd.DataFrame, mode: str, score_col: str) -> pd.DataFrame:
    out = selected.copy().reset_index(drop=True)
    if out.empty:
        out["selection_rank"] = pd.Series(dtype=int)
        out["target_weight"] = pd.Series(dtype=float)
        return out

    out["selection_rank"] = np.arange(1, len(out) + 1)
    if mode == "equal":
        weights = np.ones(len(out), dtype=float)
    elif mode == "rank":
        weights = 1.0 / out["selection_rank"].to_numpy(dtype=float)
    elif mode == "ncav_value":
        weights = pd.to_numeric(out[score_col], errors="coerce").clip(lower=0).fillna(0).to_numpy(dtype=float)
        if weights.sum() <= 0:
            weights = np.ones(len(out), dtype=float)
    else:
        raise ValueError(f"Unknown weighting mode: {mode}")
    out["target_weight"] = weights / weights.sum()
    return out

def build_targets(filings, market, *, min_ncav_ratio, top_n, positive_net_income, weighting_mode):
    if (not np.isfinite(min_ncav_ratio) or min_ncav_ratio < 0
            or not isinstance(top_n, int) or isinstance(top_n,bool) or top_n < 1
            or weighting_mode not in {"equal","rank","ncav_value"}):
        raise ValueError("invalid research parameters")
    cols=["code","fiscal_end_date","available_from","current_assets","total_liabilities","net_income"]
    fin=filings[cols].copy()
    px=market[["signal_date","code","market_cap"]].copy()
    for c in ("fiscal_end_date","available_from"):
        fin[c]=pd.to_datetime(fin[c],errors="raise")
    px["signal_date"]=pd.to_datetime(px.signal_date,errors="raise")
    fin[cols[3:]]=fin[cols[3:]].apply(pd.to_numeric,errors="raise")
    px["market_cap"]=pd.to_numeric(px.market_cap,errors="raise")
    if (fin.empty or px.empty or fin.isna().any().any() or px.isna().any().any()
            or fin.duplicated(cols[:3]).any() or px.duplicated(["signal_date","code"]).any()
            or not np.isfinite(fin[cols[3:]]).all().all()
            or not np.isfinite(px.market_cap).all() or px.market_cap.le(0).any()
            or fin[["current_assets","total_liabilities"]].lt(0).any().any()
            or fin.available_from.lt(fin.fiscal_end_date).any()):
        raise ValueError("ambiguous, invalid or missing PIT inputs")
    fin["ncav"]=fin.current_assets-fin.total_liabilities
    rows, audits=[],[]
    for date, universe in px.groupby("signal_date",sort=True):
        snapshot=get_latest_financial_snapshot_asof(fin,date)
        matched=universe.merge(snapshot,on="code",how="inner",validate="one_to_one")
        matched["ncav_ratio"]=matched.ncav/matched.market_cap
        eligible=matched.loc[matched.net_income.gt(0)] if positive_net_income else matched
        eligible=eligible.loc[eligible.ncav_ratio.ge(min_ncav_ratio)]
        selected=eligible.sort_values(["ncav_ratio","code"],ascending=[False,True]).head(top_n)
        selected=apply_weighting(selected,weighting_mode,"ncav_ratio")
        rows.append(selected)
        audits.append({"signal_date":date,"universe":len(universe),"filing_matched":len(matched),
                       "ratio_eligible":len(eligible),"selected":len(selected)})
    return pd.concat(rows,ignore_index=True),pd.DataFrame(audits)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--filings",type=Path,required=True)
    p.add_argument("--market",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--minimum-ratio",type=float,required=True)
    p.add_argument("--top-n",type=int,required=True)
    p.add_argument("--positive-net-income",action="store_true")
    p.add_argument("--weighting",choices=["equal","rank","ncav_value"],default="equal")
    args=p.parse_args()
    selected,audit=build_targets(pd.read_csv(args.filings,dtype={"code":str}),
                                 pd.read_csv(args.market,dtype={"code":str}),
                                 min_ncav_ratio=args.minimum_ratio,top_n=args.top_n,
                                 positive_net_income=args.positive_net_income,weighting_mode=args.weighting)
    args.out.mkdir(exist_ok=False,parents=True)
    selected.to_csv(args.out/"historical_targets.csv",index=False)
    audit.to_csv(args.out/"coverage.csv",index=False)


if __name__=="__main__":
    main()
