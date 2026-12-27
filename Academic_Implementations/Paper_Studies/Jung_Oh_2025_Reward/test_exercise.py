import unittest

from exercise import exposure, prior_window_exposure


class ExposureTests(unittest.TestCase):
    def test_known_slopes(self):
        f = (-0.02, 0.01, 0.03, -0.01, 0.02, 0.04)
        a = tuple(2 * x for x in f[:3]) + tuple(-x for x in f[3:])
        self.assertAlmostEqual(exposure(f[:3], a[:3]), 2)
        self.assertAlmostEqual(prior_window_exposure(f, a, 6, 3), -1)

    def test_future_values_do_not_matter(self):
        f = (1, 2, 3, 4, 5)
        self.assertAlmostEqual(prior_window_exposure(f, (2, 4, 6, 8, 10), 3, 3), 2)
        self.assertAlmostEqual(prior_window_exposure(f, (2, 4, 6, -99, 99), 3, 3), 2)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            exposure((1, 1), (1, 2))
        with self.assertRaises(ValueError):
            prior_window_exposure((1, 2), (1, 2), 1, 2)
