"""Tests for b3_adapter (Amendment 03/A3-2 + A3-3 RS2 v2). House style."""
from __future__ import annotations

import io
import sys
from contextlib import redirect_stdout

import pandas as pd

from b3_adapter import (ExclusionManifest, SymbolQuarantined, load_b31,
                        slice_membership, validate_b31)
from data_layer import DataIntegrityError

H = 3_600_000
T0 = 1_599_998_400_000  # 2020-09-13 12:00 UTC — true 1h AND 4h grid


def make_frame(n: int = 60, price: float = 100.0) -> pd.DataFrame:
    rows = []
    for i in range(n):
        rows.append((T0 + i * H, price, price * 1.001, price * 0.999,
                     price, 10.0))
    return pd.DataFrame(rows, columns=["timestamp", "open", "high",
                                       "low", "close", "volume"])


def inject_spike(df: pd.DataFrame, i: int, mult: float) -> int:
    """Jump price by `mult` at bar i and stay there (exactly one spike).
    Returns the bar's ms timestamp."""
    old = df.loc[i - 1, "close"]
    new = old * mult
    df.loc[i, "open"] = old                       # boundary continuity
    df.loc[i, "close"] = new
    df.loc[i, "high"] = max(old, new) * 1.001
    df.loc[i, "low"] = min(old, new) * 0.999
    for j in range(i + 1, len(df)):
        df.loc[j, ["open", "close"]] = new
        df.loc[j, "high"] = new * 1.001
        df.loc[j, "low"] = new * 0.999
    return int(df.loc[i, "timestamp"])


def _set_bar(df: pd.DataFrame, i: int, o: float, c: float,
             vol: float | None = None) -> int:
    """Set one bar's open/close (high/low kept consistent)."""
    df.loc[i, "open"] = o
    df.loc[i, "close"] = c
    df.loc[i, "high"] = max(o, c) * 1.001
    df.loc[i, "low"] = min(o, c) * 0.999
    if vol is not None:
        df.loc[i, "volume"] = vol
    return int(df.loc[i, "timestamp"])


def t_clean_pass():
    df = make_frame()
    out = validate_b31(df, "1h", "AAAUSDT", whitelist={})
    assert len(out) == len(df)
    assert list(out["timestamp"]) == sorted(df["timestamp"])


def t_whitelisted_spike_admitted_and_logged():
    df = make_frame()
    ts = inject_spike(df, 30, 1.50)
    buf = io.StringIO()
    with redirect_stdout(buf):
        out = validate_b31(df, "1h", "AAAUSDT",
                           whitelist={"AAAUSDT": frozenset({ts})})
    log = buf.getvalue()
    assert "WHITELISTED SPIKE admitted: AAAUSDT" in log
    assert "Amendment 03/A3-1" in log
    assert len(out) == len(df)
    # admission never edits data
    assert float(out.loc[30, "close"]) == float(df.loc[30, "close"])


# S2-F1 AMENDED (Owner-ratified): RS2-5 supersedes A3-2 re-raise for
# unlisted flagged bars -- fail-closed is now QUARANTINE, not
# DataIntegrityError. Here the bar is UNVERIFIABLE (window absent).
def t_unlisted_spike_quarantines():
    df = make_frame()
    inject_spike(df, 30, 1.50)
    try:
        validate_b31(df, "1h", "AAAUSDT", whitelist={})
    except SymbolQuarantined as e:
        assert e.symbol == "AAAUSDT" and len(e.failures) == 1
        assert "UNVERIFIABLE" in e.failures[0][1]
        return
    raise AssertionError("unlisted spike was admitted")


# S2-F1 AMENDED: same law change as above.
def t_mixed_spikes_quarantine():
    df = make_frame()
    ts1 = inject_spike(df, 20, 1.50)
    inject_spike(df, 40, 1.60)  # second spike NOT whitelisted
    try:
        validate_b31(df, "1h", "AAAUSDT",
                     whitelist={"AAAUSDT": frozenset({ts1})})
    except SymbolQuarantined as e:
        assert len(e.failures) == 1        # only the unlisted bar fails
        return
    raise AssertionError("frame with an unlisted spike was admitted")


def t_earlier_check_still_raises():
    df = make_frame()
    ts = inject_spike(df, 30, 1.50)
    df = df.drop(index=10).reset_index(drop=True)  # introduce a GAP
    try:
        validate_b31(df, "1h", "AAAUSDT",
                     whitelist={"AAAUSDT": frozenset({ts})})
    except DataIntegrityError as e:
        assert "gap" in str(e), f"wrong error surfaced: {e}"
        return
    raise AssertionError("gap frame was admitted via spike whitelist")


# S2-F1 AMENDED: cross-symbol whitelist miss now falls to L2 ->
# UNVERIFIABLE -> quarantine (was: DataIntegrityError re-raise).
def t_whitelist_is_symbol_scoped():
    df = make_frame()
    ts = inject_spike(df, 30, 1.50)
    try:
        validate_b31(df, "1h", "BBBUSDT",
                     whitelist={"AAAUSDT": frozenset({ts})})
    except SymbolQuarantined as e:
        assert e.symbol == "BBBUSDT"
        return
    raise AssertionError("whitelist leaked across symbols")


def t_limit_comes_from_frozen_law():
    # 39% move: frozen validator itself passes -> no whitelist needed.
    df = make_frame()
    inject_spike(df, 30, 1.39)
    out = validate_b31(df, "1h", "AAAUSDT", whitelist={})
    assert len(out) == len(df)
    # 41% move: flagged by frozen law, admitted only via whitelist.
    df2 = make_frame()
    ts2 = inject_spike(df2, 30, 1.41)
    buf = io.StringIO()
    with redirect_stdout(buf):
        out2 = validate_b31(df2, "1h", "AAAUSDT",
                            whitelist={"AAAUSDT": frozenset({ts2})})
    assert len(out2) == len(df2)
    assert "whitelisted spike(s)" in buf.getvalue()


def t_registered_whitelist_matches_amendments():
    from b3_adapter import SPIKE_WHITELIST_MS as W
    assert set(W) == {"DOGEUSDT", "MATICUSDT", "CHZUSDT"}
    assert len(W["DOGEUSDT"]) == 4      # A3-1 (2x 1h) + A3-6 (2x 4h)
    assert W["MATICUSDT"] == frozenset({1575939600000})   # A3-7
    assert W["CHZUSDT"] == frozenset({1613692800000})     # A3-7


