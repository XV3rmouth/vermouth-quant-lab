"""Illustrate how return, differential Sharpe and drawdown encode different quantities."""

from math import isfinite, log1p


def differential_sharpe(ret, first_moment, second_moment):
    if any(not isfinite(v) for v in (ret, first_moment, second_moment)):
        raise ValueError("Moments and return must be finite")
    variance = second_moment - first_moment ** 2
    if variance <= 1e-12:
        raise ValueError("Use a positive, nondegenerate prior variance")
    delta_first = ret - first_moment
    delta_second = ret ** 2 - second_moment
    return (second_moment * delta_first - 0.5 * first_moment * delta_second) / variance ** 1.5


def path_summary(returns):
    if not returns or any(not isfinite(r) or r <= -1 for r in returns):
        raise ValueError("Expected finite returns greater than -1")
    wealth = peak = 1.0
    max_drawdown = 0.0
    total_log = 0.0
    for ret in returns:
        wealth *= 1 + ret
        peak = max(peak, wealth)
        max_drawdown = max(max_drawdown, 1 - wealth / peak)
        total_log += log1p(ret)
    return total_log, max_drawdown


if __name__ == "__main__":
    for label, returns in (("smooth", (0.0, 0.0)), ("dip", (-0.2, 0.25))):
        total_log, drawdown = path_summary(returns)
        print(f"{label}: log growth {total_log:.6f}; max drawdown {drawdown:.6f}")
    for ret in (0.02, -0.02):
        print(f"Return {ret:+.2f}; differential Sharpe {differential_sharpe(ret, 0, 0.0004):.6f}")
