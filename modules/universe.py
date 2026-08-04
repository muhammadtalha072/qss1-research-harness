"""
QSS-1 · Module: Universe (B3-1)
================================
One job: point-in-time MONTHLY universe membership for the B3-1
cross-sectional out-of-sample test, built from daily quote-volume data
(Binance Vision archive, INCLUDING delisted pairs).

Governing documents (in order of authority):
  qss1_batch3_registration.md  — signed numbers, classes, no-lookahead law
  qss1_b3_amendment_01.md      — proportional hysteresis, delisting rule,
                                 escalation measurement, enumeration lock

Registered rule (do not change without a logged amendment):
  Candidates : all Binance USDT spot pairs in the Vision archive,
               including delisted (survivorship handling).
  Exclusions : stablecoin/fiat-pegged bases · leveraged tokens
               (UP/DOWN/BULL/BEAR, whitelist {JUP, SYRUP}) ·
               wrapped/pegged duplicates · the in-sample six.
  Entry      : listing age >= 180 days AND trailing-90d MEDIAN daily
               quote volume >= entry floor ($25M base), refreshed monthly.
  Exit       : delisting (no daily kline in month M-1)  OR
               trailing median < 50% of the ACTIVE entry floor
               (proportional hysteresis, Amendment 01/A1).
  Escalation : if mean monthly membership over the full eval window > 30,
               raise floor $25M -> $50M -> $100M (mechanical, blind).
  No-lookahead: membership at month M uses data strictly BEFORE M.

Design notes:
  * NaN in the volume matrix means "no kline that day" (not listed /
    delisted). A real zero-volume trading day is 0.0, not NaN — the
    distinction carries the liveness rule.
  * first-kline date is used as listing date. If the archive is missing
    a symbol's earliest months, age is UNDERstated -> entry is LATER ->
    conservative. Never anti-conservative.
  * Network functions import `requests` lazily; the membership logic and
    the whole test suite run offline on synthetic data.
"""

from __future__ import annotations

import io
import time
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

# ----------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class UniverseConfig:
    # --- signed numbers (registration + amendment 01) ---
    entry_floor_usd: float = 25e6          # signed number #1
    hysteresis_ratio: float = 0.5          # amendment 01/A1: exit = ratio*floor
    listing_age_days: int = 180
    trailing_window_days: int = 90
    escalation_floors: tuple = (25e6, 50e6, 100e6)
    max_avg_membership: float = 30.0
    # --- evaluation window (amendment 01/A5) ---
    eval_start: str = "2018-01-01"         # first membership month
    eval_end: str = "2026-07-01"           # last membership month (uses Jun data)
    fetch_start: str = "2017-08-01"        # archive start; feeds early windows
    # --- probe (registration, fastest-kill) ---
    probe_asof: str = "2023-01-01"
    probe_n: int = 5
    # --- plumbing ---
    quote_asset: str = "USDT"
    cache_dir: str = "data_cache/daily"
    request_pause_sec: float = 0.15
    max_retries: int = 3
    fetch_workers: int = 1     # >1 = threaded zip downloads (P5 cost note:
                               # serial ~2h for the full one-time fetch;
                               # 6 workers ~25 min; membership math unchanged)

    @property
    def exit_floor_usd(self) -> float:
        return self.entry_floor_usd * self.hysteresis_ratio


# ----------------------------------------------------------------------
# Exclusion enumeration — FROZEN at code sign-off (amendment 01/A4).
# Name-based only. Over-enumeration of never-listed symbols is a no-op
# and deliberately tolerated; under-enumeration is the risk.
# ----------------------------------------------------------------------
IN_SAMPLE_BASES = frozenset({"BTC", "ETH", "SOL", "BNB", "XRP", "PAXG"})

