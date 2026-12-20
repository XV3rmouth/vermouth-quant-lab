from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class DBConfig:
    """MariaDB connection settings.

    Password is intentionally not hard-coded.
    Set RESEARCH_DB_PASSWORD in the environment before execution.
    """
    user: str = os.getenv("RESEARCH_DB_USER", "")
    password: str = os.getenv("RESEARCH_DB_PASSWORD", "")
    host: str = os.getenv("RESEARCH_DB_HOST", "127.0.0.1")
    port: int = int(os.getenv("RESEARCH_DB_PORT", "3306"))
    database: str = os.getenv("RESEARCH_DB_NAME", "")
    charset: str = "utf8mb4"


@dataclass(frozen=True)
class AnalysisConfig:
    start_date: str = "2010-01-01"
    end_date: str = "2025-12-31"
    output_dir: Path = Path("outputs")

    # Common robustness settings
    winsor_lower: float = 0.01
    winsor_upper: float = 0.99
    nw_lags: int = 3

    # Basic universe filters
    min_market_cap: Optional[float] = None
    min_price: Optional[float] = None
    preferred_filter_mode: str = "none"  # none | name_heuristic

    # Fama-MacBeth
    fmb_min_obs_per_month: int = 30
    controlled_fmb_min_obs_per_month: int = 50
    controlled_microcap_exclude_pct: float = 0.03

    # Diagnosis
    top_n_winners: int = 200
