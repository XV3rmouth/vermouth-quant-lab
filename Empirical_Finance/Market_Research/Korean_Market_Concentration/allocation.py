"""Daily close-to-close index calculations."""
import numpy as np
import pandas as pd

TARGETS = ("005930", "000660")
WINDOWS = (60, 252)


def allocation(snapshot, method="CW", excluded=(), cap=None):
    selected = snapshot.loc[~snapshot.index.isin(excluded)]
    if selected.empty:
        raise ValueError("empty allocation universe")
    if method == "CW":
        basis = selected.market_cap
    elif method == "ES":
        basis = selected.close
    elif method == "EW":
        basis = pd.Series(1.0, index=selected.index)
    elif method == "firm_EW":
        basis = 1 / selected.groupby("firm").firm.transform("size")
    else:
        raise ValueError(f"unknown weighting method: {method}")
    if not np.isfinite(basis).all() or basis.le(0).any():
        raise ValueError(f"{method} requires positive finite allocation inputs")
    weights = basis / basis.sum()
    if cap is not None:
        if not 0 < cap < 1:
            raise ValueError("invalid cap")
        targets = weights.index.isin(TARGETS)
        excess = (weights.loc[targets] - cap).clip(lower=0).sum()
        if excess > 0:
            recipients = weights.loc[~targets]
            if recipients.empty:
                raise ValueError("cap requires eligible redistribution recipients")
            weights.loc[targets] = weights.loc[targets].clip(upper=cap)
            weights.loc[~targets] = recipients + excess * recipients / recipients.sum()
    return weights


def simulate(snapshots, days, eligible, *, method="CW", frequency="daily",
             excluded=(), cap=None, return_col="price_return"):
    """Use prior-close membership and weights. Terminal proceeds stay in cash."""
    held = pd.Series(dtype=float)
    cash = 1.0
    daily, positions = [], []
    for i, day in enumerate(days[1:], 1):
        prev = days[i - 1]
        reset = i == 1 or frequency == "daily" or (day.year, day.month) != (prev.year, prev.month)
        turnover = 0.0
        if reset:
            previous = snapshots[prev]
            target = allocation(previous.loc[eligible(previous)], method, excluded, cap)
            delta = target.subtract(held, fill_value=0)
            turnover = (delta.abs().sum() + abs(cash)) / 2
            held, cash = target, 0.0

        # Realized returns may include delisted securities outside today's universe.
        today = snapshots[day].reindex(held.index)
        returns = today[return_col]
        if not np.isfinite(returns).all() or returns.lt(-1).any() or today.terminal.isna().any():
            raise ValueError(f"missing or invalid held return or terminal status on {day.date()}")
        contribution = held * returns
        realized = contribution.sum()
        if realized <= -1:
            raise ValueError(f"portfolio exhausted on {day.date()}")
        positions.append(pd.DataFrame({
            "date": day, "security": held.index, "weight": held.values,
            "contribution": contribution.values,
        }))
        grown = held * (1 + returns) / (1 + realized)
        terminal = today.terminal.eq(True)
        forced_turnover = grown.loc[terminal].sum()
        cash = cash / (1 + realized) + forced_turnover
        held = grown.loc[~terminal & grown.gt(0)]
        daily.append((day, realized, turnover, forced_turnover, cash, reset))
    result = pd.DataFrame(daily, columns=[
        "date", "return", "rebalance_turnover", "forced_turnover", "closing_cash", "reset",
    ]).set_index("date")
    return result, pd.concat(positions, ignore_index=True)


def rolling_pair(asset, benchmark, window):
    frame = pd.concat({"asset": asset, "benchmark": benchmark}, axis=1)
    aligned = frame.where(frame.notna().all(axis=1), np.nan)
    a, b = aligned.asset, aligned.benchmark
    return pd.DataFrame({
        "correlation": a.rolling(window).corr(b),
        "beta": a.rolling(window).cov(b) / b.rolling(window).var().where(lambda x: x > 0),
    })


def pair(asset, benchmark, rf=None):
    aligned = pd.concat({"asset": asset, "benchmark": benchmark}, axis=1).dropna()
    a, b = aligned.asset, aligned.benchmark
    variance = b.var()
    beta = a.cov(b) / variance if len(aligned) >= 2 and variance > 0 else np.nan
    alpha = np.nan
    if rf is not None and len(aligned) >= 2:
        excess = aligned.sub(rf.reindex(aligned.index), axis=0)
        variance = excess.benchmark.var()
        if variance > 0:
            beta = excess.asset.cov(excess.benchmark) / variance
            alpha = 252 * (excess.asset.mean() - beta * excess.benchmark.mean())
    return {"n": len(aligned), "start": aligned.index.min(), "end": aligned.index.max(),
            "correlation": a.corr(b) if len(a) >= 2 and a.std() > 0 and b.std() > 0 else np.nan,
            "beta": beta, "annual_alpha": alpha}
