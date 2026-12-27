[한국어](README.md) | **English**

# A Deep Reinforcement Learning Framework for the Financial Portfolio Management Problem

**Paper:** Zhengyao Jiang, Dixing Xu, Jinjun Liang (2017). [Original paper](https://arxiv.org/abs/1706.10059).

[PGPortfolio](https://github.com/ZhengyaoJiang/PGPortfolio) · [v1.0 LICENSE](https://github.com/ZhengyaoJiang/PGPortfolio/blob/v1.0/LICENSE)

## Learning topic

The paper studies reinforcement learning with direct target portfolio weights instead of order quantities. This entry focuses on how previous holdings, price-induced weight drift, and transaction costs relate to a subsequent allocation.

## Earlier study and publication scope

Earlier study materials examined a historical official-source workspace and its execution structure. The equivalence of that version to every paper experiment was not established. This entry links the official source and paper without redistributing the source network, training code or experimental results.

## Independent exercise

[exercise.py](exercise.py) computes weight drift after price changes for cash and two artificial assets, then measures the amount reallocated to a target. Reallocation is half the total absolute weight change; a constant rate gives an illustrative cost. This is a simplified educational cost model, not the paper's transaction-cost equation or PG training implementation.

## Copyright and licensing

- Paper: [arXiv non-exclusive distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/). It licenses arXiv to distribute the article, not unrestricted third-party copying or translation.
- Official code: GNU GPL-3.0 confirmed at v1.0. Distribution of the original or a modified derivative requires compliance with the applicable GPL conditions and attribution. No original code is included.
- Original market inputs and models: separate use rights have not been verified and these are not included.

## Running the exercise

Run from this directory in Python 3.12. The example and tests use only the Python standard library; neither external packages nor actual market data are required.

```sh
python exercise.py
python -m unittest -v test_exercise
```

The public code is a separately designed educational exercise prepared for this collection, not a copy of the earlier reproduction project. It does not establish empirical replication or investment performance.

[Back to Paper Studies](../README.en.md)
