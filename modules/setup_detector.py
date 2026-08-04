"""
QSS-1 · Module 3 · Setup Detector (v2-ready)
=============================================
Trend-continuation pullback setups (design §3 + amendment v2).
Pure rules, fully transparent. ML (Module 5) only FILTERS these.

Timeframes are parametrized (amendment v2 H1):
  v1: tf_low="1h",  tf_high="4h"
  v2: tf_low="4h",  tf_high="1d"

Gates (unchanged from frozen v1 config):
  GATE 1 — HIGH-TF TREND: close vs 50-EMA + slope + swing structure agree;
            ADX < 18 -> tagged weak_trend.
  GATE 2 — PULLBACK: 30–70% retrace of last confirmed low-TF impulse,
            candle touches EMA20/50 value zone.
  GATE 3 — TRIGGER: engulfing / pin / rejection close, volume >= 1.0x.
  GATE 4 — GEOMETRY: SL beyond pullback extreme ± 0.5*ATR, TP1 at impulse
            extreme, RR >= 1.5 or discard.

Anti-lookahead: only confirmed swings; only COMPLETED high-TF candles.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from data_layer import TIMEFRAME_MS
from feature_engine import structure_label


@dataclass(frozen=True)
class SetupConfig:
    swing_k: float = 2.0             # calibrated visually, 2026-07-08
    pullback_min: float = 0.30
    pullback_max: float = 0.70
    vol_trigger: float = 1.0         # participation, not spike (2026-07-08)
    sl_atr_buffer: float = 0.5
    min_rr: float = 1.5              # NOT negotiable (design §3)
    adx_weak: float = 18.0
    max_bars_since_impulse: int = 72  # in LOW-tf bars (72x1h=3d for v1;
                                      #  use 18 for v2's 4h bars)
    allow_rejection_close: bool = True
    rejection_close_min: float = 0.65
    tf_low: str = "1h"                # setup/entry timeframe
    tf_high: str = "4h"               # trend timeframe
    quarantine_bars: int = 30         # no setups within this many low-TF
                                      # bars after any synthetic candle
                                      # (indicator wash-out after outages)


def last_completed_4h_index(ts_low_close: int, ts_high: np.ndarray,
                            tf_high: str = "4h") -> int:
    """Index of the last HIGH-timeframe candle whose CLOSE time <= the
    low-TF bar's close time; -1 if none. The forming high-TF candle is
    invisible by construction. (Name kept for v1 compatibility.)"""
    close_high = ts_high + TIMEFRAME_MS[tf_high]
    return int(np.searchsorted(close_high, ts_low_close, side="right")) - 1


def detect_setups(
    feat1: pd.DataFrame,
    feat4: pd.DataFrame,
    swings1: pd.DataFrame,
    swings4: pd.DataFrame,
    cfg: SetupConfig = SetupConfig(),
    start_bar: int | None = None,
) -> pd.DataFrame:
    """Scan every low-TF bar; return setups passing all four gates.
    feat1/swings1 = LOW timeframe, feat4/swings4 = HIGH timeframe."""
    ts1 = feat1["timestamp"].to_numpy()
    ts4 = feat4["timestamp"].to_numpy()
    n = len(feat1)
    first = start_bar if start_bar is not None else 200
    # Quarantine mask: True if any synthetic candle in the trailing window
    synth = feat1["synthetic"].to_numpy()
    q = int(cfg.quarantine_bars)
    in_quarantine = (
        pd.Series(synth).rolling(q + 1, min_periods=1).max().to_numpy() > 0
    )

    out: list[dict] = []
    for i in range(first, n):
        row = feat1.iloc[i]
        if in_quarantine[i]:
            continue  # synthetic candle within trailing window: quarantined

        # ---- GATE 1: high-TF trend ---------------------------------
        j = last_completed_4h_index(
            int(ts1[i]) + TIMEFRAME_MS[cfg.tf_low], ts4, cfg.tf_high
        )
        if j < 50:
            continue
        r4 = feat4.iloc[j]
        struct4 = structure_label(swings4, upto_confirm_idx=j)

        trend_up = (
            r4["close"] > r4["ema50"]
            and r4["ema50_slope"] > 0
            and struct4 == "up"
        )
        trend_down = (
            r4["close"] < r4["ema50"]
            and r4["ema50_slope"] < 0
            and struct4 == "down"
        )
        if not (trend_up or trend_down):
            continue
        direction = "long" if trend_up else "short"
        weak_trend = bool(r4["adx14"] < cfg.adx_weak)

        # ---- GATE 2: pullback vs last confirmed low-TF impulse ------
        known = swings1[swings1["confirm_idx"] <= i]
        if len(known) < 2:
            continue

        if direction == "long":
            highs = known[known["kind"] == "H"]
            if highs.empty:
                continue
            hs = highs.iloc[-1]
            lows_before = known[(known["kind"] == "L") & (known["idx"] < hs["idx"])]
            if lows_before.empty:
                continue
            ls = lows_before.iloc[-1]
            impulse = hs["price"] - ls["price"]
            if impulse <= 0 or i <= hs["idx"]:
                continue
            if i - hs["idx"] > cfg.max_bars_since_impulse:
                continue
            depth = (hs["price"] - row["low"]) / impulse
            zone_hi = max(row["ema20"], row["ema50"])
            zone_lo = min(row["ema20"], row["ema50"])
            in_zone = row["low"] <= zone_hi and row["close"] >= zone_lo
            if not (cfg.pullback_min <= depth <= cfg.pullback_max and in_zone):
                continue

            trig = None
            if row["bull_engulf"] == 1:
                trig = "bullish engulfing"
            elif row["bull_pin"] == 1:
                trig = "bull pin bar"
            elif cfg.allow_rejection_close and row["close"] > row["open"]:
                rng_ = row["high"] - row["low"]
                if rng_ > 0 and (row["close"] - row["low"]) / rng_ >= cfg.rejection_close_min:
                    trig = "rejection close (bullish)"
            if trig is None or not (row["vol_ratio_20"] >= cfg.vol_trigger):
                continue

            pull_low = float(feat1["low"].iloc[int(hs["idx"]) + 1 : i + 1].min())
            entry = float(row["close"])
            sl = pull_low - cfg.sl_atr_buffer * float(row["atr14"])
            tp1 = float(hs["price"])
            if entry <= sl or tp1 <= entry:
                continue
            rr = (tp1 - entry) / (entry - sl)

        else:  # short — mirror
            lows = known[known["kind"] == "L"]
            if lows.empty:
                continue
            ls = lows.iloc[-1]
            highs_before = known[(known["kind"] == "H") & (known["idx"] < ls["idx"])]
            if highs_before.empty:
                continue
            hs = highs_before.iloc[-1]
            impulse = hs["price"] - ls["price"]
            if impulse <= 0 or i <= ls["idx"]:
                continue
            if i - ls["idx"] > cfg.max_bars_since_impulse:
                continue
            depth = (row["high"] - ls["price"]) / impulse
            zone_hi = max(row["ema20"], row["ema50"])
            zone_lo = min(row["ema20"], row["ema50"])
            in_zone = row["high"] >= zone_lo and row["close"] <= zone_hi
            if not (cfg.pullback_min <= depth <= cfg.pullback_max and in_zone):
                continue

            trig = None
            if row["bear_engulf"] == 1:
                trig = "bearish engulfing"
            elif row["bear_pin"] == 1:
                trig = "bear pin bar"
            elif cfg.allow_rejection_close and row["close"] < row["open"]:
                rng_ = row["high"] - row["low"]
                if rng_ > 0 and (row["high"] - row["close"]) / rng_ >= cfg.rejection_close_min:
                    trig = "rejection close (bearish)"
            if trig is None or not (row["vol_ratio_20"] >= cfg.vol_trigger):
                continue

            pull_high = float(feat1["high"].iloc[int(ls["idx"]) + 1 : i + 1].max())
            entry = float(row["close"])
            sl = pull_high + cfg.sl_atr_buffer * float(row["atr14"])
            tp1 = float(ls["price"])
            if sl <= entry or tp1 >= entry:
                continue
            rr = (entry - tp1) / (sl - entry)

        if rr < cfg.min_rr:
            continue

        reasons = [
            f"{cfg.tf_high} {'up' if direction == 'long' else 'down'}trend "
            f"(EMA + structure agree, ADX {r4['adx14']:.0f}"
            f"{', weak' if weak_trend else ''})",
            f"pullback {depth * 100:.0f}% into {cfg.tf_low} value zone",
            f"{trig}, volume {row['vol_ratio_20']:.1f}x avg",
            f"volatility {row['atr_pct']:.0f}th pct",
        ]
        invalidations = [
            f"{cfg.tf_low} close beyond {sl:,.2f} before entry fills",
            f"{cfg.tf_high} close through its 50-EMA (trend premise dead)",
            "high-impact news enters the 60-min window",
        ]
        out.append(
            {
                "bar": i,
                "dt": row["dt"] if "dt" in row else pd.to_datetime(ts1[i], unit="ms", utc=True),
                "direction": direction,
                "entry": float(entry),      # FULL precision — rounding to
                "sl": float(sl),            # 2dp destroyed sub-dollar
                "tp1": float(tp1),          # symbols (XRP bug, 2026-07-09)
                "rr": round(rr, 2),
                "weak_trend": weak_trend,
                "pullback_depth": round(float(depth), 3),
                "trigger": trig,
                "reasons": " | ".join(reasons),
                "invalidations": " | ".join(invalidations),
            }
        )

    cols = [
        "bar", "dt", "direction", "entry", "sl", "tp1", "rr", "weak_trend",
        "pullback_depth", "trigger", "reasons", "invalidations",
    ]
    return pd.DataFrame(out, columns=cols)
