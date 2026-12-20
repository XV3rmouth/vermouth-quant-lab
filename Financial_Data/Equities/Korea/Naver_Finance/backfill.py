import argparse
import ast
from pathlib import Path
import pandas as pd
from prices import normalize, save

def parse_chart(text, code, start, end):
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    if start > end:
        raise ValueError("Invalid date range")
    rows = ast.literal_eval(text.strip())
    if not isinstance(rows, list) or len(rows) < 2:
        raise ValueError("Empty chart response")
    frame = normalize(pd.DataFrame(rows[1:], columns=rows[0]), code, "%Y%m%d")
    frame = frame[pd.to_datetime(frame.date).between(start, end)]
    if frame.empty:
        raise ValueError("No observations in requested range")
    return frame

def main():
    p = argparse.ArgumentParser()
    for name in ("input", "code", "start", "end", "output"):
        p.add_argument(name)
    a = p.parse_args()
    save(parse_chart(Path(a.input).read_text(encoding="utf-8-sig"), a.code, a.start, a.end), a.output)

if __name__ == "__main__":
    main()
