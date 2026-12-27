[한국어](README.md) | **English**

# Machine Learning for Asset Managers

Marcos M. López de Prado, Cambridge University Press, 2020.

These study notebooks revisit selected calculations from the methods and code examples in chapters 2–8, rewritten for a verified Python environment. Small synthetic datasets illustrate financial correlation structures, labeling, feature evaluation, and portfolio allocation, among other topics.

## Original source and study notebooks

- [Book (Cambridge University Press)](https://www.cambridge.org/core/elements/abs/machine-learning-for-asset-managers/6D9211305EA2E425D33A9F38D0AE3545) — the original reference for the methods and examples discussed in each chapter.
- [Author's publications](https://www.quantresearch.org/Publications.htm) — the author's books and related research.

No separate official code files published by the author or publisher could be verified. The corresponding book chapters are therefore identified as the original reference; third-party implementations are not presented as official source code.

| Book chapter | Learning topic | Study notebook |
| --- | --- | --- |
| 2 | Correlation-matrix denoising and common-component removal (detoning) | [Examples.ipynb](Chapter_02/Examples.ipynb) |
| 3 | Entropy, mutual information, and information-based distance | [Examples.ipynb](Chapter_03/Examples.ipynb) |
| 4 | Clustering correlation structures and evaluating silhouette scores | [Examples.ipynb](Chapter_04/Examples.ipynb) |
| 5 | Trend-scanning labels | [Examples.ipynb](Chapter_05/Examples.ipynb) |
| 6 | Feature importance and importance of feature groups | [Examples.ipynb](Chapter_06/Examples.ipynb) |
| 7 | Portfolio allocation using cluster structure | [Examples.ipynb](Chapter_07/Examples.ipynb) |
| 8 | Multiple testing and test-set overfitting | [Examples.ipynb](Chapter_08/Examples.ipynb) |

## Scope of revisions

- Selected calculations based on the book's methods have been rewritten and adapted to the specified versions of NumPy, pandas, SciPy, and scikit-learn.
- Small synthetic datasets and selected numerical checks make the calculations easier to examine. The book's prose, official code files, and original experimental outputs are not redistributed.

The scope of these revisions is limited to rewriting selected examples and checking their execution and numerical properties; the materials do not replicate all of the book's code or numerical results.

## Interpretation and limitations

- The trend-scanning labels in chapter 5 use future observations. The end of the selected trend window must be distinguished from the point at which the label becomes available.
- Stratified splits in chapter 6 are applied to independent synthetic observations and are not a substitute for chronological validation on financial time series.
- The allocation and multiple-testing exercises illustrate properties of the methods using synthetic data. They do not establish actual investment performance or the superiority of an allocation method.

## Execution and verification

All seven notebooks passed full execution. See the [textbook-study guide](../README.en.md) for the Python environment and instructions, and the [verification record](../VERIFICATION.md) for the execution and numerical-check results.

[Back to Textbook Studies](../README.en.md)