STABLE_FIAT_BASES = frozenset({
    # USD stablecoins (incl. failed/renamed — class membership, not health)
    "USDC", "BUSD", "TUSD", "DAI", "PAX", "USDP", "FDUSD", "SUSD",
    "UST", "USTC", "USDS", "USDSB", "GUSD", "PYUSD", "USDE", "USD1",
    "RLUSD", "FRAX", "LUSD", "XUSD",
    # amendment 02: A2-1 legacy OLD-alias (StableUSD archived as USDSOLD)
    # + A2-2 name-audit catches (Binance yield-USD, Binance KRW)
    "USDSOLD", "BFUSD", "BKRW",
    # EUR stablecoins
    "AEUR", "EURI",
    # fiat bases
    "EUR", "GBP", "AUD",
})

WRAPPED_PEGGED_BASES = frozenset({
    "WBTC", "WBETH", "BETH", "BNSOL", "STETH", "WETH", "RETH",
    "CBETH", "TBTC", "BTCB", "RENBTC", "WSOL", "WBNB",
})

# Amendment 02/A2-3 — tokenized equities/ETFs (Binance bStocks program).
# Complete 15-name issuer list, identity-verified via listing metadata
# on 2026-07-12 (name-only; no market data). Enumeration ONLY — never a
# *B suffix rule (protects ARB/BB/CKB/SHIB/... lookalikes, ruled IN).
TOKENIZED_EQUITY_BASES = frozenset({
    "AMDB", "CRCLB", "EWYB", "INTCB", "LITEB", "METAB", "MSFTB",
    "MSTRB", "MUB", "NVDAB", "PLTRB", "QQQB", "SNDKB", "SPCXB", "TSLAB",
})

LEVERAGED_SUFFIXES = ("UP", "DOWN", "BULL", "BEAR")
# Legitimate bases that merely END in a reserved suffix (amendment 01/A4):
LEVERAGED_WHITELIST = frozenset({"JUP", "SYRUP"})


def base_asset(symbol: str, quote: str = "USDT") -> str:
    if not symbol.endswith(quote):
        raise ValueError(f"{symbol!r} is not a {quote} pair")
    return symbol[: -len(quote)]


def classify_exclusion(symbol: str, quote: str = "USDT") -> str | None:
    """Return the exclusion reason for `symbol`, or None if it is a
    legitimate candidate. Purely name-based (blind to any market data)."""
    base = base_asset(symbol, quote)
    if base in IN_SAMPLE_BASES:
        return "in-sample six"
    if base in STABLE_FIAT_BASES:
        return "stablecoin/fiat"
    if base in WRAPPED_PEGGED_BASES:
        return "wrapped/pegged"
    if base in TOKENIZED_EQUITY_BASES:
        return "tokenized equity/ETF"
    if base not in LEVERAGED_WHITELIST and base.endswith(LEVERAGED_SUFFIXES):
        return "leveraged token"
    return None


def audit_symbol_classification(symbols: list[str],
                                quote: str = "USDT") -> pd.DataFrame:
    """One-time NAME-ONLY audit table (amendment 01/A4). No market data.

    Review this once after discovery, before membership construction.
    Any enumeration change it produces must be logged as an amendment line.
    """
    rows = []
    for s in sorted(symbols):
        reason = classify_exclusion(s, quote)
        rows.append({"symbol": s, "base": base_asset(s, quote),
                     "excluded": reason is not None,
                     "reason": reason or ""})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------
# Symbol discovery — Binance Vision S3 listing (includes DELISTED pairs;
# this is why we do NOT use the live exchangeInfo endpoint).
# ----------------------------------------------------------------------
S3_BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
KLINES_PREFIX = "data/spot/monthly/klines/"


