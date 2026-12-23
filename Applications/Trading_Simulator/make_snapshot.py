"""Convert user-authorized raw OHLCV CSV into local-currency replay JSON."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from datetime import date
from pathlib import Path


def snapshot(rows):
    assets = {}
    for row in rows:
        market, code, name = (row[k].strip() for k in ("market", "code", "name"))
        if market not in ("KR", "US", "JP") or not re.fullmatch(r"[A-Za-z0-9.-]+", code) or not name:
            raise ValueError("Invalid instrument")
        day = date.fromisoformat(row["date"])
        if day.isoformat() != row["date"]:
            raise ValueError("Date must be YYYY-MM-DD")
        o, h, l, c = (float(row[k]) for k in ("open", "high", "low", "close"))
        volume = int(row["volume"])
        if not all(math.isfinite(x) and x > 0 for x in (o, h, l, c)) or l > min(o, c) or h < max(o, c):
            raise ValueError("Invalid OHLC")
        if not 0 < volume <= 2**53 - 1:
            raise ValueError("Price-only mode requires positive safe integer volume")
        asset = assets.setdefault((market, code), {"market": market, "code": code, "name": name, "bars": []})
        if asset["name"] != name:
            raise ValueError("Inconsistent name")
        asset["bars"].append(dict(d=day.isoformat(), o=o, h=h, l=l, c=c, v=volume))
    if not assets:
        raise ValueError("No rows")
    output = {"schema": 1, "basis": "price-only", "assets": [assets[key] for key in sorted(assets)]}
    for asset in output["assets"]:
        asset["bars"].sort(key=lambda bar: bar["d"])
        dates = [bar["d"] for bar in asset["bars"]]
        if len(set(dates)) != len(dates):
            raise ValueError("Duplicate date")
    payload = json.dumps(output, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    output["version"] = hashlib.sha256(payload.encode()).hexdigest()
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.csv_file.open(encoding="utf-8-sig", newline="") as source:
        result = snapshot(csv.DictReader(source))
    with args.output.open("x", encoding="utf-8") as dest:
        json.dump(result, dest, ensure_ascii=False, allow_nan=False)


if __name__ == "__main__":
    main()
