"""Compare two fixed allocation rules under identical feature perturbations."""

from math import exp, isfinite
from statistics import mean


def allocation(signal, slope):
    if not isfinite(signal) or not isfinite(slope) or slope < 0:
        raise ValueError("Invalid signal or slope")
    z = signal * slope
    if not isfinite(z):
        raise ValueError("Nonfinite score")
    if z >= 0:
        e = exp(-z)
        first = 1 / (1 + e)
    else:
        e = exp(z)
        first = e / (1 + e)
    return first, 1 - first


def mean_displacement(signal, disturbances, slope):
    if not disturbances:
        raise ValueError("Provide at least one perturbation")
    base = allocation(signal, slope)
    shifts = []
    for noise in disturbances:
        changed = allocation(signal + noise, slope)
        shifts.append(0.5 * sum(abs(a - b) for a, b in zip(base, changed)))
    return mean(shifts)


if __name__ == "__main__":
    disturbances = (-0.4, -0.2, 0.2, 0.4)
    for slope in (1.0, 5.0):
        print(f"Slope {slope:g}: displacement {mean_displacement(0, disturbances, slope):.6f}")
