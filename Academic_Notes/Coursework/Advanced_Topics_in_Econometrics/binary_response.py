"""Independent demonstration using entirely synthetic binary observations."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, log_ndtr, ndtr


def fit_binary(x, y, model):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.ndim != 2 or y.shape != (len(x),) or not np.isfinite(x).all() or set(y) != {0.0, 1.0}:
        raise ValueError("Expected a finite design matrix and both binary outcomes")
    if np.linalg.matrix_rank(x) != x.shape[1]:
        raise ValueError("Rank-deficient design")
    if model == "lpm":
        return np.linalg.lstsq(x, y, rcond=None)[0]
    if model not in ("logit", "probit"):
        raise ValueError("Unknown link")
    sign = 2 * y - 1

    def nll(beta):
        z = sign * (x @ beta)
        return float(np.logaddexp(0, -z).sum() if model == "logit" else -log_ndtr(z).sum())

    result = minimize(nll, np.zeros(x.shape[1]), method="BFGS", options={"gtol": 1e-5, "maxiter": 300})
    if not result.success or not np.isfinite(result.x).all():
        raise ValueError("Unconverged model; inspect separation and scaling")
    return result.x


def predict(x, beta, model):
    z = np.asarray(x) @ np.asarray(beta)
    if model == "lpm":
        return z
    if model == "logit":
        return expit(z)
    if model == "probit":
        return ndtr(z)
    raise ValueError("Unknown link")


def synthetic_sample():
    rng = np.random.default_rng(42)
    feature = rng.normal(size=500)
    design = np.column_stack((np.ones(len(feature)), feature))
    outcome = rng.binomial(1, expit(-0.3 + 1.2 * feature))
    return design, outcome


if __name__ == "__main__":
    x, y = synthetic_sample()
    grid = np.column_stack((np.ones(5), [-3, -1, 0, 1, 3]))
    for model in ("lpm", "logit", "probit"):
        beta = fit_binary(x, y, model)
        print(model, "coefficients:", beta.round(3), "predictions:", predict(grid, beta, model).round(3))
