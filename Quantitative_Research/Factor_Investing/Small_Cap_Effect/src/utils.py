from __future__ import annotations

import math
from typing import Iterable

import numpy as np
import pandas as pd


PREFERRED_PATTERNS = [
    r"우$",
    r"우B$",
    r"우C$",
    r"\d+우$",
    r"\d+우B$",
    r"\d+우C$",
]


def preferred_share_mask(name: pd.Series) -> pd.Series:
    pattern = "(" + "|".join(PREFERRED_PATTERNS) + ")"
    return name.astype(str).str.contains(pattern, regex=True, na=False)


def winsorize_by_date(
    df: pd.DataFrame,
    cols: Iterable[str],
    lower: float,
    upper: float,
) -> pd.DataFrame:
    """Cross-sectionally winsorize columns within each formation date."""
    parts: list[pd.DataFrame] = []
    cols = list(cols)

    for _, g in df.groupby("date", sort=False):
        g = g.copy()
        for col in cols:
            x = g[col].dropna()
            if x.empty:
                continue
            lo = x.quantile(lower)
            hi = x.quantile(upper)
            g[col] = g[col].clip(lower=lo, upper=hi)
        parts.append(g)

    if not parts:
        return df.iloc[0:0].copy()
    return pd.concat(parts, axis=0, ignore_index=True)


def standardize_by_date(df: pd.DataFrame, cols: Iterable[str]) -> pd.DataFrame:
    """Create z_<column> using each month's cross-sectional mean/std."""
    parts: list[pd.DataFrame] = []
    cols = list(cols)

    for _, g in df.groupby("date", sort=False):
        g = g.copy()
        for col in cols:
            mu = g[col].mean()
            sd = g[col].std(ddof=0)
            zcol = f"z_{col}"
            if pd.isna(sd) or sd <= 0:
                g[zcol] = np.nan
            else:
                g[zcol] = (g[col] - mu) / sd
        parts.append(g)

    if not parts:
        return df.iloc[0:0].copy()
    return pd.concat(parts, axis=0, ignore_index=True)


def newey_west_mean_tstat(values: pd.Series, lags: int = 3) -> float:
    """Newey-West/HAC t-statistic for H0: E[x_t] = 0.

    Bartlett kernel is used. `lags` is configurable because the source
    scripts did not specify a Newey-West lag length.
    """
    x = pd.Series(values).dropna().to_numpy(dtype=float)
    t = len(x)
    if t < 2:
        return np.nan

    mu = x.mean()
    u = x - mu

    gamma0 = np.dot(u, u) / t
    long_run_var = gamma0

    max_lag = min(int(lags), t - 1)
    for lag in range(1, max_lag + 1):
        weight = 1.0 - lag / (max_lag + 1.0)
        gamma = np.dot(u[lag:], u[:-lag]) / t
        long_run_var += 2.0 * weight * gamma

    var_mean = long_run_var / t
    if not np.isfinite(var_mean) or var_mean <= 0:
        return np.nan
    return float(mu / math.sqrt(var_mean))


def naive_mean_tstat(values: pd.Series) -> float:
    x = pd.Series(values).dropna()
    if len(x) < 2:
        return np.nan
    sd = x.std(ddof=1)
    if pd.isna(sd) or sd <= 0:
        return np.nan
    return float(x.mean() / (sd / math.sqrt(len(x))))


def cumulative_return(values: pd.Series) -> float:
    x = pd.Series(values).dropna()
    if x.empty:
        return np.nan
    return float((1.0 + x).prod() - 1.0)


def ols_fit(y: np.ndarray, x: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    """OLS with intercept already included in X.

    Uses lstsq/pinv instead of inv(X'X), so a nearly singular design matrix
    does not crash the entire monthly Fama-MacBeth loop.
    """
    y = np.asarray(y, dtype=float)
    x = np.asarray(x, dtype=float)

    beta, *_ = np.linalg.lstsq(x, y, rcond=None)
    resid = y - x @ beta
    n, k = x.shape

    dof = n - k
    sigma2 = np.sum(resid ** 2) / dof if dof > 0 else np.nan
    xtx_inv = np.linalg.pinv(x.T @ x)

    if pd.notna(sigma2):
        se = np.sqrt(np.maximum(np.diag(xtx_inv) * sigma2, 0.0))
    else:
        se = np.full(k, np.nan)

    ss_tot = np.sum((y - y.mean()) ** 2)
    ss_res = np.sum(resid ** 2)
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else np.nan
    return beta, se, float(r2) if np.isfinite(r2) else np.nan
