"""Select a toy policy on validation returns before evaluating the next block."""

from math import isfinite, prod
from statistics import mean, stdev


def _check(returns):
    if not returns or any(not isfinite(x) or x <= -1 for x in returns):
        raise ValueError("Expected finite simple returns greater than -1")


def validation_score(returns):
    _check(returns)
    if len(returns) < 2:
        raise ValueError("Need at least two validation observations")
    volatility = stdev(returns)
    if volatility <= 0:
        raise ValueError("Validation volatility must be positive")
    return mean(returns) / volatility


def choose(validation):
    if not validation:
        raise ValueError("No candidate policies")
    return min(validation, key=lambda name: (-validation_score(validation[name]), name))


def evaluate_selected(name, forward):
    returns = forward[name]
    _check(returns)
    return prod(1 + ret for ret in returns) - 1


if __name__ == "__main__":
    validation = {"A": (0.01, 0.02, 0.03), "B": (-0.02, 0.04, 0.01)}
    forward = {"A": (0.03, -0.04), "B": (0.10, 0.08)}
    selected = choose(validation)
    print(f"Selected on validation: {selected}")
    print(f"Next-block cumulative return: {evaluate_selected(selected, forward):.6f}")
