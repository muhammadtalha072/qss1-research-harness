"""
QSS-1 · Module 1 tests
Run: python test_data_layer.py
Tests everything except the live network fetch (validation, resampling,
caching, incomplete-candle logic) using synthetic data.
"""

import numpy as np
import pandas as pd

from data_layer import (
    COLUMNS,
    DataConfig,
    DataIntegrityError,
    DataLayer,
    TIMEFRAME_MS,
    resample,
    validate_ohlcv,
)

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name: str, fn):
    try:
        fn()
        results.append((PASS, name))
    except AssertionError as e:
        results.append((FAIL, f"{name} -> {e}"))
    except Exception as e:  # noqa: BLE001
        results.append((FAIL, f"{name} -> unexpected {type(e).__name__}: {e}"))


def make_clean_1h(n=200, start="2024-01-01", seed=7) -> pd.DataFrame:
    """Synthetic but realistic gap-free 1H series."""
    rng = np.random.default_rng(seed)
    t0 = int(pd.Timestamp(start, tz="UTC").timestamp() * 1000)
    ts = t0 + np.arange(n) * TIMEFRAME_MS["1h"]
    close = 50_000 * np.cumprod(1 + rng.normal(0, 0.004, n))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    high = np.maximum(open_, close) * (1 + rng.uniform(0, 0.002, n))
    low = np.minimum(open_, close) * (1 - rng.uniform(0, 0.002, n))
    vol = rng.uniform(100, 1000, n)
    return pd.DataFrame(
        {"timestamp": ts, "open": open_, "high": high, "low": low,
         "close": close, "volume": vol}
    )[COLUMNS]


# ---------------------------------------------------------------- validation
def t_clean_passes():
    df = make_clean_1h()
    out = validate_ohlcv(df, "1h")
    assert len(out) == len(df), "clean data should pass unchanged"


def t_duplicate_caught():
    df = make_clean_1h()
    df = pd.concat([df, df.iloc[[50]]], ignore_index=True)
    try:
        validate_ohlcv(df, "1h")
        assert False, "duplicate not detected"
    except DataIntegrityError as e:
        assert "duplicate" in str(e).lower()


def t_gap_caught():
    df = make_clean_1h().drop(index=100).reset_index(drop=True)
    try:
        validate_ohlcv(df, "1h")
        assert False, "gap not detected"
    except DataIntegrityError as e:
        assert "gap" in str(e).lower()


def t_bad_price_caught():
    df = make_clean_1h()
    df.loc[10, "high"] = df.loc[10, "low"] - 1  # impossible: high < low
    try:
        validate_ohlcv(df, "1h")
        assert False, "impossible OHLC not detected"
    except DataIntegrityError as e:
        assert "impossible" in str(e).lower()


def t_spike_caught():
    df = make_clean_1h()
    df.loc[120, "close"] = df.loc[119, "close"] * 1.6  # +60% bar
    df.loc[120, "high"] = max(df.loc[120, "high"], df.loc[120, "close"])
    try:
        validate_ohlcv(df, "1h")
        assert False, "spike not detected"
    except DataIntegrityError as e:
        assert "40%" in str(e)


# ---------------------------------------------------------------- resampling
def t_resample_counts():
    df = make_clean_1h(n=200, start="2024-01-01")  # starts at 00:00 UTC
    df4 = resample(df, "4h")
    assert len(df4) == 200 // 4, f"expected 50 complete 4H bars, got {len(df4)}"


def t_resample_values():
    df = make_clean_1h(n=8, start="2024-01-01")
    df4 = resample(df, "4h")
    g = df.iloc[0:4]
    assert np.isclose(df4.loc[0, "open"], g.iloc[0]["open"]), "4H open wrong"
    assert np.isclose(df4.loc[0, "high"], g["high"].max()), "4H high wrong"
    assert np.isclose(df4.loc[0, "low"], g["low"].min()), "4H low wrong"
    assert np.isclose(df4.loc[0, "close"], g.iloc[-1]["close"]), "4H close wrong"
    assert np.isclose(df4.loc[0, "volume"], g["volume"].sum()), "4H volume wrong"


def t_resample_drops_partial():
    # 6 hourly bars starting 00:00 -> one complete 4H bar; the 2-bar leftover
    # group must be dropped (incomplete candle = lookahead risk).
    df = make_clean_1h(n=6, start="2024-01-01")
    df4 = resample(df, "4h")
    assert len(df4) == 1, f"partial 4H candle not dropped (got {len(df4)})"


def t_resample_alignment():
    # Starting at 02:00 UTC: hours 02,03 belong to the 00:00 4H bucket ->
    # incomplete -> dropped. First complete bucket starts 04:00.
    df = make_clean_1h(n=10, start="2024-01-01 02:00")
    df4 = resample(df, "4h")
    first = pd.to_datetime(df4.loc[0, "timestamp"], unit="ms", utc=True)
    assert first.hour == 4, f"first complete 4H bar should start 04:00, got {first}"


# ---------------------------------------------------------------- cache
def t_cache_roundtrip(tmpdir="test_cache"):
    cfg = DataConfig(cache_dir=tmpdir)
    dl = DataLayer(cfg)
    df = make_clean_1h()
    dl._save_cache(df)
    loaded = dl.load("1h")
    assert len(loaded) == len(df), "cache roundtrip changed row count"
    assert "dt" in loaded.columns, "load() must add dt column"
    df4 = dl.load("4h")
    assert len(df4) == len(df) // 4, "4h load from cache wrong length"


# ---------------------------------------------------------------- run
if __name__ == "__main__":
    check("clean data passes validation", t_clean_passes)
    check("duplicate timestamp detected", t_duplicate_caught)
    check("gap detected", t_gap_caught)
    check("impossible OHLC detected", t_bad_price_caught)
    check(">40% spike detected", t_spike_caught)
    check("resample: correct bar count", t_resample_counts)
    check("resample: OHLCV aggregation correct", t_resample_values)
    check("resample: partial 4H candle dropped", t_resample_drops_partial)
    check("resample: bucket alignment correct", t_resample_alignment)
    check("cache roundtrip + multi-TF load", t_cache_roundtrip)

    width = max(len(n) for _, n in results)
    print("\n" + "=" * (width + 8))
    for status, name in results:
        print(f"[{status}]  {name}")
    print("=" * (width + 8))
    failed = sum(1 for s, _ in results if s == FAIL)
    print(f"\n{len(results) - failed}/{len(results)} tests passed")
    raise SystemExit(1 if failed else 0)
