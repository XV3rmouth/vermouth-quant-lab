import unittest

import numpy as np

from binary_response import fit_binary, predict, synthetic_sample


class BinaryModelTests(unittest.TestCase):
    def test_positive_slope_and_links(self):
        x, y = synthetic_sample()
        for model in ("lpm", "logit", "probit"):
            with self.subTest(model=model):
                beta = fit_binary(x, y, model)
                self.assertGreater(beta[1], 0)
                prediction = predict([[1, -5], [1, 0], [1, 5]], beta, model)
                self.assertTrue(np.all(np.diff(prediction) > 0))
                if model != "lpm":
                    self.assertTrue(np.all((0 <= prediction) & (prediction <= 1)))

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            fit_binary([[1], [2]], [0, 0], "logit")


if __name__ == "__main__":
    unittest.main()
