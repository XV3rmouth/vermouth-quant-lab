[한국어](README.md) | **English**

# Adversarial Deep Reinforcement Learning in Portfolio Management

**Paper:** Zhipeng Liang, Hao Chen, Junhao Zhu, Kangkang Jiang, Yanran Li (2018). [Original paper](https://arxiv.org/abs/1808.09940).

[Original repository](https://github.com/deepcrypto/Reinforcement-learning-in-portfolio-management-) · [Referenced revision LICENSE](https://github.com/deepcrypto/Reinforcement-learning-in-portfolio-management-/blob/52969efdd83d473d2f1f2ef1471929431836406f/LICENSE)

## Learning topic

The paper applies several policy-learning methods to portfolio allocation and examines how perturbations and training choices affect allocation. The learning question is how small changes in an observation propagate into a portfolio decision.

## Earlier study and publication scope

Earlier study records cover a modern PyTorch methodological reimplementation and comparison with recovered historical TensorFlow behavior. Exact original numerical reproduction has not been established because the full case-specific inputs and seeds are unavailable. The earlier experiment code, recovered checkpoints, CSV inputs and original tables are not published here.

## Independent exercise

[exercise.py](exercise.py) subjects two fixed softmax allocation rules to the same observation perturbations for two fictitious assets. Displacement from the baseline allocation illustrates policy sensitivity. This fixed-score exercise does not perform adversarial training, train PG/PPO/DDPG agents or reproduce the empirical paper.

## Copyright and licensing

- Paper: [arXiv non-exclusive distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/). The paper is linked, not reposted.
- Official code: MIT License confirmed at the referenced commit (Copyright 2018 Louis Liang). Any redistribution of that code must preserve the applicable copyright and permission notices and meet the license terms; no official code is copied here.
- Financial data, original graphs, checkpoints and tables: code licensing alone does not establish redistribution rights for each of these assets. They are withheld pending verification of separate rights and provenance.

## Running the exercise

Run from this directory in Python 3.12. The example and tests use only the Python standard library; neither external packages nor actual market data are required.

```sh
python exercise.py
python -m unittest -v test_exercise
```

The public code is a separately designed educational exercise prepared for this collection, not a copy of the earlier reproduction project. It does not establish empirical replication or investment performance.

[Back to Paper Studies](../README.en.md)
