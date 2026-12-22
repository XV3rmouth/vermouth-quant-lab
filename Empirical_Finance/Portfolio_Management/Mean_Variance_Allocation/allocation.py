from __future__ import annotations

import operator

import numpy as np
import pandas as pd
from scipy.optimize import minimize


def return_moments(returns, *, periods_per_year=252):
    if not np.isfinite(periods_per_year) or periods_per_year < 1 or returns.shape[0] < 3 or returns.shape[1] < 1 or returns.columns.has_duplicates or returns.index.has_duplicates or returns.index.hasnans:
        raise ValueError('at least three observations and unique assets required')
    values = returns.to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values < -1).any():
        raise ValueError('complete decimal simple returns required')
    numeric = pd.DataFrame(values, index=returns.index, columns=returns.columns)
    return numeric.mean() * periods_per_year, numeric.cov() * periods_per_year


def sampled_portfolios(returns, *, samples=20000, seed=42, risk_free=0.0, periods_per_year=252):
    try:
        samples = operator.index(samples)
    except TypeError as exc:
        raise ValueError('samples must be an integer') from exc
    if samples < 1 or not np.isfinite(risk_free):
        raise ValueError('invalid simulation settings')
    mean, cov = return_moments(returns, periods_per_year=periods_per_year)
    weights = np.random.default_rng(seed).dirichlet(np.ones(len(mean)), size=samples)
    expected = weights @ mean.to_numpy()
    volatility = np.sqrt(np.maximum(np.einsum('ij,jk,ik->i', weights, cov.to_numpy(), weights), 0))
    out = pd.DataFrame({'expected_return': expected, 'volatility': volatility})
    out['sharpe'] = np.divide(expected - risk_free, volatility, out=np.full(samples, np.nan), where=volatility > 0)
    return out.join(pd.DataFrame(weights, columns=['weight:' + str(c) for c in mean.index]))


def efficient_frontier(returns, *, points=25, lower=0.0, upper=1.0, periods_per_year=252):
    try:
        points = operator.index(points)
    except TypeError as exc:
        raise ValueError('points must be an integer') from exc
    mean, cov = return_moments(returns, periods_per_year=periods_per_year)
    n = len(mean)
    if points < 2 or not 0 <= lower <= upper <= 1 or n * lower > 1 or n * upper < 1:
        raise ValueError('infeasible bounds or invalid number of points')
    mu, sigma = mean.to_numpy(), cov.to_numpy()
    bounds = [(lower, upper)] * n
    budget = {'type': 'eq', 'fun': lambda w: w.sum() - 1}
    initial = np.full(n, 1 / n)
    def solve(objective, constraints, start=initial):
        result = minimize(objective, start, method='SLSQP', bounds=bounds, constraints=constraints, options={'ftol': 1e-12, 'maxiter': 2000})
        if not result.success or abs(result.x.sum() - 1) > 1e-7 or (result.x < lower - 1e-7).any() or (result.x > upper + 1e-7).any():
            raise RuntimeError(f'portfolio optimization failed: {result.message}')
        return result.x
    variance = lambda w: w @ sigma @ w
    minimum = solve(variance, [budget])
    maximum = solve(lambda w: -w @ mu, [budget])
    records = []
    for target in np.linspace(minimum @ mu, maximum @ mu, points):
        if np.ptp(mu) < 1e-12:
            weight = minimum
        else:
            weight = solve(variance, [budget, {'type': 'eq', 'fun': lambda w, target=target: w @ mu - target}], minimum)
        if abs(weight @ mu - target) > 1e-7:
            raise RuntimeError('target return constraint not satisfied')
        records.append({'expected_return': weight @ mu, 'volatility': np.sqrt(max(variance(weight), 0)), **{'weight:' + str(code): value for code, value in zip(mean.index, weight)}})
    return pd.DataFrame(records)


def rebalance_plan(current_values, target_weights, *, capital=None, band=0.0):
    if current_values.index.has_duplicates or target_weights.index.has_duplicates or set(current_values.index) != set(target_weights.index):
        raise ValueError('current and target assets must match uniquely, including cash')
    current = current_values.astype(float)
    target = target_weights.reindex(current.index).astype(float)
    if not np.isfinite(current).all() or not np.isfinite(target).all() or current.lt(0).any() or target.lt(0).any() or abs(target.sum() - 1) > 1e-8 or not np.isfinite(band) or band < 0:
        raise ValueError('invalid values, weights or band')
    value = current.sum() if capital is None else float(capital)
    if not np.isfinite(value) or value <= 0 or current.sum() <= 0:
        raise ValueError('positive current value and capital required')
    deviation = target - current / current.sum()
    trade = target * value - current
    if capital is None and deviation.abs().max() <= band:
        trade[:] = 0
    return pd.DataFrame({'current_value': current, 'target_weight': target, 'target_value': target * value, 'deviation': deviation, 'trade_value': trade})
