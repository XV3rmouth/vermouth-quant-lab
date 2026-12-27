[한국어](README.md) | **English**

# Numerical Methods and Optimization in Finance

Manfred Gilli, Dietmar Maringer, and Enrico Schumann, *Numerical Methods and Optimization in Finance*, Academic Press, 2011. Chapter 4: Finite difference methods.

These independent Python exercises implement mathematical methods discussed in the book. They compare numerical approximations of differential equations and option prices with analytical solutions to illustrate approximation error.

## Exercises

- **Explicit Euler method:** Solve the differential equation y′ = −y/x numerically and compare the approximation with the exact solution y(x) = x₀y₀/x.
- **Backward-Euler finite difference method:** Approximate the price of a European put option and compare it with the Black–Scholes formula.

The option exercise uses a uniform grid of underlying asset prices. It works backward from the payoff at maturity to the present, using the discounted strike at an underlying price of zero and an approximate value of zero at the upper grid boundary. Each step solves a sparse linear system. Accuracy depends on the grid size, time step, upper grid boundary, and model assumptions.

## Running the exercises

The directory contains the [exercise script](finite_difference.py) and [unit tests](test_finite_difference.py). Run these commands from this directory.

```sh
python -m pip install -r requirements.txt
python finite_difference.py
python -m unittest -v test_finite_difference
```

The original textbook code is not redistributed, and all numerical parameters are illustrative. The exercises do not assess the fair value of actual options or investment performance.

[Back to Textbook Studies](../README.en.md)
