[한국어](README.md) | **English**

# Machine Learning for Asset Managers

Marcos M. López de Prado, Cambridge University Press, 2020. [Book page](https://www.cambridge.org/core/books/machine-learning-for-asset-managers/6D9211305EA2E425D33A9F38D0AE3545)

These Python exercises explore correlation and covariance structures, information measures, labeling, feature evaluation, portfolio allocation, and multiple testing. They are independent educational implementations of methods discussed in the book, illustrated with synthetic data.

## Exercises

| Chapter | Topic | Implementation |
| --- | --- | --- |
| 2 | Correlation-matrix denoising and common-component removal (detoning) | [Notebook](Chapter_02/Examples.ipynb) |
| 3 | Entropy, mutual information, and information-based distance | [Notebook](Chapter_03/Examples.ipynb) |
| 4 | Clustering correlation structures and evaluating silhouette scores | [Notebook](Chapter_04/Examples.ipynb) |
| 5 | Trend-scanning labels | [Notebook](Chapter_05/Examples.ipynb) |
| 6 | Feature importance and importance of feature groups | [Notebook](Chapter_06/Examples.ipynb) |
| 7 | Portfolio allocation using cluster structure | [Notebook](Chapter_07/Examples.ipynb) |
| 8 | Multiple testing and test-set overfitting | [Notebook](Chapter_08/Examples.ipynb) |

## Interpretation and limitations

- The trend-scanning exercise distinguishes the end of the selected labeling window from the time at which the label becomes available. Labels depend on future observations within the evaluated windows and are unavailable before those observations are known.
- Stratified splits in the feature-importance exercise are applied to independent synthetic observations and are not a substitute for time-series validation.
- The allocation and multiple-testing exercises illustrate properties of the methods using synthetic data. They do not establish actual investment performance or the superiority of an allocation method.

## Execution and attribution

See the [textbook-study guide](../README.en.md) and [verification record](../VERIFICATION.md) for the execution environment, numerical checks, and execution results of all seven notebooks.

This collection does not redistribute the book's official code or prose, reproduce its full contents, or replicate its original experimental results.

[Back to Textbook Studies](../README.en.md)
