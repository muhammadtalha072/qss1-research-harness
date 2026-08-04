"""
QSS-1 · Batch 2 · H5 — Open-Interest expansion on ignition
===========================================================
Hypothesis: a compression breakout accompanied by EXPANDING open interest
(new positions entering) is real participation; a breakout on flat or
shrinking OI is closing-flow / stop-runs and fails more often.

Data: Binance futures metrics archive (5-minute snapshots incl.
sum_open_interest), published as DAILY zip files:
  {FUT_BASE}/daily/metrics/{SYM}/{SYM}-metrics-YYYY-MM-DD.zip

Fetch strategy: thousands of daily files exist; we download ONLY the
dates on which setups occurred (plus the prior day for bar-open lookups).
Fetched days accumulate in a per-symbol parquet cache.

No-lookahead: OI at a time t = last snapshot with timestamp <= t.
oi_change of a setup bar = (OI at bar CLOSE − OI at bar OPEN) / OI at open.
Missing data (pre-2020, gaps, PAXG) -> NaN -> setup PASSES (veto needs
evidence, same law as H4).
"""

from __future__ import annotations

import io
import zipfile
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from data_layer import TIMEFRAME_MS

FUT_BASE = "https://data.binance.vision/data/futures/um"


# ----------------------------------------------------------------------
# Fetching (targeted, cached)
# ----------------------------------------------------------------------
def _download_metrics_day(sym: str, d: date) -> pd.DataFrame | None:
    url = f"{FUT_BASE}/daily/metrics/{sym}/{sym}-metrics-{d.isoformat()}.zip"
    r = requests.get(url, timeout=60)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        with z.open(z.namelist()[0]) as fh:
            df = pd.read_csv(fh)
    cols = {c.lower().strip(): c for c in df.columns}
    t_col = next((cols[k] for k in cols if "time" in k), None)
    oi_col = next((cols[k] for k in cols
                   if "sum_open_interest" == k or k == "sum_open_interest"), None)
    if oi_col is None:
        oi_col = next((cols[k] for k in cols
                       if "open_interest" in k and "value" not in k), None)
    if t_col is None or oi_col is None:
        return None
    ts = pd.to_numeric(df[t_col], errors="coerce")
    if ts.isna().mean() > 0.5:                       # datetime strings
        ts = pd.to_datetime(df[t_col], utc=True, errors="coerce")
        ts = (ts - pd.Timestamp(0, tz="UTC")) // pd.Timedelta(milliseconds=1)
    out = pd.DataFrame({
        "timestamp": pd.to_numeric(ts, errors="coerce"),
        "oi": pd.to_numeric(df[oi_col], errors="coerce"),
    }).dropna()
    out["timestamp"] = out["timestamp"].astype("int64")
    out.loc[out["timestamp"] > 10**14, "timestamp"] //= 1000
    return out.sort_values("timestamp").reset_index(drop=True)


def fetch_oi_for_dates(sym: str, dates: set[date],
                       cache_dir: str = "data_cache") -> pd.DataFrame:
    """Fetch metrics for the given dates (plus prior days) with caching.
    Returns all cached snapshots for the symbol."""
    cache = Path(cache_dir) / f"oi_{sym}.parquet"
    cache.parent.mkdir(parents=True, exist_ok=True)
    have = pd.read_parquet(cache) if cache.exists() else \
           pd.DataFrame(columns=["timestamp", "oi"])
    have_days = set(pd.to_datetime(have["timestamp"], unit="ms", utc=True)
                    .dt.date.unique()) if len(have) else set()
    need = set()
    for d in dates:
        need.add(d); need.add(d - timedelta(days=1))
    need -= have_days
    frames = [have] if len(have) else []
    for d in sorted(need):
        df = _download_metrics_day(sym, d)
        if df is not None and len(df):
            frames.append(df)
    if not frames:
        return have
    out = (pd.concat(frames, ignore_index=True)
           .drop_duplicates("timestamp").sort_values("timestamp")
           .reset_index(drop=True))
    out.to_parquet(cache, index=False)
    return out


# ----------------------------------------------------------------------
# OI-change attachment + veto (no-lookahead)
# ----------------------------------------------------------------------
def oi_at(oi_df: pd.DataFrame, t_ms: int, max_stale_ms: int = 3 * 3600 * 1000):
    """Last OI snapshot at or before t_ms; NaN if none or too stale."""
    if oi_df is None or oi_df.empty:
        return np.nan
    idx = oi_df["timestamp"].searchsorted(t_ms, side="right") - 1
    if idx < 0:
        return np.nan
    ts = int(oi_df["timestamp"].iloc[idx])
    if t_ms - ts > max_stale_ms:
        return np.nan
    return float(oi_df["oi"].iloc[idx])


def attach_oi_change(setups: pd.DataFrame, feats: dict[str, pd.DataFrame],
                     oi_data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Add oi_change (fractional) for each setup's breakout bar."""
    s = setups.copy()
    changes = []
    for _, row in s.iterrows():
        f = feats[row["symbol"]]
        bar_open_t = int(f["timestamp"].iloc[int(row["bar"])])
        bar_close_t = bar_open_t + TIMEFRAME_MS["4h"]
        od = oi_data.get(row["symbol"])
        a = oi_at(od, bar_open_t)
        b = oi_at(od, bar_close_t)
        changes.append((b - a) / a if (not np.isnan(a) and not np.isnan(b)
                                       and a > 0) else np.nan)
    s["oi_change"] = changes
    return s


def oi_expansion_veto(setups_with_oi: pd.DataFrame,
                      min_expansion: float = 0.005) -> pd.DataFrame:
    """H5 rule: veto setups whose breakout bar's OI change < +0.5%.
    NaN (no data) -> passes: veto requires evidence."""
    s = setups_with_oi
    keep = s["oi_change"].isna() | (s["oi_change"] >= min_expansion)
    return s.loc[keep].reset_index(drop=True)
