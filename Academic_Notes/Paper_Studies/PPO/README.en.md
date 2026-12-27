[한국어](README.md) | **English**

# Proximal Policy Optimization (PPO)

**Paper:** John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford and Oleg Klimov (2017), [Proximal Policy Optimization Algorithms](https://arxiv.org/abs/1707.06347).

PPO-Clip uses the old policy likelihood as a fixed reference while improving the policy on collected experiences. The probability ratio r compares new with old likelihood for the same state and action. The clipped surrogate takes the smaller of r times the advantage and the clipped ratio times that advantage.

For positive advantages, increases in the ratio beyond 1 + epsilon bring no additional surrogate benefit. For negative advantages, decreases below 1 − epsilon bring no additional benefit. This is **not** a hard bound on the actual likelihood ratio or KL divergence.

## Independent objective demonstration

```sh
python clip_objective.py
python -m unittest -v test_clip_objective
```

The example computes the scalar clipped objective and checks both advantage signs with synthetic inputs. It does not train an agent, reproduce financial paper results, or reproduce the UROP presentation material.

[Back to Paper Studies](../README.en.md)
