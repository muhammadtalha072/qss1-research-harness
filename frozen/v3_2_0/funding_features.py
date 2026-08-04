"""
QSS-1 · Funding-Rate Extension (Batch 2 · H4)
==============================================
Fetches perpetual-futures funding-rate history from the Binance public
archive and turns it into no-lookahead features on the 4H frame.

Archive: data.binance.vision/data/futures/um/monthly/fundingRate/
         {SYM}/{SYM}-fundingRate-YYYY-MM.zip
Funding events occur every 8h; timestamps are event times in ms.

No-lookahead rule: a 4H bar may only see funding events whose timestamp
is <= that bar's CLOSE time (merge_asof on close time). Verified by test.

Features added by attach_funding():
  funding_rate  — last known funding rate at bar close
  funding_pct   — rolling percentile of funding_rate over ~90 days
                  (270 funding events), the H4 crowding gauge
Symbols without perps (e.g. PAXG) simply get NaN features and are never
vetoed — the veto only fires on definite crowding evidence.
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
from feature_engine import rolling_percentile

FUT_BASE = "https://data.binance.vision/data/futures/um"
FUNDING_WINDOW = 270          # ~90 days of 8h funding events


# ----------------------------------------------------------------------
# Fetching
# ----------------------------------------------------------------------
def _download_zip_csv(url: str) -> pd.DataFrame | None:
    r = requests.get(url, timeout=60)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        with z.open(z.namelist()[0]) as fh:
            df = pd.read_csv(fh)
    return df


def _normalize_funding(df: pd.DataFrame) -> pd.DataFrame:
    """Archive columns have varied over the years; find them robustly:
    timestamp = the column whose values look like epoch ms; rate = the
    small-magnitude float column."""
    cols = {c.lower().strip(): c for c in df.columns}
    ts_col = next((cols[k] for k in cols if "time" in k), None)
    rate_col = next((cols[k] for k in cols if "rate" in k), None)
    if ts_col is None or rate_col is None:   # headerless fallback
        df = df.copy()
        df.columns = [f"c{i}" for i in range(df.shape[1])]
        ts_col = max(df.columns, key=lambda c: pd.to_numeric(df[c], errors="coerce").abs().median())
        rate_col = min(df.columns, key=lambda c: pd.to_numeric(df[c], errors="coerce").abs().median())
    out = pd.DataFrame({
        "timestamp": pd.to_numeric(df[ts_col], errors="coerce"),
        "funding_rate": pd.to_numeric(df[rate_col], errors="coerce"),
    }).dropna()
    out["timestamp"] = out["timestamp"].astype("int64")
    # normalize µs -> ms if needed (same 2025 quirk as klines)
    out.loc[out["timestamp"] > 10**14, "timestamp"] //= 1000
    return out.sort_values("timestamp").reset_index(drop=True)


def fetch_funding(symbol_nosl: str, start: date = date(2019, 9, 1),
                  cache_dir: str = "data_cache") -> pd.DataFrame:
    """Download all monthly funding files for one symbol (e.g. 'BTCUSDT').
    Cached to parquet; re-runs are instant."""
    cache = Path(cache_dir) / f"funding_{symbol_nosl}.parquet"
    cache.parent.mkdir(parents=True, exist_ok=True)
    if cache.exists():
        return pd.read_parquet(cache)

    frames, today = [], date.today()
    y, m = start.year, start.month
    while (y, m) <= (today.year, today.month):
        url = (f"{FUT_BASE}/monthly/fundingRate/{symbol_nosl}/"
               f"{symbol_nosl}-fundingRate-{y}-{m:02d}.zip")
        df = _download_zip_csv(url)
        if df is not None and len(df):
            frames.append(_normalize_funding(df))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    if not frames:
        raise RuntimeError(f"no funding data found for {symbol_nosl}")
    out = (pd.concat(frames, ignore_index=True)
           .drop_duplicates("timestamp").sort_values("timestamp")
           .reset_index(drop=True))
    out.to_parquet(cache, index=False)
    return out


# ----------------------------------------------------------------------
# Feature attachment (no-lookahead)
# ----------------------------------------------------------------------
def attach_funding(feat4: pd.DataFrame, funding: pd.DataFrame | None) -> pd.DataFrame:
    """Add funding_rate + funding_pct to a 4H feature frame.
    funding=None (no perp for this symbol) -> NaN columns (veto-immune)."""
    f = feat4.copy()
    if funding is None or funding.empty:
        f["funding_rate"] = np.nan
        f["funding_pct"] = np.nan
        return f
    fd = funding.sort_values("timestamp").copy()
    fd["funding_pct"] = rolling_percentile(fd["funding_rate"], FUNDING_WINDOW)

    close_time = f["timestamp"] + TIMEFRAME_MS["4h"]   # bar CLOSE
    merged = pd.merge_asof(
        pd.DataFrame({"close_time": close_time.astype("int64")}),
        fd.rename(columns={"timestamp": "close_time"})[
            ["close_time", "funding_rate", "funding_pct"]],
        on="close_time", direction="backward", allow_exact_matches=True,
    )
    f["funding_rate"] = merged["funding_rate"].to_numpy()
    f["funding_pct"] = merged["funding_pct"].to_numpy()
    return f


# ----------------------------------------------------------------------
# H4: the crowding veto
# ----------------------------------------------------------------------
def funding_crowding_veto(
    setups: pd.DataFrame, feats: dict[str, pd.DataFrame],
    hi: float = 85.0, lo: float = 15.0,
) -> pd.DataFrame:
    """Drop LONG setups when funding_pct > hi (crowded longs) and SHORT
    setups when funding_pct < lo (crowded shorts). NaN funding (no perp,
    warm-up) -> setup passes through untouched: veto needs evidence."""
    if setups.empty:
        return setups
    keep = []
    for _, s in setups.iterrows():
        fp = feats[s["symbol"]]["funding_pct"].iloc[int(s["bar"])]
        if pd.isna(fp):
            keep.append(True)
        elif s["direction"] == "long" and fp > hi:
            keep.append(False)
        elif s["direction"] == "short" and fp < lo:
            keep.append(False)
        else:
            keep.append(True)
    return setups.loc[keep].reset_index(drop=True)
