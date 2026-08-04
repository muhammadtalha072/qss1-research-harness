"""
QSS-1 · Batch 3 · b3_oi — OI metrics acquisition (ADAPTER level)
=================================================================
Owner rulings 2026-07-25: D-5 = ADAPTER MODULE, D-2 = QUARANTINE AND
REBUILD, E-4 = per-spell grouping.

Frozen `oi_features.py` is NOT modified. This module only ACQUIRES and
assembles a cache byte-compatible with frozen `attach_oi_change`: one
parquet per symbol, columns `timestamp` (int64 ms) and `oi` (float),
deduped and sorted.

Why an adapter exists (all measured 2026-07-25):
  * need-set 5902 (symbol, day) -> 11510 requests. Frozen
    `fetch_oi_for_dates` calls raise_for_status() on any non-404 with no
    retry, so at a CDN-grade 1e-4 per-request failure rate its chance of
    completing is ~32%; it cannot resume; and `need -= have_days`
    re-requests every legitimately absent day on every future run.
  * the upstream archive is NOT immutable (a cached row was found
    unreproducible from current source), so raw zips + checksums are
    RETAINED and re-verified locally.
  * file structure varies: two span conventions ([d 00:00..23:55] and
    [d 00:05..d+1 00:00]), two duplication conventions (dup 2.00 before
    2021-07, 1.00 after), isolated non-monotone days, second-level
    timestamp jitter.

Three deliberate divergences from `fetch_vision_month`, which this
otherwise mirrors:
  1. HTTP states are NEVER collapsed (M-021). In the klines path a
     collapse yields ABSTAIN and falls through to the L2 admission leg,
     so nothing is lost; here it would yield NaN -> the veto passes ->
     v3.2.0 runs without its only discriminator. This is NOT a defect
     claim against fetch_binance_vision.py: its consequence differs and
     it is pinned and under test.
  2. Availability is ENUMERATED from the bucket listing, never inferred
     from a 404. A day is either published or terminally absent with no
     HTTP call at all.
  3. Per-file structure is RECORDED, never assumed.

Paths: this module hardcodes NONE (M-012). Callers pass Drive-backed
directories so every artifact is durable the moment it lands — free-tier
Colab sessions are reclaimable mid-run (M-008).
"""

from __future__ import annotations

import csv
import hashlib
import io
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

S3_ENDPOINT = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
FUT_BASE = "https://data.binance.vision/data/futures/um"
PREFIX = "data/futures/um/daily/metrics/{sym}/"

TERMINAL = ("PRESENT_VERIFIED", "NOT_PUBLISHED", "PRESENT_UNVERIFIED",
            "CHECKSUM_MISMATCH")
RETRYABLE = ("HTTP_RETRYABLE", "TRANSPORT_ERROR", "UNREADABLE")

LEDGER_COLUMNS = [
    "utc", "symbol", "day", "state", "http_zip", "http_ck", "bytes",
    "sha256", "rows", "uniq", "dup_factor", "first_ts", "last_ts",
    "spill", "cadences", "n_nonpositive",
]


class MetricsUnavailable(Exception):
    """`state` carries the specific reason; the failure modes are never
    merged into one (M-021)."""

    def __init__(self, message, state, http_zip=None, http_ck=None):
        super().__init__(message)
        self.state = state
        self.http_zip = http_zip
        self.http_ck = http_ck


# ----------------------------------------------------------------------
# Enumeration
# ----------------------------------------------------------------------
def metrics_url(symbol: str, day: date) -> str:
    return (f"{FUT_BASE}/daily/metrics/{symbol}/"
            f"{symbol}-metrics-{day.isoformat()}.zip")


def _parse_keys(xml: str):
    """Split form proven against the live endpoint (EXEC-3/EXEC-6).
    ElementTree is avoided: the response carries a default namespace and
    this is the parser that was actually verified."""
    return [k.split("<Key>")[1] for k in xml.split("</Key>")[:-1]
            if "<Key>" in k]


