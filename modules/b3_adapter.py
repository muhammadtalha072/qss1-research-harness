"""
QSS-1 · Batch 3 · b3_adapter — registered spike-whitelist ingestion door
========================================================================
Amendment 03 (A3-2) + A3-3 RULE SPEC v2 (signed worksheet + addendum,
frozen 2026-07-19). Wraps the FROZEN data_layer.validate_ohlcv for
cross-sectional (B3) symbols ONLY. The frozen module is never modified;
the in-sample six and the v3.2.0 archive never pass through this file.

Design (fail-closed):
- Run the frozen validator unchanged.
- On DataIntegrityError, engage ONLY IF the error is provably the spike
  branch (the LAST frozen check, so a spike error proves checks 1-4
  already passed): the message matches the spike format, and its
  reported count and limit -- both parsed FROM the frozen message; this
  adapter owns NO threshold of its own (Talha sign-off note on A3-2) --
  exactly match a local recomputation with the frozen formula.
- S2 admission chain per flagged bar (RS2-3/RS2-4):
    L0 registered whitelist -> admit;
    L1 Vision exact-match  -> admit / DIVERGENT / ABSTAIN (seam; the
       S2 default ABSTAINS -- Vision wiring lands at S3);
    L2 TH fallback (TH-1/2/3, worksheet §7) -> admit or fail.
  Any flagged bar failing all legs -> the SYMBOL is QUARANTINED
  (RS2-5): loud log, manifest row, SymbolQuarantined raised.
- Any non-spike error, any recomputation mismatch: re-raise unchanged.
- No bar is altered, dropped, or synthesized. Admission only. Slicing
  the load range per RS2-1 is not dropping.
"""
from __future__ import annotations

import csv
import math
import re

import pandas as pd

from data_layer import (DataConfig, DataIntegrityError, DataLayer,
                        resample, validate_ohlcv)
from fetch_binance_vision import (VisionUnavailable, canonical_decimal,
                                  fetch_vision_month, vision_rows_at)

# Amendment 03 / A3-1 -- registered spike whitelist (evidence on record).
# Keys: symbol (concat form). Values: frozenset of bar-open ms timestamps.
SPIKE_WHITELIST_MS: dict[str, frozenset[int]] = {
    "DOGEUSDT": frozenset({
        1611806400000,  # 2021-01-28 04:00 UTC  +48.6%  WSB ignition bar
        1611889200000,  # 2021-01-29 03:00 UTC  +70.0%  blow-off top bar
        # A3-6 -- 4h-frame manifestations of the SAME registered episode
        # (frozen load re-validates the resampled 4h at its 55% limit):
        1611864000000,  # 2021-01-28 20:00 UTC 4h  +64.7%   evening leg
        1611878400000,  # 2021-01-29 00:00 UTC 4h  +128.2%  peak bucket
    }),
    # A3-7 -- remaining probe symbols, evidence I3 (LTC/ADA: clean, none)
    "MATICUSDT": frozenset({
        1575939600000,  # 2019-12-10 01:00 UTC 1h  -49.3%  flash crash
    }),
    "CHZUSDT": frozenset({
        1613692800000,  # 2021-02-19 00:00 UTC 1h  +45.8%  fan-token leg
    }),
}

_SPIKE_MSG_RE = re.compile(r"^(\d+) bar\(s\) with >(\d+)% single-bar move")

# =====================================================================
# S2 · RS2 v2 constants -- mirrors of Amendment-04 law (RS2-9). No
# config surface. Registry-pin test asserting equality with A-04's
# registered values lands at A-04; FROZEN_WARMUP_BARS pins at S4.
# =====================================================================
TH_GAP_MAX = 0.015                    # TH-1  (worksheet §7)
TH_VMULT_MIN = 20.0                   # TH-2
TH_RFRAC_MAX = 0.90                   # TH-3  (Owner baseline; 0.95 never signed)
TH_WINDOW_BARS = {"1h": 480, "4h": 120}   # 20d excl-current (F5 pin, R-C2 V1)
PAD_1H_BARS_FLOOR = 480               # RS2-1: PAD = max(480, FROZEN_WARMUP_BARS)
FROZEN_WARMUP_BARS = 2232             # S4 measured 2026-07-23: gate-4h 558x4
                                      # (binding col bbw_pct); gate-1h 2178.
                                      # Recorded for A-04 (RS2-1/RS2-9).
