import unittest

from make_snapshot import snapshot


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.bar = {"market": "KR", "code": "DEMO", "name": "Synthetic", "date": "2020-01-02",
                    "open": "10", "high": "12", "low": "9", "close": "11", "volume": "100"}

    def test_canonical_order(self):
        later = dict(self.bar, date="2020-01-03")
        self.assertEqual(snapshot([later, self.bar]), snapshot([self.bar, later]))
        self.assertEqual(snapshot([self.bar])["basis"], "price-only")

    def test_invalid_rows(self):
        for patch in ({"low": "11"}, {"high": "nan"}, {"volume": "0"}, {"volume": "1.5"},
                      {"date": "2020-02-30"}, {"code": "<script>"}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                snapshot([dict(self.bar, **patch)])

    def test_empty_duplicate(self):
        for rows in ([], [self.bar, self.bar]):
            with self.assertRaises(ValueError):
                snapshot(rows)


if __name__ == "__main__":
    unittest.main()
