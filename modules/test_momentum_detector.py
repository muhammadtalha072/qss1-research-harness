"""
QSS-1 · Momentum detector tests (charter v3.1)
Gate-isolation strategy: build a realistic frame, then INJECT controlled
values into the feature columns the gates read — so each gate is tested
surgically. Plus the traditional truncation no-lookahead test.
"""
import numpy as np
import pandas as pd

from data_layer import TIMEFRAME_MS, COLUMNS
from momentum_detector import (
    MomentumConfig, apply_one_per_day, detect_momentum_setups,
)

PASS, FAIL = "PASS", "FAIL"; results = []

def check(name, fn):
    try: fn(); results.append((PASS, name))
    except AssertionError as e: results.append((FAIL, f"{name} -> {e}"))
    except Exception as e: results.append((FAIL, f"{name} -> {type(e).__name__}: {e}"))


def make_frame(n=200, base=100.0, seed=0):
    """Feature-frame skeleton with controllable columns. Price is a calm
    band around `base` unless overridden."""
    rng = np.random.default_rng(seed)
    close = base + rng.normal(0, 0.2, n).cumsum() * 0.1
    t0 = int(pd.Timestamp("2025-01-01", tz="UTC").timestamp() * 1000)
    f = pd.DataFrame({
        "timestamp": t0 + np.arange(n) * TIMEFRAME_MS["4h"],
        "open": np.r_[close[0], close[:-1]],
        "high": close + 0.3, "low": close - 0.3,
        "close": close, "volume": 100.0,
    })[COLUMNS]
    f["dt"] = pd.to_datetime(f["timestamp"], unit="ms", utc=True)
    # injected feature columns (gates read these)
    f["atr_pct"] = 60.0          # default: NOT compressed
    f["bbw_pct"] = 60.0
    f["vol_ratio_20"] = 1.0      # default: volume gate fails
    f["atr14"] = 1.0
    f["synthetic"] = 0
    return f


def inject_setup(f, i=150, run=12, direction="long", vol=1.5):
    """Make bars [i-run, i-1] compressed and bar i an ignition."""
    f.loc[i - run : i - 1, ["atr_pct", "bbw_pct"]] = 10.0
    rng_high = f["high"].iloc[i - run : i].max()
    rng_low = f["low"].iloc[i - run : i].min()
    if direction == "long":
        f.loc[i, "close"] = rng_high + 1.0
        f.loc[i, "high"] = f.loc[i, "close"] + 0.2
        f.loc[i, "low"] = rng_high - 0.5
    else:
        f.loc[i, "close"] = rng_low - 1.0
        f.loc[i, "low"] = f.loc[i, "close"] - 0.2
        f.loc[i, "high"] = rng_low + 0.5
    f.loc[i, "open"] = (rng_high + rng_low) / 2
    f.loc[i, "vol_ratio_20"] = vol
    return f


# ---------------------------------------------------------------- gates
def t_long_breakout_detected():
    f = inject_setup(make_frame(), direction="long")
    st = detect_momentum_setups(f)
    assert len(st) == 1 and st.iloc[0]["direction"] == "long", st.to_dict("records")
    assert st.iloc[0]["compression_bars"] == 12

def t_short_mirror():
    f = inject_setup(make_frame(seed=1), direction="short")
    st = detect_momentum_setups(f)
    assert len(st) == 1 and st.iloc[0]["direction"] == "short", st.to_dict("records")

def t_run_too_short_rejected():
    f = inject_setup(make_frame(seed=2), run=9)     # < min 10
    st = detect_momentum_setups(f)
    assert len(st) == 0, f"9-bar compression must fail Gate 1: {len(st)}"

def t_close_inside_range_rejected():
    f = make_frame(seed=3)
    f = inject_setup(f, direction="long")
    i = 150
    rng_high = f["high"].iloc[138:150].max()
    f.loc[i, "close"] = rng_high - 0.1               # back inside
    f.loc[i, "high"] = rng_high + 0.5                # wick above doesn't count
    st = detect_momentum_setups(f)
    assert len(st) == 0, "wick beyond range without close must fail Gate 2"

def t_volume_gate():
    f = inject_setup(make_frame(seed=4), vol=1.1)    # < 1.3
    st = detect_momentum_setups(f)
    assert len(st) == 0, "volume 1.1x must fail the 1.3x gate"

def t_partial_compression_break_rejected():
    """One un-compressed bar inside the run resets it."""
    f = inject_setup(make_frame(seed=5), run=12)
    f.loc[145, ["atr_pct", "bbw_pct"]] = 60.0        # hole in the run
    st = detect_momentum_setups(f)
    assert len(st) == 0, "broken compression run must fail Gate 1"

