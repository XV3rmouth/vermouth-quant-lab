[한국어](README.md) | **English**

# Paper Studies

Study the problem formulations, algorithms, computational steps and reproduction methods of published research. The original paper, official implementation, scope of earlier reproduction work and publicly available exercise are identified separately.

| Paper | Learning topic | Public material |
| --- | --- | --- |
| [Schulman et al. (2017) — PPO](PPO/README.en.md) | Clipped policy objective | Independent computational exercise |
| [Jiang et al. (2017) — PGPortfolio](Jiang_2017_PGPortfolio/README.en.md) | Portfolio-weight drift and costs | Independent computational exercise |
| [Liang et al. (2018)](Liang_2018_Portfolio/README.en.md) | Observation perturbations and allocation sensitivity | Independent computational exercise |
| [Yang et al. (2020) — FinRL](Yang_2020_FinRL/README.en.md) | Validation-based policy selection | Independent computational exercise |
| [Liu et al. (2022) — FinRL-Meta](FinRL_Meta_2022/README.en.md) | Requested orders, constraints and fills | Independent computational exercise |
| [Choudhary et al. (2025)](Choudhary_2025_MultiReward/README.en.md) | Log return, DSR and drawdown | Independent computational exercise |
| [Jung & Oh (2025)](Jung_Oh_2025_Reward/README.en.md) | Static and rolling-window factor exposure | Independent computational exercise |

## Publication and reproduction scope

The current collection provides learning explanations and small independent exercises for seven papers. Each entry also documents the scope and limits of earlier reproduction work without moving original or research code, financial data, models, collaborative materials, or unpublished experimental results. The public exercises neither train actual agents nor reproduce the papers' numerical results.

Learning and reproduction studies of published papers belong here; new financial ML research questions and independent experiments belong in [Financial Machine Learning](../../Financial_Machine_Learning/README.en.md).

Rights applying to the article, official code and datasets may differ. Consult the [source and publication review](PUBLICATION_REVIEW.en.md) and each entry's README.

## Running the exercises

Follow each paper's instructions in Python 3.12. All seven public exercises use only the standard library. Validation concerns execution and calculations, not financial-market performance.

## Verification record (2026-12-27)

Compilation and independent execution of all seven exercises and all 21 unit tests (18 new, three existing PPO) passed on Ubuntu GitHub Actions with Python 3.12.16. The publication-layout and relative-link checks for 46 related documents also passed. The one-off workflow was confined to a verification branch. Windows execution and training the earlier reproduction projects were not verified. [Execution evidence](https://github.com/XV3rmouth/vermouth-quant-lab/actions/runs/52088789450)

[Back to Academic Implementations](../README.en.md)
