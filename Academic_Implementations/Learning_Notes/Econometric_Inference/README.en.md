[한국어](README.md) | **English**

# Time-Series Regression and Statistical Inference

## Distributed-lag regression

Explanatory variables may affect outcomes over several periods.

$$y_t=a+b_0x_t+b_1x_{t-1}+u_t$$

An isolated unit pulse has impact $b_0$ and next-period effect $b_1$. For a permanent one-unit increase in the level of $x$, this model without lagged dependent variables has long-run level effect $b_0+b_1$. If the variables measure growth rates, interpret the effect on growth rates rather than levels.

Suppose the estimated sum is 0.8. Its difference from $H_0:b_0+b_1=1$ is -0.2, but rejection depends on the standard error.

$$\operatorname{Var}(\hat b_0+\hat b_1)=V_{00}+V_{11}+2V_{01}$$

Individual p-values do not determine the test of the sum. Failure to reject does not establish an exact effect of one. Report the estimate, confidence interval, power considerations and economic magnitude.

## Serial dependence and heteroskedasticity

Conventional OLS standard errors rely on assumptions such as independent, homoskedastic errors. Newey–West HAC covariance estimation aims to provide inference robust to serial correlation and heteroskedasticity. Document bandwidth, kernel and sample size. HAC does not correct omitted-variable bias, endogeneity or spurious regression.

## Research checklist

- Construct lagged variables with correctly ordered observations and explicit handling of gaps.
- Make predictors available only after their release times.
- Assess stationarity and structural shifts; respecify the model if needed.
- Distinguish multiple testing from post-hoc model selection.
- Evaluate statistical significance, economic magnitude and future predictive accuracy separately.

Further reading: Newey and West (1987), *A Simple, Positive Semi-definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix*.

[Back to Learning Notes](../README.en.md)
