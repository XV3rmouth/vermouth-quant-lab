[한국어](README.md) | **English**

# Conditional Volatility: ARCH, GARCH and EGARCH

## Mean and variance

Write returns as $r_t=\mu_t+\epsilon_t$, with $\epsilon_t=\sqrt{h_t}z_t$. The innovation $z_t$ has conditional mean zero and variance one; $h_t$ is conditional variance. Volatility is $\sqrt{h_t}$, so variance and volatility have different units.

ARCH(q) uses past squared shocks; GARCH(1,1) also uses the previous conditional variance.

$$h_t=\omega+\alpha\epsilon_{t-1}^2+\beta h_{t-1}$$

With $\omega>0$, $\alpha,\beta\geq0$ and $\alpha+\beta<1$, the standard model has finite unconditional variance $\omega/(1-\alpha-\beta)$. Higher persistence $\alpha+\beta$ slows convergence of variance forecasts toward the long-run mean.

In a dimensionless hypothetical example with $\omega=0.1$, $\alpha=0.1$, $\beta=0.8$, $h_t=2$ and $\epsilon_t^2=4$, the next variance forecast is $0.1+0.4+1.6=2.1$. Long-run variance is 1 and the two-step forecast is $0.1+0.9(2.1)=1.99$.

## Asymmetry and distributions

One EGARCH specification is:

$$\log h_t=\omega+\beta\log h_{t-1}+\alpha(|z_{t-1}|-E|z|)+\gamma z_{t-1}$$

Modeling log variance ensures positivity, and $\gamma$ captures asymmetric responses to shock direction. Check coefficient conventions against the software's parameterization. Heavy-tailed Student t innovations are an alternative to Gaussian innovations.

## Validation

- Specify the mean and volatility models separately; verify convergence and parameter constraints.
- Examine standardized residuals and squared standardized residuals for remaining dependence and ARCH effects.
- Forecast from information available at each origin. Compare identical evaluation dates and loss functions. For positive forecasts $\hat h_t$, QLIKE is $\log\hat h_t+v_t/\hat h_t$, where $v_t$ proxies realized variance.
- A single squared return is a noisy variance proxy. Removing extreme returns can erase genuine risk; treat cleaning as a prespecified sensitivity analysis.

Further reading: Engle (1982), ARCH; Bollerslev (1986), GARCH; Nelson (1991), EGARCH. This note explains models rather than reporting fitted empirical performance.

[Back to Learning Notes](../README.en.md)
