"""
QSS-1 · Module 2 tests
Run: python test_feature_engine.py
Includes the most important test in the whole project so far:
the NO-LOOKAHEAD truncation test.
"""

import numpy as np
import pandas as pd

from feature_engine import (
    adx, atr, build_features, build_swings, candle_features,
    detect_swings, ema, rolling_percentile, structure_label,
    volume_features,
)
from test_data_layer import make_clean_1h
from data_layer import TIMEFRAME_MS, COLUMNS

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


# ------------------------------------------------------------- indicators
def t_ema_matches_hand_calc():
    s = pd.Series([10.0, 11.0, 12.0, 11.0, 10.0])
    e = ema(s, 3)  # alpha = 2/(3+1) = 0.5
    hand = [10.0]
    for x in s.iloc[1:]:
        hand.append(0.5 * x + 0.5 * hand[-1])
    assert np.allclose(e.to_numpy(), hand), f"{e.tolist()} vs {hand}"


def t_atr_hand_calc():
    df = pd.DataFrame({
        "open":  [10, 11, 12],
        "high":  [11, 13, 12.5],
        "low":   [9, 10.5, 11],
        "close": [10.5, 12, 11.5],
    })
    a = atr(df, n=2)  # alpha = 0.5
    # TR: bar0 = 2.0 ; bar1 = max(2.5, |13-10.5|, |10.5-10.5|) = 2.5
    # bar2 = max(1.5, |12.5-12|, |11-12|) = 1.5
    # Wilder: 2.0 -> 0.5*2.5+0.5*2.0 = 2.25 -> 0.5*1.5+0.5*2.25 = 1.875
    assert np.allclose(a.to_numpy(), [2.0, 2.25, 1.875]), a.tolist()


def t_adx_range_and_behavior():
    n = 300
    t0 = 1_600_000_000_000
    ts = t0 + np.arange(n) * TIMEFRAME_MS["1h"]
    # strong uptrend
    close = 100 + np.arange(n) * 0.5
    up = pd.DataFrame({"timestamp": ts, "open": close - 0.4,
                       "high": close + 0.3, "low": close - 0.6,
                       "close": close, "volume": 100.0})[COLUMNS]
    # flat noise
    rng = np.random.default_rng(0)
    close2 = 100 + rng.normal(0, 0.3, n).cumsum() * 0.05
    flat = up.copy()
    flat["close"] = close2
    flat["open"] = close2 + rng.normal(0, 0.05, n)
    flat["high"] = np.maximum(flat["open"], flat["close"]) + 0.1
    flat["low"] = np.minimum(flat["open"], flat["close"]) - 0.1

    adx_up = adx(up).iloc[-1]
    adx_flat = adx(flat).iloc[-1]
    assert 0 <= adx_flat <= 100 and 0 <= adx_up <= 100, "ADX out of [0,100]"
    assert adx_up > 30, f"strong trend should give ADX>30, got {adx_up:.1f}"
    assert adx_up > adx_flat, f"trend ADX ({adx_up:.1f}) should exceed flat ({adx_flat:.1f})"


def t_rolling_percentile():
    s = pd.Series(np.arange(100, dtype=float))  # strictly increasing
    p = rolling_percentile(s, 50)
    # current value is always the max of its window -> 100th pct
    assert np.allclose(p.dropna().to_numpy(), 100.0), "increasing series must be 100th pct"


# ------------------------------------------------------------- swings
def make_zigzag(n_legs=6, leg_len=20, amp=50.0, base=1000.0):
    """Deterministic zigzag: up leg, down leg, alternating. Volatile enough
    that 1*ATR confirmation triggers on every reversal."""
    prices = []
    level = base
    for leg in range(n_legs):
        direction = 1 if leg % 2 == 0 else -1
        for _ in range(leg_len):
            level += direction * (amp / leg_len)
            prices.append(level)
    close = np.array(prices)
    n = len(close)
    t0 = 1_600_000_000_000
    df = pd.DataFrame({
        "timestamp": t0 + np.arange(n) * TIMEFRAME_MS["1h"],
        "open": np.r_[close[0], close[:-1]],
        "high": close + 1.0,
        "low": close - 1.0,
        "close": close,
        "volume": 100.0,
    })[COLUMNS]
    return df


