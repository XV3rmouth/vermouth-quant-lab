# Notebook verification

## Current verification: independent exercises (2026-12-27)

The seven *Machine Learning for Asset Managers* notebooks are replaced with newly designed learning exercises; the other 17 notebooks and the numerical methods script and tests are unchanged. The replacement exercises use synthetic or exactly constructed probability-table data and do not adapt the former study code or the book's code snippets. The numerical core checker has been replaced to test the new examples. The same Python and package versions recorded below were installed on a clean Ubuntu GitHub Actions runner.

| Check | Result |
| --- | --- |
| Fresh dependency installation and dependency consistency | Passed |
| Compilation and cleared-output checks | 24/24 notebooks passed |
| Analytical numerical checks of the seven new exercises | 7/7 passed |
| Full independent Python process execution | 24/24 notebooks passed |
| Schema validation and actual independent Jupyter kernel execution | 24/24 passed, 74 code cells (21 new and 53 unchanged); no cell errors |
| Numerical methods script and unit tests | Script executed; 3/3 unit tests passed |

Execution evidence: [Complete regression and Jupyter validation](https://github.com/XV3rmouth/vermouth-quant-lab/actions/runs/52085376698).

A line-level provenance comparison covered all seven replacement notebooks. After whitespace normalization and excluding blank lines and comments, nine of the 271 new code lines matched either the preceding public version or corresponding private study notes; all nine were ordinary library imports. No non-import lines matched either version. This is limited evidence of a separate implementation, not a legal determination or a direct comparison with the copyrighted book's complete source. The current notebooks explicitly distinguish the new exercises from the book's specific implementations, including ONC, NCO and the original Sharpe-ratio experiment.

The one-off workflow was confined to a verification branch. The notebook and numerical checker content was identical to the publication candidate; documentation was updated after verification. The workflow is not included in main. The records below are historical and refer to earlier notebook revisions.

## Historical verification: initial nine notebooks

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

### Initial results

| Check | Result |
| --- | --- |
| Fresh dependency installation and dependency consistency | Passed |
| Python compilation and cleared-output checks | 9/9 notebooks passed |
| Selected numerical checks | 7/7 passed |
| Full execution in independent Python processes | 9/9 passed in two runs |
| Notebook schema validation and independent Jupyter kernel execution | 9/9 passed, all 57 code cells completed without cell errors |

The seven historical numerical checks covered spectral density, eigendecomposition and covariance conversion, covariance denoising and detoning, minimum-variance allocation, histogram binning validation, nested covariance aggregation and a two-draw independent-normal maximum benchmark.

Execution evidence:

- [Full notebook execution](https://github.com/XV3rmouth/vermouth-quant-lab/actions/runs/52076668558).
- [Repeated execution and actual Jupyter kernel validation](https://github.com/XV3rmouth/vermouth-quant-lab/actions/runs/52076868548).

The one-off verification branch had identical content to the notebook candidate, apart from the verification workflow itself. The tested content was unchanged when this verification record was updated. The workflow is not included in the main publication tree.

## Historical verification: addition of 15 independently written notebooks

The 15 exercises for *선형대수와 통계학으로 배우는 머신러닝 with 파이썬* (2021) use synthetic datasets and independently written code. The earlier nine notebooks were unchanged and included in the regression run. Verification used the same dependency versions listed above and a clean GitHub Actions Ubuntu runner.

| Check | Result |
| --- | --- |
| Fresh dependency installation and dependency consistency | Passed |
| Python compilation and cleared-output checks | 24/24 notebooks passed |
| Existing numerical core checks | 7/7 passed |
| Full execution in independent Python processes | 24/24 passed |
| Notebook schema validation and independent Jupyter kernel execution | 24/24 passed, 102 code cells (57 existing and 45 new), no cell errors |

Execution evidence: [Full regression and Jupyter validation](https://github.com/XV3rmouth/vermouth-quant-lab/actions/runs/52083116990).

The one-off workflow was present only on the verification branch. The notebook and verification-script content tested there was unchanged in that publication tree; documentation was updated to record the results. The official textbook examples and prior private revisions are not redistributed. The linked official repository revision was reviewed for attribution and redistribution notices; no explicit license was identified. The examples use training-only model selection and synthetic data, and do not establish replication of the textbook or investment performance.

## Reproduce

From this directory in a Python 3.12 environment:

```sh
python -m pip install -r requirements.txt
python -m pip check
python verify_notebooks.py --syntax-only
python verify_numerical_core.py
python verify_notebooks.py
```

The last command executes all 24 notebooks in separate Python processes, including their assertion cells. To run the notebooks themselves in Jupyter, install a compatible Jupyter kernel and execute all cells from top to bottom in a fresh kernel. Saved outputs remain cleared in the repository.

For the separate finite-difference script and unit tests, run the commands in [Numerical Methods and Optimization in Finance](Numerical_Methods_and_Optimization_in_Finance/README.en.md).

## Scope

The verification establishes that the current educational examples execute with the recorded dependencies in the tested Ubuntu environment. It does not establish Windows or other environment compatibility, exact reproduction of textbook results, empirical financial performance, or live investment readiness. Examples use offline, generated or package-bundled data.
