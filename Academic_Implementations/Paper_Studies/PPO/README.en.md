[한국어](README.md) | **English**

# Proximal Policy Optimization (PPO)

**Paper:** John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford, and Oleg Klimov (2017), [Proximal Policy Optimization Algorithms](https://arxiv.org/abs/1707.06347).

This exercise illustrates how PPO's clipped surrogate objective responds to changes in the probability ratio during policy improvement.

## Implementation

The probability ratio `r` divides the new policy's conditional probability of an action given a state by the old policy's probability of the same action in that state (probability density for continuous actions). The advantage represents the relative value of an action compared with the policy's baseline value.

The PPO-Clip surrogate objective takes the smaller of the probability ratio multiplied by the advantage and the clipped ratio multiplied by that advantage.

- For a positive advantage, an increase in the ratio beyond `1 + epsilon` produces no additional surrogate benefit.
- For a negative advantage, a decrease in the ratio below `1 − epsilon` produces no additional surrogate benefit.

Clipping limits the benefit in the objective; it is not a hard constraint on the actual probability ratio or the KL divergence between policies.

## Copyright and licensing

The article's [arXiv non-exclusive distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/) grants distribution rights to arXiv. No article text, figures or official implementation files are included; this exercise links the source and illustrates the mathematical objective.

## Running the exercise

The [objective implementation](clip_objective.py) and [unit tests](test_clip_objective.py) use only the Python standard library.

```sh
python clip_objective.py
python -m unittest -v test_clip_objective
```

Synthetic inputs are used to calculate a single state-action term of the clipped surrogate objective and compare cases with positive and negative advantages. The exercise does not train an agent or reproduce empirical paper results.

[Back to Paper Studies](../README.en.md)