PAD_1H_BARS = max(PAD_1H_BARS_FLOOR, FROZEN_WARMUP_BARS)   # = 2232
_H_MS = 3_600_000                     # one 1h bar in ms (TN-1 stamps)

L1_ADMIT = "ADMIT"
L1_ABSTAIN = "ABSTAIN"
# L1 DIVERGENT is expressed as the tuple ("DIVERGENT", "<detail>").

ESC1_FRACTION = 0.10   # RS2-6 -- UNDERIVED-OPEN, ratified/amended at A-04


class EscalationHardStop(Exception):
    """RS2-6 ESC-1: systemic quarantine level -> the RUN aborts.
    Deliberately not a SymbolQuarantined: this is a run verdict."""


def _l1_abstain(symbol: str, timeframe: str, bar) -> str:
    """Default L1 seam: ABSTAIN unconditionally, falling through to
    the L2 TH leg. Production B3 ingestion wires the real Vision leg
    via make_l1_vision / load_b31(vision_cache_dir=...)."""
    return L1_ABSTAIN


def _l1_verify_1h(symbol: str, ts_ms: int, ohlcv, cache_dir, _http):
    """RS2-3 L1 core: verify ONE 1h bar against its checksum-verified
    Vision monthly file. Returns L1_ADMIT, L1_ABSTAIN, or
    ("DIVERGENT", detail). All Vision I/O stays in
    fetch_binance_vision (S1); this function only decides admission.
    - File unavailable / checksum invalid / unreadable -> ABSTAIN
      (SD-2a), logged loudly.
    - Row absent inside a checksum-VALID file -> DIVERGENT reason
      ROW-ABSENT (RS2-3a) -- an existence-level contradiction, never
      an ABSTAIN.
    - Any field mismatch after canonical decimal normalization ->
      DIVERGENT with BOTH value sets logged; no adjudication (SD-1).
    """
    when = pd.to_datetime(ts_ms, unit="ms", utc=True)
    kw = {} if _http is None else {"_http": _http}
    try:
        zp = fetch_vision_month(symbol, when.year, when.month, tf="1h",
                                cache_dir=cache_dir, **kw)
        rows = vision_rows_at(zp, [ts_ms])
    except VisionUnavailable as e:
        print(f"[b3_adapter] L1 ABSTAIN {symbol} {when}: {e} -- SD-2a")
        return L1_ABSTAIN
    row = rows[ts_ms]
    if row is None:
        return ("DIVERGENT", f"ROW-ABSENT at {when} in checksum-valid "
                             f"{zp.name} -- RS2-3a")
    names = ("open", "high", "low", "close", "volume")
    mism = [f"{n} frame={fv!r} vision={sv}"
            for n, fv, sv in zip(names, ohlcv, row)
            if canonical_decimal(fv) != canonical_decimal(sv)]
    if mism:
        return ("DIVERGENT", "field mismatch: " + "; ".join(mism)
                             + " -- SD-1 (no adjudication)")
    return L1_ADMIT


