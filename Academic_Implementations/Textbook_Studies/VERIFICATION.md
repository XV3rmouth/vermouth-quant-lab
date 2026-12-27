# Notebook verification

## Executed environment

All nine revised notebooks passed in a clean GitHub Actions Ubuntu runner using the versions in `requirements.txt`.

| Component | Verified version |
| --- | --- |
| Python | 3.12.16 |
| NumPy | 2.3.5 |
| pandas | 2.2.3 |
| SciPy | 1.17.0 |
| scikit-learn | 1.8.0 |
| Matplotlib | 3.10.8 |
| nbformat | 5.11.1 |
| nbclient | 0.11.0 |
| ipykernel | 7.4.0 |

## Results

| Check | Result |
| --- | --- |
| Fresh dependency installation and dependency consistency | Passed |
| Python compilation and cleared-output checks | 9/9 notebooks passed |
| Selected numerical checks | 7/7 passed |
| Full execution in independent Python processes | 9/9 passed in two runs |
| Notebook schema validation and independent Jupyter kernel execution | 9/9 passed, all 57 code cells completed without cell errors |

The seven numerical checks cover spectral density, eigendecomposition and covariance conversion, covariance denoising and detoning, minimum-variance allocation, histogram binning validation, nested covariance aggregation and a two-draw independent-normal maximum benchmark.

Execution evidence:

- [Full notebook execution](https://github.com/XV3rmouth/vermouth-quant-lab/actions/runs/52076668558).
- [Repeated execution and actual Jupyter kernel validation](https://github.com/XV3rmouth/vermouth-quant-lab/actions/runs/52076868548).

The one-off verification branch had identical content to the notebook candidate, apart from the verification workflow itself. The tested content was unchanged when this verification record was updated. The workflow is not included in the main publication tree.

## Reproduce

From this directory in a Python 3.12 environment:

```sh
python -m pip install -r requirements.txt
python -m pip check
python verify_notebooks.py --syntax-only
python verify_numerical_core.py
python verify_notebooks.py
```

The last command executes every notebook in a separate Python process, including its assertion cells. To run the notebooks themselves in Jupyter, install a compatible Jupyter kernel and execute all cells from top to bottom in a fresh kernel. Saved outputs remain cleared in the repository.

## Scope

The verification establishes that the current educational examples execute with the recorded dependencies in the tested Ubuntu environment. It does not establish Windows or other environment compatibility, exact reproduction of textbook results, empirical financial performance, or live investment readiness. Examples use offline, generated or package-bundled data.
