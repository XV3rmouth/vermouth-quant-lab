[한국어](README.md) | **English**

# Textbook Studies

Implementations written independently from mathematical methods in textbooks, or adaptations of examples whose redistribution terms have been checked. The collection publishes implemented topics and changes rather than attempting to cover every chapter.

| Book | Published scope |
| --- | --- |
| [Machine Learning for Asset Managers](Machine_Learning_for_Asset_Managers/README.en.md) | Covariance, information-based distance, clustering, labels, feature importance, portfolio construction and multiple testing (seven notebooks) |
| [Hands-On Machine Learning, second edition](Hands_On_Machine_Learning_2nd_Edition/README.en.md) | Offline regression and classification workflows (two notebooks) |
| [Numerical Methods and Optimization in Finance](Numerical_Methods_and_Optimization_in_Finance/README.en.md) | Independent differential-equation and finite-difference exercises |

Original book code and explanatory text with unclear redistribution rights or provenance are not redistributed.

## Running the notebooks

Install the dependencies in this directory in a Python 3.12 environment.

```sh
python -m pip install -r requirements.txt
python verify_notebooks.py --syntax-only
python verify_numerical_core.py
python verify_notebooks.py
```

These two notebook collections use generated data or bundled scikit-learn examples without downloads. All nine notebooks passed full sequential execution and actual Jupyter kernel execution in a clean Python environment. See the [verification scope](VERIFICATION.md) for the environment and execution evidence. Saved outputs have been cleared.

[Back to Academic Implementations](../README.en.md)
