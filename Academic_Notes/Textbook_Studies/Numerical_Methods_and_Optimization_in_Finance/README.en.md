[한국어](README.md) | **English**

# Numerical Methods and Optimization in Finance

**Source:** Manfred Gilli, Dietmar Maringer and Enrico Schumann, *Numerical Methods and Optimization in Finance*, Academic Press, 2011. Chapter 4: Finite difference methods.

The original private study archive contains chapter notes and independently reconstructed MATLAB examples. This public folder contains a separate Python educational implementation based on the underlying mathematical method, not copied textbook listings.

## Exercises

- Explicit Euler approximation for the differential equation y′ = −y/x, with exact solution y(x) = x₀y₀/x.
- A backward-Euler finite-difference approximation for a European put, compared with the Black–Scholes formula.

The latter uses a uniform grid, payoff at expiry, discounted strike at zero underlying price and zero at the truncated upper boundary. The sparse linear system advances in time-to-expiry. Accuracy depends on grid size, time step, truncation and model assumptions.

```sh
python -m pip install -r requirements.txt
python finite_difference.py
python -m unittest -v test_finite_difference
```

All numerical parameters are illustrative; this is a numerical methods exercise, not a valuation recommendation.

[Back to Textbook Studies](../README.en.md)