def _dl_with(frame):
    from data_layer import DataConfig, DataLayer
    dl = DataLayer(DataConfig(symbol="ZZZ/USDT"))
    dl._load_cache = lambda: frame.copy()
    return dl


def t_load_b31_both_gates_admit():
    df = make_frame(n=64)
    i = 30                                   # mid-bucket 1h spike
    ts1 = inject_spike(df, i, 1.50)          # 1h move 50% (>40%)
    ts4 = T0 + (i // 4) * 4 * H              # its true 4h bucket stamp
    # push the bucket close past the 55% 4h limit with a second leg:
    inject_spike(df, i + 1, 1.10)            # bucket close = 1.65x (>55%)
    ts1b = int(df.loc[i + 1, "timestamp"])
    wl = {"ZZZUSDT": frozenset({ts1, ts1b, ts4})}
    buf = io.StringIO()
    with redirect_stdout(buf):
        out = load_b31("ZZZUSDT", "4h", whitelist=wl, _dl=_dl_with(df))
    assert "dt" in out.columns and len(out) == len(df) // 4
    assert buf.getvalue().count("frame admitted") == 2  # both gates logged
    # 1h-only whitelist variant handled in the next test


# S2-F1 AMENDED: the 4h gate now fails closed by QUARANTINE (RS2-5);
# the unlisted 4h bucket is UNVERIFIABLE (16-bar frame < W=120).
def t_load_b31_4h_gate_quarantines():
    df = make_frame(n=64)
    i = 30
    ts1 = inject_spike(df, i, 1.50)
    inject_spike(df, i + 1, 1.10)
    ts1b = int(df.loc[i + 1, "timestamp"])
    wl = {"ZZZUSDT": frozenset({ts1, ts1b})}   # 4h bucket NOT whitelisted
    try:
        load_b31("ZZZUSDT", "4h", whitelist=wl, _dl=_dl_with(df))
    except SymbolQuarantined as e:
        assert e.timeframe == "4h"
        assert "UNVERIFIABLE" in e.failures[0][1]
        return
    raise AssertionError("4h gate admitted an unlisted bucket spike")


# ---------------------------------------------------------------------
# S1: Vision fetch + canonical normalization (RS2-3 L1 plumbing, R-I2-4)
# All offline: HTTP is faked, fixtures are built in a temp dir.
# ---------------------------------------------------------------------
import hashlib
import tempfile
import zipfile
from pathlib import Path

from fetch_binance_vision import (
    VisionUnavailable, canonical_decimal, fetch_vision_month,
    vision_rows_at,
)

FIX_ROWS = [
    ["open_time", "open", "high", "low", "close", "volume", "ig"],
    ["1609459200000", "0.00468000", "0.00470", "0.00466",
     "0.011668000", "123.4500", "ig"],
    ["1609462800000000", "0.0116680", "0.0117", "0.0116",
     "0.0117000", "99.000", "ig"],
]


def _fixture_bytes(rows, name="AAAUSDT-1h-2021-01.zip"):
    import io as _io
    buf = _io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(name.replace(".zip", ".csv"),
                   "\n".join(",".join(r) for r in rows))
    zb = buf.getvalue()
    ck = f"{hashlib.sha256(zb).hexdigest()}  {name}\n"
    return zb, ck


class _FakeResp:
    def __init__(self, status_code, content=b"", text=""):
        self.status_code, self.content, self.text = status_code, content, text


class _FakeHTTP:
    def __init__(self, zb, ck, zip_status=200, ck_status=200):
        self.calls = 0
        self._zb, self._ck = zb, ck
        self._zs, self._cs = zip_status, ck_status

    def get(self, url, timeout=0):
        self.calls += 1
        if url.endswith(".CHECKSUM"):
            return _FakeResp(self._cs, text=self._ck)
        return _FakeResp(self._zs, content=self._zb)


def t_canonical_decimal_is_the_single_normalizer():
    assert canonical_decimal(0.011668) == canonical_decimal("0.011668000")
    assert canonical_decimal("123.4500") == canonical_decimal(123.45)
    assert canonical_decimal(7) == canonical_decimal("7.000")
    assert canonical_decimal(0.011668) != canonical_decimal("0.0116681")


def t_vision_fetch_verifies_then_caches():
    zb, ck = _fixture_bytes(FIX_ROWS)
    http = _FakeHTTP(zb, ck)
    with tempfile.TemporaryDirectory() as td:
        p1 = fetch_vision_month("AAAUSDT", 2021, 1, cache_dir=td, _http=http)
        assert p1.exists() and http.calls == 2          # zip + checksum
        p2 = fetch_vision_month("AAAUSDT", 2021, 1, cache_dir=td, _http=http)
        assert p2 == p1 and http.calls == 2             # cache hit, no HTTP


def t_vision_bad_checksum_abstains_never_caches():
    zb, _ = _fixture_bytes(FIX_ROWS)
    bad = "0" * 64 + "  AAAUSDT-1h-2021-01.zip\n"
    http = _FakeHTTP(zb, bad)
    with tempfile.TemporaryDirectory() as td:
        try:
            fetch_vision_month("AAAUSDT", 2021, 1, cache_dir=td, _http=http)
        except VisionUnavailable as e:
            assert "checksum mismatch" in str(e)
            assert list(Path(td).iterdir()) == []       # nothing cached
            return
    raise AssertionError("bad checksum did not ABSTAIN")


def t_vision_http_failure_abstains():
    zb, ck = _fixture_bytes(FIX_ROWS)
    http = _FakeHTTP(zb, ck, zip_status=404)
    with tempfile.TemporaryDirectory() as td:
        try:
            fetch_vision_month("AAAUSDT", 2021, 1, cache_dir=td, _http=http)
        except VisionUnavailable:
            return
    raise AssertionError("HTTP 404 did not ABSTAIN")


def t_vision_corrupted_cache_refetches_once():
    zb, ck = _fixture_bytes(FIX_ROWS)
    http = _FakeHTTP(zb, ck)
    with tempfile.TemporaryDirectory() as td:
        name = "AAAUSDT-1h-2021-01.zip"
        (Path(td) / name).write_bytes(b"garbage")        # corrupt cache
        (Path(td) / (name + ".CHECKSUM")).write_text(ck)
        p = fetch_vision_month("AAAUSDT", 2021, 1, cache_dir=td, _http=http)
        assert http.calls == 2                           # one refetch
        assert hashlib.sha256(p.read_bytes()).hexdigest() == \
            ck.split()[0]


def t_vision_rows_raw_strings_and_row_absent():
    zb, ck = _fixture_bytes(FIX_ROWS)
    http = _FakeHTTP(zb, ck)
    with tempfile.TemporaryDirectory() as td:
        p = fetch_vision_month("AAAUSDT", 2021, 1, cache_dir=td, _http=http)
        rows = vision_rows_at(
            p, [1609459200000, 1609462800000, 1609466400000])
        assert rows[1609459200000] == (
            "0.00468000", "0.00470", "0.00466", "0.011668000", "123.4500")
        assert rows[1609462800000] == (
            "0.0116680", "0.0117", "0.0116", "0.0117000", "99.000")
        assert rows[1609466400000] is None               # ROW-ABSENT


def t_vision_unreadable_verified_zip_abstains():
    junk = b"not a zip at all"
    ck = f"{hashlib.sha256(junk).hexdigest()}  AAAUSDT-1h-2021-01.zip\n"
    http = _FakeHTTP(junk, ck)
    with tempfile.TemporaryDirectory() as td:
        p = fetch_vision_month("AAAUSDT", 2021, 1, cache_dir=td, _http=http)
        try:
            vision_rows_at(p, [1609459200000])
        except VisionUnavailable:
            return
    raise AssertionError("unreadable verified zip did not ABSTAIN")


# ---------------------------------------------------------------------
# S2: RS2 v2 admission chain -- slicing, TH legs, quarantine, manifest.
# All offline synthetic. Flagged bar sits at i=481 so the full W=480
# window (bars 1..480) and both neighbors exist (n=484).
# ---------------------------------------------------------------------

def _th_frame(n: int = 484) -> pd.DataFrame:
    return make_frame(n=n)


def t_th1_gap_print_quarantines():
    # Gapped open (+2%) on an otherwise clean high-volume move that
    # holds: only TH-1 fails.
    df = _th_frame()
    old = float(df.loc[480, "close"])
    inject_spike(df, 481, 1.45)
    df.loc[481, "volume"] = 300.0            # TH-2 passes
    df.loc[481, "open"] = old * 1.02         # 2% boundary gap > 1.5%
    try:
        validate_b31(df, "1h", "AAAUSDT", whitelist={})
    except SymbolQuarantined as e:
        d = e.failures[0][1]
        assert "TH-1" in d and "TH-2" not in d and "TH-3" not in d
        return
    raise AssertionError("gap print was admitted")


def t_th2_normal_volume_spike_quarantines():
    # Continuity clean, holds (rfrac=0), but volume stays at print-
    # normal 1x: only TH-2 fails.
    df = _th_frame()
    inject_spike(df, 481, 1.45)
    try:
        validate_b31(df, "1h", "AAAUSDT", whitelist={})
    except SymbolQuarantined as e:
        d = e.failures[0][1]
        assert "TH-2" in d and "TH-1" not in d and "TH-3" not in d
        return
    raise AssertionError("normal-volume spike was admitted")


def t_th3_snap_back_quarantines():
    # High-volume, continuity-clean spike that fully snaps back next
    # bar (rfrac=1.0): only TH-3 fails.
    df = _th_frame()
    old = float(df.loc[480, "close"])
    _set_bar(df, 481, old, old * 1.45, vol=300.0)
    _set_bar(df, 482, old * 1.45, old)           # full retrace, -31%
    try:
        validate_b31(df, "1h", "AAAUSDT", whitelist={})
    except SymbolQuarantined as e:
        d = e.failures[0][1]
        assert "TH-3" in d and "TH-1" not in d and "TH-2" not in d
        return
    raise AssertionError("snap-back print was admitted")


def t_th_all_legs_pass_admits_via_l2():
    # Clean gaps, 30x volume, holds: verified -> frame admitted via L2.
    df = _th_frame()
    inject_spike(df, 481, 1.45)
    df.loc[481, "volume"] = 300.0
    buf = io.StringIO()
    with redirect_stdout(buf):
        out = validate_b31(df, "1h", "AAAUSDT", whitelist={})
    log = buf.getvalue()
    assert len(out) == len(df)
    assert "TH-VERIFIED admitted: AAAUSDT" in log and "RS2-4/L2" in log
    assert "L0=0/L1=0/L2=1" in log
    assert "QUARANTINE" not in log


def t_paired_flag_print_quarantines():
    # Isolated bad print: entry AND exit both flagged (worksheet §2
    # consequence). x1.7 up then back => -41.2% return leg also >40%.
    df = _th_frame()
    old = float(df.loc[480, "close"])
    _set_bar(df, 481, old, old * 1.7, vol=10.0)
    _set_bar(df, 482, old * 1.7, old, vol=10.0)
    try:
        validate_b31(df, "1h", "AAAUSDT", whitelist={})
    except SymbolQuarantined as e:
        assert len(e.failures) == 2               # both legs fail
        assert "TH-3" in e.failures[0][1]         # print signature
        return
    raise AssertionError("paired-flag print was admitted")


def t_slice_edge_spike_unverifiable_quarantines():
    # Flagged bar inside the slice but with < W prior slice bars:
    # UNVERIFIABLE -> failing (RS2-4).
    df = make_frame(n=600)
    inject_spike(df, 505, 1.45)
    df.loc[505, "volume"] = 300.0                # would pass TH itself
    s = slice_membership(df, int(df.loc[520, "timestamp"]),
                         int(df.loc[599, "timestamp"]), pad_bars=100)
    assert len(s) == 180                         # bars 420..599
    try:
        validate_b31(s, "1h", "AAAUSDT", whitelist={})
    except SymbolQuarantined as e:
        assert "UNVERIFIABLE" in e.failures[0][1]
        assert "window" in e.failures[0][1]
        return
    raise AssertionError("slice-edge spike was admitted")


def t_slicing_exact_and_outside_bars_never_evaluated():
    # RS2-1: [member_start - PAD, member_end] inclusive; a wild spike
    # BEFORE the slice is never evaluated.
    df = make_frame(n=1000)
    inject_spike(df, 100, 3.0)                   # outside, unlisted
    ms = int(df.loc[600, "timestamp"])
    me = int(df.loc[800, "timestamp"])
    s = slice_membership(df, ms, me, pad_bars=100)
    assert len(s) == 301                         # bars 500..800
    assert int(s["timestamp"].iloc[0]) == T0 + 500 * H
    assert int(s["timestamp"].iloc[-1]) == me
    out = validate_b31(s, "1h", "AAAUSDT", whitelist={})  # clean pass
    assert len(out) == 301


def t_4h_th_via_load_path():
    # 1h gate clean (two +26% legs, each < 40%); the 4h bucket closes
    # +59% (> 55%) -> flagged at 4h, verified by TH with W=120.
    df = make_frame(n=520)
    old = 100.0
    _set_bar(df, 500, old, old * 1.26, vol=300.0)
    _set_bar(df, 501, old * 1.26, old * 1.59, vol=300.0)
    for j in range(502, 520):
        _set_bar(df, j, old * 1.59, old * 1.59,
                 vol=300.0 if j in (502, 503) else 10.0)
    buf = io.StringIO()
    with redirect_stdout(buf):
        out = load_b31("ZZZUSDT", "4h", whitelist={}, _dl=_dl_with(df))
    log = buf.getvalue()
    assert len(out) == 130
    assert "TH-VERIFIED admitted: ZZZUSDT" in log
    assert "L0=0/L1=0/L2=1" in log
    assert "QUARANTINE" not in log


def t_quarantine_manifest_row_and_log():
    df = _th_frame()
    inject_spike(df, 481, 1.45)                  # TH-2 fail vehicle
    mf = ExclusionManifest()
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            validate_b31(df, "1h", "AAAUSDT", whitelist={}, manifest=mf)
    except SymbolQuarantined:
        log = buf.getvalue()
        assert "[b3_adapter] QUARANTINE AAAUSDT 1h" in log
        assert "RS2-5" in log
        assert len(mf.rows) == 1
        r = mf.rows[0]
        assert r["symbol"] == "AAAUSDT" and r["timeframe"] == "1h"
        assert r["n_flagged"] == 1 and r["n_failing"] == 1
        assert "TH-2" in r["detail"]
        with tempfile.TemporaryDirectory() as td:
            p = mf.to_csv(Path(td) / "exclusions.csv")
            first = Path(p).read_text().splitlines()[0]
            assert first == ",".join(ExclusionManifest.COLUMNS)
        return
    raise AssertionError("quarantine did not raise")


def t_l0_precedes_l2():
    # A whitelisted bar admits with NO TH evaluation even where L2
    # would quarantine (short frame -> UNVERIFIABLE): L0 is first.
    df = make_frame()
    ts = inject_spike(df, 30, 1.50)
    buf = io.StringIO()
    with redirect_stdout(buf):
        out = validate_b31(df, "1h", "AAAUSDT",
                           whitelist={"AAAUSDT": frozenset({ts})})
    log = buf.getvalue()
    assert len(out) == len(df)
    assert "WHITELISTED SPIKE admitted" in log
    assert "QUARANTINE" not in log and "TH-" not in log


# ---------------------------------------------------------------------
# S3a: L1 Vision leg -- exact-match admission, SD-1/SD-2a/RS2-3a/TN-1.
# All offline: fixtures are Vision zips built FROM the synthetic frame.
# ---------------------------------------------------------------------
from b3_adapter import make_l1_vision


def _vision_fixture_for(df, idxs, name, override=None):
    """Vision monthly zip whose rows mirror frame bars `idxs` exactly
    (8-dp strings; canonical_decimal makes them equal to the floats).
    `override[i]` replaces named fields to fabricate divergence."""
    keys = ("open", "high", "low", "close", "volume")
    rows = [["open_time", "open", "high", "low", "close", "volume", "ig"]]
    for i in idxs:
        # repr() = exact shortest round-trip image of the float; .8f
        # would ROUND (150*1.001 -> "150.15000000" vs true
        # 150.14999999999998) and fabricate a 1e-14 divergence that
        # canonical_decimal rightly refuses to adjudicate.
        vals = {k: repr(float(df.loc[i, k])) for k in keys}
        if override and i in override:
            vals.update(override[i])
        rows.append([str(int(df.loc[i, "timestamp"]))]
                    + [vals[k] for k in keys] + ["ig"])
    return _fixture_bytes(rows, name=name)


def t_l1_match_admits_in_isolation():
    # n=60 frame: L2 would be UNVERIFIABLE, so admission proves L1.
    df = make_frame()
    inject_spike(df, 30, 1.50)
    zb, ck = _vision_fixture_for(df, [30], "AAAUSDT-1h-2020-09.zip")
    http = _FakeHTTP(zb, ck)
    buf = io.StringIO()
    with tempfile.TemporaryDirectory() as td:
        with redirect_stdout(buf):
            out = validate_b31(df, "1h", "AAAUSDT", whitelist={},
                               l1=make_l1_vision(td, _http=http))
    log = buf.getvalue()
    assert len(out) == len(df)
    assert "VISION-VERIFIED admitted: AAAUSDT" in log
    assert "L0=0/L1=1/L2=0" in log and "QUARANTINE" not in log


def t_l1_field_mismatch_source_divergent():
    df = make_frame()
    inject_spike(df, 30, 1.50)
    zb, ck = _vision_fixture_for(
        df, [30], "AAAUSDT-1h-2020-09.zip",
        override={30: {"close": "150.00000001"}})
    http = _FakeHTTP(zb, ck)
    with tempfile.TemporaryDirectory() as td:
        try:
            validate_b31(df, "1h", "AAAUSDT", whitelist={},
                         l1=make_l1_vision(td, _http=http))
        except SymbolQuarantined as e:
            d = e.failures[0][1]
            assert "SOURCE-DIVERGENT" in d and "close" in d
            assert "frame=" in d and "vision=" in d   # both value sets
            assert "SD-1" in d
            return
    raise AssertionError("field mismatch did not quarantine")


def t_l1_row_absent_divergent_quarantine():
    df = make_frame()
    inject_spike(df, 30, 1.50)
    zb, ck = _vision_fixture_for(df, [], "AAAUSDT-1h-2020-09.zip")
    http = _FakeHTTP(zb, ck)                 # valid file, row missing
    with tempfile.TemporaryDirectory() as td:
        try:
            validate_b31(df, "1h", "AAAUSDT", whitelist={},
                         l1=make_l1_vision(td, _http=http))
        except SymbolQuarantined as e:
            d = e.failures[0][1]
            assert "SOURCE-DIVERGENT" in d and "ROW-ABSENT" in d
            assert "RS2-3a" in d
            return
    raise AssertionError("ROW-ABSENT did not quarantine")


def t_l1_checksum_fail_abstains_to_l2():
    # SD-2a: invalid checksum -> ABSTAIN, never divergence; the bar
    # then verifies via L2 (full window, clean legs).
    df = make_frame(n=484)
    inject_spike(df, 481, 1.45)
    df.loc[481, "volume"] = 300.0
    zb, _ = _vision_fixture_for(df, [481], "AAAUSDT-1h-2020-10.zip")
    bad = "0" * 64 + "  AAAUSDT-1h-2020-10.zip\n"
    http = _FakeHTTP(zb, bad)
    buf = io.StringIO()
    with tempfile.TemporaryDirectory() as td:
        with redirect_stdout(buf):
            out = validate_b31(df, "1h", "AAAUSDT", whitelist={},
                               l1=make_l1_vision(td, _http=http))
    log = buf.getvalue()
    assert len(out) == len(df)
    assert "L1 ABSTAIN" in log and "SD-2a" in log
    assert "TH-VERIFIED" in log and "L0=0/L1=0/L2=1" in log


def _frame_4h_flagged(n: int = 520) -> pd.DataFrame:
    """1h gate clean (two +26% legs); 4h bucket 125 closes +59%."""
    df = make_frame(n=n)
    old = 100.0
    _set_bar(df, 500, old, old * 1.26, vol=300.0)
    _set_bar(df, 501, old * 1.26, old * 1.59, vol=300.0)
    for j in range(502, n):
        _set_bar(df, j, old * 1.59, old * 1.59,
                 vol=300.0 if j in (502, 503) else 10.0)
    return df


def t_l1_4h_via_four_1h_inputs():
    df = _frame_4h_flagged()
    zb, ck = _vision_fixture_for(df, [500, 501, 502, 503],
                                 "ZZZUSDT-1h-2020-10.zip")
    http = _FakeHTTP(zb, ck)
    buf = io.StringIO()
    with tempfile.TemporaryDirectory() as td:
        with redirect_stdout(buf):
            out = load_b31("ZZZUSDT", "4h", whitelist={},
                           _dl=_dl_with(df), vision_cache_dir=td,
                           _vision_http=http)
    log = buf.getvalue()
    assert len(out) == 130
    assert "VISION-VERIFIED admitted: ZZZUSDT" in log
    assert "L0=0/L1=1/L2=0" in log and "QUARANTINE" not in log


def t_l1_4h_row_absent_names_missing_input():
    df = _frame_4h_flagged()
    zb, ck = _vision_fixture_for(df, [500, 501, 503],   # 502 missing
                                 "ZZZUSDT-1h-2020-10.zip")
    http = _FakeHTTP(zb, ck)
    with tempfile.TemporaryDirectory() as td:
        try:
            load_b31("ZZZUSDT", "4h", whitelist={}, _dl=_dl_with(df),
                     vision_cache_dir=td, _vision_http=http)
        except SymbolQuarantined as e:
            d = e.failures[0][1]
            assert "ROW-ABSENT" in d and "RS2-3a" in d
            assert "1h input" in d and "10:00:00" in d   # names the row
            return
    raise AssertionError("missing 1h input did not quarantine")


# ---------------------------------------------------------------------
# S3b: run orchestration (ESC-1, F-6, RS2-7) + Option-A emitter schema.
# ---------------------------------------------------------------------
from b3_adapter import EscalationHardStop, ingest_b31
from universe import write_b3_membership


def _memb(entries):
    """b3_membership-schema frame from [(sym, start_ms, end_ms), ...]."""
    return pd.DataFrame([{"symbol": s, "spell": 0,
                          "member_start_ms": a, "member_end_ms": b,
                          "months": 1} for s, a, b in entries])


def _frames_factory(frames: dict):
    return lambda sym: _dl_with(frames[sym])


def _bad_frame():
    df = make_frame()
    inject_spike(df, 30, 1.50)     # UNVERIFIABLE at L2 -> quarantine
    return df


def t_esc1_trip_aborts():
    syms = [f"S{i}USDT" for i in range(10)]
    frames = {s: make_frame() for s in syms}
    frames["S3USDT"] = _bad_frame()
    frames["S7USDT"] = _bad_frame()
    memb = _memb([(s, T0, T0 + 59 * H) for s in syms])
    mf = ExclusionManifest()
    try:
        ingest_b31(syms, "1h", memb, pad_bars=0, whitelist={},
                   manifest=mf, _dl_factory=_frames_factory(frames))
    except EscalationHardStop as e:
        assert "2/10" in str(e)               # limit = ceil(1.0) = 1
        assert len(mf.rows) == 2              # both quarantines logged
        return
    raise AssertionError("ESC-1 did not abort at quarantined > limit")


def t_f6_denominator_is_run_scoped():
    # membership table holds 50 symbols; THIS run enters only 5 ->
    # attempted = 5, limit = ceil(0.5) = 1 (F-6), one bad tolerated.
    all_syms = [f"S{i}USDT" for i in range(50)]
    run = all_syms[:5]
    frames = {s: make_frame() for s in run}
    frames["S2USDT"] = _bad_frame()
    memb = _memb([(s, T0, T0 + 59 * H) for s in all_syms])
    admitted, rep = ingest_b31(run, "1h", memb, pad_bars=0, whitelist={},
                               _dl_factory=_frames_factory(frames))
    assert rep["attempted"] == 5 and rep["esc1_limit"] == 1
    assert set(admitted) == set(run) - {"S2USDT"}


def t_coverage_report_numbers_and_log():
    syms = [f"S{i}USDT" for i in range(5)]
    frames = {s: make_frame() for s in syms}
    frames["S4USDT"] = _bad_frame()
    memb = _memb([(s, T0, T0 + 59 * H) for s in syms])
    buf = io.StringIO()
    with redirect_stdout(buf):
        admitted, rep = ingest_b31(syms, "1h", memb, pad_bars=0,
                                   whitelist={},
                                   _dl_factory=_frames_factory(frames))
    log = buf.getvalue()
    assert rep["admitted"] == 4 and rep["quarantined"] == ["S4USDT"]
    assert abs(rep["coverage"] - 0.8) < 1e-12
    assert "coverage 4/5" in log and "RS2-7" in log


def t_ingest_per_spell_membership_wiring():
    # Two spells; a wild unlisted spike far BEFORE both is never seen.
    df = make_frame(n=1000)
    inject_spike(df, 100, 3.0)
    memb = pd.DataFrame([
        {"symbol": "AAAUSDT", "spell": 0,
         "member_start_ms": int(df.loc[600, "timestamp"]),
         "member_end_ms": int(df.loc[700, "timestamp"]), "months": 1},
        {"symbol": "AAAUSDT", "spell": 1,
         "member_start_ms": int(df.loc[750, "timestamp"]),
         "member_end_ms": int(df.loc[800, "timestamp"]), "months": 1},
    ])
    admitted, rep = ingest_b31(["AAAUSDT"], "1h", memb, pad_bars=100,
                               whitelist={},
                               _dl_factory=_frames_factory(
                                   {"AAAUSDT": df}))
    assert rep["admitted"] == 1 and rep["quarantined"] == []
    lens = [len(f) for f in admitted["AAAUSDT"]]
    assert lens == [201, 151]        # [500..700], [650..800] inclusive


def t_write_b3_membership_schema():
    months = pd.date_range("2021-01-01", "2021-04-01", freq="MS", tz="UTC")
    m = pd.DataFrame(False, index=months, columns=["AAA", "BBB", "CCC"])
    m.loc[months[0]:months[1], "AAA"] = True      # Jan-Feb spell
    m.loc[months[3], "AAA"] = True                # Apr re-entry spell
    m.loc[months[1], "BBB"] = True                # Feb only
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "b3_membership.parquet"
        buf = io.StringIO()
        with redirect_stdout(buf):
            out = write_b3_membership(m, p, audit_csv=Path(td) / "a.csv")
        back = pd.read_parquet(p)
    assert list(back.columns) == ["symbol", "spell", "member_start_ms",
                                  "member_end_ms", "months"]
    assert back["member_start_ms"].dtype == "int64"
    aaa = back[back["symbol"] == "AAA"].reset_index(drop=True)
    assert list(aaa["spell"]) == [0, 1] and list(aaa["months"]) == [2, 1]
    ms0 = int(pd.Timestamp("2021-01-01", tz="UTC").value // 10**6)
    me0 = int(pd.Timestamp("2021-03-01", tz="UTC").value // 10**6) - H
    ms1 = int(pd.Timestamp("2021-04-01", tz="UTC").value // 10**6)
    me1 = int(pd.Timestamp("2021-05-01", tz="UTC").value // 10**6) - H
    assert list(aaa["member_start_ms"]) == [ms0, ms1]
    assert list(aaa["member_end_ms"]) == [me0, me1]
    assert len(back[back["symbol"] == "BBB"]) == 1
    assert "CCC" not in set(back["symbol"])
    assert "b3_membership written: 3 spell(s), 2 symbol(s)" in buf.getvalue()


def t_vision_all_rows_full_file():
    # Reads EVERY data row (SD-3 surface): header skipped, us->ms
    # normalized, raw strings preserved; unreadable -> ABSTAIN.
    from fetch_binance_vision import vision_all_rows
    zb, ck = _fixture_bytes(FIX_ROWS)
    http = _FakeHTTP(zb, ck)
    with tempfile.TemporaryDirectory() as td:
        p = fetch_vision_month("AAAUSDT", 2021, 1, cache_dir=td, _http=http)
        rows = vision_all_rows(p)
        assert set(rows) == {1609459200000, 1609462800000}
        assert rows[1609462800000] == (
            "0.0116680", "0.0117", "0.0116", "0.0117000", "99.000")
    junk = b"not a zip at all"
    ck2 = f"{hashlib.sha256(junk).hexdigest()}  AAAUSDT-1h-2021-01.zip\n"
    http2 = _FakeHTTP(junk, ck2)
    with tempfile.TemporaryDirectory() as td:
        p = fetch_vision_month("AAAUSDT", 2021, 1, cache_dir=td, _http=http2)
        try:
            vision_all_rows(p)
        except VisionUnavailable:
            return
    raise AssertionError("unreadable zip did not ABSTAIN in all_rows")


def t_registry_pins_match_signed_law():
    # RS2-9: constants are law; code mirrors them; this test is the pin.
    import inspect
    from b3_adapter import (ESC1_FRACTION, FROZEN_WARMUP_BARS,
                            PAD_1H_BARS, PAD_1H_BARS_FLOOR, TH_GAP_MAX,
                            TH_RFRAC_MAX, TH_VMULT_MIN, TH_WINDOW_BARS)
    assert TH_GAP_MAX == 0.015                      # TH-1 (worksheet 7)
    assert TH_VMULT_MIN == 20.0                     # TH-2
    assert TH_RFRAC_MAX == 0.90                     # TH-3 (0.95 never signed)
    assert TH_WINDOW_BARS == {"1h": 480, "4h": 120}  # F5 pin, R-C2 V1
    assert PAD_1H_BARS_FLOOR == 480                 # RS2-1 floor
    assert ESC1_FRACTION == 0.10                    # RS2-6 UNDERIVED-OPEN
    assert FROZEN_WARMUP_BARS == 2232               # S4 measured (558x4)
    assert FROZEN_WARMUP_BARS % 4 == 0              # 4h-grid alignment
    assert PAD_1H_BARS == max(480, FROZEN_WARMUP_BARS) == 2232
    # No config surface: the production default IS the pinned constant.
    sig = inspect.signature(ingest_b31)
    assert sig.parameters["pad_bars"].default == PAD_1H_BARS


def _gapped_frame():
    """Frame with a hole -> frozen validator raises a NON-spike
    DataIntegrityError (gap branch), as in t_earlier_check_still_raises."""
    return make_frame(n=60).drop(index=range(10, 31)).reset_index(drop=True)


def t_ingest_data_fault_quarantines_not_aborts():
    # A-H1: one bad symbol must not kill the run.
    syms = ["S0USDT", "S1USDT", "S2USDT"]
    frames = {s: make_frame() for s in syms}
    frames["S1USDT"] = _gapped_frame()
    memb = _memb([(s, T0, T0 + 59 * H) for s in syms])
    mf = ExclusionManifest()
    buf = io.StringIO()
    with redirect_stdout(buf):
        admitted, rep = ingest_b31(syms, "1h", memb, pad_bars=0,
                                   whitelist={}, manifest=mf,
                                   _dl_factory=_frames_factory(frames))
    assert set(admitted) == {"S0USDT", "S2USDT"}       # run continued
    assert rep["quarantined"] == ["S1USDT"] and rep["admitted"] == 2
    assert len(mf.rows) == 1
    assert mf.rows[0]["detail"].startswith("DATA-INTEGRITY:")
    assert "gap" in mf.rows[0]["detail"]
    assert "DATA-INTEGRITY" in buf.getvalue() and "A-H1" in buf.getvalue()


def t_ingest_writes_manifest_csv():
    # A-H3: RS2-5 requires the CSV artifact; RS2-7 cites it.
    syms = ["S0USDT", "S1USDT"]
    frames = {"S0USDT": make_frame(), "S1USDT": _gapped_frame()}
    memb = _memb([(s, T0, T0 + 59 * H) for s in syms])
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "exclusions.csv"
        buf = io.StringIO()
        with redirect_stdout(buf):
            _, rep = ingest_b31(syms, "1h", memb, pad_bars=0, whitelist={},
                                manifest_path=p,
                                _dl_factory=_frames_factory(frames))
        assert rep["manifest_path"] == str(p) and rep["manifest_rows"] == 1
        lines = p.read_text().splitlines()
        assert lines[0] == ",".join(ExclusionManifest.COLUMNS)
        assert len(lines) == 2 and "S1USDT" in lines[1]


def t_esc1_persists_manifest_and_report():
    # A-M4: the hard stop must not discard the artifact or the numbers.
    syms = [f"S{i}USDT" for i in range(10)]           # limit = ceil(1.0) = 1
    frames = {s: make_frame() for s in syms}
    frames["S3USDT"] = _gapped_frame()
    frames["S7USDT"] = _gapped_frame()
    memb = _memb([(s, T0, T0 + 59 * H) for s in syms])
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "exclusions.csv"
        buf = io.StringIO()
        try:
            with redirect_stdout(buf):
                ingest_b31(syms, "1h", memb, pad_bars=0, whitelist={},
                           manifest_path=p,
                           _dl_factory=_frames_factory(frames))
        except EscalationHardStop as e:
            assert p.exists(), "manifest lost on ESC-1 abort"
            assert len(p.read_text().splitlines()) == 3   # header + 2
            assert e.report["quarantined"] == ["S3USDT", "S7USDT"]
            # S0-S2 and S4-S6 cleared before the second quarantine tripped
            # the limit -- six frames' work that the old code discarded.
            assert e.report["admitted"] == 6 and e.report["esc1_limit"] == 1
            assert e.report["coverage"] == 0.6
            return
    raise AssertionError("ESC-1 did not abort")


def t_is_member_marks_pad_versus_member_window():
    # A-H2: registration -- setups only while a member. PAD must be
    # distinguishable from the tradeable window in the frame itself.
    df = make_frame(n=1000)
    ms, me = int(df.loc[600, "timestamp"]), int(df.loc[800, "timestamp"])
    out = load_b31("AAAUSDT", "1h", whitelist={}, _dl=_dl_with(df),
                   member_window=(ms, me, 100))
    assert "is_member" in out.columns
    assert len(out) == 301                       # bars 500..800
    assert int(out["is_member"].sum()) == 201     # bars 600..800
    assert not out["is_member"].iloc[0]           # PAD start
    assert out["is_member"].iloc[-1]              # member end
    assert int(out.loc[~out["is_member"], "timestamp"].max()) < ms
    # absent when no window is supplied (backwards compatible)
    assert "is_member" not in load_b31("AAAUSDT", "1h", whitelist={},
                                       _dl=_dl_with(make_frame())).columns


def _bars(start_i, n, price=100.0):
    """n consecutive 1h bars beginning at grid offset start_i."""
    return pd.DataFrame([(T0 + (start_i + k) * H, price, price * 1.001,
                          price * 0.999, price, 10.0) for k in range(n)],
                        columns=["timestamp", "open", "high", "low",
                                 "close", "volume"])


def t_segment_repair_matches_frozen_when_no_halt():
    # Equivalence guarantee: with no halt, output is bit-identical to the
    # frozen function, so the normal path is provably unchanged.
    from fetch_binance_vision import segment_repair
    from data_layer import repair_small_gaps as frozen_repair
    d = pd.concat([_bars(0, 20), _bars(23, 20)], ignore_index=True)  # gap 3
    out, halts = segment_repair(d, "1h")
    assert halts == []
    assert out.equals(frozen_repair(d, "1h", max_consecutive=3))


def t_segment_repair_preserves_halt_and_repairs_both_sides():
    from fetch_binance_vision import segment_repair
    # left: 20 bars then a 2-bar gap (repairable) then 10 bars;
    # halt of 200 bars; right: 15 bars then 1-bar gap then 15 bars.
    left = pd.concat([_bars(0, 20), _bars(22, 10)], ignore_index=True)
    right = pd.concat([_bars(232, 15), _bars(248, 15)], ignore_index=True)
    out, halts = segment_repair(pd.concat([left, right], ignore_index=True),
                                "1h")
    assert len(halts) == 1
    last_before, first_after, missing = halts[0]
    assert last_before == T0 + 31 * H and first_after == T0 + 232 * H
    assert missing == 200
    # both sides patched contiguous; the halt itself is NOT patched
    assert len(out) == 32 + 31                       # 30+2 and 30+1
    gaps = (out["timestamp"].diff().dropna() // H - 1).astype(int)
    assert list(gaps[gaps > 0]) == [200]             # exactly one hole left
    assert int((out["volume"] == 0).sum()) == 3      # 2 + 1 synthetic


def t_segment_repair_outage_boundary_is_frozen_law():
    # 48 missing bars is repairable (frozen max_outage); 49 is a halt.
    from fetch_binance_vision import segment_repair
    ok, h_ok = segment_repair(
        pd.concat([_bars(0, 5), _bars(53, 5)], ignore_index=True), "1h")
    assert h_ok == [] and len(ok) == 58
    halt, h_bad = segment_repair(
        pd.concat([_bars(0, 5), _bars(54, 5)], ignore_index=True), "1h")
    assert len(h_bad) == 1 and h_bad[0][2] == 49 and len(halt) == 10


CHECKS = [
    ("ADAPTER: clean frame passes through", t_clean_pass),
    ("ADAPTER: whitelisted spike admitted + loud log",
     t_whitelisted_spike_admitted_and_logged),
    ("ADAPTER: unlisted spike -> quarantine (S2-F1, RS2-5)",
     t_unlisted_spike_quarantines),
    ("ADAPTER: mixed listed+unlisted -> quarantine (S2-F1)",
     t_mixed_spikes_quarantine),
    ("ADAPTER: earlier-check failure (gap) still raises",
     t_earlier_check_still_raises),
    ("ADAPTER: whitelist is symbol-scoped (S2-F1 quarantine)",
     t_whitelist_is_symbol_scoped),
    ("ADAPTER: limit parsed from frozen law (39% in / 41% gated)",
     t_limit_comes_from_frozen_law),
    ("ADAPTER: load_b31 two-gate admission (1h + 4h)",
     t_load_b31_both_gates_admit),
    ("ADAPTER: load_b31 4h gate -> quarantine (S2-F1, RS2-5)",
     t_load_b31_4h_gate_quarantines),
    ("ADAPTER: registered whitelist matches amendments A3-1/6/7",
     t_registered_whitelist_matches_amendments),
    ("VISION: canonical_decimal is the single normalizer",
     t_canonical_decimal_is_the_single_normalizer),
    ("VISION: fetch verifies checksum then caches",
     t_vision_fetch_verifies_then_caches),
    ("VISION: bad checksum -> ABSTAIN, never cached",
     t_vision_bad_checksum_abstains_never_caches),
    ("VISION: HTTP failure -> ABSTAIN",
     t_vision_http_failure_abstains),
    ("VISION: corrupted cache re-verified -> refetched once",
     t_vision_corrupted_cache_refetches_once),
    ("VISION: raw-string rows + ROW-ABSENT as None",
     t_vision_rows_raw_strings_and_row_absent),
    ("VISION: unreadable verified zip -> ABSTAIN",
     t_vision_unreadable_verified_zip_abstains),
    ("S2/TH: decimal-shift gap print fails TH-1 only",
     t_th1_gap_print_quarantines),
    ("S2/TH: normal-volume spike fails TH-2 only",
     t_th2_normal_volume_spike_quarantines),
    ("S2/TH: snap-back print fails TH-3 only",
     t_th3_snap_back_quarantines),
    ("S2/TH: all legs pass -> admitted via L2 + loud log",
     t_th_all_legs_pass_admits_via_l2),
    ("S2: paired-flag print quarantines (both legs fail)",
     t_paired_flag_print_quarantines),
    ("S2: slice-edge spike UNVERIFIABLE -> quarantine (RS2-4)",
     t_slice_edge_spike_unverifiable_quarantines),
    ("S2: RS2-1 slicing exact; outside bars never evaluated",
     t_slicing_exact_and_outside_bars_never_evaluated),
    ("S2: 4h TH verification via load path (W=120)",
     t_4h_th_via_load_path),
    ("S2: quarantine manifest row + RS2-5 log under test",
     t_quarantine_manifest_row_and_log),
    ("S2: L0 whitelist precedes L2 (no TH evaluation)",
     t_l0_precedes_l2),
    ("S3a/L1: Vision exact-match admits in isolation (RS2-3)",
     t_l1_match_admits_in_isolation),
    ("S3a/L1: field mismatch -> SOURCE-DIVERGENT (SD-1)",
     t_l1_field_mismatch_source_divergent),
    ("S3a/L1: ROW-ABSENT in valid file -> quarantine (RS2-3a)",
     t_l1_row_absent_divergent_quarantine),
    ("S3a/L1: checksum-fail ABSTAIN falls to L2 (SD-2a)",
     t_l1_checksum_fail_abstains_to_l2),
    ("S3a/L1: 4h verified via four 1h inputs (TN-1)",
     t_l1_4h_via_four_1h_inputs),
    ("S3a/L1: 4h ROW-ABSENT names the missing 1h row (RS2-3a)",
     t_l1_4h_row_absent_names_missing_input),
    ("S3b: ESC-1 trip aborts the run (RS2-6)",
     t_esc1_trip_aborts),
    ("S3b: F-6 denominator = symbols entering THIS run",
     t_f6_denominator_is_run_scoped),
    ("S3b: RS2-7 coverage report numbers + loud log",
     t_coverage_report_numbers_and_log),
    ("S3b: per-spell membership wiring through ingest (RS2-1/F-1)",
     t_ingest_per_spell_membership_wiring),
    ("S3b: write_b3_membership pinned schema + ms mapping",
     t_write_b3_membership_schema),
    ("S3c: vision_all_rows full-file read (SD-3 surface)",
     t_vision_all_rows_full_file),
    ("S4: registry pins match signed law (RS2-9)",
     t_registry_pins_match_signed_law),
    ("A-H1: data fault quarantines, run continues",
     t_ingest_data_fault_quarantines_not_aborts),
    ("A-H3: exclusion manifest CSV written (RS2-5 artifact)",
     t_ingest_writes_manifest_csv),
    ("A-M4: ESC-1 persists manifest + report before abort",
     t_esc1_persists_manifest_and_report),
    ("A-H2: is_member marks PAD vs member window",
     t_is_member_marks_pad_versus_member_window),
    ("SEG: segment_repair == frozen repair when no halt",
     t_segment_repair_matches_frozen_when_no_halt),
    ("SEG: halt preserved, both sides repaired",
     t_segment_repair_preserves_halt_and_repairs_both_sides),
    ("SEG: 48 repairable / 49 is a halt (frozen law)",
     t_segment_repair_outage_boundary_is_frozen_law),
]



if __name__ == "__main__":
    passed = 0
    print("=" * 56)
    for name, fn in CHECKS:
        try:
            fn()
            print(f"[PASS]  {name}")
            passed += 1
        except Exception as e:  # noqa: BLE001
            print(f"[FAIL]  {name}: {type(e).__name__}: {e}")
    print("=" * 56)
    print(f"\n{passed}/{len(CHECKS)} tests passed")
    if passed != len(CHECKS):
        sys.exit(1)
