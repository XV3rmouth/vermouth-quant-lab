[한국어](README.md) | **English**

# Factor-based Deep Reinforcement Learning for Asset Allocation: Comparative Analysis of Static and Dynamic Beta Reward Designs

**Paper:** Nak Hyun Jung, Taeyeon Oh (2025), PLOS One. [Original paper](https://doi.org/10.1371/journal.pone.0332779).

[Official repository](https://github.com/nhjung-phd/FactorBasedDRL) · [Research archive (Zenodo)](https://doi.org/10.5281/zenodo.17639570)

## Learning topic

The paper studies reinforcement learning rewards and asset allocation based on static and dynamic factor beta. The learning focus here is the distinction between a fixed exposure estimate and an estimate from a rolling historical window.

## Earlier study and publication scope

Earlier records include audits of the original environment and evaluation, followed by extensions on action representation and execution constraints. The initial README and later records describe different scopes; those extensions do not establish exact numerical replication. The authors' code, modified code, data and earlier analysis results are not published.

## Independent exercise

[exercise.py](exercise.py) constructs two artificial time series and calculates factor exposure as a linear-regression slope. It compares the initial sample with a later rolling window, using only observations prior to the decision. This does not implement the paper's factor definitions, reward formulas, training environment or results.

## Copyright and licensing

- Paper: the [PLOS One rights notice](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0332779) applies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use is permitted subject to conditions including attribution and indication of changes, but no article, figures or tables are reposted here.
- Official code: no separate explicit software license was identified in the official GitHub [reviewed revision](https://github.com/nhjung-phd/FactorBasedDRL/tree/c4dbf2c5affc2bb006123d7eb553c754cc4a6151) root listing or README. The article license is not automatically applied to the external source repository.
- Zenodo: the archive linked by the paper is listed for reference, but its separate license could not be verified through the available access. Archive files are not copied; underlying processed market data also require separate rights verification.

## Running the exercise

Run from this directory in Python 3.12. The example and tests use only the Python standard library; neither external packages nor actual market data are required.

```sh
python exercise.py
python -m unittest -v test_exercise
```

The public code is a separately designed educational exercise prepared for this collection, not a copy of the earlier reproduction project. It does not establish empirical replication or investment performance.

[Back to Paper Studies](../README.en.md)
