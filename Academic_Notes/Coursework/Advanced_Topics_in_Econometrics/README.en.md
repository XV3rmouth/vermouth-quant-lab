[한국어](README.md) | **English**

# Advanced Topics in Econometrics

**Course:** Advanced Topics in Econometrics (Hanyang University).

The course study archive covers ordinary least squares, binary response models (linear probability, logit and probit), panel estimators, measurement error and top coding.

## Binary response models

An independently written synthetic exercise compares LPM, logit and probit predictions for a small binary outcome problem. It illustrates the different response functions and the fact that linear probability predictions can fall outside the unit interval. It is not the original employment-probability assignment, does not use its dataset, and makes no claim about its results.

```sh
python -m pip install -r requirements.txt
python binary_response.py
python -m unittest -v test_binary_response
```

The actual employment analysis and original course materials remain **Pending Publication Review**. Regression coefficients are associations in this exercise, not causal effects.

[Back to Coursework](../README.en.md)
