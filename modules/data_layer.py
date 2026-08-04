"""
QSS-1 · Module 1 · Data Layer
==============================
One job: deliver clean, gap-checked, multi-timeframe OHLCV data.
Used identically by the backtester and the live signal engine.

Design decisions (from the approved design doc):
- 1H is the base timeframe; 4H is RESAMPLED from 1H (single source of truth,
  timeframes can never disagree).
- Data is cached locally (parquet). Re-runs only fetch new candles.
- The still-forming (incomplete) candle is ALWAYS dropped -> no lookahead.
- Integrity checks run on every load; problems raise loud errors, never
  silent fixes.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

# ccxt is only needed for live fetching; the rest of the module (validation,
# resampling, caching) works without it, so we import lazily.
try:
    import ccxt
    HAS_CCXT = True
except ImportError:
    HAS_CCXT = False


# ----------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class DataConfig:
    exchange_id: str = "binance"
    symbol: str = "BTC/USDT"
    base_timeframe: str = "1h"          # everything derives from this
    cache_dir: str = "data_cache"
    max_candles_per_request: int = 1000  # Binance API page size
    request_pause_sec: float = 0.4       # stay well under rate limits

    @property
    def cache_path(self) -> Path:
        safe_symbol = self.symbol.replace("/", "-")
        return Path(self.cache_dir) / f"{self.exchange_id}_{safe_symbol}_{self.base_timeframe}.parquet"


TIMEFRAME_MS = {
    "15m": 15 * 60 * 1000,
    "1h": 60 * 60 * 1000,
    "4h": 4 * 60 * 60 * 1000,
    "1d": 24 * 60 * 60 * 1000,
}

COLUMNS = ["timestamp", "open", "high", "low", "close", "volume"]


# ----------------------------------------------------------------------
# Integrity checks — the paranoid part
# ----------------------------------------------------------------------
class DataIntegrityError(Exception):
    """Raised when data fails validation. We never trade on broken data."""


def validate_ohlcv(df: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    """Run every integrity check. Returns the df (sorted) or raises loudly.

    Checks:
      1. required columns present
      2. no duplicate timestamps
      3. no gaps (every bar exactly one step after the previous)
      4. prices positive, high >= low, high >= open/close >= low
      5. no absurd single-bar spikes (>40% move in one candle -> inspect)
    """
    if df.empty:
        raise DataIntegrityError("DataFrame is empty.")

    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise DataIntegrityError(f"Missing columns: {missing}")

    df = df.sort_values("timestamp").reset_index(drop=True)

    # 2. duplicates
    dup = df["timestamp"].duplicated()
    if dup.any():
        raise DataIntegrityError(
            f"{dup.sum()} duplicate timestamps, first at "
            f"{pd.to_datetime(df.loc[dup.idxmax(), 'timestamp'], unit='ms')}"
        )

    # 3. gaps
    step = TIMEFRAME_MS[timeframe]
    diffs = df["timestamp"].diff().dropna()
    gaps = diffs[diffs != step]
    if not gaps.empty:
        first_gap_at = pd.to_datetime(
            df.loc[gaps.index[0] - 1, "timestamp"], unit="ms"
        )
        raise DataIntegrityError(
            f"{len(gaps)} gap(s)/irregular step(s); first after {first_gap_at} "
            f"(expected {step} ms, got {int(gaps.iloc[0])} ms)"
        )

    # 4. price sanity
    bad_price = (
        (df[["open", "high", "low", "close"]] <= 0).any(axis=1)
        | (df["high"] < df["low"])
        | (df["high"] < df[["open", "close"]].max(axis=1))
        | (df["low"] > df[["open", "close"]].min(axis=1))
        | (df["volume"] < 0)
    )
    if bad_price.any():
        raise DataIntegrityError(
            f"{bad_price.sum()} bar(s) with impossible OHLCV values, first at "
            f"{pd.to_datetime(df.loc[bad_price.idxmax(), 'timestamp'], unit='ms')}"
        )

    # 5. spike check — timeframe-aware. Hourly bars beyond 40% are near
    # certainly corrupt; DAILY bars legitimately reach 40%+ in real crashes
    # (ETH -43% on 2020-03-12, Black Thursday). Thresholds admit history,
    # refuse corruption (e.g. decimal-shift errors).
    spike_limit = {"15m": 0.30, "1h": 0.40, "4h": 0.55, "1d": 0.75}[timeframe]
    ret = df["close"].pct_change().abs()
    spikes = ret[ret > spike_limit]
    if not spikes.empty:
        raise DataIntegrityError(
            f"{len(spikes)} bar(s) with >{spike_limit:.0%} single-bar move — "
            f"inspect manually "
            f"(first at {pd.to_datetime(df.loc[spikes.index[0], 'timestamp'], unit='ms')})"
        )

    return df


def snap_to_grid(df: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    """Snap off-grid timestamps to the timeframe grid (floor).

    Archive artifact: after long outages, Binance's first kline can carry
    its actual mid-hour resume time instead of a round hour. We floor such
    rows to their containing bar, report loudly, and guard collisions
    (if a snapped row would collide with an existing on-grid row, the
    on-grid row wins).
    """
    step = TIMEFRAME_MS[timeframe]
    df = df.sort_values("timestamp").reset_index(drop=True)
    off = df["timestamp"] % step != 0
    n_off = int(off.sum())
    if n_off == 0:
        return df
    for idx in df.index[off]:
        old = int(df.loc[idx, "timestamp"])
        new = (old // step) * step
        print(f"[SNAP] off-grid timestamp "
              f"{pd.to_datetime(old, unit='ms')} -> "
              f"{pd.to_datetime(new, unit='ms')} UTC (archive artifact)")
        df.loc[idx, "timestamp"] = new
    df = (
        df.drop_duplicates(subset="timestamp", keep="first")
        .sort_values("timestamp")
        .reset_index(drop=True)
    )
    return df


def repair_small_gaps(
    df: pd.DataFrame, timeframe: str, max_consecutive: int = 3,
    max_outage: int = 48,
) -> pd.DataFrame:
    """Patch gaps (exchange outages) with flat synthetic candles.

    Two-tier policy (decided 2026-07-09 after the Feb-2018 Binance outage):
      * gaps <= max_consecutive: silent small patch (as before)
      * gaps <= max_outage (default 48 bars = 2 days on 1h): patched for
        CONTINUITY, but printed LOUDLY as [OUTAGE]. Downstream, the setup
        detector quarantines a window after synthetic runs so distorted
        indicators are never traded on.
      * gaps > max_outage: refused — that is a data boundary, human eyes
        required.
    Synthetic candles: open=high=low=close=previous close, volume=0.
    """
    df = df.sort_values("timestamp").reset_index(drop=True)
    step = TIMEFRAME_MS[timeframe]
    diffs = df["timestamp"].diff()
    gap_idx = diffs[diffs > step].index

    if len(gap_idx) == 0:
        return df

    patches = []
    for i in gap_idx:
        n_missing = int(diffs[i] // step) - 1
        gap_start = pd.to_datetime(df.loc[i - 1, "timestamp"], unit="ms")
        if n_missing > max_outage:
            raise DataIntegrityError(
                f"Gap of {n_missing} candles after {gap_start} exceeds "
                f"outage limit ({max_outage}) — investigate manually."
            )
        if n_missing > max_consecutive:
            print(f"[OUTAGE] {n_missing} candles missing after {gap_start} "
                  f"UTC — flat-patched; detector will quarantine this window")
        prev_close = df.loc[i - 1, "close"]
        for k in range(1, n_missing + 1):
            patches.append(
                {
                    "timestamp": int(df.loc[i - 1, "timestamp"] + k * step),
                    "open": prev_close, "high": prev_close,
                    "low": prev_close, "close": prev_close, "volume": 0.0,
                }
            )
        print(
            f"[repair] {n_missing} synthetic candle(s) inserted after "
            f"{gap_start} UTC (exchange outage patch)"
        )

    out = (
        pd.concat([df, pd.DataFrame(patches)], ignore_index=True)
        .sort_values("timestamp")
        .reset_index(drop=True)
    )
    return out


# ----------------------------------------------------------------------
# Resampling — 4H (or any TF) built from 1H, never downloaded separately
# ----------------------------------------------------------------------
def resample(df_1h: pd.DataFrame, target: str = "4h") -> pd.DataFrame:
    """Build a higher timeframe from base 1H candles.

    Uses standard OHLCV aggregation:
      open  = first open of the group
      high  = max high
      low   = min low
      close = last close
      volume= sum

    Only COMPLETE target candles are returned (a 4H candle made of fewer
    than 4 one-hour bars is dropped) -> no partial-candle lookahead.
    """
    rule = {"4h": "4h", "1h": "1h", "1d": "1D"}[target]
    bars_needed = TIMEFRAME_MS[target] // TIMEFRAME_MS["1h"]

    d = df_1h.copy()
    d["dt"] = pd.to_datetime(d["timestamp"], unit="ms", utc=True)
    d = d.set_index("dt")

    agg = d.resample(rule, label="left", closed="left").agg(
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        volume=("volume", "sum"),
        n_bars=("close", "count"),
    )
    agg = agg[agg["n_bars"] == bars_needed].drop(columns="n_bars")
    agg = agg.reset_index()
    # Unit-independent conversion to epoch milliseconds (works whether pandas
    # stores datetimes in ns, us, or ms internally).
    agg["timestamp"] = (
        (agg["dt"] - pd.Timestamp(0, tz="UTC")) // pd.Timedelta(milliseconds=1)
    )
    return agg[COLUMNS].reset_index(drop=True)


# ----------------------------------------------------------------------
# Fetching + caching
# ----------------------------------------------------------------------
class DataLayer:
    """Public interface of Module 1.

    Typical use:
        dl = DataLayer(DataConfig())
        dl.update()                    # fetch new candles into cache
        df1h = dl.load("1h")           # validated 1H data
        df4h = dl.load("4h")           # resampled + validated 4H data
    """

    def __init__(self, config: DataConfig):
        self.cfg = config
        self.cfg.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self._exchange = None

    # -- exchange ------------------------------------------------------
    def _get_exchange(self):
        if not HAS_CCXT:
            raise RuntimeError("ccxt not installed — live fetching unavailable.")
        if self._exchange is None:
            self._exchange = getattr(ccxt, self.cfg.exchange_id)(
                {"enableRateLimit": True}
            )
        return self._exchange

    # -- cache ---------------------------------------------------------
    def _load_cache(self) -> pd.DataFrame:
        if self.cfg.cache_path.exists():
            return pd.read_parquet(self.cfg.cache_path)
        return pd.DataFrame(columns=COLUMNS)

    def _save_cache(self, df: pd.DataFrame) -> None:
        df.to_parquet(self.cfg.cache_path, index=False)

    # -- fetching ------------------------------------------------------
    def update(self, start: str = "2022-01-01") -> int:
        """Fetch candles from `start` (or from last cached candle) to now.

        Returns the number of NEW candles added. The still-forming candle
        is dropped before saving.
        """
        ex = self._get_exchange()
        step = TIMEFRAME_MS[self.cfg.base_timeframe]

        cached = self._load_cache()
        if cached.empty:
            since = int(pd.Timestamp(start, tz="UTC").timestamp() * 1000)
        else:
            since = int(cached["timestamp"].max()) + step

        rows = []
        while True:
            batch = ex.fetch_ohlcv(
                self.cfg.symbol,
                timeframe=self.cfg.base_timeframe,
                since=since,
                limit=self.cfg.max_candles_per_request,
            )
            if not batch:
                break
            rows.extend(batch)
            since = batch[-1][0] + step
            if len(batch) < self.cfg.max_candles_per_request:
                break
            time.sleep(self.cfg.request_pause_sec)

        if not rows:
            return 0

        new = pd.DataFrame(rows, columns=COLUMNS)

        # Drop the still-forming candle: its timestamp + one step is in the future.
        now_ms = int(time.time() * 1000)
        new = new[new["timestamp"] + step <= now_ms]

        merged = (
            pd.concat([cached, new], ignore_index=True)
            .drop_duplicates(subset="timestamp", keep="last")
            .sort_values("timestamp")
            .reset_index(drop=True)
        )
        merged = validate_ohlcv(merged, self.cfg.base_timeframe)
        self._save_cache(merged)
        return len(merged) - len(cached)

    # -- loading -------------------------------------------------------
    def load(self, timeframe: str = "1h") -> pd.DataFrame:
        """Return validated data for the requested timeframe.

        1h  -> straight from cache (validated).
        4h  -> resampled from 1h, then validated.
        Adds a human-readable 'dt' column (UTC) for convenience.
        """
        base = validate_ohlcv(self._load_cache(), self.cfg.base_timeframe)
        if timeframe == self.cfg.base_timeframe:
            out = base
        elif timeframe in ("4h", "1d"):
            out = validate_ohlcv(resample(base, timeframe), timeframe)
        else:
            raise ValueError(f"Unsupported timeframe: {timeframe}")
        out = out.copy()
        out["dt"] = pd.to_datetime(out["timestamp"], unit="ms", utc=True)
        return out
