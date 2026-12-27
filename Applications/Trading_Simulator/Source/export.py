"""Portable snapshot serialization; no database or network access."""

import datetime as dt
import hashlib
import json


def write_snapshot(folder, assets, *, basis="raw"):
    version = hashlib.sha256(json.dumps(assets, sort_keys=True).encode()).hexdigest()
    source = (folder / "source.txt").read_text(encoding="utf8")
    if not source.strip():
        raise ValueError("Missing provenance")
    payload = {
        "schema": 1,
        "version": version,
        "created": dt.datetime.now(dt.UTC).isoformat(),
        "source": source,
        "basis": basis,
        "assets": assets,
    }
    path = folder / (version + ".dune")
    path.write_text(json.dumps(payload, allow_nan=False), encoding="utf8")
    return path

