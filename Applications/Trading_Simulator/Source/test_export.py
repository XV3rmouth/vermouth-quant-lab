import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from export import write_snapshot


class ExportTest(unittest.TestCase):
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            assets = [{"market": "KR", "code": "005930.KS", "name": "005930.KS",
                       "price_model": "yahoo-total-return-adjusted", "currency": "KRW",
                       "bars": [{"d": "2024-01-02", "o": 99, "h": 102, "l": 98, "c": 100, "v": 123}]}]
            (root / "source.txt").write_text("synthetic fixture", encoding="utf8")
            p = write_snapshot(root, assets, basis="price-only")
            data = json.loads(p.read_text())
            self.assertEqual(data["assets"], assets)
            self.assertEqual(data["version"], hashlib.sha256(json.dumps(assets, sort_keys=True).encode()).hexdigest())
            self.assertEqual(p.stem, data["version"])
            self.assertEqual(data["basis"], "price-only")
            (root / "source.txt").write_text(" ", encoding="utf8")
            with self.assertRaisesRegex(ValueError, "provenance"):
                write_snapshot(root, assets, basis="price-only")
