"""
QSS-1 · Module 3 tests
Run: python test_setup_detector.py
Strategy: generate realistic trending synthetic data, run the full
pipeline (features -> swings -> setups), and verify gate behavior,
geometry sanity, long/short mirror symmetry, and no-lookahead.
"""

import numpy as np
import pandas as pd

from data_layer import COLUMNS, TIMEFRAME_MS
from feature_engine import build_features, build_swings
from setup_detector import SetupConfig, detect_setups, last_completed_4h_index
from data_layer import resample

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


def make_market(n=4000, drift=0.0006, seed=3, base=50_000.0):
    """Synthetic market: random walk + drift, with volume tied to candle
    body so engulfing bars naturally carry volume spikes (as in reality).
    drift > 0 -> uptrending market, < 0 -> downtrending, 0 -> chop.
    """
    rng = np.random.default_rng(seed)
    rets = rng.normal(drift, 0.006, n)
    close = base * np.cumprod(1 + rets)
    open_ = np.r_[close[0], close[:-1]]
    spread = np.abs(rng.normal(0, 0.002, n))
    high = np.maximum(open_, close) * (1 + spread)
    low = np.minimum(open_, close) * (1 - np.abs(rng.normal(0, 0.002, n)))
    body_pct = np.abs(close - open_) / close
    vol = 200 + 60_000 * body_pct + rng.uniform(0, 60, n)
    t0 = int(pd.Timestamp("2024-01-01", tz="UTC").timestamp() * 1000)
    df = pd.DataFrame({
        "timestamp": t0 + np.arange(n) * TIMEFRAME_MS["1h"],
        "open": open_, "high": high, "low": low, "close": close,
        "volume": vol,
    })[COLUMNS]
    return df


def full_pipeline(df, cfg=SetupConfig()):
    f1 = build_features(df, "1h")
    f4 = build_features(resample(df, "4h"), "4h")
    s1 = build_swings(f1, k=cfg.swing_k)
    s4 = build_swings(f4, k=cfg.swing_k)
    setups = detect_setups(f1, f4, s1, s4, cfg)
    return f1, f4, s1, s4, setups


# ---------------------------------------------------------------- helpers
def t_4h_alignment():
    """1H bar closing at 13:00 must see the 4H candle 08:00-12:00 as the
    last completed one, NOT the forming 12:00-16:00 candle."""
    t0 = int(pd.Timestamp("2024-01-01", tz="UTC").timestamp() * 1000)
    ts4 = np.array([t0 + k * TIMEFRAME_MS["4h"] for k in range(6)])
    close_1h_13 = t0 + 13 * TIMEFRAME_MS["1h"]
    j = last_completed_4h_index(close_1h_13, ts4)
    assert j == 2, f"expected index 2 (08:00 candle), got {j}"
    # exactly at 12:00 close, the 08:00-12:00 candle just completed
    close_1h_12 = t0 + 12 * TIMEFRAME_MS["1h"]
    assert last_completed_4h_index(close_1h_12, ts4) == 2


# ---------------------------------------------------------------- gates
def t_uptrend_produces_longs_only_mostly():
    df = make_market(drift=0.0008, seed=11)
    *_, setups = full_pipeline(df)
    assert len(setups) > 0, "strong uptrend produced zero setups"
    longs = (setups["direction"] == "long").mean()
    assert longs > 0.8, f"uptrend should be mostly longs, got {longs:.0%} long"


def t_downtrend_produces_shorts_only_mostly():
    df = make_market(drift=-0.0008, seed=12)
    *_, setups = full_pipeline(df)
    assert len(setups) > 0, "strong downtrend produced zero setups"
    shorts = (setups["direction"] == "short").mean()
    assert shorts > 0.8, f"downtrend should be mostly shorts, got {shorts:.0%} short"


def t_geometry_sane():
    for drift, seed in [(0.0008, 11), (-0.0008, 12)]:
        df = make_market(drift=drift, seed=seed)
        *_, setups = full_pipeline(df)
        for _, s in setups.iterrows():
            if s["direction"] == "long":
                assert s["sl"] < s["entry"] < s["tp1"], f"bad long geometry: {s.to_dict()}"
            else:
                assert s["tp1"] < s["entry"] < s["sl"], f"bad short geometry: {s.to_dict()}"
            assert s["rr"] >= 1.5, f"RR below minimum slipped through: {s['rr']}"
            assert 0.30 <= s["pullback_depth"] <= 0.70, \
                f"pullback depth outside gate: {s['pullback_depth']}"


