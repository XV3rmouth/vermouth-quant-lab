import argparse
from io import StringIO
from pathlib import Path
import pandas as pd
from prices import MAPPING, normalize, unique, save

def parse_daily(html, code):
    required = set(MAPPING)
    table = next((t for t in pd.read_html(StringIO(html)) if required.issubset(t.columns)), None)
    if table is None:
        raise ValueError("Daily price table missing")
    frame = normalize(table.dropna(subset=["날짜"]), code, "%Y.%m.%d")
    if frame.empty:
        raise ValueError("Empty daily snapshot")
    return frame

def update(frame, output):
    path = Path(output)
    if path.exists():
        old = pd.read_csv(path, dtype={"code": str, "date": str})
        if set(old.code) != set(frame.code):
            raise ValueError("Use a separate file per security")
        frame = unique(pd.concat([old, frame], ignore_index=True))
    save(frame, path)

def main():
    p = argparse.ArgumentParser()
    for name in ("input", "code", "output"):
        p.add_argument(name)
    p.add_argument("--encoding", default="utf-8-sig")
    a = p.parse_args()
    update(parse_daily(Path(a.input).read_text(encoding=a.encoding), a.code), a.output)

if __name__ == "__main__":
    main()
