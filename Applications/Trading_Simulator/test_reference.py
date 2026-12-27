"""Compare every output including warm-up with pandas on synthetic observations."""

import json
import subprocess

import numpy as np
import pandas as pd

data = json.loads(subprocess.check_output(["node", "test.js", "study"]))
df = pd.DataFrame(data["bars"])
c, h, l, v = (df[k] for k in "chlv")


def ema(series, n, wilder=False):
    x = series.dropna().astype(float)
    x.iloc[n - 1] = x.iloc[:n].mean()
    return (
        x.iloc[n - 1 :]
        .ewm(alpha=1 / n if wilder else 2 / (n + 1), adjust=False)
        .mean()
        .reindex(c.index)
    )


def w(x):
    return ema(x, 14, True)


def check(key, *series):
    np.testing.assert_allclose(
        np.array(data["values"][key], dtype=float),
        np.array(series),
        equal_nan=True,
        atol=1e-8,
        err_msg=key,
    )


mid = c.rolling(20).mean()
std = c.rolling(20).std(ddof=0)
check("SMA", c.rolling(5).mean())
check("EMA", ema(c, 12))
check("Bollinger", mid, mid - 2 * std, mid + 2 * std)
check("Z-Score", (c - mid) / std)
check("RSI", 100 * w(c.diff().clip(lower=0)) / w(c.diff().abs()))
line = ema(c, 12) - ema(c, 26)
signal = ema(line, 9)
check("MACD", line, signal, line - signal)
low = l.rolling(14).min()
k = (100 * (c - low) / (h.rolling(14).max() - low)).rolling(3).mean()
check("Stochastic", k, k.rolling(3).mean())
tr = np.maximum(h, c.shift()) - np.minimum(l, c.shift())
check("ATR", w(tr))
up, down = h.diff(), -l.diff()
plus = w(up.where(up > down, 0).clip(lower=0).iloc[1:])
minus = w(down.where(down > up, 0).clip(lower=0).iloc[1:])
check("ADX", w(100 * (plus - minus).abs() / (plus + minus)))
check("Volume", v)
check("Volume MA", v.rolling(5).mean())
check("OBV", (np.sign(c.diff().fillna(0)) * v).cumsum())
price = (h + l + c) / 3
flow = price * v * np.sign(price.diff())
check("MFI", 100 * flow.clip(lower=0).rolling(14).sum() / flow.abs().rolling(14).sum())
print("13 pandas comparisons passed")
