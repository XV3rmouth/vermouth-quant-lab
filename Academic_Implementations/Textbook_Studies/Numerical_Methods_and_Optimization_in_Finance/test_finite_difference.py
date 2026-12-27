import unittest

import numpy as np

from finite_difference import euler_inverse, put_closed_form, put_implicit


class FiniteDifferenceTests(unittest.TestCase):
    def test_euler_refinement(self):
        _, y, exact = euler_inverse(1, 1, 2, 10)
        _, fy, fx = euler_inverse(1, 1, 2, 100)
        self.assertLess(np.max(abs(fy - fx)), np.max(abs(y - exact)))

    def test_put_matches_analytic_limit(self):
        args = (100, 100, 0.03, 0.01, 1, 0.2)
        value = put_closed_form(*args)
        coarse = put_implicit(*args, ceiling=400, space_steps=40, time_steps=40)
        fine = put_implicit(*args, ceiling=400, space_steps=200, time_steps=400)
        self.assertLess(abs(fine - value), abs(coarse - value))
        self.assertLess(abs(fine - value), 0.04)

    def test_invalid_grid(self):
        with self.assertRaises(ValueError):
            euler_inverse(0, 1, 2, 10)


if __name__ == "__main__":
    unittest.main()