def list_metrics_days(symbol, *, _http=requests, max_pages: int = 40):
    """Fully paginated enumeration. Returns (days, skipped_keys, pages).

    Keys whose date component is not ISO are QUARANTINED into
    skipped_keys rather than raising: the archive contains at least one
    malformed key (MATICUSDT-metrics-1993.zip) which would otherwise
    take the whole run down via date.fromisoformat.
    """
    days, skipped, marker, pages = set(), [], "", 0
    while pages < max_pages:
        params = {"delimiter": "/", "max-keys": "1000",
                  "prefix": PREFIX.format(sym=symbol)}
        if marker:
            params["marker"] = marker
        r = _http.get(S3_ENDPOINT, params=params, timeout=60)
        if r.status_code != 200:
            raise MetricsUnavailable(
                f"{symbol}: listing HTTP {r.status_code} page {pages}",
                "HTTP_RETRYABLE", http_zip=r.status_code)
        pages += 1
        keys = _parse_keys(r.text)
        if not keys:
            break
        for k in keys:
            if not k.endswith(".zip"):
                continue
            stem = k.rsplit("/", 1)[-1]
            if "-metrics-" not in stem:
                skipped.append(k)
                continue
            token = stem.split("-metrics-", 1)[1][:-4]
            try:
                days.add(date.fromisoformat(token))
            except ValueError:
                skipped.append(k)
        if "<IsTruncated>true</IsTruncated>" not in r.text:
            break
        marker = (r.text.split("<NextMarker>")[1].split("</NextMarker>")[0]
                  if "<NextMarker>" in r.text else keys[-1])
    return sorted(days), skipped, pages


# ----------------------------------------------------------------------
# Fetch
# ----------------------------------------------------------------------
def fetch_metrics_day(symbol, day, zip_dir, *, _http=requests):
    """Path of a CHECKSUM-VERIFIED daily metrics zip.

    Cache-first; the cached copy is RE-verified against the CACHED
    checksum on every read (determinism law, load-bearing because the
    upstream archive mutates). A corrupted cache copy is deleted and
    refetched once. Nothing is ever cached unverified.
    """
    cdir = Path(zip_dir)
    cdir.mkdir(parents=True, exist_ok=True)
    name = f"{symbol}-metrics-{day.isoformat()}.zip"
    zpath, cpath = cdir / name, cdir / (name + ".CHECKSUM")

    def _verified():
        if not (zpath.exists() and cpath.exists()):
            return False
        want = cpath.read_text().split()[0].strip().lower()
        return hashlib.sha256(zpath.read_bytes()).hexdigest() == want

    if _verified():
        return zpath
    if zpath.exists() or cpath.exists():
        print(f"[b3_oi] cache failed re-verification -> refetch: {name}")
        for p in (zpath, cpath):
            if p.exists():
                p.unlink()

    url = metrics_url(symbol, day)
    try:
        rz = _http.get(url, timeout=60)
        rc = _http.get(url + ".CHECKSUM", timeout=60)
    except Exception as e:  # noqa: BLE001
        raise MetricsUnavailable(f"{name}: transport: {e}",
                                 "TRANSPORT_ERROR") from e

    if rz.status_code == 404:
        raise MetricsUnavailable(f"{name}: not published", "NOT_PUBLISHED",
                                 http_zip=404, http_ck=rc.status_code)
    if rz.status_code != 200:
        raise MetricsUnavailable(f"{name}: zip HTTP {rz.status_code}",
                                 "HTTP_RETRYABLE", http_zip=rz.status_code,
                                 http_ck=rc.status_code)
    if rc.status_code != 200:
        raise MetricsUnavailable(
            f"{name}: zip present, CHECKSUM HTTP {rc.status_code}; data "
            f"EXISTS and is unverifiable - NOT the same as absent",
            "PRESENT_UNVERIFIED", http_zip=200, http_ck=rc.status_code)
    want = rc.text.split()[0].strip().lower()
    if hashlib.sha256(rz.content).hexdigest() != want:
        raise MetricsUnavailable(f"{name}: checksum mismatch",
                                 "CHECKSUM_MISMATCH", http_zip=200,
                                 http_ck=200)
    zpath.write_bytes(rz.content)
    cpath.write_text(rc.text)
    return zpath


