from __future__ import annotations

import numpy as np
import pandas as pd


def return_statistics(returns, *, periods_per_year=252, risk_free_per_period=0.0):
    if not np.isfinite(periods_per_year) or periods_per_year < 1 or not np.isfinite(risk_free_per_period):
        raise ValueError('invalid annualization or risk-free rate')
    if returns.empty or returns.columns.has_duplicates or returns.index.has_duplicates or returns.index.hasnans or not returns.index.is_monotonic_increasing:
        raise ValueError('nonempty returns with unique assets and sorted unique observations required')
    records = []
    for code in returns:
        values = returns[code].dropna().astype(float)
        if not len(values) or not np.isfinite(values).all() or values.lt(-1).any():
            raise ValueError('finite decimal simple returns, at least -1, required')
        growth = (1 + values).cumprod()
        peak = growth.cummax().clip(lower=1)
        sd = values.std(ddof=1)
        records.append({'asset': code, 'observations': len(values), 'annual_arithmetic_return': values.mean() * periods_per_year, 'annual_geometric_return': growth.iloc[-1] ** (periods_per_year / len(values)) - 1, 'annual_volatility': sd * np.sqrt(periods_per_year), 'sharpe': (values.mean() - risk_free_per_period) / sd * np.sqrt(periods_per_year) if sd > 0 else np.nan, 'max_drawdown': (growth / peak - 1).min()})
    return pd.DataFrame(records).set_index('asset')
