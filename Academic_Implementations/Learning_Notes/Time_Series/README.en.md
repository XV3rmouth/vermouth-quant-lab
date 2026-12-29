[한국어](README.md) | **English**

# Financial Time Series: Returns and ARMA

## Returns and stationarity

Prices may contain trends or unit roots. Returns reduce dependence on the price scale but do not automatically guarantee stationarity.

- Simple return: $R_t=P_t/P_{t-1}-1$.
- Log return: $r_t=\log(P_t/P_{t-1})$. Log returns add across periods; gross simple returns $(1+R_t)$ multiply.
- Document split/dividend adjustments and align trading dates. Arbitrarily interpolating missing prices can alter dependence.
- Distinguish mean, standard deviation, skewness and excess kurtosis (zero for a normal distribution). The Jarque–Bera test uses skewness and kurtosis; strong serial dependence can affect its usual null approximation.

## Model identification

| Model | Autocorrelation function (ACF) | Partial ACF (PACF) |
|---|---|---|
| White noise | Zero at positive lags | Zero at positive lags |
| AR(p) | Tails off or oscillates | Cuts off after p |
| MA(q) | Cuts off after q | Tails off |
| ARMA(p,q) | Generally tails off | Generally tails off |

These are population properties under appropriate stationarity and identification assumptions. Sample estimates are noisy. The PACF of an ARMA model does not generally cut off at lag one. Compute empirical ACF on the observations, not on a vector of theoretical autocorrelations.

For stationary AR(1), $x_t=\phi x_{t-1}+\epsilon_t$, $\rho(k)=\phi^k$ when $|\phi|<1$. For $\phi=0.6$, the first three autocorrelations are 0.6, 0.36 and 0.216. For MA(1), $\rho(1)=\theta/(1+\theta^2)$, with zero population ACF at later lags.

## Validation

1. Maintain temporal order and separate training from evaluation. Examine levels and differences; the ADF null is a unit root.
2. Use training ACF/PACF to propose candidates and compare AIC/BIC on likelihoods fitted to identical observations.
3. In residual Ljung–Box tests, prespecify lags and account for fitted parameters in degrees of freedom. Failure to reject is not proof of independence.
4. Evaluate sequential forecasts against simple benchmarks such as the historical mean or no-change forecast. Selecting the smallest p-value across lags or repeatedly pruning coefficients on the same sample risks overfitting.
5. Distinguish the mean parameter in R's `arima()` from the constant in the AR equation. Use `pnorm` for normal-approximation p-values and `pt` for Student t probabilities.

ARMA models conditional means. Weak return-mean predictability can coexist with clustered volatility in squared returns.

Further reading: Ruey S. Tsay, *Analysis of Financial Time Series*; Box, Jenkins, Reinsel and Ljung, *Time Series Analysis: Forecasting and Control*.

[Back to Learning Notes](../README.en.md)
