[한국어](README.md) | **English**

# Hands-On Machine Learning, second edition

Aurélien Géron, *Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow*, second edition (2019).

Selected regression and classification exercises based on the author's official second-edition notebooks have been adapted for a verified Python environment. The revised materials follow the original teaching workflow while providing condensed examples that run without external data downloads.

## Original notebooks and study revisions

[Book (O'Reilly)](https://www.oreilly.com/library/view/hands-on-machine-learning/9781492032632/) · [Author's official example repository](https://github.com/ageron/handson-ml2)

| Chapter | Learning topic | Author's original notebook | Revised study notebook |
| --- | --- | --- | --- |
| 2 | End-to-end regression project: data splitting, preprocessing pipelines, model comparison, and evaluation | [02_end_to_end_machine_learning_project.ipynb](https://github.com/ageron/handson-ml2/blob/master/02_end_to_end_machine_learning_project.ipynb) | [Regression.ipynb](Chapter_02/Regression.ipynb) |
| 3 | Classification: stratified splits, cross-validation, precision and recall, and decision thresholds | [03_classification.ipynb](https://github.com/ageron/handson-ml2/blob/master/03_classification.ipynb) | [Classification.ipynb](Chapter_03/Classification.ipynb) |

## Scope of modifications

- **Chapter 2:** Synthetic housing data replaces the original housing dataset, and the preprocessing, training, and evaluation workflow has been revised. Models are compared through cross-validation on the training data; preprocessing is fitted only within each training fold.
- **Chapter 3:** Scikit-learn's bundled 8×8 handwritten digits dataset replaces MNIST. The exercise classifies the digit 5 against other digits and selects a decision threshold using out-of-fold prediction scores on the training data.
- **Both chapters:** Execution and evaluation APIs have been adapted to the specified library versions. Neither exercise uses the final holdout set for model or threshold selection.

These materials do not update the original notebooks in their entirety or reproduce the book's original datasets and numerical results.

## Execution and verification

The [textbook-study guide](../README.en.md) describes the Python setup and how to run the notebooks. Both notebooks passed full execution; details of the environment and results are available in the [verification record](../VERIFICATION.md).

## Attribution and license

The original examples are by Aurélien Géron. A [copy of the license](LICENSE) is included in accordance with the official code's [Apache License 2.0](https://github.com/ageron/handson-ml2/blob/master/LICENSE). The contribution of these materials is limited to the study adaptations described above. The official code license does not grant redistribution rights to the book's prose or external datasets.

### Dataset used in Chapter 3

The handwritten digits data are loaded through scikit-learn's [`load_digits`](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html). Their original source is E. Alpaydin and C. Kaynak (1998), *Optical Recognition of Handwritten Digits*, UCI Machine Learning Repository ([DOI: 10.24432/C50P49](https://doi.org/10.24432/C50P49)), listed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This repository does not redistribute the underlying dataset files, images or saved outputs.

[Back to Textbook Studies](../README.en.md)