def t_rr_gate_enforced():
    """Raising min_rr must strictly reduce (or keep) setup count, and all
    survivors must satisfy the higher bar."""
    df = make_market(drift=0.0008, seed=11)
    f1 = build_features(df, "1h")
    f4 = build_features(resample(df, "4h"), "4h")
    s1 = build_swings(f1, k=2.0)
    s4 = build_swings(f4, k=2.0)
    lo = detect_setups(f1, f4, s1, s4, SetupConfig(min_rr=1.5))
    hi = detect_setups(f1, f4, s1, s4, SetupConfig(min_rr=2.5))
    assert len(hi) <= len(lo), "stricter RR produced MORE setups?"
    if len(hi):
        assert (hi["rr"] >= 2.5).all(), "RR gate leak"


def t_volume_gate_enforced():
    df = make_market(drift=0.0008, seed=11)
    f1 = build_features(df, "1h")
    f4 = build_features(resample(df, "4h"), "4h")
    s1 = build_swings(f1, k=2.0)
    s4 = build_swings(f4, k=2.0)
    normal = detect_setups(f1, f4, s1, s4, SetupConfig(vol_trigger=1.2))
    impossible = detect_setups(f1, f4, s1, s4, SetupConfig(vol_trigger=99.0))
    assert len(impossible) == 0, "volume gate not enforced"
    assert len(normal) > 0


def t_chop_produces_few_setups():
    """No drift + noise -> 4H trend gate should block nearly everything."""
    df = make_market(drift=0.0, seed=13)
    *_, setups = full_pipeline(df)
    per_1000 = len(setups) / (len(df) / 1000)
    assert per_1000 < 5, f"chop market produced too many setups: {per_1000:.1f}/1000 bars"


def t_synthetic_candles_never_trigger():
    df = make_market(drift=0.0008, seed=11)
    f1 = build_features(df, "1h")
    f4 = build_features(resample(df, "4h"), "4h")
    s1 = build_swings(f1, k=2.0)
    s4 = build_swings(f4, k=2.0)
    setups = detect_setups(f1, f4, s1, s4)
    if len(setups):
        f1_synth = f1.copy()
        f1_synth.loc[setups["bar"].tolist(), "synthetic"] = 1
        again = detect_setups(f1_synth, f4, s1, s4)
        assert not set(again["bar"]).intersection(set(setups["bar"])), \
            "synthetic candle produced a setup"


# ---------------------------------------------------------------- THE BIG ONE
def t_no_lookahead_truncation():
    """Every setup found at bar b in the full run must also be found (with
    identical numbers) when the data ends at bar b. If the detector
    secretly uses future information, this fails. Setups are collected
    across several seeds because the detector is (by design) selective."""
    tested = 0
    for seed in (11, 21, 31):
        df = make_market(drift=0.0008, seed=seed)
        f1, f4, s1, s4, setups = full_pipeline(df)
        for _, s in setups.head(3).iterrows():
            b = int(s["bar"])
            part = df.iloc[: b + 1].copy()
            *_, setups_part = full_pipeline(part)
            match = setups_part[setups_part["bar"] == b]
            assert len(match) == 1, f"setup at bar {b} (seed {seed}) vanished when future removed"
            m = match.iloc[0]
            for col in ["direction", "entry", "sl", "tp1", "rr"]:
                assert m[col] == s[col], \
                    f"LOOKAHEAD: {col} changed at bar {b}: {s[col]} vs {m[col]}"
            tested += 1
    assert tested >= 5, f"only {tested} setups available for truncation testing"


if __name__ == "__main__":
    check("4H alignment: forming candle invisible", t_4h_alignment)
    check("uptrend -> mostly long setups", t_uptrend_produces_longs_only_mostly)
    check("downtrend -> mostly short setups", t_downtrend_produces_shorts_only_mostly)
    check("geometry sane (SL<entry<TP, RR>=1.5, depth in gate)", t_geometry_sane)
    check("RR gate enforced", t_rr_gate_enforced)
    check("volume gate enforced", t_volume_gate_enforced)
    check("chop market -> almost no setups", t_chop_produces_few_setups)
    check("synthetic candles never trigger", t_synthetic_candles_never_trigger)
    check("NO-LOOKAHEAD: setups (truncation test)", t_no_lookahead_truncation)

    width = max(len(n) for _, n in results)
    print("\n" + "=" * (width + 8))
    for status, name in results:
        print(f"[{status}]  {name}")
    print("=" * (width + 8))
    failed = sum(1 for s, _ in results if s == FAIL)
    print(f"\n{len(results) - failed}/{len(results)} tests passed")
    raise SystemExit(1 if failed else 0)
