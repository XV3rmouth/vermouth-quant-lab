import math
import unittest

from clip_objective import clipped_objective


class ClipTests(unittest.TestCase):
    def test_positive_advantage(self):
        self.assertAlmostEqual(clipped_objective(-1, -1 + math.log(1.5), 2), 2.4)
        self.assertAlmostEqual(clipped_objective(-1, -1 + math.log(0.5), 2), 1)

    def test_negative_advantage(self):
        self.assertAlmostEqual(clipped_objective(-1, -1 + math.log(0.5), -2), -1.6)
        self.assertAlmostEqual(clipped_objective(-1, -1 + math.log(1.5), -2), -3)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            clipped_objective(-1, -1, 1, 0)


if __name__ == "__main__":
    unittest.main()
