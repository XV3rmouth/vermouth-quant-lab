[한국어](README.md) | **English**

# Numerical Methods and Optimization in Finance

Manfred Gilli, Dietmar Maringer, and Enrico Schumann, *Numerical Methods and Optimization in Finance*, first edition (Academic Press, 2011). Chapter 4: Finite difference methods.

These study materials revisit selected calculations from the book's MATLAB examples and mathematical methods in Python. Numerical approximations of a differential equation and a European put option are compared with their analytical solutions.

## Original files and Python study exercises

[Book (Elsevier)](https://www.sciencedirect.com/science/book/9780123756626) · [Authors' book website](https://enricoschumann.net/NMOF.htm) · [Official first-edition example repository](https://gitlab.com/NMOF/NMOF1-Code) · [Original chapter 4 MATLAB files](https://gitlab.com/NMOF/NMOF1-Code/-/tree/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M)

| Learning topic | Related original files by the authors | Python study exercise |
| --- | --- | --- |
| Explicit Euler method | [ODE1a.m](https://gitlab.com/NMOF/NMOF1-Code/-/blob/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M/ODE1a.m) | [finite_difference.py](finite_difference.py) |
| Finite differences for a European put and comparison with an analytical price | [FDM1DEuPut.m](https://gitlab.com/NMOF/NMOF1-Code/-/blob/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M/FDM1DEuPut.m), [GridU1D.m](https://gitlab.com/NMOF/NMOF1-Code/-/blob/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M/GridU1D.m), [BSput.m](https://gitlab.com/NMOF/NMOF1-Code/-/blob/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M/BSput.m) | [finite_difference.py](finite_difference.py) |

## Scope of revisions

- **Euler method:** The explicit Euler approximation of the differential equation y′ = −y/x is implemented with NumPy and compared with the exact solution y(x) = x₀y₀/x.
- **Put option:** The Python exercise focuses on the backward-Euler case of the original, more general finite difference example. It uses a uniform underlying-price grid, the payoff at maturity, the discounted strike at an underlying price of zero, and an approximate value of zero at the upper boundary. It works backward from maturity to the present with SciPy's sparse linear-system solver and compares the result with the analytical Black–Scholes price.
- [Unit tests](test_finite_difference.py) allow readers to check aspects of numerical accuracy.

This is not a line-by-line translation of the original MATLAB files and does not implement all of the original numerical-method choices. Accuracy depends on the grid, time step, upper boundary, and model assumptions.

## Running the exercises

Run these commands from the book's directory.

```sh
python -m pip install -r requirements.txt
python finite_difference.py
python -m unittest -v test_finite_difference
```

## Attribution and scope

The mathematical methods and original MATLAB examples are credited to Gilli, Maringer, and Schumann's book and the official repository linked above. The study material is a Python study reimplementation of those methods. Original files are linked rather than redistributed. All numerical parameters are illustrative; the exercises do not assess the fair value of actual options or investment performance.

No explicit adaptation or redistribution license was identified in the official first-edition [referenced revision](https://gitlab.com/NMOF/NMOF1-Code/-/tree/f63934ead29ea58cf46b836474f6effa57739b81), its README or the linked MATLAB files. Public availability for download does not itself grant redistribution rights. The Python exercise independently implements standard numerical and Black–Scholes mathematical methods; it is not a translation or redistribution of the official code and does not claim separate permission to reuse that code.

[Back to Textbook Studies](../README.en.md)