def parse_s3_listing(xml_text: str) -> tuple[list[str], list[str], str | None]:
    """Parse one S3 ListBucket XML page (namespace-agnostic).

    Returns (common_prefixes, content_keys, next_marker) where next_marker
    is None when the listing is complete.
    """
    root = ET.fromstring(xml_text)

    def local(tag: str) -> str:
        return tag.rsplit("}", 1)[-1]

    prefixes: list[str] = []
    keys: list[str] = []
    next_marker: str | None = None
    truncated = False
    for el in root.iter():
        t = local(el.tag)
        if t == "Prefix":
            # CommonPrefixes/Prefix and the echoed request Prefix share a
            # tag name; the echo is harmless downstream (filtered by the
            # USDT-suffix / .zip checks), so collect uniques plainly.
            if el.text and el.text.endswith("/") and el.text not in prefixes:
                prefixes.append(el.text)
        elif t == "Key" and el.text:
            keys.append(el.text)
        elif t == "IsTruncated" and el.text:
            truncated = el.text.strip().lower() == "true"
        elif t == "NextMarker" and el.text:
            next_marker = el.text
    if truncated and next_marker is None:
        # V1 listing without NextMarker: last returned item is the marker.
        last_prefix = prefixes[-1] if prefixes else None
        last_key = keys[-1] if keys else None
        next_marker = max(filter(None, [last_prefix, last_key]), default=None)
    if not truncated:
        next_marker = None
    return prefixes, keys, next_marker


def _s3_get(params: dict, cfg: UniverseConfig) -> str:
    import requests  # lazy: tests never need the network
    last_err: Exception | None = None
    for attempt in range(cfg.max_retries):
        try:
            r = requests.get(S3_BASE, params=params, timeout=60)
            r.raise_for_status()
            return r.text
        except Exception as e:  # noqa: BLE001
            last_err = e
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"S3 listing failed after {cfg.max_retries} tries: "
                       f"{last_err}")


def discover_usdt_symbols(cfg: UniverseConfig = UniverseConfig()) -> list[str]:
    """All symbols ever archived under spot/monthly/klines (incl. delisted),
    filtered to *USDT pairs. Network required."""
    symbols: list[str] = []
    marker: str | None = None
    while True:
        params = {"delimiter": "/", "prefix": KLINES_PREFIX}
        if marker:
            params["marker"] = marker
        prefixes, _keys, marker = parse_s3_listing(_s3_get(params, cfg))
        for p in prefixes:
            sym = p[len(KLINES_PREFIX):].strip("/")
            if sym.endswith(cfg.quote_asset):
                symbols.append(sym)
        if marker is None:
            break
        time.sleep(cfg.request_pause_sec)
    return sorted(set(symbols))


def list_symbol_month_zips(symbol: str,
                           cfg: UniverseConfig = UniverseConfig()) -> list[str]:
    """Exact list of available 1d monthly zip keys for `symbol` (no 404
    probing). Network required."""
    prefix = f"{KLINES_PREFIX}{symbol}/1d/"
    keys: list[str] = []
    marker: str | None = None
    while True:
        params = {"prefix": prefix}
        if marker:
            params["marker"] = marker
        _prefixes, page_keys, marker = parse_s3_listing(_s3_get(params, cfg))
        keys.extend(k for k in page_keys if k.endswith(".zip"))
        if marker is None:
            break
        time.sleep(cfg.request_pause_sec)
    return sorted(set(keys))


# ----------------------------------------------------------------------
# Daily quote-volume fetch + cache
# ----------------------------------------------------------------------
# Binance kline CSV columns (identical convention to fetch_binance_vision)
KL_COLS = [
    "timestamp", "open", "high", "low", "close", "volume",
    "close_time", "quote_vol", "trades", "taker_base", "taker_quote", "ignore",
]
DAILY_COLS = ["timestamp", "quote_vol"]  # all the universe rule needs


def _parse_kline_zip(content: bytes) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(content)) as z:
        with z.open(z.namelist()[0]) as f:
            df = pd.read_csv(f, header=None, names=KL_COLS)
    # Some archive files ship a header row — drop it if present.
    if isinstance(df.iloc[0]["timestamp"], str) \
            and not str(df.iloc[0]["timestamp"]).isdigit():
        df = df.iloc[1:].reset_index(drop=True)
    df = df[DAILY_COLS].astype(float)
    df["timestamp"] = df["timestamp"].astype("int64")
    # 2025-01+ archive timestamps are MICROseconds; normalize to ms.
    df.loc[df["timestamp"] > 10**14, "timestamp"] //= 1000
    if (df["quote_vol"] < 0).any():
        raise ValueError("negative quote volume in archive file")
    return df


