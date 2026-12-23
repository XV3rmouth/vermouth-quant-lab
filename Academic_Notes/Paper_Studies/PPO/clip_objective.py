"""Educational scalar implementation of the PPO-Clip surrogate."""
import math


def clipped_objective(old_log_probability, new_log_probability, advantage, epsilon=0.2):
    values = (old_log_probability, new_log_probability, advantage, epsilon)
    if not all(map(math.isfinite, values)) or not 0 < epsilon < 1:
        raise ValueError("Expected finite inputs and an epsilon between zero and one")
    ratio = math.exp(new_log_probability - old_log_probability)
    clipped = min(max(ratio, 1 - epsilon), 1 + epsilon)
    return min(ratio * advantage, clipped * advantage)


if __name__ == "__main__":
    for r in (0.6, 0.8, 1, 1.2, 1.4):
        print(r, clipped_objective(-1, -1 + math.log(r), 1),
              clipped_objective(-1, -1 + math.log(r), -1))