# ----------------------------------------------------------------------
# Parse
# ----------------------------------------------------------------------
def read_metrics_day(zip_path):
    """(DataFrame[timestamp int64 ms, oi float], facts dict).

    Each constraint traces to a measurement made 2026-07-25:
      * `create_time` matched EXACTLY. The frozen helper uses
        `"time" in k`, which resolves by column order and would silently
        pick a different column if Binance added one.
      * ms via the frozen resolution-independent idiom, never
        astype('int64') - pandas no longer guarantees ns resolution.
      * duplicate timestamps ASSERTED equal. Some eras duplicate every
        snapshot; keep-first would be an unrecorded adjudication.
      * non-positive `oi` COUNTED. In the CLOSE position it yields
        oi_change = -1.0 and a hard false veto.
    """
    zp = Path(zip_path)
    with zipfile.ZipFile(io.BytesIO(zp.read_bytes())) as z:
        with z.open(z.namelist()[0]) as fh:
            raw = pd.read_csv(fh)
    for col in ("create_time", "sum_open_interest"):
        if col not in raw.columns:
            raise ValueError(f"{zp.name}: no {col} column; got "
                             f"{list(raw.columns)}")

    ct = pd.to_datetime(raw["create_time"], utc=True, format="mixed")
    ts = (ct - pd.Timestamp(0, tz="UTC")) // pd.Timedelta(milliseconds=1)
    oi = pd.to_numeric(raw["sum_open_interest"], errors="coerce")
    df = pd.DataFrame({"timestamp": ts, "oi": oi}).dropna()
    df["timestamp"] = df["timestamp"].astype("int64")

    dup = df.groupby("timestamp")["oi"].nunique(dropna=False)
    bad = dup[dup > 1]
    if len(bad):
        raise ValueError(
            f"{zp.name}: {len(bad)} timestamp(s) carry conflicting oi "
            f"values; keep-first would be an unrecorded adjudication. "
            f"First: {int(bad.index[0])}")

    out = (df.drop_duplicates("timestamp")
             .sort_values("timestamp").reset_index(drop=True))
    u = out["timestamp"].to_numpy()
    deltas = pd.Series(u).diff().dropna()
    lo = pd.to_datetime(u[0], unit="ms", utc=True) if len(u) else None
    hi = pd.to_datetime(u[-1], unit="ms", utc=True) if len(u) else None
    facts = {
        "rows": int(len(raw)),
        "uniq": int(len(out)),
        "dup_factor": round(len(raw) / max(len(out), 1), 4),
        "first_ts": lo.isoformat() if lo is not None else "",
        "last_ts": hi.isoformat() if hi is not None else "",
        "spill": bool(lo is not None and hi is not None
                      and hi.date() > lo.date()),
        "cadences": int(deltas.nunique()),
        "n_nonpositive": int((out["oi"] <= 0).sum()),
    }
    return out, facts


# ----------------------------------------------------------------------
# Ledger
# ----------------------------------------------------------------------
def read_ledger(ledger_path):
    """{(symbol, day_iso): state} for TERMINAL rows only."""
    p = Path(ledger_path)
    if not p.is_file():
        return {}
    done = {}
    with p.open(newline="") as fh:
        for row in csv.DictReader(fh):
            if row.get("state") in TERMINAL:
                done[(row["symbol"], row["day"])] = row["state"]
    return done


def append_ledger(ledger_path, rows):
    """Append, writing the header exactly once, flushed so a reclaimed
    session loses nothing already recorded."""
    p = Path(ledger_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    new = not p.is_file()
    with p.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=LEDGER_COLUMNS)
        if new:
            w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in LEDGER_COLUMNS})
        fh.flush()
    return p


def _row(symbol, day, state, **kw):
    r = {k: "" for k in LEDGER_COLUMNS}
    r.update(utc=datetime.now(timezone.utc).isoformat(),
             symbol=symbol, day=day.isoformat(), state=state)
    r.update({k: v for k, v in kw.items() if k in LEDGER_COLUMNS})
    return r


# ----------------------------------------------------------------------
# Acquisition
# ----------------------------------------------------------------------
def need_days(setup_days, back: int = 1, forward: int = 0):
    """Frozen rule: each setup date plus `back` prior days.

    Defaults reproduce `fetch_oi_for_dates` exactly ({d, d-1}). D-1 is
    UNRULED; `forward` exists so the alternative is a parameter change
    rather than a rewrite, and is not exercised by default.
    """
    out = set()
    for d in setup_days:
        for k in range(-back, forward + 1):
            out.add(d + timedelta(days=k))
    return sorted(out)


