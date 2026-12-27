import unittest

from exercise import execute


class OrderTests(unittest.TestCase):
    def test_cash_limited_buy_and_fees(self):
        self.assertEqual(execute(2500, 2, 20, 500, 10, 5), (480, 6, 4))
        self.assertEqual(execute(480, 6, 20, 500, 10, 5), (480, 6, 0))

    def test_inventory_and_cap(self):
        self.assertEqual(execute(480, 6, -20, 500, 10, 5), (3450, 0, -6))
        self.assertEqual(execute(10000, 0, 20, 500, 3), (8500, 3, 3))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            execute(-1, 0, 1, 100, 2)
        with self.assertRaises(ValueError):
            execute(100, 0, 2, 100, 2, 100)
