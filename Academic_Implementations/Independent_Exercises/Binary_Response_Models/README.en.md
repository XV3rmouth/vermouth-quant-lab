[한국어](README.md) | **English**

# Binary Response Models

Compare how linear probability, logit, and probit models estimate the probability of an event with a binary outcome. The exercise illustrates why different response functions produce different predictions.

## Implementation

- Generate 500 synthetic observations. Estimate the linear probability model using least squares and the logit and probit models using maximum likelihood.
- Examine the estimated coefficients of each model and compare predicted probabilities at the same explanatory-variable values.
- Linear probability predictions can fall outside the interval from zero to one, whereas logit and probit predictions remain within the probability range.

## Running the exercise

Run the [implementation](binary_response.py) and [unit tests](test_binary_response.py) from this directory.

```sh
python -m pip install -r requirements.txt
python binary_response.py
python -m unittest -v test_binary_response
```

The exercise uses only synthetic data. Estimated coefficients illustrate associations between variables and outcomes, not causal effects.

[Back to Independent Exercises](../README.en.md)
