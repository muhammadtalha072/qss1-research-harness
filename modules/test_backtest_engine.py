"""
QSS-1 · Module 4 tests
Run: python test_backtest_engine.py
Every trade outcome is verified against HAND-CALCULATED numbers on
constructed bar sequences — no trust without arithmetic.
"""

import numpy as np
import pandas as pd

from backtest_engine import (
    BacktestConfig, compute_metrics, run_backtest, simulate_trade,
)
from data_layer import TIMEFRAME_MS

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name, fn):
    try:
        fn()
        results.append((PASS, name))
    except AssertionError as e:
        results.append((FAIL, f"{name} -> {e}"))
    except Exception as e:  # noqa: BLE001
        results.append((FAIL, f"{name} -> unexpected {type(e).__name__}: {e}"))


def make_bars(path):
    """Build a tiny feature-like frame from a list of (o,h,l,c) tuples."""
    t0 = int(pd.Timestamp("2025-01-01", tz="UTC").timestamp() * 1000)
    df = pd.DataFrame(path, columns=["open", "high", "low", "close"])
    df["timestamp"] = t0 + np.arange(len(df)) * TIMEFRAME_MS["1h"]
    df["dt"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df["volume"] = 100.0
    df["atr_pct"] = 50.0        # NORMAL regime unless a test overrides
    return df


def long_setup(bar=0, entry=100.0, sl=95.0, tp=110.0):
    return pd.Series({
        "symbol": "TEST", "bar": bar,
        "dt": pd.Timestamp("2025-01-01", tz="UTC"),
        "direction": "long", "entry": entry, "sl": sl, "tp1": tp,
        "rr": (tp - entry) / (entry - sl), "weak_trend": False,
        "trigger": "test",
    })


NOCOST = BacktestConfig(taker_fee=0.0, slippage=0.0)


# ---------------------------------------------------------------- outcomes
def t_tp_hit_frictionless():
    bars = make_bars([(100,100,100,100), (100,104,99,103), (103,111,102,110)])
    tr = simulate_trade(bars, long_setup(), NOCOST)
    # risk 5, reward 10 -> exactly +2R with no costs
    assert tr["exit_reason"] == "tp" and np.isclose(tr["r_net"], 2.0), tr


def t_sl_hit_frictionless():
    bars = make_bars([(100,100,100,100), (100,101,98,99), (99,99,94,95)])
    tr = simulate_trade(bars, long_setup(), NOCOST)
    assert tr["exit_reason"] == "sl" and np.isclose(tr["r_net"], -1.0), tr


def t_pessimistic_both_touch():
    """One bar spans BOTH SL and TP -> must count as SL."""
    bars = make_bars([(100,100,100,100), (100,111,94,105)])
    tr = simulate_trade(bars, long_setup(), NOCOST)
    assert tr["exit_reason"] == "sl_pessimistic_bothtouch", tr
    assert np.isclose(tr["r_net"], -1.0), tr


def t_time_stop():
    flat = [(100,100.5,99.5,100)] * 30
    bars = make_bars([(100,100,100,100)] + flat)
    tr = simulate_trade(bars, long_setup(), NOCOST)
    assert tr["exit_reason"] == "time", tr
    assert tr["bars_held"] == 24, tr
    assert np.isclose(tr["r_net"], 0.0), tr


def t_short_mirror():
    setup = pd.Series({
        "symbol": "TEST", "bar": 0,
        "dt": pd.Timestamp("2025-01-01", tz="UTC"),
        "direction": "short", "entry": 100.0, "sl": 105.0, "tp1": 90.0,
        "rr": 2.0, "weak_trend": False, "trigger": "test",
    })
    bars = make_bars([(100,100,100,100), (100,101,95,96), (96,96,89,90)])
    tr = simulate_trade(bars, setup, NOCOST)
    assert tr["exit_reason"] == "tp" and np.isclose(tr["r_net"], 2.0), tr


def t_costs_hand_calculated():
    """Full cost arithmetic, verified by hand.
    fee 0.1% per side, slippage 0.1% per side, NORMAL regime.
    entry fill = 100*1.001 = 100.1 ; SL 95 ; TP 110
    risk/unit = 5.1
    TP exit fill = 110*0.999 = 109.89
    gross = 9.79 ; fees = 0.001*(100.1+109.89) = 0.20999
    net = 9.58001 ; R = 9.58001/5.1 = 1.87843...
    """
    cfg = BacktestConfig(taker_fee=0.001, slippage=0.001)
    bars = make_bars([(100,100,100,100), (100,104,99,103), (103,111,102,110)])
    tr = simulate_trade(bars, long_setup(), cfg)
    assert tr["exit_reason"] == "tp", tr
    assert np.isclose(tr["r_net"], 9.58001 / 5.1, atol=1e-4), \
        f"expected {9.58001/5.1:.4f}, got {tr['r_net']}"


def t_hot_regime_doubles_slippage():
    cfg = BacktestConfig(taker_fee=0.0, slippage=0.001, hot_slippage_mult=2.0)
    bars = make_bars([(100,100,100,100), (100,104,99,103), (103,111,102,110)])
    bars_hot = bars.copy()
    bars_hot["atr_pct"] = 90.0
    r_norm = simulate_trade(bars, long_setup(), cfg)["r_net"]
    r_hot = simulate_trade(bars_hot, long_setup(), cfg)["r_net"]
    assert r_hot < r_norm, f"HOT regime should cost more: {r_hot} vs {r_norm}"


# ---------------------------------------------------------------- portfolio
def t_single_position_rule():
    """Second setup arrives while first trade is open -> skipped."""
    bars = make_bars([(100,100,100,100)] + [(100,100.5,99.5,100)] * 30)
    feats = {"A": bars, "B": bars.copy()}
    s1 = long_setup(bar=0).to_dict();  s1["symbol"] = "A"
    s2 = long_setup(bar=5).to_dict();  s2["symbol"] = "B"
    s2["dt"] = bars["dt"].iloc[5]
    setups = pd.DataFrame([s1, s2])
    out = run_backtest(feats, setups, NOCOST)
    assert (out["status"] == "skipped_concurrent").sum() == 1, out["status"].tolist()
    out2 = run_backtest(feats, setups,
                        BacktestConfig(taker_fee=0, slippage=0,
                                       enforce_single_position=False))
    assert (out2["status"] == "filled").all(), "flag off should fill both"


def t_after_exit_next_setup_fills():
    """First trade hits TP quickly; a later setup must be allowed."""
    barsA = make_bars([(100,100,100,100), (100,111,99,110)] +
                      [(110,110.5,109.5,110)] * 30)
    s1 = long_setup(bar=0).to_dict(); s1["symbol"] = "A"
    s2 = long_setup(bar=10, entry=110.0, sl=105.0, tp=120.0).to_dict()
    s2.update(symbol="A", dt=barsA["dt"].iloc[10])
    setups = pd.DataFrame([s1, s2])
    out = run_backtest({"A": barsA}, setups, NOCOST)
    assert (out["status"] == "filled").all(), out[["status", "exit_reason"]].to_dict()


# ---------------------------------------------------------------- metrics
def t_metrics_hand_calculated():
    trades = pd.DataFrame({
        "status": ["filled"] * 4,
        "r_net": [2.0, -1.0, 2.0, -1.0],
        "dt": pd.date_range("2025-01-01", periods=4, freq="D", tz="UTC"),
        "bars_held": [3, 2, 3, 2],
        "exit_reason": ["tp", "sl", "tp", "sl"],
    })
    m = compute_metrics(trades, n_mc=100)
    assert m["n_trades"] == 4
    assert np.isclose(m["expectancy_R"], 0.5), m
    assert np.isclose(m["win_rate"], 0.5), m
    assert np.isclose(m["profit_factor"], 2.0), m
    assert np.isclose(m["total_R"], 2.0), m
    # equity path 2,1,3,2 -> peaks 2,2,3,3 -> max DD = 1
    assert np.isclose(m["max_dd_R_hist"], 1.0), m
    assert m["longest_loss_streak"] == 1, m
    # MC 95th percentile DD can never be below the best-case DD... sanity:
    assert m["max_dd_R_mc95"] >= 1.0, m



# ---------------------------------------------------------------- breakeven
def t_breakeven_saves_reversal():
    """Trade reaches +1R (bar closes), then reverses to entry -> exits ~0R
    with BE armed, instead of -1R."""
    cfg = BacktestConfig(taker_fee=0.0, slippage=0.0, breakeven_at_R=1.0)
    # entry 100, sl 95 (risk 5), tp 110. Bar1 reaches 105 (+1R) and closes;
    # bar2 falls back through entry to 97.
    bars = make_bars([(100,100,100,100), (100,105.5,99.5,105), (105,105,97,98)])
    tr = simulate_trade(bars, long_setup(), cfg)
    assert tr["exit_reason"] == "be", tr
    assert np.isclose(tr["r_net"], 0.0), tr
    # same path WITHOUT breakeven -> survives (no SL hit at 95): time/open
    tr2 = simulate_trade(bars, long_setup(), NOCOST)
    assert tr2["exit_reason"] == "time", tr2

def t_breakeven_not_intrabar():
    """A single bar that spikes to +1R and returns to entry must NOT be
    stopped at breakeven (activation is on close, next bar onward)."""
    cfg = BacktestConfig(taker_fee=0.0, slippage=0.0, breakeven_at_R=1.0)
    bars = make_bars([(100,100,100,100), (100,105.5,99.9,100.2),
                      (100.2,111,100.3,110)])
    tr = simulate_trade(bars, long_setup(), cfg)
    assert tr["exit_reason"] == "tp", tr   # spike bar didn't self-stop
    assert np.isclose(tr["r_net"], 2.0), tr

def t_breakeven_winner_unaffected():
    cfg = BacktestConfig(taker_fee=0.0, slippage=0.0, breakeven_at_R=1.0)
    bars = make_bars([(100,100,100,100), (100,104,99,103), (103,111,102,110)])
    tr = simulate_trade(bars, long_setup(), cfg)
    assert tr["exit_reason"] == "tp" and np.isclose(tr["r_net"], 2.0), tr


if __name__ == "__main__":
    check("TP hit -> exactly +2R (frictionless)", t_tp_hit_frictionless)
    check("SL hit -> exactly -1R (frictionless)", t_sl_hit_frictionless)
    check("both-touch bar -> pessimistic SL", t_pessimistic_both_touch)
    check("time stop after 24 bars, ~0R", t_time_stop)
    check("short trade mirrors long", t_short_mirror)
    check("costs match hand calculation", t_costs_hand_calculated)
    check("HOT regime doubles slippage", t_hot_regime_doubles_slippage)
    check("single-position rule skips concurrent setup", t_single_position_rule)
    check("setup after exit fills normally", t_after_exit_next_setup_fills)
    check("metrics match hand calculation", t_metrics_hand_calculated)


    check("breakeven: reversal after +1R exits ~0R", t_breakeven_saves_reversal)
    check("breakeven: never arms intrabar", t_breakeven_not_intrabar)
    check("breakeven: clean winner unaffected", t_breakeven_winner_unaffected)

    width = max(len(n) for _, n in results)
    print("\n" + "=" * (width + 8))
    for status, name in results:
        print(f"[{status}]  {name}")
    print("=" * (width + 8))
    failed = sum(1 for s, _ in results if s == FAIL)
    print(f"\n{len(results) - failed}/{len(results)} tests passed")
    raise SystemExit(1 if failed else 0)
