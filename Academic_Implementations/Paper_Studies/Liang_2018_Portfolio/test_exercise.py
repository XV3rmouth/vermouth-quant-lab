import unittest

from exercise import allocation, mean_displacement


class PerturbationTests(unittest.TestCase):
    def test_symmetry_and_simplex(self):
        a = allocation(0.4, 2)
        b = allocation(-0.4, 2)
        self.assertAlmostEqual(sum(a), 1)
        self.assertAlmostEqual(a[0], b[1])
        self.assertEqual(allocation(0, 9), (0.5, 0.5))

    def test_sensitivity(self):
        noise = (-0.4, -0.2, 0.2, 0.4)
        self.assertGreater(mean_displacement(0, noise, 5), mean_displacement(0, noise, 1))
        self.assertEqual(mean_displacement(0.2, (0, 0), 5), 0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            allocation(float("nan"), 1)
        with self.assertRaises(ValueError):
            mean_displacement(0, (), 1)