def _cache_path(symbol: str, cfg: UniverseConfig) -> Path:
    return Path(cfg.cache_dir) / f"{symbol}_1d.parquet"


def fetch_daily_quote_volume(symbol: str,
                             cfg: UniverseConfig = UniverseConfig(),
                             verbose: bool = True) -> pd.DataFrame:
    """Download (incrementally) all monthly 1d-kline zips for `symbol`,
    keep [timestamp, quote_vol], cache to parquet. Network required."""
    import requests  # lazy

    path = _cache_path(symbol, cfg)
    path.parent.mkdir(parents=True, exist_ok=True)
    cached = pd.read_parquet(path) if path.exists() else \
        pd.DataFrame(columns=DAILY_COLS)
    have_last = int(cached["timestamp"].max()) if len(cached) else -1

    def _download_one(key: str) -> pd.DataFrame | None:
        last_err: Exception | None = None
        for attempt in range(cfg.max_retries):
            try:
                r = requests.get(f"https://data.binance.vision/{key}",
                                 timeout=60)
                if r.status_code == 404:
                    return None
                r.raise_for_status()
                time.sleep(cfg.request_pause_sec)
                return _parse_kline_zip(r.content)
            except Exception as e:  # noqa: BLE001
                last_err = e
                time.sleep(1.5 * (attempt + 1))
        raise RuntimeError(f"{symbol} {key}: fetch failed: {last_err}")

    # Filter to months not yet cached. Monthly zips are atomic complete
    # months: any cached row inside a month implies the whole month is
    # cached -> skip it.
    todo = []
    for key in list_symbol_month_zips(symbol, cfg):
        ym = key.rsplit("-1d-", 1)[-1].replace(".zip", "")          # YYYY-MM
        month_start = pd.Timestamp(f"{ym}-01", tz="UTC")
        if int(month_start.timestamp() * 1000) <= have_last:
            continue
        if month_start < pd.Timestamp(cfg.fetch_start, tz="UTC"):
            continue
        todo.append(key)

    frames = [cached] if len(cached) else []
    if cfg.fetch_workers <= 1:
        got = [_download_one(k) for k in todo]
    else:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=cfg.fetch_workers) as ex:
            got = list(ex.map(_download_one, todo))
    new_frames = [g for g in got if g is not None]
    n_new = len(new_frames)
    frames.extend(new_frames)
    if not frames:
        raise RuntimeError(f"{symbol}: no archive data found at all")

    full = (
        pd.concat(frames, ignore_index=True)
        .drop_duplicates(subset="timestamp", keep="last")
        .sort_values("timestamp")
        .reset_index(drop=True)
    )
    full.to_parquet(path, index=False)
    if verbose:
        print(f"[{symbol}] daily rows: {len(full):,} (+{n_new} month files)")
    return full


def load_quote_volume_matrix(symbols: list[str],
                             cfg: UniverseConfig = UniverseConfig()
                             ) -> pd.DataFrame:
    """Wide matrix: index = daily UTC dates, columns = symbols, values =
    quote volume. NaN = no kline that day (not listed / delisted) — this
    NaN carries the liveness rule; never fill it with zero."""
    cols = {}
    for s in symbols:
        path = _cache_path(s, cfg)
        if not path.exists():
            raise FileNotFoundError(f"no cache for {s}: run fetch first")
        df = pd.read_parquet(path)
        idx = pd.to_datetime(df["timestamp"], unit="ms", utc=True).dt.normalize()
        ser = pd.Series(df["quote_vol"].values, index=idx)
        ser = ser[~ser.index.duplicated(keep="last")]
        cols[s] = ser
    return pd.DataFrame(cols).sort_index()


# ----------------------------------------------------------------------
# Membership — the pure, testable core
# ----------------------------------------------------------------------
def trailing_medians(qv: pd.DataFrame, month_start: pd.Timestamp,
                     window_days: int) -> pd.Series:
    """Median daily quote volume per symbol over [M - window, M).
    Rows dated exactly at M are excluded (data through M-1 only)."""
    lo = month_start - pd.Timedelta(days=window_days)
    win = qv.loc[(qv.index >= lo) & (qv.index < month_start)]
    return win.median(axis=0, skipna=True)


