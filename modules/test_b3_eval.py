"""Tests for b3_eval (registered B3-1 evaluation surface). House style."""
from __future__ import annotations

import sys

import pandas as pd

from backtest_engine import BacktestConfig
from b3_eval import (FROZEN_DEFAULTS_THAT_DIFFER, V32_BACKTEST_KWARGS,
                     b31_backtest_config, dedup_global_per_day,
                     dedup_per_symbol_per_day)
from momentum_detector import apply_one_per_day


def _setups(rows) -> pd.DataFrame:
    """rows = [(symbol, iso_dt), ...] -> setups frame with a payload
    column so column preservation is exercised."""
    return pd.DataFrame([
        {"symbol": s, "dt": pd.Timestamp(t, tz="UTC"), "tag": f"{s}@{t}"}
        for s, t in rows
    ])


# ---------------------------------------------------------------------
# Registry pins (registration 8374 B / a3e4b769b2e56ca8)
# ---------------------------------------------------------------------
def t_registry_pins_match_registration():
    assert V32_BACKTEST_KWARGS["exit_variant"] == "A"        # L18
    assert V32_BACKTEST_KWARGS["time_stop_bars"] == 10       # L18
    assert V32_BACKTEST_KWARGS["taker_fee"] == 0.0005        # L36
    assert V32_BACKTEST_KWARGS["slippage"] == 0.0005         # L37
    assert V32_BACKTEST_KWARGS["hot_slippage_mult"] == 2.0   # L37-38
    assert V32_BACKTEST_KWARGS["enforce_single_position"] is True  # design 4


def t_constructor_yields_registered_config():
    c = b31_backtest_config()
    for k, v in V32_BACKTEST_KWARGS.items():
        assert getattr(c, k) == v, f"{k}: {getattr(c, k)!r} != {v!r}"


def t_frozen_defaults_still_differ_as_recorded():
    # A-C2 / A-C5: the hazard this module exists to close. If frozen
    # defaults ever change, that is an archive breach -- fail loudly.
    d = BacktestConfig()
    for k, v in FROZEN_DEFAULTS_THAT_DIFFER.items():
        assert getattr(d, k) == v, (
            f"frozen default {k} changed: {getattr(d, k)!r} != {v!r} "
            f"-- investigate before proceeding")
        assert V32_BACKTEST_KWARGS[k] != v, f"{k} no longer differs"


def t_partial_constructor_is_insufficient():
    # The historic incantation leaves slippage at the majors value.
    legacy = BacktestConfig(exit_variant="A", time_stop_bars=10)
    assert legacy.slippage == 0.0003
    assert b31_backtest_config().slippage == 0.0005
    assert legacy != b31_backtest_config()


# ---------------------------------------------------------------------
# Dedup modes (registration L18-21)
# ---------------------------------------------------------------------
def t_primary_keeps_one_per_symbol_per_day():
    s = _setups([("AAAUSDT", "2021-01-01 01:00"),
                 ("AAAUSDT", "2021-01-01 09:00"),   # same sym+day -> drop
                 ("AAAUSDT", "2021-01-02 03:00"),   # next day     -> keep
                 ("BBBUSDT", "2021-01-01 05:00")])  # other symbol -> keep
    out = dedup_per_symbol_per_day(s)
    assert len(out) == 3
    assert list(out["tag"]) == ["AAAUSDT@2021-01-01 01:00",
                               "BBBUSDT@2021-01-01 05:00",
                               "AAAUSDT@2021-01-02 03:00"]


def t_primary_keeps_first_by_dt_not_input_order():
    s = _setups([("AAAUSDT", "2021-01-01 20:00"),
                 ("AAAUSDT", "2021-01-01 02:00")])   # earlier, listed 2nd
    out = dedup_per_symbol_per_day(s)
    assert len(out) == 1
    assert out.loc[0, "tag"] == "AAAUSDT@2021-01-01 02:00"


def t_primary_and_secondary_differ_on_the_same_input():
    # THE finding: same day, three symbols. Primary keeps all three
    # (signal quality); the global rule keeps one (portfolio sim).
    s = _setups([("AAAUSDT", "2021-01-01 01:00"),
                 ("BBBUSDT", "2021-01-01 02:00"),
                 ("CCCUSDT", "2021-01-01 03:00")])
    assert len(dedup_per_symbol_per_day(s)) == 3
    assert len(dedup_global_per_day(s)) == 1


def t_secondary_delegates_to_frozen_helper():
    s = _setups([("AAAUSDT", "2021-01-01 01:00"),
                 ("BBBUSDT", "2021-01-01 02:00"),
                 ("AAAUSDT", "2021-01-02 01:00")])
    assert dedup_global_per_day(s).equals(apply_one_per_day(s))


def t_primary_preserves_columns_and_handles_empty():
    s = _setups([("AAAUSDT", "2021-01-01 01:00")])
    assert list(dedup_per_symbol_per_day(s).columns) == list(s.columns)
    empty = s.iloc[0:0]
    assert len(dedup_per_symbol_per_day(empty)) == 0


def t_primary_requires_symbol_column():
    s = _setups([("AAAUSDT", "2021-01-01 01:00")]).drop(columns="symbol")
    try:
        dedup_per_symbol_per_day(s)
    except KeyError as e:
        assert "symbol" in str(e)
        return
    raise AssertionError("missing symbol column was accepted")


CHECKS = [
    ("PIN: V32 kwargs match the registration", t_registry_pins_match_registration),
    ("PIN: constructor yields the registered config",
     t_constructor_yields_registered_config),
    ("PIN: frozen defaults still differ as recorded (A-C2/A-C5)",
     t_frozen_defaults_still_differ_as_recorded),
    ("PIN: the legacy partial constructor is insufficient",
     t_partial_constructor_is_insufficient),
    ("DEDUP: primary keeps one per symbol per UTC day",
     t_primary_keeps_one_per_symbol_per_day),
    ("DEDUP: primary keeps FIRST by dt, not input order",
     t_primary_keeps_first_by_dt_not_input_order),
    ("DEDUP: primary and secondary differ on the same input (A-C4)",
     t_primary_and_secondary_differ_on_the_same_input),
    ("DEDUP: secondary delegates unchanged to the frozen helper",
     t_secondary_delegates_to_frozen_helper),
    ("DEDUP: primary preserves columns; empty passes through",
     t_primary_preserves_columns_and_handles_empty),
    ("DEDUP: primary requires a symbol column",
     t_primary_requires_symbol_column),
]


if __name__ == "__main__":
    passed = 0
    print("=" * 56)
    for name, fn in CHECKS:
        try:
            fn()
            print(f"[PASS]  {name}")
            passed += 1
        except Exception as e:  # noqa: BLE001
            print(f"[FAIL]  {name}: {type(e).__name__}: {e}")
    print("=" * 56)
    print(f"\n{passed}/{len(CHECKS)} tests passed")
    if passed != len(CHECKS):
        sys.exit(1)
