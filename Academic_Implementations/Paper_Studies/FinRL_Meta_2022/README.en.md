[한국어](README.md) | **English**

# FinRL-Meta: Market Environments and Benchmarks for Data-Driven Financial Reinforcement Learning

**Paper:** Xiao-Yang Liu, Ziyi Xia, Jingyang Rui, Jiechao Gao, Hongyang Yang, Ming Zhu, Christina Dan Wang, Zhaoran Wang, Jian Guo (2022), NeurIPS. [Original paper](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0bf54b80686d2c4dc0808c2e98d430f7-Abstract-Datasets_and_Benchmarks.html).

[FinRL-Meta](https://github.com/AI4Finance-Foundation/FinRL-Meta) · [LICENSE](https://github.com/AI4Finance-Foundation/FinRL-Meta/blob/fabd0077c1b6cb07d52d6de04315859705884696/LICENSE)

## Learning topic

The paper studies infrastructure for evaluating financial reinforcement learning algorithms in shared market environments. Distinguishing a policy's requested action from an executable transaction is the focus of this entry.

## Earlier study and publication scope

Earlier reproduction work compared PPO, SAC and TD3 on common inputs and examined share orders, execution constraints and realized trades. Exact figure values and identity with the authors' historical runtime were not established. Collaborative-project code and results, frozen prices and trained models are not published.

## Independent exercise

[exercise.py](exercise.py) applies available cash, holdings, a share limit and a fictitious fee per share to integer orders in one artificial asset. It illustrates how the same request can result in different fills. It does not implement the FinRL environment, trained agents or multi-asset execution logic.

## Copyright and licensing

- Paper: see the [NeurIPS copyright guidance](https://neurips.cc/FAQ/Copyright) and the [arXiv version](https://arxiv.org/abs/2211.03107) with its [non-exclusive distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/). The publication is linked.
- Official code: MIT License confirmed in the FinRL-Meta official repository. This alone does not settle the exact dependency revision and redistribution rights for the earlier experiment; no official source copy is included.
- Data: [Yahoo Finance's data-provider notice](https://help.yahoo.com/kb/account/SLN2310.html) includes redistribution restrictions. Frozen training and evaluation CSVs, other third-party materials, empirical results and trained models require separate publication clearance and are excluded.

## Running the exercise

Run from this directory in Python 3.12. The example and tests use only the Python standard library; neither external packages nor actual market data are required.

```sh
python exercise.py
python -m unittest -v test_exercise
```

The public code is a separately designed educational exercise prepared for this collection, not a copy of the earlier reproduction project. It does not establish empirical replication or investment performance.

[Back to Paper Studies](../README.en.md)
