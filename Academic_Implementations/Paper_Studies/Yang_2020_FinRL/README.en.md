[한국어](README.md) | **English**

# Deep Reinforcement Learning for Automated Stock Trading: An Ensemble Strategy

**Paper:** Hongyang Yang, Xiao-Yang Liu, Shan Zhong, Anwar Walid (2020), ICAIF. [Original paper](https://doi.org/10.1145/3383455.3422540).

[FinRL](https://github.com/AI4Finance-Foundation/FinRL) · [v0.3.8 LICENSE](https://github.com/AI4Finance-Foundation/FinRL/blob/v0.3.8/LICENSE)

## Learning topic

The paper trains several reinforcement learning policies and uses evaluation on a validation period to choose a policy for later trading. The learning focus is the chronological separation of model selection and forward evaluation.

## Earlier study and publication scope

Earlier work designed a modern baseline comparing PPO, TD3 and SAC using FinRL v0.3.8. This differs from the paper's PPO, A2C and DDPG combination and rolling ensemble selection. No replication of the original table or empirical performance is claimed; earlier code and financial inputs are not included here.

## Independent exercise

[exercise.py](exercise.py) selects one of two fictitious candidate policies using a risk-adjusted score calculated solely from validation returns. It then evaluates only the already selected policy on a separate forward block. The forward returns cannot affect selection. This does not train agents or implement the rolling ensemble algorithm.

## Copyright and licensing

- Paper: © 2020 ACM. The [rights notice in the publicly available paper](https://openfin.engineering.columbia.edu/sites/openfin.engineering.columbia.edu/files/content/publications/ensemble.pdf) permits credited abstracting but requires separate permission for general republication. No article or figures are reposted.
- Official code: FinRL v0.3.8 MIT License verified, separate from article rights. Redistribution of covered code must retain the applicable copyright and permission notices. No official code is included.
- Financial data: separate redistribution rights unverified; excluded.

## Running the exercise

Run from this directory in Python 3.12. The example and tests use only the Python standard library; neither external packages nor actual market data are required.

```sh
python exercise.py
python -m unittest -v test_exercise
```

The public code is a separately designed educational exercise prepared for this collection, not a copy of the earlier reproduction project. It does not establish empirical replication or investment performance.

[Back to Paper Studies](../README.en.md)
