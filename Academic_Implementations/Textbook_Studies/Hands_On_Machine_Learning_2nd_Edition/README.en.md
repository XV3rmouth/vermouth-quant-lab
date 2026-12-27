[한국어](README.md) | **English**

# Hands-On Machine Learning, second edition

Aurélien Géron, *Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow*, second edition. [Official example repository](https://github.com/ageron/handson-ml2).

Selected exercises from chapters 2 and 3 of the existing study notes have been condensed for offline use. This collection does not reproduce the complete chapters or replace the official notebooks.

| Chapter | Topic | Implementation |
| --- | --- | --- |
| 2 | Regression: splitting, preprocessing pipelines, model comparison and final evaluation | [Notebook](Chapter_02/Regression.ipynb) |
| 3 | Classification: stratified splits, cross-validation, precision and recall, decision thresholds | [Notebook](Chapter_03/Classification.ipynb) |

## Changes

- Removed external housing and MNIST downloads, original images and historical outputs.
- Chapter 2 uses synthetic housing-like data; chapter 3 uses the bundled eight-by-eight scikit-learn digits data. The original datasets and numerical results are not replicated.
- Uses current preprocessing and evaluation APIs, fits preprocessing within validation splits and reserves the final holdout from model and threshold selection.
- See the [textbook-study guide](../README.en.md) and [verification scope](../VERIFICATION.md) for execution status.

## Source and license

The official example repository is distributed under Apache License 2.0. These notebooks modify the workflow of those examples and the existing personal study implementations. Credit is given to Aurélien Géron, and the [original license](LICENSE) is included. This does not license the book's prose or external datasets.

[Back to Textbook Studies](../README.en.md)
