from __future__ import annotations

import time

from config import AnalysisConfig, DBConfig
from data import (
    apply_universe_filters,
    attach_forward_returns,
    build_controls,
    build_engine,
    load_formation_panel,
    load_full_month_end_prices,
    load_indicator_panel,
    load_month_end_calendar,
)
from decile import run_decile_analysis
from diagnosis import run_diagnosis
from fmb import run_basic_fmb, run_controlled_fmb
from robustness import run_robustness


def main() -> None:
    t0 = time.time()

    db_cfg = DBConfig()
    cfg = AnalysisConfig()
    cfg.output_dir.mkdir(parents=True, exist_ok=True)

    engine = build_engine(db_cfg)

    print("[1/9] Loading month-end calendar...")
    calendar = load_month_end_calendar(engine, cfg)

    print("[2/9] Loading eligible non-financial formation universe...")
    formation_raw = load_formation_panel(engine, cfg)

    print("[3/9] Loading full month-end prices for exact t+1 price lookup...")
    full_prices = load_full_month_end_prices(engine, cfg)

    print("[4/9] Attaching exact next-month-end returns...")
    base_panel = attach_forward_returns(
        formation=formation_raw,
        calendar=calendar,
        full_prices=full_prices,
        eligible_panel=formation_raw,
    )

    print("[5/9] Applying common base filters...")
    base_panel = apply_universe_filters(
        base_panel,
        min_market_cap=cfg.min_market_cap,
        min_price=cfg.min_price,
        preferred_filter_mode=cfg.preferred_filter_mode,
    )

    print("[6/9] Running Decile analysis...")
    decile_result = run_decile_analysis(
        base_panel,
        formation_raw,
        nw_lags=cfg.nw_lags,
        output_path=cfg.output_dir / "small_cap_decile.xlsx",
    )

    print("[7/9] Running Diagnosis and Robustness analyses...")
    run_diagnosis(
        decile_result["panel"],
        winsor_lower=cfg.winsor_lower,
        winsor_upper=cfg.winsor_upper,
        nw_lags=cfg.nw_lags,
        top_n_winners=cfg.top_n_winners,
        output_path=cfg.output_dir / "small_cap_diagnosis.xlsx",
    )
    run_robustness(
        base_panel,
        winsor_lower=cfg.winsor_lower,
        winsor_upper=cfg.winsor_upper,
        nw_lags=cfg.nw_lags,
        output_path=cfg.output_dir / "small_cap_robustness.xlsx",
    )

    print("[8/9] Running basic Fama-MacBeth analysis...")
    run_basic_fmb(
        base_panel,
        winsor_lower=cfg.winsor_lower,
        winsor_upper=cfg.winsor_upper,
        min_obs_per_month=cfg.fmb_min_obs_per_month,
        nw_lags=cfg.nw_lags,
        output_path=cfg.output_dir / "small_cap_fmb.xlsx",
    )

    print("[9/9] Building controls and running Controlled Fama-MacBeth...")
    indicator = load_indicator_panel(engine, cfg)
    control_panel = build_controls(base_panel, indicator)

    run_controlled_fmb(
        control_panel,
        microcap_exclude_pct=cfg.controlled_microcap_exclude_pct,
        min_price=cfg.min_price,
        preferred_filter_mode=cfg.preferred_filter_mode,
        winsor_lower=cfg.winsor_lower,
        winsor_upper=cfg.winsor_upper,
        min_obs_per_month=cfg.controlled_fmb_min_obs_per_month,
        nw_lags=cfg.nw_lags,
        output_path=cfg.output_dir / "small_cap_controlled_fmb.xlsx",
    )

    elapsed = time.time() - t0
    print(f"[DONE] All analyses completed. elapsed_sec={elapsed:,.2f}")
    print(f"[DONE] Output directory: {cfg.output_dir.resolve()}")


if __name__ == "__main__":
    main()
