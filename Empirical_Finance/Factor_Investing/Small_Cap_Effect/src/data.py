from __future__ import annotations

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from config import AnalysisConfig, DBConfig
from utils import preferred_share_mask


def build_engine(db: DBConfig):
    url = URL.create(
        drivername="mysql+pymysql",
        username=db.user,
        password=db.password,
        host=db.host,
        port=db.port,
        database=db.database,
        query={"charset": db.charset},
    )
    return create_engine(url, future=True)


def load_month_end_calendar(engine, cfg: AnalysisConfig) -> pd.DataFrame:
    sql = text(
        """
        SELECT month_end_trading_date
        FROM v_month_end_trading_date
        WHERE month_end_trading_date BETWEEN :start_date AND :end_date
        ORDER BY month_end_trading_date
        """
    )
    with engine.connect() as conn:
        cal = pd.read_sql(
            sql,
            conn,
            params={"start_date": cfg.start_date, "end_date": cfg.end_date},
        )

    cal["date"] = pd.to_datetime(cal["month_end_trading_date"])
    cal = cal[["date"]].drop_duplicates().sort_values("date").reset_index(drop=True)
    cal["next_month_end"] = cal["date"].shift(-1)
    return cal


def load_formation_panel(engine, cfg: AnalysisConfig) -> pd.DataFrame:
    """Eligible non-financial universe at each month-end.

    This determines membership at formation date t.
    It is intentionally separated from the full price panel used to obtain
    t+1 prices.
    """
    sql = text(
        """
        SELECT
            p.date,
            p.code,
            p.name_kr,
            p.close,
            p.market_cap,
            p.trading_value,
            p.volume,
            p.listed_shares
        FROM stock_price_trading p
        INNER JOIN v_month_end_trading_date m
            ON p.date = m.month_end_trading_date
        INNER JOIN v_stock_non_financial u
            ON p.date = u.date
           AND p.code = u.code
        WHERE p.date BETWEEN :start_date AND :end_date
          AND p.close IS NOT NULL
          AND p.market_cap IS NOT NULL
          AND p.close > 0
          AND p.market_cap > 0
        ORDER BY p.code, p.date
        """
    )
    with engine.connect() as conn:
        df = pd.read_sql(
            sql,
            conn,
            params={"start_date": cfg.start_date, "end_date": cfg.end_date},
        )

    df["date"] = pd.to_datetime(df["date"])
    df["code"] = df["code"].astype(str).str.zfill(6)
    df["name_kr"] = df["name_kr"].astype(str)

    numeric_cols = [
        "close",
        "market_cap",
        "trading_value",
        "volume",
        "listed_shares",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["date", "code", "close", "market_cap"]).copy()
    return df.sort_values(["code", "date"]).reset_index(drop=True)


def load_full_month_end_prices(engine, cfg: AnalysisConfig) -> pd.DataFrame:
    """All available month-end prices, independent of research-universe membership.

    The original scripts looked up next-month prices inside the already
    filtered universe. This could incorrectly treat a universe exit as a
    missing price. This loader fixes that problem.
    """
    sql = text(
        """
        SELECT
            p.date,
            p.code,
            p.close
        FROM stock_price_trading p
        INNER JOIN v_month_end_trading_date m
            ON p.date = m.month_end_trading_date
        WHERE p.date BETWEEN :start_date AND :end_date
          AND p.close IS NOT NULL
          AND p.close > 0
        ORDER BY p.code, p.date
        """
    )
    with engine.connect() as conn:
        df = pd.read_sql(
            sql,
            conn,
            params={"start_date": cfg.start_date, "end_date": cfg.end_date},
        )

    df["date"] = pd.to_datetime(df["date"])
    df["code"] = df["code"].astype(str).str.zfill(6)
    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    return df.dropna(subset=["date", "code", "close"]).drop_duplicates(
        ["date", "code"], keep="last"
    ).sort_values(["code", "date"]).reset_index(drop=True)


