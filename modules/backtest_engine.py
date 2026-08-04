"""
QSS-1 · Module 4 · Backtest Engine
===================================
Event-driven, bar-by-bar replay of detected setups with realistic costs.
Built paranoid (design §13):

  * Entry at setup bar CLOSE, slippage applied AGAINST us.
  * Pessimistic intrabar rule: if one bar touches both SL and TP,
    the SL is assumed to have been hit FIRST.
  * Taker fees both sides; slippage doubled in HOT volatility regime.
  * Time stop: neither level hit within `time_stop_bars` -> exit at close.
  * Portfolio rule: max ONE open position across ALL symbols (design §4).
    Setups arriving while a trade is open are logged as skipped.
  * Results are expressed in R (multiples of initial risk) AFTER costs —
    the only honest common currency across symbols and prices.

v1 management = simplest baseline: full exit at TP1 / SL / time stop.
Breakeven moves and partials (§12) are HYPOTHESES to test against this
baseline later, not assumptions.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


# ----------------------------------------------------------------------
# Cost & management configuration (design §13 / §12)
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class BacktestConfig:
    taker_fee: float = 0.0005        # 0.05% per side (Binance spot taker)
    slippage: float = 0.0003         # 0.03% baseline, applied per side
    hot_atr_pct: float = 80.0        # ATR percentile above which slippage
    hot_slippage_mult: float = 2.0   #   is multiplied by this factor
    time_stop_bars: int = 24         # exit at close after this many bars
    breakeven_at_R: float | None = None  # §12 hypothesis: REJECTED in v1
                                         # (kept for reproducibility)
    exit_variant: str = "A"          # amendment H2: 'A' = structure target
                                     # (setup tp1) | 'B' = fixed-R target
    fixed_r_target: float = 1.5      # target in R for variant B
    enforce_single_position: bool = True


# ----------------------------------------------------------------------
# Single-trade simulation
# ----------------------------------------------------------------------
def simulate_trade(
    feat: pd.DataFrame, setup: pd.Series, cfg: BacktestConfig
) -> dict:
    """Replay one setup on its symbol's bars. Returns a trade record.

    All prices already include slippage/fees where relevant; the final
    `r_net` is the profit in R AFTER all costs.
    """
    i0 = int(setup["bar"])
    long = setup["direction"] == "long"
    sign = 1.0 if long else -1.0

    # --- entry fill: close of setup bar, slippage against us -----------
    atr_pct = float(feat["atr_pct"].iloc[i0]) if not np.isnan(feat["atr_pct"].iloc[i0]) else 50.0
    slip = cfg.slippage * (cfg.hot_slippage_mult if atr_pct >= cfg.hot_atr_pct else 1.0)
    raw_entry = float(setup["entry"])
    entry = raw_entry * (1 + sign * slip)

    sl = float(setup["sl"])
    if cfg.exit_variant == "B":
        planned_risk = abs(raw_entry - sl)
        tp = raw_entry + sign * cfg.fixed_r_target * planned_risk
    else:
        tp = float(setup["tp1"])
    risk_per_unit = sign * (entry - sl)          # positive by construction
    # Degenerate-risk guard: a stop closer than 0.02% of price means broken
    # inputs (e.g. precision loss); R would explode. Refuse, never trade.
    if risk_per_unit <= 0 or risk_per_unit < raw_entry * 2e-4:
        return {**_base_record(setup), "status": "invalid_after_slippage",
                "r_net": 0.0, "exit_reason": "invalid", "bars_held": 0,
                "exit_dt": setup["dt"]}

    # --- walk forward bar by bar ---------------------------------------
    n = len(feat)
    exit_price, exit_reason, exit_bar = None, None, None
    mfe = 0.0   # max favorable excursion (in R, before exit)
    mae = 0.0   # max adverse excursion (in R, before exit)
    stop = sl                      # current active stop (may move to BE)
    be_armed = False
    for i in range(i0 + 1, min(i0 + 1 + cfg.time_stop_bars, n)):
        hi, lo = float(feat["high"].iloc[i]), float(feat["low"].iloc[i])
        fav = (hi - entry) if long else (entry - lo)
        adv = (entry - lo) if long else (hi - entry)
        mfe = max(mfe, fav / risk_per_unit)
        mae = max(mae, adv / risk_per_unit)
        hit_sl = lo <= stop if long else hi >= stop
        hit_tp = hi >= tp if long else lo <= tp
        if hit_sl and hit_tp:
            reason = "be" if be_armed else "sl_pessimistic_bothtouch"
            exit_price, exit_reason, exit_bar = stop, reason, i
            break
        if hit_sl:
            exit_price, exit_reason, exit_bar = stop, ("be" if be_armed else "sl"), i
            break
        if hit_tp:
            exit_price, exit_reason, exit_bar = tp, "tp", i
            break
        # Breakeven arms only AFTER this bar closes (never intrabar):
        if (cfg.breakeven_at_R is not None and not be_armed
                and mfe >= cfg.breakeven_at_R):
            stop = entry
            be_armed = True
    if exit_reason is None:                       # time stop
        i = min(i0 + cfg.time_stop_bars, n - 1)
        exit_price, exit_reason, exit_bar = float(feat["close"].iloc[i]), "time", i

    # --- exit slippage (against us) and fees ----------------------------
    atr_pct_x = float(feat["atr_pct"].iloc[exit_bar]) if not np.isnan(feat["atr_pct"].iloc[exit_bar]) else 50.0
    slip_x = cfg.slippage * (cfg.hot_slippage_mult if atr_pct_x >= cfg.hot_atr_pct else 1.0)
    exit_fill = exit_price * (1 - sign * slip_x)

    gross_pnl_per_unit = sign * (exit_fill - entry)
    fee_cost_per_unit = cfg.taker_fee * (entry + exit_fill)
    net_pnl_per_unit = gross_pnl_per_unit - fee_cost_per_unit

    r_net = net_pnl_per_unit / risk_per_unit

    rec = _base_record(setup)
    rec.update(
        status="filled",
        entry_fill=round(entry, 4),
        exit_fill=round(exit_fill, 4),
        exit_reason=exit_reason,
        exit_dt=feat["dt"].iloc[exit_bar],
        bars_held=exit_bar - i0,
        r_net=round(float(r_net), 4),
        mfe_R=round(float(mfe), 3),
        mae_R=round(float(mae), 3),
    )
    return rec


def _base_record(setup: pd.Series) -> dict:
    return {
        "symbol": setup.get("symbol", "?"),
        "dt": setup["dt"],
        "direction": setup["direction"],
        "rr_planned": setup["rr"],
        "weak_trend": setup.get("weak_trend", False),
        "trigger": setup.get("trigger", "?"),
    }


# ----------------------------------------------------------------------
# Portfolio-level backtest (single-position rule across symbols)
# ----------------------------------------------------------------------
def run_backtest(
    feats: dict[str, pd.DataFrame],
    setups: pd.DataFrame,
    cfg: BacktestConfig = BacktestConfig(),
) -> pd.DataFrame:
    """Replay all setups chronologically across symbols.

    feats:  {symbol: feature DataFrame} (1H, from build_features)
    setups: combined setups table with a 'symbol' column.

    Returns one row per setup: filled trades with results, or skipped
    entries with the reason.
    """
    st = setups.sort_values("dt").reset_index(drop=True)
    records: list[dict] = []
    busy_until = pd.Timestamp.min.tz_localize("UTC")

    for _, s in st.iterrows():
        if cfg.enforce_single_position and s["dt"] < busy_until:
            rec = _base_record(s)
            rec.update(status="skipped_concurrent", r_net=0.0,
                       exit_reason="skipped", bars_held=0, exit_dt=s["dt"])
            records.append(rec)
            continue
        trade = simulate_trade(feats[s["symbol"]], s, cfg)
        records.append(trade)
        if trade["status"] == "filled":
            busy_until = trade["exit_dt"]

    return pd.DataFrame(records)


# ----------------------------------------------------------------------
# Metrics (design §14) — computed on FILLED trades only
# ----------------------------------------------------------------------
def compute_metrics(trades: pd.DataFrame, n_mc: int = 10_000, seed: int = 7) -> dict:
    t = trades[trades["status"] == "filled"].reset_index(drop=True)
    if len(t) == 0:
        return {"n_trades": 0}

    r = t["r_net"].to_numpy()
    wins, losses = r[r > 0], r[r <= 0]
    gross_win, gross_loss = wins.sum(), -losses.sum()

    equity = np.cumsum(r)
    peak = np.maximum.accumulate(equity)
    max_dd_hist = float((peak - equity).max())

    # Monte Carlo: shuffle trade ORDER -> distribution of max drawdowns
    rng = np.random.default_rng(seed)
    dds = np.empty(n_mc)
    for k in range(n_mc):
        rs = rng.permutation(r)
        eq = np.cumsum(rs)
        dds[k] = (np.maximum.accumulate(eq) - eq).max()
    mc_dd_95 = float(np.percentile(dds, 95))

    # longest losing streak
    streak = longest = 0
    for x in r:
        streak = streak + 1 if x <= 0 else 0
        longest = max(longest, streak)

    return {
        "n_trades": int(len(t)),
        "n_skipped_concurrent": int((trades["status"] == "skipped_concurrent").sum()),
        "expectancy_R": round(float(r.mean()), 4),
        "win_rate": round(float((r > 0).mean()), 4),
        "avg_win_R": round(float(wins.mean()), 4) if len(wins) else 0.0,
        "avg_loss_R": round(float(losses.mean()), 4) if len(losses) else 0.0,
        "profit_factor": round(float(gross_win / gross_loss), 3) if gross_loss > 0 else float("inf"),
        "total_R": round(float(r.sum()), 2),
        "max_dd_R_hist": round(max_dd_hist, 2),
        "max_dd_R_mc95": round(mc_dd_95, 2),
        "longest_loss_streak": int(longest),
        "avg_bars_held": round(float(t["bars_held"].mean()), 1),
        "exit_mix": t["exit_reason"].value_counts().to_dict(),
    }


def metrics_by(trades: pd.DataFrame, key: str) -> pd.DataFrame:
    """Expectancy/win-rate breakdown by a column (symbol, direction, year...)."""
    t = trades[trades["status"] == "filled"].copy()
    if key == "year":
        t["year"] = pd.to_datetime(t["dt"]).dt.year
        key = "year"
    g = t.groupby(key)["r_net"]
    out = pd.DataFrame({
        "trades": g.size(),
        "expectancy_R": g.mean().round(3),
        "win_rate": t.groupby(key)["r_net"].apply(lambda s: (s > 0).mean()).round(3),
        "total_R": g.sum().round(2),
    })
    return out
