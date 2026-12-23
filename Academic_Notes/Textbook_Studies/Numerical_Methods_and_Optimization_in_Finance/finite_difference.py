"""Independent Python exercises for finite-difference study."""
from math import erf, exp, isfinite, log, sqrt

import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import factorized


def euler_inverse(x0, y0, end, steps):
    if not all(map(isfinite, (x0, y0, end))) or not 0 < x0 < end or not isinstance(steps, int) or steps < 1:
        raise ValueError("Invalid grid")
    grid = np.linspace(x0, end, steps + 1)
    dx = grid[1] - grid[0]
    y = np.empty_like(grid)
    y[0] = y0
    for i, x in enumerate(grid[:-1]):
        y[i + 1] = y[i] - dx * y[i] / x
    return grid, y, x0 * y0 / grid


def put_closed_form(spot, strike, rate, dividend, expiry, sigma):
    if not all(map(isfinite, (spot, strike, rate, dividend, expiry, sigma))) or min(spot, strike, expiry, sigma) <= 0:
        raise ValueError("Positive spot/strike/expiry/volatility required")
    d1 = (log(spot / strike) + (rate - dividend + sigma**2 / 2) * expiry) / (sigma * sqrt(expiry))
    d2 = d1 - sigma * sqrt(expiry)
    cdf = lambda z: (1 + erf(z / sqrt(2))) / 2
    return strike * exp(-rate * expiry) * cdf(-d2) - spot * exp(-dividend * expiry) * cdf(-d1)


def put_implicit(spot, strike, rate, dividend, expiry, sigma, *, ceiling, space_steps=200, time_steps=400):
    if not all(map(isfinite, (spot, strike, rate, dividend, expiry, sigma, ceiling))) or not (
        0 < spot < ceiling and 0 < strike < ceiling and expiry > 0 and sigma > 0
    ):
        raise ValueError("Invalid model or boundary")
    if not isinstance(space_steps, int) or not isinstance(time_steps, int) or space_steps < 3 or time_steps < 1:
        raise ValueError("Invalid steps")
    grid = np.linspace(0, ceiling, space_steps + 1)
    j = np.arange(1, space_steps)
    dt = expiry / time_steps
    lower = 0.5 * (sigma**2 * j**2 - (rate - dividend) * j)
    upper = 0.5 * (sigma**2 * j**2 + (rate - dividend) * j)
    center = -sigma**2 * j**2 - rate
    matrix = diags((-dt * lower[1:], 1 - dt * center, -dt * upper[:-1]),
                   offsets=(-1, 0, 1), format="csc")
    solve = factorized(matrix)
    prices = np.maximum(strike - grid, 0)
    for step in range(1, time_steps + 1):
        boundary = strike * exp(-rate * step * dt)
        rhs = prices[1:-1].copy()
        rhs[0] += dt * lower[0] * boundary
        prices[1:-1] = solve(rhs)
        prices[0], prices[-1] = boundary, 0
    return float(np.interp(spot, grid, prices))


if __name__ == "__main__":
    _, y, exact = euler_inverse(1, 1, 2, 20)
    print("Euler maximum absolute error:", max(abs(y - exact)))
    args = (100, 100, 0.03, 0.01, 1, 0.2)
    print("European put, implicit / closed form:", put_implicit(*args, ceiling=400), put_closed_form(*args))
