"""
QSS-1 · Alternative fetcher: Binance Vision public data archive
================================================================
Use this on Google Colab (Binance's normal API blocks US IPs, which is
where Colab runs). Downloads official monthly + daily kline zip files
from data.binance.vision and saves them into the SAME parquet cache
that data_layer.py uses — so everything downstream is unchanged.

Run:
    !pip install pandas pyarrow requests -q
    !python fetch_binance_vision.py
Then load data exactly as before:
    from data_layer import DataConfig, DataLayer
    dl = DataLayer(DataConfig())
    df1h = dl.load("1h")
"""

from __future__ import annotations

import io
import zipfile
from datetime import date, timedelta

import pandas as pd
import requests

from data_layer import (
    COLUMNS, DataConfig, DataLayer, repair_small_gaps, snap_to_grid,
    validate_ohlcv,
)

BASE = "https://data.binance.vision/data/spot"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "SOLUSDT"]  # v2 set
TF = "1h"
START = date(2018, 1, 1)

# Binance kline CSV columns (no header row in the files)
KL_COLS = [
    "timestamp", "open", "high", "low", "close", "volume",
    "close_time", "quote_vol", "trades", "taker_base", "taker_quote", "ignore",
]


def _download_zip_csv(url: str) -> pd.DataFrame | None:
    """Download one zip, return its CSV as a DataFrame, or None if 404."""
    r = requests.get(url, timeout=60)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        with z.open(z.namelist()[0]) as f:
            df = pd.read_csv(f, header=None, names=KL_COLS)
    # Some files ship with a header row — drop it if present.
    if isinstance(df.iloc[0]["timestamp"], str) and not str(df.iloc[0]["timestamp"]).isdigit():
        df = df.iloc[1:].reset_index(drop=True)
    df = df[COLUMNS].astype(float)
    df["timestamp"] = df["timestamp"].astype("int64")
    # From 2025-01 onward, archive timestamps are MICROseconds; before that,
    # milliseconds. Normalize everything to milliseconds.
    df.loc[df["timestamp"] > 10**14, "timestamp"] //= 1000
    return df


def _month_iter(start: date, end: date):
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1


def fetch_symbol(symbol: str) -> pd.DataFrame:
    today = date.today()
    frames = []
    last_full_month = (today.replace(day=1) - timedelta(days=1))
    print(f"[{symbol}] downloading monthly files...")
    for y, m in _month_iter(START, last_full_month):
        url = f"{BASE}/monthly/klines/{symbol}/{TF}/{symbol}-{TF}-{y}-{m:02d}.zip"
        df = _download_zip_csv(url)
        if df is None:
            print(f"  {y}-{m:02d}: not found (skipped)")
            continue
        frames.append(df)
    print(f"[{symbol}] downloading daily files for current month...")
    d = today.replace(day=1)
    while d < today:
        url = f"{BASE}/daily/klines/{symbol}/{TF}/{symbol}-{TF}-{d.isoformat()}.zip"
        df = _download_zip_csv(url)
        if df is not None:
            frames.append(df)
        d += timedelta(days=1)
    full = (
        pd.concat(frames, ignore_index=True)
        .drop_duplicates(subset="timestamp", keep="last")
        .sort_values("timestamp")
        .reset_index(drop=True)
    )
    return full


if __name__ == "__main__":
    for sym in SYMBOLS:
        pretty = sym.replace("USDT", "/USDT")
        cfg = DataConfig(symbol=pretty)
        dl = DataLayer(cfg)
        data = fetch_symbol(sym)
        data = snap_to_grid(data, "1h")
        data = repair_small_gaps(data, "1h", max_consecutive=3)
        data = validate_ohlcv(data, "1h")
        dl._save_cache(data)
        df1 = dl.load("1h")
        print(f"[{sym}] 1H candles: {len(df1):,} "
              f"({df1['dt'].iloc[0]} -> {df1['dt'].iloc[-1]})")
        print(f"[{sym}] cache: {cfg.cache_path}\n")
