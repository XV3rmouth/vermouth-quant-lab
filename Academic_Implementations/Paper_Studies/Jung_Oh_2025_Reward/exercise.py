"""Illustrate a static factor exposure and a trailing-window exposure."""

from math import isfinite
from statistics import mean


def exposure(factor, asset):
    if len(factor) != len(asset) or len(factor) < 2:
        raise ValueError("Require at least two aligned observations")
    if any(not isfinite(v) for v in (*factor, *asset)):
        raise ValueError("Observations must be finite")
    fbar, abar = mean(factor), mean(asset)
    denom = sum((f - fbar) ** 2 for f in factor)
    if denom <= 1e-14:
        raise ValueError("Factor variation is too small")
    return sum((f - fbar) * (a - abar) for f, a in zip(factor, asset)) / denom


def prior_window_exposure(factor, asset, decision_index, window):
    if len(factor) != len(asset) or not 2 <= window <= decision_index <= len(factor):
        raise ValueError("Require a complete window strictly before the decision")
    return exposure(factor[decision_index - window:decision_index],
                    asset[decision_index - window:decision_index])


if __name__ == "__main__":
    factor = (-0.02, 0.01, 0.03, -0.01, 0.02, 0.04)
    asset = tuple(2 * f for f in factor[:3]) + tuple(-f for f in factor[3:])
    initial = exposure(factor[:3], asset[:3])
    recent = prior_window_exposure(factor, asset, 6, 3)
    print(f"Initial exposure: {initial:.6f}; latest trailing exposure: {recent:.6f}")
