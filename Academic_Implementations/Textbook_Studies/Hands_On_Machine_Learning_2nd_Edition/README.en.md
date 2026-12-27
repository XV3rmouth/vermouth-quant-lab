[한국어](README.md) | **English**

# Hands-On Machine Learning, second edition

Aurélien Géron, *Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow*, second edition. [Official example repository](https://github.com/ageron/handson-ml2)

These exercises introduce the workflow of data splitting, preprocessing, model selection, and evaluation through regression and classification. Selected exercises based on the official examples in chapters 2 and 3 have been adapted to run without external data downloads.

| Chapter | Topic | Implementation |
| --- | --- | --- |
| 2 | Regression: data splitting, preprocessing pipelines, model comparison, and final evaluation | [Notebook](Chapter_02/Regression.ipynb) |
| 3 | Classification: stratified splits, cross-validation, precision and recall, and decision thresholds | [Notebook](Chapter_03/Classification.ipynb) |

## Data and evaluation

- Chapter 2 uses synthetic data resembling housing features and prices. Models are compared through cross-validation on the training data, and preprocessing is fitted only on each training fold.
- Chapter 3 uses scikit-learn's bundled 8×8 handwritten digits dataset to classify the digit 5 against all other digits. The decision threshold is selected using out-of-fold prediction scores from the training data.
- Neither exercise uses the final holdout set for model or threshold selection.

These datasets replace the original housing data and MNIST, so the exercises do not replicate the book's original data or numerical results. See the [textbook-study guide](../README.en.md) and [verification record](../VERIFICATION.md) for the execution environment and results.

## Source and license

The official example code is distributed under the Apache License 2.0. These notebooks adapt the workflow of Aurélien Géron's official examples, modifying the data, preprocessing, and evaluation procedures. The [original license](LICENSE) is included. It does not grant redistribution rights to the book's prose or separate external datasets.

[Back to Textbook Studies](../README.en.md)
