[한국어](README.md) | **English**

# Textbook Studies

Implementations of mathematical concepts and methods from textbooks in finance, statistics, and machine learning. The collection includes independent exercises and examples updated for current software environments under licenses that permit redistribution.

| Book | Learning topics | Format |
| --- | --- | --- |
| [Machine Learning for Asset Managers](Machine_Learning_for_Asset_Managers/README.en.md) | Correlation and covariance structure, information-based distance, clustering, financial labels, feature importance, portfolio allocation, and multiple testing | Seven notebooks |
| [Hands-On Machine Learning, second edition](Hands_On_Machine_Learning_2nd_Edition/README.en.md) | Data preparation, model fitting, and evaluation for regression and classification | Two notebooks |
| [Numerical Methods and Optimization in Finance](Numerical_Methods_and_Optimization_in_Finance/README.en.md) | Numerical methods for differential equations and finite differences | Python script |

## Running the examples

**Jupyter notebooks (first two books)**

Install the shared dependencies from this directory in a Python 3.12 environment.

```sh
python -m pip install -r requirements.txt
python verify_notebooks.py --syntax-only
python verify_numerical_core.py
python verify_notebooks.py
```

The final command executes the code cells of all nine notebooks in separate Python processes, in order. To work through the notebooks interactively, open them using Jupyter or a compatible editor with a fresh kernel in the same Python environment and run the cells from top to bottom. After installing the dependencies, no external dataset downloads are needed.

**Python script (third book)**

Follow the instructions on the book's page to install its dependencies and run the implementation and its tests from that directory.

## Verification scope

All nine notebooks passed full sequential execution and actual Jupyter kernel execution using the specified dependencies on Ubuntu. Windows compatibility has not been verified separately. See the [verification record](VERIFICATION.md) for the environment, tests, and execution evidence.

Saved notebook outputs have been cleared. The examples are not intended to reproduce the textbooks' numerical results or establish empirical findings about financial markets.

[Back to Academic Implementations](../README.en.md)
