import re
import tempfile
from pathlib import Path
import pandas as pd

COLUMNS = ["date", "code", "open", "high", "low", "close", "volume"]
MAPPING = {"날짜":"date", "시가":"open", "고가":"high", "저가":"low", "종가":"close", "거래량":"volume"}

def normalize(frame, code, date_format):
    if not re.fullmatch(r"[0-9A-Z]{6}", code):
        raise ValueError("Expected a six-character security code")
    frame = frame.rename(columns=MAPPING).copy()
    frame["code"] = code
    frame = frame[COLUMNS].copy()
    frame["date"] = pd.to_datetime(frame["date"].astype(str), format=date_format, errors="raise").dt.strftime("%Y-%m-%d")
    for col in COLUMNS[2:]:
        frame[col] = pd.to_numeric(frame[col].astype(str).str.replace(",", "", regex=False), errors="raise")
        if frame[col].isna().any() or frame[col].isin([float("inf"), -float("inf")]).any() or frame[col].lt(0).any():
            raise ValueError(f"Invalid {col}")
    return unique(frame)

def unique(frame):
    frame = frame[COLUMNS].drop_duplicates()
    if frame.duplicated(["date", "code"]).any():
        raise ValueError("Conflicting observations")
    return frame.sort_values(["date", "code"]).reset_index(drop=True)

def save(frame, output):
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         dir=path.parent, suffix=".tmp", delete=False) as handle:
            tmp = Path(handle.name)
            frame.to_csv(handle, index=False)
        tmp.replace(path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
