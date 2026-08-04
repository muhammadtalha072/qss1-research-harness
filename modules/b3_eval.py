"""
QSS-1 · Batch 3 · b3_eval — registered B3-1 evaluation surface
==============================================================
Single home for the two things the B3-1 run must not get wrong:
  1. the COMPLETE registered backtest configuration, and
  2. the registered PRIMARY dedup mode.

Authority: qss1_batch3_registration.md (canon-verified 8374 B, sha256
a3e4b769b2e56ca8…), lines cited per item below; design §4 for the
portfolio rule. Nothing here alters frozen v3.2.0 behaviour: this
module only CONSTRUCTS frozen objects and SELECTS registered modes.
It imports the frozen modules and modifies none of them.

Why this module exists (audit findings A-C2 / A-C4 / A-C5, 2026-07-23):
- `BacktestConfig` dataclass defaults are the v1/v2-era values, NOT the
  B3-1 registered values: `time_stop_bars` defaults to 24 (registered
  10) and `slippage` to 0.0003 (registered 0.0005). A default-
  constructed run silently violates the registration.
- The registered PRIMARY dedup ("one-signal-per-UTC-day per symbol")
  had no implementation in canon; the only dedup helper,
  `momentum_detector.apply_one_per_day`, is the GLOBAL rule, which the
  registration designates a SECONDARY diagnostic. The two modes are
  given unmistakable names here so they cannot be transposed.
"""
from __future__ import annotations

import pandas as pd

from backtest_engine import BacktestConfig
from momentum_detector import apply_one_per_day

# =====================================================================
# Registered B3-1 backtest configuration (registry-pinned by
# test_b3_eval.py; no config surface — callers use the constructor)
# =====================================================================
V32_BACKTEST_KWARGS: dict = {
    # registration L18 "exit variant A" (== dataclass default)
    "exit_variant": "A",
    # registration L18 "time_stop_bars=10" (dataclass default is 24)
    "time_stop_bars": 10,
    # registration L36 "fee 0.05%/side unchanged" (== dataclass default)
    "taker_fee": 0.0005,
    # registration L37 "slippage 0.05%/side base (vs 0.03% on majors)"
    # -- the paranoid-alt assumption; dataclass default is 0.0003
    "slippage": 0.0005,
    # registration L37-38 "doubled in HOT regime" (== dataclass default)
    "hot_slippage_mult": 2.0,
    # design §4 portfolio rule: max ONE open position across ALL
    # symbols (backtest_engine module docstring line 12; treated as
    # established law in qss1_amendment_v2.md line 61). Stated
    # explicitly so a future default change cannot alter B3-1 silently.
    "enforce_single_position": True,
}

# Values the frozen dataclass ships with that DIFFER from the
# registered B3-1 values. Pinned so that a change to frozen defaults
# (which would itself be an archive breach) fails the suite loudly.
FROZEN_DEFAULTS_THAT_DIFFER: dict = {
    "time_stop_bars": 24,
    "slippage": 0.0003,
}


def b31_backtest_config() -> BacktestConfig:
    """THE constructor for every B3-1 backtest call site.

    Use `run_backtest(feats, setups, b31_backtest_config())`. Never
    `BacktestConfig()` and never a partial constructor: the registered
    configuration spans six fields, two of which differ from the
    dataclass defaults.
    """
    return BacktestConfig(**V32_BACKTEST_KWARGS)


# =====================================================================
# Dedup modes (registration L18-21)
# =====================================================================
def dedup_per_symbol_per_day(setups: pd.DataFrame) -> pd.DataFrame:
    """PRIMARY evaluation mode (registration L18-19): keep only the
    FIRST setup per UTC day PER SYMBOL.

    Registration L19-21: "per-symbol dedup measures signal quality;
    the global one-per-day portfolio simulation is reported as a
    secondary diagnostic only." Ordering matches the frozen global
    helper: sort by `dt`, keep first.

    Note this is a SIGNAL-SET rule and is independent of the design §4
    portfolio rule, which is applied later inside `run_backtest` via
    `enforce_single_position`. Both apply to the primary run.
    """
    if setups.empty:
        return setups
    if "symbol" not in setups.columns:
        raise KeyError("dedup_per_symbol_per_day requires a 'symbol' "
                       "column (see run_backtest's contract)")
    s = setups.sort_values("dt").reset_index(drop=True)
    key = pd.DataFrame({
        "symbol": s["symbol"].to_numpy(),
        "day": pd.to_datetime(s["dt"], utc=True).dt.date.to_numpy(),
    })
    return s.loc[~key.duplicated(keep="first")].reset_index(drop=True)


def dedup_global_per_day(setups: pd.DataFrame) -> pd.DataFrame:
    """SECONDARY diagnostic (registration L20-21): the global
    one-per-day portfolio simulation. Delegates unchanged to the frozen
    `momentum_detector.apply_one_per_day` (charter §2). Reported
    alongside the primary result, never in place of it.
    """
    return apply_one_per_day(setups)