def make_l1_vision(cache_dir, _http=None,
                   base_1h: pd.DataFrame | None = None):
    """Factory for the RS2-3 L1 Vision leg; the returned callable
    matches the validate_b31 seam. Paths are supplied by the caller
    (M-012); this module hardcodes none. For the 4h gate the caller
    MUST supply the admitted 1h base frame: per TN-1 a flagged 4h bar
    is verified by authenticating its FOUR underlying 1h inputs
    against Vision -- never by comparing an aggregated 4h candle,
    which would import an unadjudicable false-divergence class."""

    def l1(symbol: str, timeframe: str, bar):
        if timeframe == "1h":
            ohlcv = tuple(float(bar[k]) for k in
                          ("open", "high", "low", "close", "volume"))
            return _l1_verify_1h(symbol, int(bar["timestamp"]),
                                 ohlcv, cache_dir, _http)
        if timeframe == "4h":
            if base_1h is None:
                raise ValueError("4h L1 verification requires base_1h "
                                 "(TN-1 decomposition)")
            ts4 = int(bar["timestamp"])
            tcol = base_1h["timestamp"]
            div, abstained = [], False
            for ts in (ts4 + k * _H_MS for k in range(4)):
                j = int(tcol.searchsorted(ts))
                # Complete-buckets law (TN-1): a flagged 4h bar cannot
                # lack a 1h input; a miss is a broken frozen invariant
                # -> stop loudly rather than degrade.
                assert j < len(base_1h) and int(tcol.iloc[j]) == ts, \
                    f"TN-1 invariant: 1h input {ts} missing from base"
                r = base_1h.iloc[j]
                ohlcv = tuple(float(r[k]) for k in
                              ("open", "high", "low", "close", "volume"))
                res = _l1_verify_1h(symbol, ts, ohlcv, cache_dir, _http)
                if isinstance(res, tuple) and res and res[0] == "DIVERGENT":
                    w = pd.to_datetime(ts, unit="ms", utc=True)
                    div.append(f"[1h input {w}] {res[1]}")
                elif res == L1_ABSTAIN:
                    abstained = True
            if div:
                return ("DIVERGENT", "; ".join(div))
            if abstained:
                return L1_ABSTAIN
            return L1_ADMIT
        return L1_ABSTAIN        # RS2-0: only the 1h/4h gates exist

    return l1


class SymbolQuarantined(Exception):
    """RS2-5: symbol excluded from this B3 run. Deliberately NOT a
    DataIntegrityError subclass, so no existing data-error handler can
    ever swallow a quarantine as an ordinary validation failure."""

    def __init__(self, symbol: str, timeframe: str, failures):
        self.symbol, self.timeframe = symbol, timeframe
        self.failures = list(failures)          # [(Timestamp, detail), ...]
        super().__init__(
            f"{symbol} {timeframe}: {len(self.failures)} flagged bar(s) "
            f"failed admission (RS2-5)")


class ExclusionManifest:
    """RS2-5 run artifact (CSV) -- one row per quarantined symbol.
    A run-level object owned by the B3 orchestration (S3); NOT a
    canonical register. Coverage admitted/attempted is reported by the
    run that owns this object (RS2-7)."""

    COLUMNS = ["utc", "symbol", "timeframe", "n_flagged", "n_failing",
               "detail"]

    def __init__(self) -> None:
        self.rows: list[dict] = []

    def add(self, **row) -> None:
        self.rows.append({c: row.get(c, "") for c in self.COLUMNS})

    def to_csv(self, path) -> str:
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=self.COLUMNS)
            w.writeheader()
            for r in self.rows:
                w.writerow(r)
        return str(path)


def slice_membership(df: pd.DataFrame, member_start_ms: int,
                     member_end_ms: int, pad_bars: int) -> pd.DataFrame:
    """RS2-1 window scoping: slice the 1h frame to
    [member_start - PAD, member_end], both ends inclusive, in frozen
    sorted order. Bars outside the slice are never evaluated. Slicing
    the load range is not dropping (RS2-1). `pad_bars` (1h bars) is an
    explicit seam until PAD = max(480, FROZEN_WARMUP_BARS) pins at S4;
    production callers will use the pinned constant."""
    lo = int(member_start_ms) - int(pad_bars) * 3_600_000
    d = df.sort_values("timestamp").reset_index(drop=True)
    keep = (d["timestamp"] >= lo) & (d["timestamp"] <= int(member_end_ms))
    return d[keep].reset_index(drop=True)


