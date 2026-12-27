"""Self-contained, reproducible Windows portable archive. No network or npm."""

import base64
import hashlib
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
DIST = ROOT.parent


def read(name):
    return (ROOT / name).read_text(encoding="utf8")


def bundle():
    hashes = []

    def inline(match):
        script = read(match.group(1))
        if "</script" in script.lower():
            raise ValueError(match.group(1))
        digest = hashlib.sha256(script.encode()).digest()
        hashes.append("'sha256-" + base64.b64encode(digest).decode() + "'")
        return "<script>" + script + "</script>"

    html = re.sub(r'<script src="([^"]+)"></script>', inline, read("index.html"))
    html = re.sub(
        r'<link rel="stylesheet"[^>]+>',
        lambda _: "<style>" + read("style.css") + "</style>",
        html,
    )
    return html.replace(
        "connect-src", "script-src " + " ".join(hashes) + "; connect-src"
    )


if __name__ == "__main__":
    with ZipFile(DIST / "Dune-Windows.zip", "w") as archive:
        for name in (
            "index.html",
            "Dune.cmd",
            "Yahoo-Dataset.cmd",
            "yahoo_builder.py",
            "yahoo_gui.py",
            "yahoo_lookup.py",
            "yahoo_dates.py",
            "START_KO.txt",
            "VERSION",
            "README.md",
            "DESIGN.md",
            "VERIFICATION.md",
            "vendor/LICENSE.txt",
            "export.py",
        ):
            text = bundle() if name == "index.html" else read(name)
            if name.endswith((".cmd", ".txt")):
                text = text.replace("\n", "\r\n")
            if name == "START_KO.txt":
                text = "\ufeff" + text
            archive.writestr(
                ZipInfo("Dune/" + name), text.encode(), compress_type=ZIP_DEFLATED
            )

    path = DIST / "Dune-Windows.zip"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    (DIST / "Dune-Windows.zip.sha256").write_bytes(
        f"{digest}  {path.name}\n".encode()
    )
    print(read("VERSION").strip(), digest)
