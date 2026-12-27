[한국어](README.md) | **English**

# Mean–Variance Portfolio Allocation

**Status: Ongoing — numerical methods implemented; no new empirical performance claim.**

**Description**

Compare long-only portfolios with simulated weight vectors and a constrained mean–variance efficient frontier. The allocation module estimates annualized historical means and covariances, draws seeded simplex weights, and minimizes variance for target returns with SLSQP and user-defined weight bounds.

**Conclusion**

The implementation checks the budget and weight bounds explicitly. These constraints and historical moments do not establish future performance. No optimized strategy has been validated against a live investment universe here.

## Run

Install the [requirements](requirements.txt), then execute from this directory:

```bash
python -m unittest discover -s tests -v
```

For example, using artificial returns only:

```python
import numpy as np
import pandas as pd
from allocation import efficient_frontier, sampled_portfolios

returns = pd.DataFrame(np.random.default_rng(42).normal(0.0002, 0.01, (500, 3)), columns=["A", "B", "C"])
print(efficient_frontier(returns, points=5, upper=0.7))
print(sampled_portfolios(returns, samples=5, seed=42))
```

Use a complete panel of decimal simple returns, with unique dates and assets. Annualization defaults to 252 for daily data. A sampled cloud is not the exact efficient frontier. In financial experiments estimate input moments using only information before the evaluation period; evaluate estimation error, turnover, liquidity and costs independently. The helper `rebalance_plan` computes notional value differences (including cash), not order instructions; no API or account connection exists.

## Provenance

The numerical module and regression tests are adapted from the author's independent portfolio research tools. Reference implementations inspired the methodology: [Stock Analysis in Python](https://github.com/INVESTAR/StockAnalysisInPython) and [Quantitative Investment Portfolio](https://github.com/hyunyulhenry/quant_py). No source-book content, finance datasets or external solver implementation is included.

[Back to Portfolio Management](../README.en.md)
