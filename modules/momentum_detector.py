"""
QSS-1 · Module 3-M · Momentum Detector (charter v3.1)
======================================================
Symmetric momentum after volatility compression. Pure rules; the ML
scorer (Module 5) will only FILTER these if the family passes Bar A.

A LONG setup requires ALL of (shorts are the mirror):
  GATE 1 — COMPRESSION: the `min_compression_bars` bars ENDING AT THE
            PREVIOUS bar all have atr_pct < atr_pct_max AND
            bbw_pct < bbw_pct_max (sustained coil).
  GATE 2 — IGNITION: current bar CLOSES beyond the compression range's
            high (long) / low (short), with volume >= vol_trigger x
            its 20-bar baseline. Volume strictness is part of the
            hypothesis and NOT relaxable for sample size (charter §2).
  GATE 3 — GEOMETRY: stop = 1.0 x ATR beyond the breakout bar's origin
            side (bar LOW for longs / bar HIGH for shorts);
            target = entry + 1.0 x risk  ->  symmetric 1:1 by
            construction. Time stop lives in the backtester (10 bars).

Portfolio rule (charter §2): apply_one_per_day() keeps only the FIRST
setup per UTC day across all symbols.
Anti-lookahead: quarantine after synthetic candles; truncation-tested.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class MomentumConfig:
    atr_pct_max: float = 25.0
    bbw_pct_max: float = 25.0
    min_compression_bars: int = 10
    max_compression_lookback: int = 100
    vol_trigger: float = 1.3              # strict per charter
    # H2 ledger challenger knobs (default OFF -> champion v3.1.0 unchanged)
    min_body_pct: float = 0.0             # breakout bar body/range floor
    min_break_atr: float = 0.0            # close must clear range by x ATR
    stop_atr: float = 1.0
    quarantine_bars: int = 30


REQUIRED_COLS = ("atr_pct", "bbw_pct", "vol_ratio_20", "atr14", "synthetic")


def detect_momentum_setups(
    feat: pd.DataFrame,
    cfg: MomentumConfig = MomentumConfig(),
    start_bar: int | None = None,
) -> pd.DataFrame:
    """Scan one symbol's 4H feature frame for compression-breakout setups."""
    for c in REQUIRED_COLS:
        if c not in feat.columns:
            raise ValueError(f"feature frame missing required column '{c}'")

    n = len(feat)
    first = start_bar if start_bar is not None else 60

    atrp = feat["atr_pct"].to_numpy()
    bbwp = feat["bbw_pct"].to_numpy()
    compressed = (atrp < cfg.atr_pct_max) & (bbwp < cfg.bbw_pct_max)
    compressed &= ~np.isnan(atrp) & ~np.isnan(bbwp)

    synth = feat["synthetic"].to_numpy()
    q = int(cfg.quarantine_bars)
    in_quarantine = (
        pd.Series(synth).rolling(q + 1, min_periods=1).max().to_numpy() > 0
    )

    highs = feat["high"].to_numpy()
    lows = feat["low"].to_numpy()

    out: list[dict] = []
    for i in range(first, n):
        if in_quarantine[i]:
            continue
        row = feat.iloc[i]

        # ---- GATE 1: sustained compression ending at bar i-1 ----------
        j = i - 1
        run = 0
        while j >= 0 and compressed[j] and run < cfg.max_compression_lookback:
            run += 1
            j -= 1
        if run < cfg.min_compression_bars:
            continue
        lo_idx, hi_idx = i - run, i - 1
        range_high = float(highs[lo_idx : hi_idx + 1].max())
        range_low = float(lows[lo_idx : hi_idx + 1].min())

        # ---- GATE 2: ignition ------------------------------------------
        close = float(row["close"])
        vol_ok = (not np.isnan(row["vol_ratio_20"])) and \
                 row["vol_ratio_20"] >= cfg.vol_trigger
        atr_i0 = float(row["atr14"])
        margin = cfg.min_break_atr * atr_i0 if not np.isnan(atr_i0) else 0.0
        if close > range_high + margin and vol_ok:
            direction = "long"
        elif close < range_low - margin and vol_ok:
            direction = "short"
        else:
            continue
        if cfg.min_body_pct > 0:
            rng_bar = float(row["high"]) - float(row["low"])
            body = abs(close - float(row["open"]))
            if rng_bar <= 0 or body / rng_bar < cfg.min_body_pct:
                continue

        # ---- GATE 3: symmetric geometry (charter wording exact) --------
        atr_i = float(row["atr14"])
        if np.isnan(atr_i) or atr_i <= 0:
            continue
        entry = close
        if direction == "long":
            sl = float(row["low"]) - cfg.stop_atr * atr_i
            risk = entry - sl
            tp1 = entry + risk
        else:
            sl = float(row["high"]) + cfg.stop_atr * atr_i
            risk = sl - entry
            tp1 = entry - risk
        if risk <= 0:
            continue

        reasons = [
            f"compression {run} bars (ATR {row['atr_pct']:.0f}th pct, "
            f"BBW {row['bbw_pct']:.0f}th pct)",
            f"ignition close {'above' if direction == 'long' else 'below'} "
            f"{run}-bar range ({range_low:,.2f}-{range_high:,.2f})",
            f"volume {row['vol_ratio_20']:.1f}x avg (>= {cfg.vol_trigger}x)",
        ]
        invalidations = [
            "close back inside the range before entry fills",
            f"stop {sl:,.2f} (1 ATR beyond breakout bar origin)",
            "high-impact news enters the 60-min window",
        ]
        out.append(
            {
                "bar": i,
                "dt": row["dt"] if "dt" in row else
                      pd.to_datetime(row["timestamp"], unit="ms", utc=True),
                "direction": direction,
                "entry": float(entry),
                "sl": float(sl),
                "tp1": float(tp1),
                "rr": 1.0,
                "weak_trend": False,
                "compression_bars": int(run),
                "trigger": "compression breakout",
                "reasons": " | ".join(reasons),
                "invalidations": " | ".join(invalidations),
            }
        )

    cols = ["bar", "dt", "direction", "entry", "sl", "tp1", "rr",
            "weak_trend", "compression_bars", "trigger", "reasons",
            "invalidations"]
    return pd.DataFrame(out, columns=cols)


def apply_one_per_day(setups: pd.DataFrame) -> pd.DataFrame:
    """Charter §2: across ALL symbols, keep only the FIRST setup per UTC
    day (v3.1.0 rule; ML confidence takes over ranking in Module 5)."""
    if setups.empty:
        return setups
    s = setups.sort_values("dt").reset_index(drop=True)
    day = pd.to_datetime(s["dt"], utc=True).dt.date
    return s.loc[~day.duplicated(keep="first")].reset_index(drop=True)
