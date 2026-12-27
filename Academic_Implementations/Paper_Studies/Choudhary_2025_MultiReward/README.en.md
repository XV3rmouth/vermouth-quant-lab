[한국어](README.md) | **English**

# Risk-Adjusted Deep Reinforcement Learning for Portfolio Optimization: A Multi-reward Approach

**Paper:** Himanshu Choudhary, Arishi Orra, Kartik Sahoo, Manoj Thakur (2025), International Journal of Computational Intelligence Systems 18, 126. [Original paper](https://doi.org/10.1007/s44196-025-00875-8).

## Learning topic

The paper compares and combines policies trained with reward concepts related to log returns, the differential Sharpe ratio (DSR) and maximum drawdown. The exercise focuses on whether different reward quantities measure the same aspect of risk or performance.

## Earlier study and publication scope

Earlier work explored a methodological reproduction comparing the three reward concepts in a common PPO environment. The exact author universe and optimized settings were unavailable, and the final CNN integration was not reproduced. Earlier experiment code, collaborative-study results and price inputs are excluded.

## Independent exercise

[exercise.py](exercise.py) compares two fictitious return paths with identical terminal growth but different intermediate drawdowns. It also evaluates a standard first-order differential Sharpe term using given prior first and second moments, rejecting degenerate variance. It does not implement a complete RL reward system, moment updates, CNN integration or agent training.

## Copyright and licensing

- Paper: [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/), also confirmed in the [rights notice on page 17](https://d-nb.info/1372490175/34#page=17). No translated or adapted version of the article is distributed. This page is a newly written learning explanation of related concepts, not a translation of the article.
- Official code: no author implementation with verified public licensing was identified. The article license is not treated as permission to use source code. No original code is included.
- Financial data: see [Yahoo Finance's data-provider notice](https://help.yahoo.com/kb/account/SLN2310.html) regarding redistribution. Actual price files are excluded.

## Running the exercise

Run from this directory in Python 3.12. The example and tests use only the Python standard library; neither external packages nor actual market data are required.

```sh
python exercise.py
python -m unittest -v test_exercise
```

The public code is a separately designed educational exercise prepared for this collection, not a copy of the earlier reproduction project. It does not establish empirical replication or investment performance.

[Back to Paper Studies](../README.en.md)
