"""Shared synthetic market generator (extracted so multiple suites use it)."""
import numpy as np, pandas as pd
from data_layer import COLUMNS, TIMEFRAME_MS

def make_market(n=4000, drift=0.0006, seed=3, base=50_000.0):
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
    return pd.DataFrame({
        "timestamp": t0 + np.arange(n) * TIMEFRAME_MS["1h"],
        "open": open_, "high": high, "low": low, "close": close,
        "volume": vol,
    })[COLUMNS]
