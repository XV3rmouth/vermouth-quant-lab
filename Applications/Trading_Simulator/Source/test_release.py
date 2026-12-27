"""Release artifact integrity and optional offline Yahoo browser smoke."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import build
from test_yahoo import DAYS, FIRST, LAST, TODAY, dataset
from yahoo_builder import build_dataset

ROOT = Path(__file__).resolve().parent
DIST = ROOT.parent
EXPECTED = {"index.html", "Dune.cmd", "Yahoo-Dataset.cmd", "yahoo_builder.py",
            "yahoo_gui.py", "yahoo_lookup.py", "yahoo_dates.py", "START_KO.txt", "VERSION", "README.md", "DESIGN.md",
            "VERIFICATION.md", "vendor/LICENSE.txt", "export.py"}


class LocalPackage(unittest.TestCase):
    def test_archive(self):
        p = DIST / "Dune-Windows.zip"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),
                         (DIST / "Dune-Windows.zip.sha256").read_text().split()[0])
        with ZipFile(p) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()), {"Dune/" + f for f in EXPECTED})
            for f in EXPECTED:
                t = build.bundle() if f == "index.html" else build.read(f)
                if f.endswith((".cmd", ".txt")):
                    t = t.replace("\n", "\r\n")
                if f == "START_KO.txt":
                    t = "\ufeff" + t
                self.assertEqual(z.read("Dune/" + f), t.encode(), f)

    def test_no_db_collection(self):
        for name in ("Prepare.cmd", "prepare.py", "arthur.py", "test_arthur.py"):
            self.assertFalse((ROOT / name).exists())
        for name in ("export.py", "yahoo_builder.py", "yahoo_gui.py", "Yahoo-Dataset.cmd"):
            s = (ROOT / name).read_text().lower()
            for marker in ("pymysql", "arthur_db_", "kis_daily_price", "arthur_global_ohlcv"):
                self.assertNotIn(marker, s)

    def test_extracted_builder_is_standalone(self):
        with tempfile.TemporaryDirectory() as tmp:
            with ZipFile(DIST / "Dune-Windows.zip") as z:
                z.extractall(tmp)
            result = subprocess.run([sys.executable, "yahoo_builder.py", "--help"],
                                    cwd=Path(tmp) / "Dune", capture_output=True, text=True, check=True)
            self.assertIn("--tickers", result.stdout)
            self.assertIn("--acknowledge-provider-terms", result.stdout)
            subprocess.run([sys.executable, "-c", "import yahoo_gui, yahoo_lookup, yahoo_dates"],
                           cwd=Path(tmp) / "Dune", capture_output=True, check=True)

    @unittest.skipUnless(os.getenv("SMOKE") == "1", "set SMOKE=1 for offline browser restart")
    def test_portable(self):
        from desktop_check import check
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with ZipFile(DIST / "Dune-Windows.zip") as z:
                html = Path(z.extract("Dune/index.html", root))
            p = build_dataset("AAPL,005930.KS,7203.T", str(FIRST), str(LAST), root,
                authorized=True, fetch=lambda t, *_: dataset(t, {"AAPL":"US","005930.KS":"KR","7203.T":"JP"}[t]),
                calendar=lambda *_: DAYS, today=TODAY, progress=lambda _: None)
            check(html, p, fixture=True, limited=True)
            r = json.loads((p.parent / "browser.report.json").read_text())
            self.assertEqual(r["status"], "SYNTHETIC_PASS")
            self.assertEqual(len(r["instruments"]), 3)

if __name__ == "__main__":
    unittest.main()
