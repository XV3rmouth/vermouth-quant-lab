[한국어](README.md) | **English**

# Textbook Studies

This collection contains study examples adapted or rewritten for a verified Python environment while working through textbooks on finance, statistics, and machine learning. The methods are credited to the original authors; this collection documents changes for software compatibility, study reimplementations, and execution checks.

Each book's page distinguishes the original publication and official examples, where available, from the study materials in this repository, and explains the scope of adaptations or independent implementations.

## Books and exercises

| Book | Learning topics | Study materials | Original source |
| --- | --- | --- | --- |
| [Machine Learning for Asset Managers](Machine_Learning_for_Asset_Managers/README.en.md) | Financial machine learning: correlation structure, clustering, labeling, feature importance, portfolio allocation, and multiple testing | Seven independently written Python notebooks (Ch. 2–8) | [Book](https://www.cambridge.org/core/elements/abs/machine-learning-for-asset-managers/6D9211305EA2E425D33A9F38D0AE3545) |
| [Hands-On Machine Learning, second edition](Hands_On_Machine_Learning_2nd_Edition/README.en.md) | Regression and classification: data preparation, model fitting, and evaluation | Two Python notebooks (Ch. 2–3) | [Author's official notebooks](https://github.com/ageron/handson-ml2) |
| [Numerical Methods and Optimization in Finance, first edition](Numerical_Methods_and_Optimization_in_Finance/README.en.md) | Numerical approximations of differential equations and option prices | Independent Python script (Ch. 4) | [Authors' official MATLAB examples](https://gitlab.com/NMOF/NMOF1-Code/-/tree/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M) |
| [Machine Learning with Python through Linear Algebra and Statistics](Machine_Learning_Through_Linear_Algebra_and_Statistics/README.en.md) | Supervised learning, ensembles, dimensionality reduction | 15 independently written Python notebooks (Ch. 8–10) | [Publisher's official examples](https://github.com/bjpublic/MachineLearning) |

The revised study materials are not identical to the original files or copies of entire textbooks. Adapted official source code follows the applicable license. Where original files are not redistributed, links direct readers to the book or material published by the authors.

## Original sources and licenses

- **Hands-On Machine Learning (second edition):** includes a copy of the official code's Apache 2.0 license and identifies the modifications. The original dataset used in Chapter 3 is credited with its CC BY 4.0 license.
- **Machine Learning for Asset Managers, Numerical Methods and Optimization in Finance, and Machine Learning with Python through Linear Algebra and Statistics:** original publications and official examples, where verified, are linked for reference; only independently written exercises are included. Permission to adapt or redistribute the original code is not claimed.

Each book's README identifies its sources and the scope of reuse. A license pertaining to one source does not automatically apply to the entire repository or to other textbook materials.

## Getting started

### Jupyter notebooks

The notebooks for the three books share a Python 3.12 environment. From this directory (`Academic_Implementations/Textbook_Studies`), install the dependencies:

```sh
python -m pip install -r requirements.txt
```

In Jupyter or a compatible editor, select a fresh kernel in the same Python environment, open the notebook of interest, and run its cells from top to bottom. No external dataset downloads are required after installation.

To run all notebooks and the numerical checks, use:

```sh
python verify_notebooks.py --syntax-only
python verify_numerical_core.py
python verify_notebooks.py
```

The last command runs each of the 24 notebooks sequentially in its own Python process.

### Numerical methods script

Numerical Methods and Optimization in Finance is covered by a Python script and unit tests rather than notebooks. Follow the [book-specific execution instructions](Numerical_Methods_and_Optimization_in_Finance/README.en.md).

## Verification scope

All 24 notebooks passed independent Python-process execution and actual Jupyter kernel execution (74 code cells) on Ubuntu with the specified dependencies. The seven analytical checks of the independent financial-ML exercises, the numerical methods script and its three unit tests also passed. Windows has not been verified separately. See the [verification record](VERIFICATION.md) for exact versions and execution evidence.

Saved notebook outputs have been cleared. Verification establishes that the examples execute and satisfy selected numerical checks; it does not establish replication of the books' numerical results or actual investment performance.

[Back to Academic Implementations](../README.en.md)