def load_indicator_panel(engine, cfg: AnalysisConfig) -> pd.DataFrame:
    sql = text(
        """
        SELECT
            i.date,
            i.code,
            i.name_kr,
            i.per,
            i.pbr,
            i.dividend_yield
        FROM stock_indicator i
        INNER JOIN v_month_end_trading_date m
            ON i.date = m.month_end_trading_date
        WHERE i.date BETWEEN :start_date AND :end_date
        ORDER BY i.code, i.date
        """
    )
    with engine.connect() as conn:
        df = pd.read_sql(
            sql,
            conn,
            params={"start_date": cfg.start_date, "end_date": cfg.end_date},
        )

    df["date"] = pd.to_datetime(df["date"])
    df["code"] = df["code"].astype(str).str.zfill(6)
    for col in ["per", "pbr", "dividend_yield"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.sort_values(["code", "date"]).reset_index(drop=True)


def apply_universe_filters(
    df: pd.DataFrame,
    *,
    min_market_cap: float | None = None,
    min_price: float | None = None,
    microcap_exclude_pct: float | None = None,
    preferred_filter_mode: str = "none",
) -> pd.DataFrame:
    """Apply filters at formation date t only."""
    out = df.copy()

    if min_market_cap is not None:
        out = out.loc[out["market_cap"] >= min_market_cap].copy()

    if min_price is not None:
        out = out.loc[out["close"] >= min_price].copy()

    if preferred_filter_mode == "name_heuristic":
        out = out.loc[~preferred_share_mask(out["name_kr"])].copy()

    if microcap_exclude_pct is not None and microcap_exclude_pct > 0:
        parts: list[pd.DataFrame] = []
        for _, g in out.groupby("date", sort=False):
            cutoff = g["market_cap"].quantile(microcap_exclude_pct)
            parts.append(g.loc[g["market_cap"] > cutoff].copy())
        out = pd.concat(parts, axis=0, ignore_index=True) if parts else out.iloc[0:0].copy()

    return out.sort_values(["date", "code"]).reset_index(drop=True)


from forward_returns import attach_forward_returns


def build_controls(
    panel: pd.DataFrame,
    indicator_df: pd.DataFrame,
) -> pd.DataFrame:
    """Build controls on the unfiltered eligible formation history."""
    df = panel.copy().sort_values(["code", "date"]).reset_index(drop=True)

    df["log_mcap"] = np.log(df["market_cap"])
    df["log_trading_value"] = np.where(
        df["trading_value"].notna() & (df["trading_value"] >= 0),
        np.log1p(df["trading_value"]),
        np.nan,
    )
    df["turnover"] = np.where(
        df["listed_shares"].notna()
        & (df["listed_shares"] > 0)
        & df["volume"].notna(),
        df["volume"] / df["listed_shares"],
        np.nan,
    )

    gclose = df.groupby("code")["close"]
    df["ret_1m_lag"] = gclose.shift(0) / gclose.shift(1) - 1.0
    df["mom_6_1"] = gclose.shift(1) / gclose.shift(6) - 1.0
    df["mom_12_1"] = gclose.shift(1) / gclose.shift(12) - 1.0

    monthly_ret = gclose.pct_change()
    df["vol_3m"] = (
        monthly_ret.groupby(df["code"])
        .rolling(3, min_periods=3)
        .std()
        .reset_index(level=0, drop=True)
    )

    ind = indicator_df.copy()
    ind["inv_pbr"] = np.where(
        ind["pbr"].notna() & (ind["pbr"] > 0),
        1.0 / ind["pbr"],
        np.nan,
    )

    merge_cols = ["date", "code", "pbr", "inv_pbr", "dividend_yield"]
    out = df.merge(ind[merge_cols], on=["date", "code"], how="left")
    return out.sort_values(["date", "code"]).reset_index(drop=True)
