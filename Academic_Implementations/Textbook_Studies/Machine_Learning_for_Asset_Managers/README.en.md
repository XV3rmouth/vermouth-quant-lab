[한국어](README.md) | **English**

# Machine Learning for Asset Managers

Marcos M. López de Prado, Cambridge University Press, 2020.

These independently designed Python exercises accompany selected concepts from chapters 2–8. Rather than updating or translating the book's chapter code, they explore covariance estimation, information-based distance, clustering, labels, feature importance, grouped allocation and multiple testing through separate synthetic-data experiments.

## Book and references

- [Book (Cambridge University Press)](https://www.cambridge.org/core/elements/abs/machine-learning-for-asset-managers/6D9211305EA2E425D33A9F38D0AE3545)
- [Publisher's copyright information](https://assets.cambridge.org/97811087/92899/copyright/9781108792899_copyright_info.pdf)
- [Author's publications](https://www.quantresearch.org/Publications.htm) · [Author's algorithm and public implementation references](https://www.quantresearch.org/Software.htm)

The original methods and academic contributions are credited to the author and established literature. Permission to adapt or redistribute official code files was not verified, so the book's code snippets, prose, figures, datasets and results are not included. The exercises below are related to the book's topics but were not written by adapting the book's code or the earlier private study revisions.

## Topics covered

| Book chapter | Independent exercise | Notebook |
| --- | --- | --- |
| 2 | Sample covariance, regularization and common-factor projection | [Examples.ipynb](Chapter_02/Examples.ipynb) |
| 3 | Discrete probability tables, correlation and information distance | [Examples.ipynb](Chapter_03/Examples.ipynb) |
| 4 | Hierarchical correlation clustering and sample stability | [Examples.ipynb](Chapter_04/Examples.ipynb) |
| 5 | Forward trend labels and availability | [Examples.ipynb](Chapter_05/Examples.ipynb) |
| 6 | Individual and grouped permutation on correlated features | [Examples.ipynb](Chapter_06/Examples.ipynb) |
| 7 | Equal weights within groups and inverse-variance group budgets | [Examples.ipynb](Chapter_07/Examples.ipynb) |
| 8 | Multiple testing, Bonferroni and independent confirmation | [Examples.ipynb](Chapter_08/Examples.ipynb) |

## Scope and limitations

- Chapter 2 explores eigenvalue floors and projection away from a common direction; it does not replicate the book's denoising or detoning implementations.
- Chapter 4 compares the stability of hierarchical clustering across independent panels. It does not implement the book's optimal-number-of-clusters (ONC) algorithm.
- The forward-looking trend labels in Chapter 5 are supervised targets. The selected endpoint and the time at which all required information becomes available are distinguished.
- Chapter 6 illustrates model dependence on features through permutation on synthetic data, not causal effects.
- Chapter 7 illustrates a simple two-stage group allocation and Chapter 8 studies multiple-testing error rates. Neither replicates the book's NCO or Sharpe-ratio experiments, nor establishes actual investment performance.

## Running and verification

See the [shared textbook environment and instructions](../README.en.md). Each notebook is independently executable and uses fixed-seed synthetic data or exactly constructed discrete probability data, along with numerical consistency checks. Actual execution evidence is provided in the [verification record](../VERIFICATION.md).

[Back to Textbook Studies](../README.en.md)
