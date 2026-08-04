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

import csv
import hashlib

import pandas as pd
import requests

from decimal import Decimal
from pathlib import Path

from data_layer import (
    COLUMNS, TIMEFRAME_MS, DataConfig, DataLayer, repair_small_gaps,
    snap_to_grid, validate_ohlcv,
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


# =====================================================================
# A3-3 / RS2-3 (L1) plumbing - checksum-verified monthly fetch + RAW rows
# Spec: qss1_a33_addendum_rt.md RULE SPEC v2 + RT-6 (RS2-3a).
# This path never parses prices as floats (R-I2-4).
# =====================================================================


class VisionUnavailable(Exception):
    """L1 ABSTAIN signal (SD-2a): file unavailable or checksum invalid."""


def canonical_decimal(x) -> Decimal:
    """THE single canonical normalizer (R-I2-4, Owner-ruled): the
    implementation and the tests MUST both use this function. floats go
    through repr() (shortest round-trip); strings are stripped. Decimal
    equality is numeric, which realizes the registered comparison
    ('string-equal, trailing zeros stripped') exactly:
    Decimal('0.0116680') == Decimal('0.011668')."""
    if isinstance(x, float):
        return Decimal(repr(x))
    if isinstance(x, str):
        return Decimal(x.strip())
    return Decimal(x)


def vision_month_url(symbol: str, tf: str, year: int, month: int) -> str:
    return (f"{BASE}/monthly/klines/{symbol}/{tf}/"
            f"{symbol}-{tf}-{year}-{month:02d}.zip")


def fetch_vision_month(symbol: str, year: int, month: int, tf: str = "1h",
                       cache_dir: str = "vision_cache",
                       _http=requests) -> Path:
    """Return the path of a CHECKSUM-VERIFIED monthly zip (RS2-3 / SD-2).
    Cache-first; the cached copy is RE-verified on every read
    (determinism law). A corrupted cache copy is deleted and refetched
    once. Any transport failure, non-200, or hash mismatch raises
    VisionUnavailable (-> ABSTAIN, SD-2a) and never caches."""
    cdir = Path(cache_dir)
    cdir.mkdir(parents=True, exist_ok=True)
    name = f"{symbol}-{tf}-{year}-{month:02d}.zip"
    zpath, cpath = cdir / name, cdir / (name + ".CHECKSUM")

    def _verified() -> bool:
        if not (zpath.exists() and cpath.exists()):
            return False
        want = cpath.read_text().split()[0].strip().lower()
        return hashlib.sha256(zpath.read_bytes()).hexdigest() == want

    if _verified():
        return zpath
    if zpath.exists() or cpath.exists():
        print(f"[vision] cache failed re-verification -> refetch: {name}")
        for p in (zpath, cpath):
            if p.exists():
                p.unlink()
    url = vision_month_url(symbol, tf, year, month)
    try:
        rz = _http.get(url, timeout=60)
        rc = _http.get(url + ".CHECKSUM", timeout=60)
    except Exception as e:  # noqa: BLE001
        raise VisionUnavailable(f"{name}: transport error: {e}") from e
    if rz.status_code != 200 or rc.status_code != 200:
        raise VisionUnavailable(f"{name}: HTTP {rz.status_code}/{rc.status_code}")
    want = rc.text.split()[0].strip().lower()
    if hashlib.sha256(rz.content).hexdigest() != want:
        raise VisionUnavailable(f"{name}: checksum mismatch (SD-2)")
    zpath.write_bytes(rz.content)
    cpath.write_text(rc.text)
    print(f"[vision] fetched + verified: {name} ({len(rz.content)} B)")
    return zpath


def vision_rows_at(zip_path: Path, ts_ms_list) -> dict:
    """RAW-STRING (o,h,l,c,v) rows keyed by requested open-time ms.
    A requested stamp with no row -> None (ROW-ABSENT signal, RS2-3a).
    Header rows are skipped. From 2025-01 the archive uses MICROsecond
    open times; they are normalized to ms (same convention as
    _download_zip_csv). A checksum-valid but unreadable zip raises
    VisionUnavailable (-> ABSTAIN)."""
    want = {int(t) for t in ts_ms_list}
    out = {int(t): None for t in ts_ms_list}
    try:
        with zipfile.ZipFile(zip_path) as z:
            with z.open(z.namelist()[0]) as f:
                for row in csv.reader(io.TextIOWrapper(f, encoding="utf-8")):
                    if len(row) < 6 or not row[0].strip().isdigit():
                        continue  # header or junk
                    ts = int(row[0])
                    if ts > 10**14:
                        ts //= 1000
                    if ts in want:
                        out[ts] = (row[1], row[2], row[3], row[4], row[5])
    except (zipfile.BadZipFile, KeyError, IndexError, OSError) as e:
        raise VisionUnavailable(f"{zip_path.name}: unreadable ({e})") from e
    return out


def vision_all_rows(zip_path: Path) -> dict:
    """ALL data rows of a verified monthly zip as RAW-STRING
    (o,h,l,c,v) tuples keyed by ms open time -- the SD-3 (RS2-8)
    full-file probe surface. Same conventions as vision_rows_at:
    header rows skipped, MICROsecond open times normalized to ms,
    checksum-valid-but-unreadable zip raises VisionUnavailable
    (-> ABSTAIN)."""
    out: dict = {}
    try:
        with zipfile.ZipFile(zip_path) as z:
            with z.open(z.namelist()[0]) as f:
                for row in csv.reader(io.TextIOWrapper(f, encoding="utf-8")):
                    if len(row) < 6 or not row[0].strip().isdigit():
                        continue  # header or junk
                    ts = int(row[0])
                    if ts > 10**14:
                        ts //= 1000
                    out[ts] = (row[1], row[2], row[3], row[4], row[5])
    except (zipfile.BadZipFile, KeyError, IndexError, OSError) as e:
        raise VisionUnavailable(f"{zip_path.name}: unreadable ({e})") from e
    return out


def segment_repair(df: pd.DataFrame, timeframe: str = "1h",
                   max_consecutive: int = 3, max_outage: int = 48):
    """Repair small gaps WITHIN contiguous trading segments, leaving
    genuine trading halts intact.

    Frozen `repair_small_gaps` refuses any gap > max_outage, and that is
    correct: flat-patching a multi-month exchange halt would fabricate
    prices that never traded. But a symbol whose history spans such a
    halt (fork, delisting, collapse) then cannot be assembled at all --
    and qss1_batch3_registration.md deliberately includes delisted pairs
    for survivorship handling, so dropping them is not available either.

    This splits the frame at halts, calls the FROZEN repair function
    unchanged on each side, and concatenates. The halt survives as a real
    gap. Per-spell slicing at ingestion (RS2-1) keeps it out of every
    evaluated window unless a membership spell genuinely spans it, in
    which case that symbol surfaces at the registered ingestion gate
    rather than being silently dropped here.

    Returns (frame, halts); halts = [(last_ts_before, first_ts_after,
    missing_bars), ...] in chronological order.
    """
    step = TIMEFRAME_MS[timeframe]
    d = df.sort_values("timestamp").reset_index(drop=True)
    if len(d) < 2:
        return d, []
    ts = d["timestamp"].to_numpy()
    missing = (ts[1:] - ts[:-1]) // step - 1
    cuts = [i for i in range(len(missing)) if missing[i] > max_outage]
    halts = [(int(ts[i]), int(ts[i + 1]), int(missing[i])) for i in cuts]
    bounds = [0] + [i + 1 for i in cuts] + [len(d)]
    segs = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        seg = d.iloc[a:b].reset_index(drop=True)
        segs.append(seg if len(seg) < 2 else repair_small_gaps(
            seg, timeframe, max_consecutive=max_consecutive,
            max_outage=max_outage))
    out = pd.concat(segs, ignore_index=True) if len(segs) > 1 else segs[0]
    return out.sort_values("timestamp").reset_index(drop=True), halts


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
