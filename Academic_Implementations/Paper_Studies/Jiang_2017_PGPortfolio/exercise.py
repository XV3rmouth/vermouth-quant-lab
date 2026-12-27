"""Illustrate weight drift and a simplified turnover-based cost."""

from math import isclose, isfinite


def _weights(values):
    if not values or any(not isfinite(w) or w < 0 for w in values):
        raise ValueError("Expected finite, nonnegative weights")
    if not isclose(sum(values), 1.0, abs_tol=1e-12):
        raise ValueError("Weights must sum to one")


def drift(weights, relatives):
    _weights(weights)
    if len(weights) != len(relatives) or any(
        not isfinite(x) or x <= 0 for x in relatives
    ):
        raise ValueError("Expected positive price relatives for every asset")
    gross = sum(w * x for w, x in zip(weights, relatives))
    return gross, tuple(w * x / gross for w, x in zip(weights, relatives))


def rebalance_cost(current, target, rate):
    _weights(current)
    _weights(target)
    if len(current) != len(target) or not isfinite(rate) or not 0 <= rate < 1:
        raise ValueError("Invalid dimensions or cost rate")
    turnover = 0.5 * sum(abs(a - b) for a, b in zip(current, target))
    return turnover, rate * turnover


if __name__ == "__main__":
    target = (0.2, 0.4, 0.4)
    gross, post = drift(target, (1, 1.25, 0.75))
    turnover, cost = rebalance_cost(post, target, 0.002)
    print(f"Gross factor: {gross:.6f}; drifted weights: {post}")
    print(f"Reallocation: {turnover:.6f}; illustrative cost fraction: {cost:.6f}")
