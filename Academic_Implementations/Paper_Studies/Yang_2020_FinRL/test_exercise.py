import unittest

from exercise import choose, evaluate_selected, validation_score


class SelectionTests(unittest.TestCase):
    def test_validation_selection(self):
        validation = {"A": (0.01, 0.02, 0.03), "B": (-0.02, 0.04, 0.01)}
        self.assertEqual(choose(validation), "A")
        self.assertAlmostEqual(evaluate_selected("A", {"A": (0.03, -0.04)}), -0.0112)

    def test_tie_break(self):
        self.assertEqual(choose({"B": (0.01, 0.02), "A": (0.01, 0.02)}), "A")

    def test_invalid(self):
        for values in ((0.01,), (0.01, 0.01), (0.01, -1)):
            with self.assertRaises(ValueError):
                validation_score(values)