def verify_th(d: pd.DataFrame, i: int, timeframe: str):
    """RS2-4 (L2) verification of the flagged bar at positional index
    `i` of the frozen-sorted frame `d`. Returns (verified, detail).
    UNVERIFIABLE (neighbor bar or full window absent within the slice,
    or non-RS2-0 timeframe) is failing, per spec."""
    W = TH_WINDOW_BARS.get(timeframe)
    if W is None:
        return False, f"UNVERIFIABLE: timeframe {timeframe} (RS2-0)"
    if i - 1 < 0 or i + 1 >= len(d):
        return False, "UNVERIFIABLE: neighbor bar absent (slice edge)"
    if i < W:
        return False, f"UNVERIFIABLE: window {W} bars absent (have {i})"
    prev_c = float(d["close"].iloc[i - 1])
    open_t = float(d["open"].iloc[i])
    close_t = float(d["close"].iloc[i])
    next_o = float(d["open"].iloc[i + 1])
    next_c = float(d["close"].iloc[i + 1])
    vol_t = float(d["volume"].iloc[i])

    gap_o = abs(open_t / prev_c - 1.0)
    gap_c = abs(next_o / close_t - 1.0)
    med = float(d["volume"].iloc[i - W:i].median())
    if med == 0.0:
        # Literal math, fail-closed: a zero-volume print (0/0) becomes
        # NaN and NaN >= 20 is False -> TH-2 fails.
        vmult = float("inf") if vol_t > 0 else float("nan")
    else:
        vmult = vol_t / med
    denom = close_t - prev_c
    if denom == 0.0:
        # Impossible for a spike-flagged bar (|move| > limit); guarded
        # anyway so the leg fails closed instead of raising.
        return False, "UNVERIFIABLE: zero rfrac denominator"
    rfrac = (close_t - next_c) / denom

    legs = []
    if not (gap_o <= TH_GAP_MAX):
        legs.append(f"TH-1 gap_o={gap_o:.4%}")
    if not (gap_c <= TH_GAP_MAX):
        legs.append(f"TH-1 gap_c={gap_c:.4%}")
    if not (vmult >= TH_VMULT_MIN):
        legs.append(f"TH-2 vmult={vmult:.1f}x")
    if not (rfrac < TH_RFRAC_MAX):
        legs.append(f"TH-3 rfrac={rfrac:+.2f}")
    if legs:
        return False, "; ".join(legs)
    return True, (f"gap_o={gap_o:.4%} gap_c={gap_c:.4%} "
                  f"vmult={vmult:.1f}x rfrac={rfrac:+.2f}")


def validate_b31(df: pd.DataFrame, timeframe: str, symbol: str,
                 whitelist: dict[str, frozenset[int]] | None = None,
                 l1=None,
                 manifest: ExclusionManifest | None = None,
                 ) -> pd.DataFrame:
    """Frozen validation with the RS2 v2 admission chain for spikes.

    `whitelist` is a test seam; production callers omit it and get the
    registered SPIKE_WHITELIST_MS. `l1` is the Vision leg seam (S3
    supplies the real implementation; the S2 default ABSTAINS).
    `manifest` is the run exclusion manifest owned by the caller.
    """
    wl = SPIKE_WHITELIST_MS if whitelist is None else whitelist
    l1_fn = _l1_abstain if l1 is None else l1
    try:
        return validate_ohlcv(df, timeframe)
    except DataIntegrityError as err:
        m = _SPIKE_MSG_RE.match(str(err))
        if m is None:
            raise  # not the spike branch -> some earlier check failed
        msg_count = int(m.group(1))
        msg_limit = int(m.group(2)) / 100.0  # frozen law, parsed not owned

        # Recompute exactly as frozen code does, in frozen (sorted) order.
        d = df.sort_values("timestamp").reset_index(drop=True)
        ret = d["close"].pct_change().abs()
        spikes = ret[ret > msg_limit]
        if len(spikes) != msg_count:
            raise  # recomputation disagrees with frozen error -> fail closed

        allowed = wl.get(symbol, frozenset())
        n_l0 = n_l1 = n_l2 = 0
        failures: list[tuple[pd.Timestamp, str]] = []
        for i in spikes.index:                       # frozen sorted order
            ts = int(d.loc[i, "timestamp"])
            when = pd.to_datetime(ts, unit="ms", utc=True)
            if ts in allowed:                                        # L0
                n_l0 += 1
                print(f"[b3_adapter] WHITELISTED SPIKE admitted: {symbol} "
                      f"{when}  ({ret[i]:+.1%})  -- Amendment 03/A3-1")
                continue
            r = l1_fn(symbol, timeframe, d.loc[i])                   # L1
            if r == L1_ADMIT:
                n_l1 += 1
                print(f"[b3_adapter] VISION-VERIFIED admitted: {symbol} "
                      f"{when}  ({ret[i]:+.1%})  -- RS2-3/L1")
                continue
            if isinstance(r, tuple) and r and r[0] == "DIVERGENT":
                # SD-1: divergence means only divergence -- no
                # adjudication; both value sets are in the detail.
                failures.append((when, f"SOURCE-DIVERGENT: {r[1]}"))
                continue
            ok, detail = verify_th(d, i, timeframe)                  # L2
            if ok:
                n_l2 += 1
                print(f"[b3_adapter] TH-VERIFIED admitted: {symbol} "
                      f"{when}  ({ret[i]:+.1%})  {detail}  -- RS2-4/L2")
            else:
                failures.append((when, detail))

        if failures:
            fdetail = "; ".join(f"{w} {msg}" for w, msg in failures)
            print(f"[b3_adapter] QUARANTINE {symbol} {timeframe}: "
                  f"{len(failures)}/{msg_count} flagged bar(s) failed: "
                  f"{fdetail}  -- RS2-5")
            if manifest is not None:
                manifest.add(utc=str(pd.Timestamp.now(tz="UTC")),
                             symbol=symbol, timeframe=timeframe,
                             n_flagged=msg_count,
                             n_failing=len(failures), detail=fdetail)
            raise SymbolQuarantined(symbol, timeframe, failures) from err

        if n_l1 == 0 and n_l2 == 0:
            print(f"[b3_adapter] {symbol}: frame admitted with {msg_count} "
                  f"whitelisted spike(s); frozen checks 1-4 passed")
        else:
            print(f"[b3_adapter] {symbol}: frame admitted, {msg_count} "
                  f"flagged bar(s) via L0={n_l0}/L1={n_l1}/L2={n_l2}; "
                  f"frozen checks 1-4 passed")
        return d