def t_swings_on_zigzag():
    df = make_zigzag()
    a = atr(df, 14)
    sw = detect_swings(df, a, k=1.0)
    kinds = "".join(sw["kind"].tolist())
    assert "HH" not in kinds and "LL" not in kinds, f"swings must alternate, got {kinds}"
    assert len(sw) >= 4, f"zigzag with 6 legs should yield >=4 swings, got {len(sw)}"
    # every confirmation must come AFTER its extreme
    assert (sw["confirm_idx"] > sw["idx"]).all(), "confirm_idx must be after extreme idx"


def t_swing_prices_near_true_extremes():
    df = make_zigzag()
    sw = detect_swings(df, atr(df, 14), k=1.0)
    highs = sw[sw["kind"] == "H"]["price"]
    lows = sw[sw["kind"] == "L"]["price"]
    # true zigzag tops ~1051, bottoms ~1001 (+/- wick 1.0)
    assert (highs > 1040).all(), f"swing highs wrong: {highs.tolist()}"
    assert (lows < 1012).all(), f"swing lows wrong: {lows.tolist()}"


def t_structure_labels():
    # ascending zigzag -> 'up'
    df = make_zigzag()
    close_up = df["close"].to_numpy() + np.linspace(0, 200, len(df))
    df_up = df.copy()
    df_up["close"] = close_up
    df_up["open"] = np.r_[close_up[0], close_up[:-1]]
    df_up["high"] = close_up + 1
    df_up["low"] = close_up - 1
    sw = detect_swings(df_up, atr(df_up, 14), k=1.0)
    lbl = structure_label(sw, upto_confirm_idx=len(df_up) - 1)
    assert lbl == "up", f"ascending zigzag should be 'up', got '{lbl}'"

    # too few swings -> 'undefined'
    lbl2 = structure_label(sw.iloc[:2], upto_confirm_idx=len(df_up) - 1)
    assert lbl2 == "undefined", f"expected 'undefined', got '{lbl2}'"


def t_structure_respects_confirmation():
    """Structure asked 'as of bar X' must ignore swings confirmed later."""
    df = make_zigzag()
    sw = detect_swings(df, atr(df, 14), k=1.0)
    mid = int(sw["confirm_idx"].iloc[1])  # only 2 swings known here
    known = sw[sw["confirm_idx"] <= mid]
    assert len(known) == 2, "test setup: expected exactly 2 confirmed swings"
    assert structure_label(sw, mid) == "undefined", \
        "structure must be undefined when only 2 swings are confirmed"


# ------------------------------------------------------------- candles
def t_candle_patterns():
    df = pd.DataFrame({
        "open":  [100, 105, 100, 100.0],
        "high":  [106, 106, 101, 110.0],
        "low":   [99, 99, 90, 99.5],
        "close": [105, 100, 99.5, 100.5],
        "volume": [1, 1, 1, 1.0],
    })
    cf = candle_features(df)
    # bar1: red body engulfing bar0's green body -> bear_engulf
    assert cf.loc[1, "bear_engulf"] == 1, "bear engulfing not detected"
    # bar2: long lower wick (low 90, body 100->99.5) -> bull pin
    assert cf.loc[2, "bull_pin"] == 1, "bull pin not detected"
    # bar3: long upper wick -> bear pin
    assert cf.loc[3, "bear_pin"] == 1, "bear pin not detected"


# ------------------------------------------------------------- volume
def t_volume_ratio_excludes_current_bar():
    df = make_clean_1h(n=60)
    df["volume"] = 100.0
    df.loc[59, "volume"] = 300.0  # spike on the last bar
    vf = volume_features(df)
    # baseline must be the PREVIOUS 20 bars (all 100) -> ratio exactly 3
    assert np.isclose(vf.loc[59, "vol_ratio_20"], 3.0), \
        f"expected 3.0, got {vf.loc[59, 'vol_ratio_20']:.3f} (current bar leaked into baseline?)"


