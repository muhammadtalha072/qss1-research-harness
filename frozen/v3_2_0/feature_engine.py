"""
QSS-1 · Module 2 · Feature Engine
==================================
Translates raw OHLCV candles into the features the setup detector (M3)
and ML scorer (M5) consume. Downstream modules NEVER touch raw candles.

Cardinal rule: NO LOOKAHEAD. Every value in row i uses only data from
rows <= i. Swings are only usable once CONFIRMED (price moved away by
1 ATR), and we store when each swing became known.

Feature families (each with a written hypothesis — see design doc §11):
  1. Trend:      ema20, ema50, slopes, adx14
  2. Volatility: atr14, atr_pct (percentile over rolling 90d)
  3. Structure:  confirmed swings, HH/HL/LH/LL labels, structure trend
  4. Candles:    body/wick geometry, engulfing, pin bars
  5. Volume:     vol_ratio_20, rel_vol_hour (same-hour-of-day seasonality)
  6. Context:    session tag, weekend, synthetic-candle flag
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# ----------------------------------------------------------------------
# 1. Trend tools
# ----------------------------------------------------------------------
def ema(close: pd.Series, n: int) -> pd.Series:
    """Standard exponential moving average."""
    return close.ewm(span=n, adjust=False).mean()


def slope_pct(series: pd.Series, lookback: int = 10) -> pd.Series:
    """Percent change of a series over `lookback` bars.
    Used on EMAs: 'is the 50-EMA rising?' -> slope_pct(ema50) > 0.
    """
    return series.pct_change(lookback) * 100.0


def _wilder_smooth(s: pd.Series, n: int) -> pd.Series:
    """Wilder's smoothing = EMA with alpha 1/n (used by ATR, ADX, RSI)."""
    return s.ewm(alpha=1.0 / n, adjust=False).mean()


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    """Average True Range (Wilder). True range handles overnight gaps by
    including distance from previous close."""
    prev_close = df["close"].shift(1)
    tr = pd.concat(
        [
            df["high"] - df["low"],
            (df["high"] - prev_close).abs(),
            (df["low"] - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return _wilder_smooth(tr, n)


def adx(df: pd.DataFrame, n: int = 14) -> pd.Series:
    """Average Directional Index (Wilder). Trend STRENGTH, not direction.
    Rough reading: <18 weak/no trend, 18-30 developing, >30 strong."""
    up_move = df["high"].diff()
    down_move = -df["low"].diff()
    plus_dm = pd.Series(
        np.where((up_move > down_move) & (up_move > 0), up_move, 0.0),
        index=df.index,
    )
    minus_dm = pd.Series(
        np.where((down_move > up_move) & (down_move > 0), down_move, 0.0),
        index=df.index,
    )
    atr_n = atr(df, n)
    plus_di = 100 * _wilder_smooth(plus_dm, n) / atr_n
    minus_di = 100 * _wilder_smooth(minus_dm, n) / atr_n
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)
    return _wilder_smooth(dx.fillna(0), n)


# ----------------------------------------------------------------------
# 2. Volatility regime
# ----------------------------------------------------------------------
def rolling_percentile(series: pd.Series, window: int) -> pd.Series:
    """Percentile rank (0-100) of the CURRENT value within the trailing
    `window` values. Only past data -> no lookahead by construction."""
    def pct_rank(x: np.ndarray) -> float:
        return float((x[:-1] < x[-1]).mean() * 100.0)
    return series.rolling(window, min_periods=window).apply(pct_rank, raw=True)


# ----------------------------------------------------------------------
# 3. Swing detection & market structure (the lookahead minefield)
# ----------------------------------------------------------------------
def detect_swings(df: pd.DataFrame, atr_series: pd.Series, k: float = 1.0):
    """ATR-scaled zigzag with CONFIRMATION-based swings.

    Real-time logic (bar by bar, like live trading):
      - While searching for a swing HIGH: track the running maximum. The
        moment price drops k*ATR below that maximum, the swing high is
        CONFIRMED (we now know the top is in) and we flip to searching
        for a swing low. Mirror logic for lows.
      - Each swing records: bar index of the extreme, price, type, and
        crucially `confirm_idx` — the bar where it became KNOWN.
        Downstream code may only use swings with confirm_idx <= now.

    Returns a DataFrame: [idx, price, kind ('H'/'L'), confirm_idx].
    """
    highs = df["high"].to_numpy()
    lows = df["low"].to_numpy()
    a = atr_series.to_numpy()
    n = len(df)

    swings = []
    # warm-up: need ATR to exist
    start = int(np.argmax(~np.isnan(a))) if np.isnan(a).any() else 0
    mode = None                      # 'seek_high' or 'seek_low'
    ext_i = start                    # index of current extreme candidate
    ext_hi, ext_lo = highs[start], lows[start]

    for i in range(start + 1, n):
        thr = k * a[i]
        if np.isnan(thr) or thr <= 0:
            continue
        if mode is None:
            # bootstrap: first decisive move sets initial direction
            if highs[i] >= ext_lo + thr:
                mode, ext_i, ext_hi = "seek_high", i, highs[i]
            elif lows[i] <= ext_hi - thr:
                mode, ext_i, ext_lo = "seek_low", i, lows[i]
            else:
                ext_hi = max(ext_hi, highs[i])
                ext_lo = min(ext_lo, lows[i])
                if highs[i] >= ext_hi:
                    ext_i = i
            continue

        if mode == "seek_high":
            if highs[i] > ext_hi:                     # new candidate top
                ext_hi, ext_i = highs[i], i
            elif lows[i] <= ext_hi - thr:             # top CONFIRMED
                swings.append(
                    {"idx": ext_i, "price": ext_hi, "kind": "H", "confirm_idx": i}
                )
                mode, ext_lo, ext_i = "seek_low", lows[i], i
        else:  # seek_low
            if lows[i] < ext_lo:                      # new candidate bottom
                ext_lo, ext_i = lows[i], i
            elif highs[i] >= ext_lo + thr:            # bottom CONFIRMED
                swings.append(
                    {"idx": ext_i, "price": ext_lo, "kind": "L", "confirm_idx": i}
                )
                mode, ext_hi, ext_i = "seek_high", highs[i], i

    return pd.DataFrame(swings, columns=["idx", "price", "kind", "confirm_idx"])


def structure_label(swings: pd.DataFrame, upto_confirm_idx: int) -> str:
    """Classify market structure using ONLY swings confirmed by the given
    bar. Compares the last two highs and last two lows:
      HH+HL -> 'up' | LH+LL -> 'down' | otherwise -> 'mixed'
    Needs >= 2 highs and >= 2 lows, else 'undefined'.
    """
    known = swings[swings["confirm_idx"] <= upto_confirm_idx]
    hs = known[known["kind"] == "H"]["price"].tail(2).to_numpy()
    ls = known[known["kind"] == "L"]["price"].tail(2).to_numpy()
    if len(hs) < 2 or len(ls) < 2:
        return "undefined"
    hh, hl = hs[1] > hs[0], ls[1] > ls[0]
    lh, ll = hs[1] < hs[0], ls[1] < ls[0]
    if hh and hl:
        return "up"
    if lh and ll:
        return "down"
    return "mixed"


# ----------------------------------------------------------------------
# 4. Candle anatomy
# ----------------------------------------------------------------------
def candle_features(df: pd.DataFrame) -> pd.DataFrame:
    """Geometry of each candle + two classic rejection patterns.
    All computed from the candle itself and its predecessor -> no lookahead.
    """
    o, h, l, c = df["open"], df["high"], df["low"], df["close"]
    rng = (h - l).replace(0, np.nan)
    body = (c - o).abs()

    out = pd.DataFrame(index=df.index)
    out["body_pct"] = (body / rng).fillna(0)              # 0..1
    out["upper_wick_pct"] = ((h - o.combine(c, max)) / rng).fillna(0)
    out["lower_wick_pct"] = ((o.combine(c, min) - l) / rng).fillna(0)
    out["bullish"] = (c > o).astype(int)

    prev_o, prev_c = o.shift(1), c.shift(1)
    # Engulfing: body engulfs previous body, opposite colors
    out["bull_engulf"] = (
        (c > o) & (prev_c < prev_o) & (c >= prev_o) & (o <= prev_c)
    ).astype(int)
    out["bear_engulf"] = (
        (c < o) & (prev_c > prev_o) & (c <= prev_o) & (o >= prev_c)
    ).astype(int)
    # Pin bars: dominant wick >= 60% of range, small body (design doc §3)
    out["bull_pin"] = (
        (out["lower_wick_pct"] >= 0.60) & (out["body_pct"] <= 0.30)
    ).astype(int)
    out["bear_pin"] = (
        (out["upper_wick_pct"] >= 0.60) & (out["body_pct"] <= 0.30)
    ).astype(int)
    return out


# ----------------------------------------------------------------------
# 5. Volume features
# ----------------------------------------------------------------------
def volume_features(df: pd.DataFrame) -> pd.DataFrame:
    """vol_ratio_20: volume vs its own 20-bar mean (shifted -> excludes
    the current bar from the average, strict no-lookahead).
    rel_vol_hour: volume vs the mean of the SAME UTC hour over the last
    20 occurrences — corrects crypto's strong intraday seasonality.
    Synthetic (volume==0) candles are excluded from baselines.
    """
    vol = df["volume"].replace(0, np.nan)   # synthetic candles: not baseline
    out = pd.DataFrame(index=df.index)

    base20 = vol.shift(1).rolling(20, min_periods=5).mean()
    out["vol_ratio_20"] = df["volume"] / base20   # NaN = 'unknown', NOT 0

    hour = pd.to_datetime(df["timestamp"], unit="ms", utc=True).dt.hour
    same_hour_mean = (
        vol.shift(1)
        .groupby(hour)
        .transform(lambda s: s.rolling(20, min_periods=5).mean())
    )
    out["rel_vol_hour"] = df["volume"] / same_hour_mean  # NaN = 'unknown'
    return out


# ----------------------------------------------------------------------
# 6. Context tags
# ----------------------------------------------------------------------
def context_features(df: pd.DataFrame) -> pd.DataFrame:
    dt = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    out = pd.DataFrame(index=df.index)
    hour = dt.dt.hour
    out["session"] = np.select(
        [hour < 7, hour < 13], ["asia", "eu"], default="us"
    )
    out["weekend"] = (dt.dt.dayofweek >= 5).astype(int)
    out["synthetic"] = (df["volume"] == 0).astype(int)
    return out


# ----------------------------------------------------------------------
# Public interface
# ----------------------------------------------------------------------
ATR_PCT_WINDOW = {"1h": 24 * 90, "4h": 6 * 90, "1d": 90}  # ~90 days each


def build_features(df: pd.DataFrame, timeframe: str = "1h") -> pd.DataFrame:
    """Compute ALL features for one timeframe. Returns the input columns
    plus feature columns. Row i uses only data from rows <= i."""
    f = df.copy().reset_index(drop=True)

    # 1. trend
    f["ema20"] = ema(f["close"], 20)
    f["ema50"] = ema(f["close"], 50)
    f["ema20_slope"] = slope_pct(f["ema20"], 10)
    f["ema50_slope"] = slope_pct(f["ema50"], 10)
    f["adx14"] = adx(f, 14)

    # 2. volatility
    f["atr14"] = atr(f, 14)
    window = ATR_PCT_WINDOW[timeframe]
    f["atr_pct"] = rolling_percentile(f["atr14"], window)

    # 2b. compression vocabulary (charter v3.1 — momentum family)
    # SMA/σ of close over 20 bars; z-score; Bollinger bandwidth and its
    # rolling percentile. All rolling windows end at the current bar ->
    # no lookahead by construction (verified by the truncation test).
    f["sma20"] = f["close"].rolling(20, min_periods=20).mean()
    f["std20"] = f["close"].rolling(20, min_periods=20).std(ddof=0)
    f["zscore20"] = (f["close"] - f["sma20"]) / f["std20"].replace(0, np.nan)
    f["bb_width"] = (4.0 * f["std20"]) / f["sma20"]        # (upper-lower)/mid
    f["bbw_pct"] = rolling_percentile(f["bb_width"], window)

    # 4. candles / 5. volume / 6. context
    f = pd.concat(
        [f, candle_features(f), volume_features(f), context_features(f)],
        axis=1,
    )
    return f


def build_swings(df_feat: pd.DataFrame, k: float = 1.0) -> pd.DataFrame:
    """Swing table for a feature frame (needs atr14 already computed)."""
    return detect_swings(df_feat, df_feat["atr14"], k=k)