def build_membership(qv: pd.DataFrame,
                     cfg: UniverseConfig = UniverseConfig(),
                     entry_floor: float | None = None) -> pd.DataFrame:
    """Monthly point-in-time membership matrix (index = month starts,
    columns = symbols, values = bool).

    member[M] = alive(M) AND ( enter(M) OR stay(M) )
      alive : >=1 daily kline in calendar month M-1        (amendment A3)
      enter : not member[M-1] AND age >= 180d AND med >= entry_floor
      stay  : member[M-1] AND med >= hysteresis_ratio * entry_floor
      med   : trailing-90d median using data strictly before M

    NO-LOOKAHEAD GUARANTEE: every quantity above is computed from rows
    with index < M. first-kline dates are computed globally, which is
    provably identical to cutoff-limited computation wherever it matters:
    if a symbol's first kline is >= M, it has no data before M, its
    median is NaN and every gate fails.
    """
    entry_floor = cfg.entry_floor_usd if entry_floor is None else entry_floor
    exit_floor = entry_floor * cfg.hysteresis_ratio
    months = pd.date_range(cfg.eval_start, cfg.eval_end, freq="MS", tz="UTC")

    firsts = pd.to_datetime(pd.Series(
        {s: (qv[s].first_valid_index() if qv[s].first_valid_index()
             is not None else pd.NaT) for s in qv.columns}
    ), utc=True)

    prev = pd.Series(False, index=qv.columns)
    rows = {}
    for M in months:
        med = trailing_medians(qv, M, cfg.trailing_window_days)
        prev_month = M - pd.offsets.MonthBegin(1)
        alive = qv.loc[(qv.index >= prev_month) & (qv.index < M)] \
            .notna().any(axis=0)
        age_days = (M - firsts).dt.days                      # NaT -> NaN
        age_ok = age_days >= cfg.listing_age_days            # NaN -> False
        enter = (~prev) & age_ok & (med >= entry_floor)
        stay = prev & (med >= exit_floor)
        cur = (alive & (enter | stay)).fillna(False).astype(bool)
        rows[M] = cur
        prev = cur
    out = pd.DataFrame(rows).T
    out.index.name = "month"
    return out


@dataclass
class UniverseResult:
    membership: pd.DataFrame
    entry_floor: float
    exit_floor: float
    avg_by_floor: dict = field(default_factory=dict)
    log: list = field(default_factory=list)
    cfg: UniverseConfig = field(default_factory=UniverseConfig)


def build_universe(qv: pd.DataFrame,
                   cfg: UniverseConfig = UniverseConfig()) -> UniverseResult:
    """Membership with the MECHANICAL escalation ladder (amendment A2).

    Mean monthly membership over the full eval window > max_avg_membership
    -> next floor. Ladder ends at the last registered floor; if the mean
    still exceeds the cap there, that floor stands and the condition is
    logged loudly.
    """
    avg_by_floor: dict = {}
    log: list = []
    membership = None
    floor_used = cfg.escalation_floors[0]
    for floor in cfg.escalation_floors:
        membership = build_membership(qv, cfg, entry_floor=floor)
        avg = float(membership.sum(axis=1).mean())
        avg_by_floor[floor] = avg
        floor_used = floor
        msg = (f"[universe] floor ${floor/1e6:.0f}M -> "
               f"avg monthly membership {avg:.1f}")
        log.append(msg)
        print(msg)
        if avg <= cfg.max_avg_membership:
            break
    else:
        msg = (f"[universe] LOUD: avg membership still > "
               f"{cfg.max_avg_membership:.0f} at the last registered floor "
               f"(${floor_used/1e6:.0f}M). Ladder exhausted; floor stands "
               f"(amendment 01/A2).")
        log.append(msg)
        print(msg)
    return UniverseResult(
        membership=membership,
        entry_floor=floor_used,
        exit_floor=floor_used * cfg.hysteresis_ratio,
        avg_by_floor=avg_by_floor,
        log=log,
        cfg=cfg,
    )


