# Notebook verification

The revised notebook collection was checked locally using Python 3.12.16, NumPy 2.3.5 and pandas 3.0.1. Verification results:

| Check | Result |
| --- | --- |
| Python compilation and cleared output checks | 9 of 9 notebooks passed |
| Selected numerical functions using the available NumPy and pandas environment | 7 checks passed |
| Full notebook execution with the listed dependencies | Pending |

The seven numerical checks cover spectral density, eigendecomposition and covariance conversion, covariance denoising and detoning, minimum-variance allocation, histogram binning validation, nested covariance aggregation and a two-draw independent-normal maximum benchmark. Run:

```sh
python verify_notebooks.py --syntax-only
python verify_numerical_core.py
python verify_notebooks.py
```

The last command executes every notebook in a separate Python process, including its assertion cells. SciPy, scikit-learn and Matplotlib were unavailable in the local review environment, and a dependency installation attempt did not succeed. The selected numerical checks therefore do not establish full execution or equivalence to the recorded environment in `requirements.txt`. Earlier execution outputs recorded in the study archive do not verify these revised versions.

Examples use offline, generated or package-bundled data. They do not reproduce the textbooks' original results or establish empirical financial performance.
