"""Selected numerical routines for market concentration and representativeness.

These functions operate only on caller-prepared authorized inputs.
They do not reconstruct a historical universe, repair vendor prices, or
establish statistical significance. See REPRODUCTION.md.
"""
from itertools import combinations
from math import factorial

import numpy as np
import pandas as pd

YEAR = 252
PLAYERS = ("weight", "vol_samsung", "vol_hynix", "vol_rest", "correlation")
FLAT = 1e-6

def set_top(weight, top, target):
    """Move the top group to a target weight and keep relative weights inside both groups."""
    weight = weight / weight.sum()
    out = weight.copy()
    out[top] *= target / weight[top].sum()
    out[~top] *= (1 - target) / weight[~top].sum()
    return out


def top_two(cap):
    mask = np.zeros(len(cap), bool)
    mask[np.argsort(-cap, kind="stable")[:2]] = True
    return mask


def gap(weight, returns):
    """Index, equal-weight mean, median and log gap of one common sample."""
    index, middle = weight / weight.sum() @ returns, np.median(returns)
    spread = np.subtract(*np.percentile(np.log1p(np.maximum(returns, -.9999)), [75, 25]))
    log = np.log1p(index) - np.log1p(middle)
    return {"n": len(returns), "index": index, "equal": returns.mean(), "median": middle, "gap": log, "scaled": log / spread}

def weighted_gap_statistics(weight, returns):
    index, middle = weight @ returns, np.median(returns)
    log = np.log1p(np.clip(returns, -.9999, None))
    spread = np.subtract(*np.percentile(log, [75, 25]))
    gap = np.log1p(index) - np.log1p(middle)
    return {"n": len(returns), "index": index, "median": middle, "equal": returns.mean(), "gap": gap,
            "spread": spread, "scaled": gap / spread, "beat_index": (returns > index).mean()}

def compare_earnings_and_prices(table):
    """Earnings change over starting value beside price return for one set of companies."""
    change = (table.after - table.before) / table.cap
    weight = table.cap / table.cap.sum()
    up = table.after > table.before
    rose, fell = table.price > FLAT, table.price < -FLAT
    return {"companies": len(table), "earnings_up": int(up.sum()), "earnings_up_share": up.mean(), "unchanged": int((table.after == table.before).sum()),
            "change_median": change.median(), "change_q25": change.quantile(.25), "change_q75": change.quantile(.75),
            "change_weighted": (table.after.sum() - table.before.sum()) / table.cap.sum(),
            "price_median": table.price.median(), "price_equal": table.price.mean(), "price_weighted": float(weight @ table.price),
            **{f"{a}_{b}": int((x & y).sum()) for a, x in (("up", up), ("down", ~up)) for b, y in (("rose", rose), ("flat", ~rose & ~fell), ("fell", fell))},
            "gross_increase": (table.after - table.before)[up].sum(), "gross_decrease": (table.after - table.before)[~up].sum(), "price_median_earnings_up": table.price[up].median(),
            "price_median_earnings_down": table.price[~up].median(), "total_before": table.before.sum(), "total_after": table.after.sum()}

def shapley(value, count):
    """Shapley values of value(set of switched players)."""
    out = np.zeros(count)
    for player in range(count):
        others = [i for i in range(count) if i != player]
        for size in range(count):
            scale = factorial(size) * factorial(count - size - 1) / factorial(count)
            out[player] += scale * sum(value({*s, player}) - value(set(s)) for s in combinations(others, size))
    return out


def moments(returns):
    cov = np.cov(returns, rowvar=False) * YEAR
    vol = np.sqrt(np.diag(cov))
    return vol, cov / np.outer(vol, vol)


def variance(weight, vol, corr):
    risk = weight * vol
    return risk @ corr @ risk


def size_split(first, second):
    """Five-player split of the variance change; each state is (weights, vols, correlation)."""
    def value(on):
        vol = np.array([(second if i + 1 in on else first)[1][i] for i in range(3)])
        return variance((second if 0 in on else first)[0], vol, (second if 4 in on else first)[2])

    start, end = value(set()), value(set(range(5)))
    parts = shapley(value, 5) / (end - start)
    orders = (value({0}) - start) / (end - start), (end - value({1, 2, 3, 4})) / (end - start)
    return {"start": start, "end": end, **dict(zip(PLAYERS, parts)), "weight_first": orders[0], "weight_last": orders[1],
            "fixed_weight_end": value({1, 2, 3, 4})}


def risk_share(weight, vol, corr):
    risk = weight * vol
    return risk * (corr @ risk) / (risk @ corr @ risk)


def share_split(first, second, members):
    def value(on):
        a, b = (second if 0 in on else first), (second if 1 in on else first)
        return risk_share(a[0], b[1], b[2])[members].sum()

    start, end = value(set()), value({0, 1})
    return {"start": start, "end": end, "weight": shapley(value, 2)[0] / (end - start),
            "weight_first": (value({0}) - start) / (end - start), "weight_last": (end - value({1})) / (end - start)}

def average_corr(corr):
    n = len(corr)
    return (corr.sum() - n) / (n * (n - 1))


def exposures(returns, factor):
    f = factor - factor.mean()
    x = returns - returns.mean(axis=0)
    beta = f @ x / (f @ f)
    return beta, x - np.outer(f, beta), f @ f / (len(f) - 1)


def structure(before, after, factor_before, factor_after):
    """Exposure shift, leftover common movement and the fixed-exposure prediction for one window."""
    old, _, _ = exposures(before, factor_before)
    new, left, spread = exposures(after, factor_after)
    actual = np.corrcoef(after, rowvar=False)
    own = left.var(axis=0, ddof=2)
    total = np.sqrt(old ** 2 * spread + own)
    predicted = np.outer(old, old) * spread / np.outer(total, total)
    np.fill_diagonal(predicted, 1)
    values, vectors = np.linalg.eigh(actual)
    lead, pairs = vectors[:, -1], np.triu_indices(len(actual), 1)
    return {"S1": 1 - np.corrcoef(old, new)[0, 1], "S2": np.linalg.eigvalsh(np.corrcoef(left, rowvar=False))[-1] / len(actual),
            "average_corr": average_corr(actual), "pc1": values[-1] / len(actual), "predicted_corr": average_corr(predicted),
            "pair_fit": np.corrcoef(actual[pairs], predicted[pairs])[0, 1], "participation": 1 / (len(lead) * (lead ** 4).sum()),
            "factor_vol": np.sqrt(spread * YEAR), "own_vol": np.sqrt(np.median(own) * YEAR)}

def leading(scores, count=1):
    """Leading eigenvalue shares and directions of the residual correlation matrix."""
    values, u = np.linalg.eigh(scores @ scores.T / len(scores))
    order = np.argsort(values)[::-1][:count]
    vectors = scores.T @ u[:, order]
    return values[order] / scores.shape[1], vectors / np.linalg.norm(vectors, axis=0)


def explained(before, after):
    """Share of later residual variance along the past leading direction."""
    direction = leading(before)[1][:, 0]
    return ((after @ direction) ** 2).mean() / after.shape[1]

def scores(returns, clip=None):
    """Standardized residual scores; a firm that never moves scores zero."""
    _, left, _ = exposures(returns, returns.mean(axis=1))
    spread = left.std(axis=0)
    out = np.divide(left, spread, out=np.zeros_like(left), where=spread > 1e-10)
    if clip is None:
        return out
    out = np.clip(out, -clip, clip)
    out = out - out.mean(axis=0)
    spread = out.std(axis=0)
    return np.divide(out, spread, out=np.zeros_like(out), where=spread > 1e-10)