def t_synthetic_excluded_from_baseline():
    df = make_clean_1h(n=60)
    df["volume"] = 100.0
    df.loc[45:55, "volume"] = 0.0   # synthetic outage candles
    df.loc[59, "volume"] = 100.0
    vf = volume_features(df)
    # if zeros polluted the mean, ratio would be >1; with exclusion it's ~1
    assert 0.9 < vf.loc[59, "vol_ratio_20"] < 1.1, \
        f"synthetic candles polluted volume baseline: {vf.loc[59, 'vol_ratio_20']:.3f}"


# ------------------------------------------------------------- THE BIG ONE
def t_no_lookahead_truncation():
    """Compute features on full data, then on data truncated at several
    cut points. The last row of the truncated result must equal the same
    row from the full result. If ANY feature peeks forward, this fails."""
    df = make_clean_1h(n=600, seed=42)
    full = build_features(df, "1h")
    feature_cols = [c for c in full.columns if c not in COLUMNS + ["dt"]]

    for cut in (250, 400, 599):
        part = build_features(df.iloc[: cut + 1].copy(), "1h")
        for col in feature_cols:
            a, b = full.loc[cut, col], part.loc[cut, col]
            if isinstance(a, str):
                assert a == b, f"{col} differs at cut {cut}: {a} vs {b}"
            else:
                both_nan = pd.isna(a) and pd.isna(b)
                assert both_nan or np.isclose(a, b, equal_nan=True), \
                    f"LOOKAHEAD in '{col}' at cut {cut}: full={a}, truncated={b}"


def t_swings_no_lookahead():
    """Swings confirmed by bar X must be identical whether we run detection
    on all data or only on data up to X."""
    df = make_clean_1h(n=600, seed=42)
    feat = build_features(df, "1h")
    sw_full = build_swings(feat)
    cut = 400
    feat_part = build_features(df.iloc[: cut + 1].copy(), "1h")
    sw_part = build_swings(feat_part)
    a = sw_full[sw_full["confirm_idx"] <= cut].reset_index(drop=True)
    b = sw_part[sw_part["confirm_idx"] <= cut].reset_index(drop=True)
    assert a.equals(b), "confirmed swing set changed when future data was removed"


# ------------------------------------------------------------- integration
def t_full_pipeline_on_realistic_data():
    df = make_clean_1h(n=3000, seed=1)
    feat = build_features(df, "1h")
    sw = build_swings(feat)
    assert len(feat) == 3000
    assert feat["adx14"].dropna().between(0, 100).all(), "ADX out of range"
    assert feat["atr14"].dropna().gt(0).all(), "ATR must be positive"
    tail_pct = feat["atr_pct"].iloc[2200:].dropna()
    assert len(tail_pct) > 0 and tail_pct.between(0, 100).all()
    assert len(sw) > 10, "realistic noise should produce many swings"
    kinds = "".join(sw["kind"])
    assert "HH" not in kinds and "LL" not in kinds, "swings must alternate"


if __name__ == "__main__":
    check("EMA matches hand calculation", t_ema_matches_hand_calc)
    check("ATR matches hand calculation", t_atr_hand_calc)
    check("ADX in range + trend > flat", t_adx_range_and_behavior)
    check("rolling percentile correct", t_rolling_percentile)
    check("swings alternate on zigzag", t_swings_on_zigzag)
    check("swing prices near true extremes", t_swing_prices_near_true_extremes)
    check("structure labels (up/undefined)", t_structure_labels)
    check("structure respects confirmation time", t_structure_respects_confirmation)
    check("candle patterns detected", t_candle_patterns)
    check("volume ratio excludes current bar", t_volume_ratio_excludes_current_bar)
    check("synthetic candles excluded from volume baseline", t_synthetic_excluded_from_baseline)
    check("NO-LOOKAHEAD: features (truncation test)", t_no_lookahead_truncation)
    check("NO-LOOKAHEAD: swings (truncation test)", t_swings_no_lookahead)
    check("full pipeline on 3000 bars", t_full_pipeline_on_realistic_data)

    width = max(len(n) for _, n in results)
    print("\n" + "=" * (width + 8))
    for status, name in results:
        print(f"[{status}]  {name}")
    print("=" * (width + 8))
    failed = sum(1 for s, _ in results if s == FAIL)
    print(f"\n{len(results) - failed}/{len(results)} tests passed")
    raise SystemExit(1 if failed else 0)
