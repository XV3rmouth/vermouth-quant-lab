[한국어](README.md) | **English**

# Reward Weights in Reinforcement Learning for Portfolio Allocation

## Description

The first research question of a collaborative undergraduate research project investigates how changing the relative importance of return and downside risk in a PPO reward function affects learned portfolio allocations and realized investment outcomes.

## Research Design

The reward combines normalized return and normalized downside semivariance:

$$R_t=(1-\beta)\widetilde{r}_t-\beta\widetilde{DSV}_t$$

The original design compares beta values of 0, 0.25, 0.5, 0.75 and 1, using a DJIA 30 equity universe, long-only allocation, weekly rebalancing, a 10-basis-point transaction cost assumption and downside semivariance calculated from five-minute returns. The main experimental design uses ten walk-forward folds and ten seeds per weight, with an equal-weight benchmark.

The primary hypothesis is that increasing the downside-risk weight tends to reduce realized downside risk, without requiring strict monotonicity. Return, Sharpe ratio and maximum drawdown are also evaluated; no directional hypothesis is imposed on these measures.

## Conclusion

Experiments have been conducted, but final numerical results and statistical interpretation are not published here pending review. The first research question is distinguished from subsequent proposed reward-function comparisons.

No collaborative source code, raw data or original report is distributed here. Further publication requires contributor consent and review of the experimental evidence.

For a related but separate research question, see [UROP Reward-Controlled Experiment](../UROP_Reward_Controlled_Experiment/README.en.md). The experiments and results are not combined with this study.

[Back to Portfolio Management](../README.en.md)