def acquire_symbol(symbol, days, cache_dir, zip_dir, ledger_path, *,
                   _http=requests, max_workers: int = 8, verbose=True):
    """Fetch, verify, parse and cache one symbol.

    Concurrency is bounded and CONFINED: worker threads do network only
    and return results; every ledger append and every parquet write
    happens on the calling thread, so nothing shared is mutated
    concurrently. Days already terminal in the ledger are skipped without
    a request, which is what makes a reclaimed session cheap.
    """
    days = sorted(set(days))
    done = read_ledger(ledger_path)
    todo = [d for d in days if (symbol, d.isoformat()) not in done]
    st = {"symbol": symbol, "requested": len(days),
          "already_terminal": len(days) - len(todo), "listed": 0,
          "skipped_keys": 0, "fetched": 0, "not_published": 0,
          "unverified": 0, "checksum_mismatch": 0, "retryable": 0,
          "unreadable": 0, "rows": 0, "nonpositive": 0}
    if not todo:
        return st

    published, skipped, _pages = list_metrics_days(symbol, _http=_http)
    pub = set(published)
    st["listed"], st["skipped_keys"] = len(pub), len(skipped)

    absent = [d for d in todo if d not in pub]
    fetchable = [d for d in todo if d in pub]
    rows = [_row(symbol, d, "NOT_PUBLISHED") for d in absent]
    st["not_published"] = len(absent)

    def _work(d):
        try:
            return d, fetch_metrics_day(symbol, d, zip_dir, _http=_http), None
        except MetricsUnavailable as e:
            return d, None, e

    results = []
    if fetchable:
        with ThreadPoolExecutor(max_workers=max(1, int(max_workers))) as ex:
            results = list(ex.map(_work, fetchable))

    frames = []
    for d, zpath, err in results:
        if err is not None:
            rows.append(_row(symbol, d, err.state, http_zip=err.http_zip,
                             http_ck=err.http_ck))
            key = {"PRESENT_UNVERIFIED": "unverified",
                   "CHECKSUM_MISMATCH": "checksum_mismatch",
                   "NOT_PUBLISHED": "not_published"}.get(err.state, "retryable")
            st[key] += 1
            continue
        try:
            df, facts = read_metrics_day(zpath)
        except Exception as e:  # noqa: BLE001
            rows.append(_row(symbol, d, "UNREADABLE", sha256=str(e)[:80]))
            st["unreadable"] += 1
            continue
        b = Path(zpath).read_bytes()
        rows.append(_row(symbol, d, "PRESENT_VERIFIED", http_zip=200,
                         http_ck=200, bytes=len(b),
                         sha256=hashlib.sha256(b).hexdigest(), **facts))
        frames.append(df)
        st["fetched"] += 1
        st["nonpositive"] += facts["n_nonpositive"]

    append_ledger(ledger_path, rows)

    if frames:
        cdir = Path(cache_dir)
        cdir.mkdir(parents=True, exist_ok=True)
        target = cdir / f"oi_{symbol}.parquet"
        have = [pd.read_parquet(target)] if target.is_file() else []
        merged = (pd.concat(have + frames, ignore_index=True)
                    .drop_duplicates("timestamp")
                    .sort_values("timestamp").reset_index(drop=True))
        merged["timestamp"] = merged["timestamp"].astype("int64")
        merged["oi"] = merged["oi"].astype("float64")
        merged.to_parquet(target)
        st["rows"] = int(len(merged))
    if verbose:
        print(f"[b3_oi] {symbol:<14} req={st['requested']:<5} "
              f"skip={st['already_terminal']:<5} fetched={st['fetched']:<5} "
              f"absent={st['not_published']:<5} retry={st['retryable']:<3} "
              f"unver={st['unverified']:<3} rows={st['rows']}")
    return st


def build_oi_cache(need_by_symbol, cache_dir, zip_dir, ledger_path, *,
                   _http=requests, max_workers: int = 8, verbose=True):
    """Acquire OI for every symbol. Resumable at symbol granularity and,
    through the ledger, at day granularity."""
    out, t0 = [], time.time()
    for sym in sorted(need_by_symbol):
        out.append(acquire_symbol(sym, need_by_symbol[sym], cache_dir,
                                  zip_dir, ledger_path, _http=_http,
                                  max_workers=max_workers, verbose=verbose))
    if verbose:
        print(f"[b3_oi] {len(out)} symbols in {time.time() - t0:.0f}s")
    return pd.DataFrame(out)