# ----------------------------------------------------------------------
# Reporting helpers + probe selection
# ----------------------------------------------------------------------
def membership_intervals(membership: pd.DataFrame) -> pd.DataFrame:
    """Contiguous membership spells per symbol: symbol, start, end."""
    recs = []
    for s in membership.columns:
        m = membership[s]
        if not m.any():
            continue
        grp = (m != m.shift()).cumsum()
        for _, g in m.groupby(grp):
            if g.iloc[0]:
                recs.append({"symbol": s, "start": g.index[0],
                             "end": g.index[-1], "months": len(g)})
    return pd.DataFrame(recs).sort_values(["symbol", "start"]) \
        .reset_index(drop=True) if recs else \
        pd.DataFrame(columns=["symbol", "start", "end", "months"])


def write_b3_membership(membership: pd.DataFrame, path,
                        audit_csv=None) -> pd.DataFrame:
    """RS2-1 emitter (Owner ruling 2026-07-23, S3b/Option A): serialize
    contiguous membership spells to b3_membership.parquet.

    Schema (pinned): symbol str · spell int (0-based per symbol) ·
    member_start_ms int64 · member_end_ms int64 · months int.
    One row per SPELL, not per symbol: per F-1 only member spans (plus
    ingestion PAD) are ever validated; an envelope over exit/re-entry
    gaps would re-import the whole-life quarantine class F-1 removed.
    member_start_ms = first ms of the spell's first member month.
    member_end_ms   = open-time of the LAST 1h bar of its last member
    month (RS2-1 slice bounds are inclusive).
    """
    iv = membership_intervals(membership)
    recs = []
    for _, r in iv.iterrows():
        start_ms = int(pd.Timestamp(r["start"]).value // 10**6)
        end_next = pd.Timestamp(r["end"]) + pd.offsets.MonthBegin(1)
        end_ms = int(end_next.value // 10**6) - 3_600_000
        recs.append({"symbol": r["symbol"], "member_start_ms": start_ms,
                     "member_end_ms": end_ms, "months": int(r["months"])})
    out = pd.DataFrame(recs, columns=["symbol", "member_start_ms",
                                      "member_end_ms", "months"])
    if len(out):
        out = out.sort_values(["symbol", "member_start_ms"]) \
                 .reset_index(drop=True)
        out.insert(1, "spell", out.groupby("symbol").cumcount())
    else:
        out.insert(1, "spell", pd.Series(dtype=int))
    out.to_parquet(path, index=False)
    if audit_csv is not None:
        out.to_csv(audit_csv, index=False)
    print(f"[universe] b3_membership written: {len(out)} spell(s), "
          f"{out['symbol'].nunique() if len(out) else 0} symbol(s) -> {path}")
    return out


def select_probe_symbols(qv: pd.DataFrame, result: UniverseResult,
                         asof: str | None = None,
                         n: int | None = None) -> pd.DataFrame:
    """The registered pilot probe set: the n largest MEMBERS at `asof`,
    ranked by the same trailing-90d median (data through asof - 1 day).

    Returns symbol + trailing median only. This function knows nothing
    about setups or performance — the probe's no-r_net law lives
    downstream, but the selection itself is volume-only by construction.
    """
    cfg = result.cfg
    asof = asof or cfg.probe_asof
    n = n or cfg.probe_n
    M = pd.Timestamp(asof, tz="UTC")
    if M not in result.membership.index:
        raise ValueError(f"{asof} is not an evaluated membership month")
    members = result.membership.loc[M]
    med = trailing_medians(qv, M, cfg.trailing_window_days)
    tab = pd.DataFrame({
        "symbol": members.index,
        "member": members.values,
        "trailing_median_usd": med.reindex(members.index).values,
    })
    tab = tab[tab["member"]].drop(columns="member")
    tab = tab.sort_values("trailing_median_usd", ascending=False).head(n)
    return tab.reset_index(drop=True)