def t_geometry_symmetric_exact():
    for d, seed in [("long", 6), ("short", 7)]:
        f = inject_setup(make_frame(seed=seed), direction=d)
        s = detect_momentum_setups(f).iloc[0]
        reward = abs(s["tp1"] - s["entry"]); risk = abs(s["entry"] - s["sl"])
        assert np.isclose(reward, risk), f"{d}: reward {reward} != risk {risk}"
        if d == "long":
            assert s["sl"] < s["entry"] < s["tp1"]
            # stop is 1 ATR beyond the breakout bar's LOW (charter wording)
            assert np.isclose(s["sl"], f.loc[150, "low"] - 1.0), s["sl"]
        else:
            assert s["tp1"] < s["entry"] < s["sl"]
            assert np.isclose(s["sl"], f.loc[150, "high"] + 1.0), s["sl"]

def t_quarantine():
    f = inject_setup(make_frame(seed=8))
    f.loc[140, "synthetic"] = 1                      # within 30 bars of 150
    st = detect_momentum_setups(f)
    assert len(st) == 0, "setup within quarantine window must be suppressed"

def t_nan_percentiles_skipped():
    f = inject_setup(make_frame(seed=9))
    f.loc[138:149, "atr_pct"] = np.nan               # warm-up NaNs
    st = detect_momentum_setups(f)
    assert len(st) == 0, "NaN percentile bars must not count as compressed"

# ---------------------------------------------------------------- one/day
def t_one_per_day():
    dts = pd.to_datetime([
        "2025-01-01 04:00", "2025-01-01 12:00", "2025-01-01 20:00",
        "2025-01-02 08:00",
    ], utc=True)
    s = pd.DataFrame({"dt": dts, "symbol": ["A", "B", "A", "C"],
                      "entry": [1, 2, 3, 4]})
    kept = apply_one_per_day(s)
    assert len(kept) == 2, kept
    assert kept["entry"].tolist() == [1, 4], "must keep first per UTC day"

def t_one_per_day_empty():
    assert apply_one_per_day(pd.DataFrame()).empty

# ---------------------------------------------------------------- THE BIG ONE
def t_no_lookahead_truncation():
    """Setups found in a full run must be identical when data ends at the
    setup bar — for several injected scenarios."""
    for seed, d in [(10, "long"), (11, "short"), (12, "long")]:
        f = inject_setup(make_frame(n=200, seed=seed), direction=d)
        st = detect_momentum_setups(f)
        assert len(st) == 1
        b = int(st.iloc[0]["bar"])
        part = f.iloc[: b + 1].copy()
        st_part = detect_momentum_setups(part)
        assert len(st_part) == 1 and int(st_part.iloc[0]["bar"]) == b, \
            f"setup vanished under truncation (seed {seed})"
        for col in ["direction", "entry", "sl", "tp1"]:
            assert st_part.iloc[0][col] == st.iloc[0][col], \
                f"LOOKAHEAD: {col} changed under truncation"

# ---------------------------------------------------------------- integration
def t_realistic_pipeline_smoke():
    """Full pipeline on synthetic 1h->4h data: must run clean end to end
    and produce only sane geometry (count itself may be zero — synthetic
    random walks rarely coil-and-break)."""
    from test_setup_detector_helpers import make_market
    from data_layer import resample
    from feature_engine import build_features
    df = make_market(n=24 * 300, drift=0.0002, seed=13)
    f4 = build_features(resample(df, "4h"), "4h")
    f4["dt"] = pd.to_datetime(f4["timestamp"], unit="ms", utc=True)
    st = detect_momentum_setups(f4)
    for _, s in st.iterrows():
        assert np.isclose(abs(s["tp1"] - s["entry"]), abs(s["entry"] - s["sl"]))
    print(f"      (smoke: {len(st)} setups on synthetic data)")

if __name__ == "__main__":
    check("long breakout detected", t_long_breakout_detected)
    check("short mirror", t_short_mirror)
    check("compression run < 10 rejected", t_run_too_short_rejected)
    check("wick-beyond without close rejected", t_close_inside_range_rejected)
    check("volume 1.3x gate enforced", t_volume_gate)
    check("broken compression run rejected", t_partial_compression_break_rejected)
    check("geometry exactly symmetric + charter stop", t_geometry_symmetric_exact)
    check("quarantine suppresses post-outage setups", t_quarantine)
    check("NaN percentiles never count as compressed", t_nan_percentiles_skipped)
    check("one-per-day keeps first per UTC day", t_one_per_day)
    check("one-per-day handles empty", t_one_per_day_empty)
    check("NO-LOOKAHEAD: truncation test", t_no_lookahead_truncation)
    check("realistic pipeline smoke test", t_realistic_pipeline_smoke)

    w = max(len(n) for _, n in results); print("\n" + "=" * (w + 8))
    for s, n in results: print(f"[{s}]  {n}")
    print("=" * (w + 8)); f = sum(1 for s, _ in results if s == FAIL)
    print(f"\n{len(results) - f}/{len(results)} tests passed")
    raise SystemExit(1 if f else 0)