def load_b31(symbol: str, timeframe: str = "1h",
             whitelist: dict[str, frozenset[int]] | None = None,
             _dl: "DataLayer | None" = None,
             l1=None,
             manifest: ExclusionManifest | None = None,
             member_window: tuple[int, int, int] | None = None,
             vision_cache_dir=None,
             _vision_http=None,
             ) -> pd.DataFrame:
    """Mirror of frozen DataLayer.load with every validation checkpoint
    routed through the registered door (A3-6) and the RS2 v2 chain.
    `symbol` in concat form (e.g. 'DOGEUSDT'). `_dl` is a test seam;
    production callers omit it. `member_window` = (member_start_ms,
    member_end_ms, pad_bars) applies RS2-1 slicing to the 1h base frame
    before any validation; the 4h frame derives from the sliced base.
    Production wiring reads b3_membership.parquet at S3.
    """
    dl = _dl if _dl is not None else DataLayer(
        DataConfig(symbol=symbol.replace("USDT", "/USDT")))
    base_raw = dl._load_cache()
    if member_window is not None:
        ms, me, pad = member_window
        base_raw = slice_membership(base_raw, ms, me, pad)
    if vision_cache_dir is not None:
        assert l1 is None, "pass vision_cache_dir OR l1, not both"
        l1_lo = make_l1_vision(vision_cache_dir, _http=_vision_http)
    else:
        l1_lo = l1
    base = validate_b31(base_raw, dl.cfg.base_timeframe, symbol,
                        whitelist, l1=l1_lo, manifest=manifest)
    if timeframe == dl.cfg.base_timeframe:
        out = base
    elif timeframe in ("4h", "1d"):
        l1_hi = (make_l1_vision(vision_cache_dir, _http=_vision_http,
                                base_1h=base)
                 if vision_cache_dir is not None else l1)
        out = validate_b31(resample(base, timeframe), timeframe,
                           symbol, whitelist, l1=l1_hi, manifest=manifest)
    else:
        raise ValueError(f"Unsupported timeframe: {timeframe}")
    out = out.copy()
    out["dt"] = pd.to_datetime(out["timestamp"], unit="ms", utc=True)
    if member_window is not None:
        # A-H2: the registration requires setups be taken ONLY while a
        # symbol is a member. The frame carries PAD_1H_BARS of warmup
        # ahead of member_start; without this marker the boundary would
        # be enforced by convention in the runner instead of by data.
        ms, me, _pad = member_window
        out["is_member"] = ((out["timestamp"] >= int(ms))
                            & (out["timestamp"] <= int(me)))
    return out


def ingest_b31(symbols, timeframe, membership_df: pd.DataFrame,
               pad_bars: int = PAD_1H_BARS,
               whitelist: dict[str, frozenset[int]] | None = None,
               vision_cache_dir=None, _vision_http=None,
               manifest: ExclusionManifest | None = None,
               manifest_path=None,
               _dl_factory=None):
    """RS2-5/6/7 run orchestration for B3 ingestion.

    attempted (F-6) = len(symbols) entering THIS run -- never the size
    of the membership table. membership_df: b3_membership schema (per-
    spell rows; columns symbol/member_start_ms/member_end_ms used).
    Every spell of a symbol loads via load_b31 with member_window =
    (start, end, pad_bars); ANY spell quarantining quarantines the
    SYMBOL (RS2-5 is symbol-scoped) and its remaining spells are
    skipped. ESC-1 (RS2-6): quarantined > ceil(ESC1_FRACTION x
    attempted) -> EscalationHardStop, run aborts. `pad_bars` stays an
    explicit argument until FROZEN_WARMUP_BARS pins at S4.
    Returns (admitted, report): admitted[sym] = list of per-spell
    admitted frames; report carries the RS2-7 coverage inputs.
    """
    manifest = ExclusionManifest() if manifest is None else manifest
    attempted = len(symbols)
    esc1_limit = math.ceil(ESC1_FRACTION * attempted)
    admitted: dict[str, list] = {}
    quarantined: list[str] = []

    def _finish() -> dict:
        """RS2-5/RS2-7: the manifest is an artifact, so it is written on
        EVERY exit path -- including the ESC-1 hard stop (A-H3, A-M4)."""
        path = manifest.to_csv(manifest_path) if manifest_path else None
        return {"attempted": attempted, "admitted": len(admitted),
                "quarantined": list(quarantined),
                "esc1_limit": esc1_limit,
                "coverage": (len(admitted) / attempted) if attempted else 0.0,
                "manifest_path": path, "manifest_rows": len(manifest.rows)}

    for sym in symbols:
        spells = membership_df[membership_df["symbol"] == sym]
        if spells.empty:
            raise ValueError(f"{sym}: no membership spell in "
                             f"membership_df (wiring error)")
        frames, failed = [], False
        try:
            for _, sp in spells.sort_values("member_start_ms").iterrows():
                mw = (int(sp["member_start_ms"]),
                      int(sp["member_end_ms"]), int(pad_bars))
                frames.append(load_b31(
                    sym, timeframe, whitelist=whitelist,
                    manifest=manifest, member_window=mw,
                    vision_cache_dir=vision_cache_dir,
                    _vision_http=_vision_http,
                    _dl=(_dl_factory(sym) if _dl_factory else None)))
            admitted[sym] = frames
        except SymbolQuarantined:
            failed = True          # manifest row already added in validate_b31
        except DataIntegrityError as err:
            # A-H1: a NON-spike frozen-validator failure (gap, duplicate,
            # grid, monotonicity) is a data fault, not an admission
            # failure. RS2-5 covers the spike branch only. Aborting the
            # whole run on one symbol loses every admitted frame, the
            # coverage report and the manifest; quarantining records it
            # through the registered door instead.
            print(f"[b3_adapter] QUARANTINE {sym} {timeframe}: "
                  f"DATA-INTEGRITY: {err}  -- A-H1")
            manifest.add(utc=str(pd.Timestamp.now(tz="UTC")), symbol=sym,
                         timeframe=timeframe, n_flagged=0, n_failing=0,
                         detail=f"DATA-INTEGRITY: {err}")
            failed = True
        if failed:
            quarantined.append(sym)
            if len(quarantined) > esc1_limit:
                print(f"[b3_adapter] ESC-1 HARD-STOP: "
                      f"{len(quarantined)}/{attempted} symbols "
                      f"quarantined > ceil({ESC1_FRACTION:.0%} x "
                      f"{attempted}) = {esc1_limit} -- RS2-6 abort")
                exc = EscalationHardStop(
                    f"{len(quarantined)}/{attempted} quarantined "
                    f"(limit {esc1_limit})")
                exc.report = _finish()
                raise exc
    report = _finish()
    print(f"[b3_adapter] B3 ingestion coverage "
          f"{len(admitted)}/{attempted} admitted/attempted; "
          f"quarantined={quarantined}; "
          f"manifest rows={len(manifest.rows)} -- RS2-7")
    return admitted, report
