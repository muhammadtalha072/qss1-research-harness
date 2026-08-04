"""
QSS-1 · Batch 3 · test_b3_oi — suite for the OI acquisition adapter
===================================================================
House style: t_* functions, a CHECKS table, "[PASS] name" per test,
"N/M tests passed", nonzero exit on failure. Hermetic: _FakeHTTP
injection plus tempdirs. NO NETWORK.
"""
from __future__ import annotations

import hashlib
import io
import sys
import tempfile
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd

import b3_oi
from b3_oi import (MetricsUnavailable, acquire_symbol, append_ledger,
                   fetch_metrics_day, list_metrics_days, metrics_url,
                   need_days, read_ledger, read_metrics_day)


class _Resp:
    def __init__(self, status=200, content=b"", text=""):
        self.status_code = status
        self.content = content
        self.text = text


class _FakeHTTP:
    def __init__(self, pages=None, files=None, raise_urls=()):
        self.pages = list(pages or [])
        self.files = dict(files or {})
        self.raise_urls = set(raise_urls)
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append(url)
        if url in self.raise_urls:
            raise RuntimeError("transport exploded")
        if url.startswith("https://s3"):
            if not self.pages:
                return _Resp(200, text="<ListBucketResult></ListBucketResult>")
            return _Resp(200, text=self.pages.pop(0))
        name = url.rsplit("/", 1)[-1]
        is_ck = name.endswith(".CHECKSUM")
        base = name[:-len(".CHECKSUM")] if is_ck else name
        spec = self.files.get(base)
        if spec is None:
            return _Resp(404)
        zs, zb, cs, ct = spec
        return _Resp(cs, text=ct) if is_ck else _Resp(zs, content=zb)

    def zip_calls(self):
        return [c for c in self.calls if not c.startswith("https://s3")]


def _mkzip(rows, inner="m.csv", extra_cols=None):
    data = {"create_time": [r[0] for r in rows]}
    if extra_cols:
        data.update(extra_cols)
    data["symbol"] = ["XXXUSDT"] * len(rows)
    data["sum_open_interest"] = [r[1] for r in rows]
    data["sum_open_interest_value"] = [float(r[1]) * 7 for r in rows]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(inner, pd.DataFrame(data).to_csv(index=False))
    return buf.getvalue()


def _spec(zb):
    return (200, zb, 200, hashlib.sha256(zb).hexdigest() + "  m.zip")


def _page(keys, truncated=False, next_marker=None):
    body = "".join(f"<Key>{k}</Key>" for k in keys)
    if truncated:
        body += "<IsTruncated>true</IsTruncated>"
        if next_marker:
            body += f"<NextMarker>{next_marker}</NextMarker>"
    return f"<ListBucketResult>{body}</ListBucketResult>"


def _k(sym, d):
    return f"data/futures/um/daily/metrics/{sym}/{sym}-metrics-{d}.zip"


def _day(n=288, start="2024-01-15 00:00:00", step_min=5, oi=100.0):
    ts = pd.date_range(start, periods=n, freq=f"{step_min}min", tz="UTC")
    return [(t.strftime("%Y-%m-%d %H:%M:%S"), oi + i) for i, t in enumerate(ts)]


def _write(td, zb, name="AAA-metrics-2024-01-15.zip"):
    p = Path(td) / name
    p.write_bytes(zb)
    return p


def _acq_env(days_published, day_rows=None):
    files = {}
    for d in days_published:
        zb = _mkzip(day_rows or _day(12, start=f"{d} 00:00:00"))
        files[f"AAA-metrics-{d}.zip"] = _spec(zb)
    return _FakeHTTP(pages=[_page([_k("AAA", d) for d in days_published])],
                     files=files)


def t_listing_paginates():
    p1 = _page([_k("AAA", "2024-01-01"), _k("AAA", "2024-01-02")], True, "m1")
    p2 = _page([_k("AAA", "2024-01-03")])
    days, skipped, pages = list_metrics_days("AAA", _http=_FakeHTTP([p1, p2]))
    assert pages == 2, pages
    assert days == [date(2024, 1, 1), date(2024, 1, 2), date(2024, 1, 3)], days
    assert skipped == []


def t_listing_marker_fallback():
    p1 = _page([_k("AAA", "2024-01-01")], True)
    p2 = _page([_k("AAA", "2024-01-02")])
    days, _s, pages = list_metrics_days("AAA", _http=_FakeHTTP([p1, p2]))
    assert pages == 2 and len(days) == 2, (pages, days)


def t_listing_quarantines_malformed_key():
    p = _page([_k("MATICUSDT", "1993"), _k("MATICUSDT", "2024-01-15")])
    days, skipped, _ = list_metrics_days("MATICUSDT", _http=_FakeHTTP([p]))
    assert days == [date(2024, 1, 15)], days
    assert len(skipped) == 1 and "1993" in skipped[0], skipped


def t_listing_ignores_checksum_keys():
    p = _page([_k("AAA", "2024-01-01"), _k("AAA", "2024-01-01") + ".CHECKSUM"])
    days, skipped, _ = list_metrics_days("AAA", _http=_FakeHTTP([p]))
    assert days == [date(2024, 1, 1)] and skipped == [], (days, skipped)


def t_listing_non200_is_retryable():
    class H(_FakeHTTP):
        def get(self, url, params=None, timeout=None):
            return _Resp(503)
    try:
        list_metrics_days("AAA", _http=H())
    except MetricsUnavailable as e:
        assert e.state == "HTTP_RETRYABLE", e.state
        return
    raise AssertionError("listing 503 did not raise")


def t_fetch_verifies_then_caches():
    zb = _mkzip(_day(3))
    h = _FakeHTTP(files={"AAA-metrics-2024-01-15.zip": _spec(zb)})
    with tempfile.TemporaryDirectory() as td:
        p = fetch_metrics_day("AAA", date(2024, 1, 15), td, _http=h)
        assert p.exists() and p.read_bytes() == zb
        assert (Path(td) / (p.name + ".CHECKSUM")).exists()


def t_fetch_cache_hit_makes_no_request():
    zb = _mkzip(_day(3))
    h = _FakeHTTP(files={"AAA-metrics-2024-01-15.zip": _spec(zb)})
    with tempfile.TemporaryDirectory() as td:
        fetch_metrics_day("AAA", date(2024, 1, 15), td, _http=h)
        n = len(h.calls)
        fetch_metrics_day("AAA", date(2024, 1, 15), td, _http=h)
        assert len(h.calls) == n, "cache hit issued a request"


def t_fetch_corrupt_cache_refetches_once():
    zb = _mkzip(_day(3))
    h = _FakeHTTP(files={"AAA-metrics-2024-01-15.zip": _spec(zb)})
    with tempfile.TemporaryDirectory() as td:
        p = fetch_metrics_day("AAA", date(2024, 1, 15), td, _http=h)
        p.write_bytes(b"corrupted")
        n = len(h.calls)
        p2 = fetch_metrics_day("AAA", date(2024, 1, 15), td, _http=h)
        assert len(h.calls) > n, "corrupt cache was not refetched"
        assert p2.read_bytes() == zb


def t_fetch_404_is_not_published():
    with tempfile.TemporaryDirectory() as td:
        try:
            fetch_metrics_day("AAA", date(2024, 1, 15), td, _http=_FakeHTTP())
        except MetricsUnavailable as e:
            assert e.state == "NOT_PUBLISHED", e.state
            assert not list(Path(td).iterdir()), "404 cached something"
            return
    raise AssertionError("404 did not raise")


def t_fetch_500_is_retryable_not_absent():
    zb = _mkzip(_day(3))
    h = _FakeHTTP(files={"AAA-metrics-2024-01-15.zip": (500, zb, 200, "x  m")})
    with tempfile.TemporaryDirectory() as td:
        try:
            fetch_metrics_day("AAA", date(2024, 1, 15), td, _http=h)
        except MetricsUnavailable as e:
            assert e.state == "HTTP_RETRYABLE", e.state
            return
    raise AssertionError("500 did not raise")


def t_fetch_zip200_ck404_is_unverified_not_absent():
    zb = _mkzip(_day(3))
    h = _FakeHTTP(files={"AAA-metrics-2024-01-15.zip": (200, zb, 404, "")})
    with tempfile.TemporaryDirectory() as td:
        try:
            fetch_metrics_day("AAA", date(2024, 1, 15), td, _http=h)
        except MetricsUnavailable as e:
            assert e.state == "PRESENT_UNVERIFIED", e.state
            assert not list(Path(td).iterdir()), "unverified data was cached"
            return
    raise AssertionError("zip200/ck404 did not raise")


def t_fetch_checksum_mismatch_never_caches():
    zb = _mkzip(_day(3))
    h = _FakeHTTP(files={"AAA-metrics-2024-01-15.zip":
                         (200, zb, 200, "deadbeef  m.zip")})
    with tempfile.TemporaryDirectory() as td:
        try:
            fetch_metrics_day("AAA", date(2024, 1, 15), td, _http=h)
        except MetricsUnavailable as e:
            assert e.state == "CHECKSUM_MISMATCH", e.state
            assert not list(Path(td).iterdir()), "mismatch was cached"
            return
    raise AssertionError("checksum mismatch did not raise")


def t_fetch_transport_error_distinct():
    h = _FakeHTTP(raise_urls=[metrics_url("AAA", date(2024, 1, 15))])
    with tempfile.TemporaryDirectory() as td:
        try:
            fetch_metrics_day("AAA", date(2024, 1, 15), td, _http=h)
        except MetricsUnavailable as e:
            assert e.state == "TRANSPORT_ERROR", e.state
            return
    raise AssertionError("transport error did not raise")


def t_parse_exact_create_time_not_substring():
    rows = _day(4)
    zb = _mkzip(rows, extra_cols={"close_time": [999] * len(rows)})
    with tempfile.TemporaryDirectory() as td:
        df, _f = read_metrics_day(_write(td, zb))
        want = int(pd.Timestamp(rows[0][0], tz="UTC").timestamp() * 1000)
        assert int(df["timestamp"].iloc[0]) == want, df["timestamp"].iloc[0]


def t_parse_picks_oi_not_oi_value():
    with tempfile.TemporaryDirectory() as td:
        df, _f = read_metrics_day(_write(td, _mkzip(_day(3, oi=50.0))))
        assert float(df["oi"].iloc[0]) == 50.0, df["oi"].iloc[0]


def t_parse_ms_is_resolution_independent():
    with tempfile.TemporaryDirectory() as td:
        zb = _mkzip([("2024-01-15 00:00:00", 10.0)])
        df, _f = read_metrics_day(_write(td, zb))
        assert int(df["timestamp"].iloc[0]) == 1705276800000, df["timestamp"]
        assert str(df["timestamp"].dtype) == "int64", df["timestamp"].dtype


def t_parse_dup_factor_two_collapses():
    rows = _day(10)
    with tempfile.TemporaryDirectory() as td:
        df, f = read_metrics_day(_write(td, _mkzip(rows + rows)))
        assert f["rows"] == 20 and f["uniq"] == 10, f
        assert abs(f["dup_factor"] - 2.0) < 1e-9, f["dup_factor"]
        assert len(df) == 10


def t_parse_conflicting_duplicates_raise():
    rows = [("2024-01-15 00:00:00", 10.0), ("2024-01-15 00:00:00", 11.0)]
    with tempfile.TemporaryDirectory() as td:
        try:
            read_metrics_day(_write(td, _mkzip(rows)))
        except ValueError as e:
            assert "conflicting" in str(e), str(e)
            return
    raise AssertionError("conflicting duplicates did not raise")


def t_parse_span_no_spill():
    with tempfile.TemporaryDirectory() as td:
        _df, f = read_metrics_day(_write(td, _mkzip(_day(288))))
        assert f["spill"] is False, f
        assert f["cadences"] == 1, f


def t_parse_span_spill():
    rows = _day(288, start="2024-01-15 00:05:00")
    with tempfile.TemporaryDirectory() as td:
        _df, f = read_metrics_day(_write(td, _mkzip(rows)))
        assert f["spill"] is True, f
        assert f["last_ts"].startswith("2024-01-16T00:00"), f["last_ts"]


def t_parse_counts_cadence_irregularity():
    rows = _day(5) + [("2024-01-15 00:27:13", 999.0)]
    with tempfile.TemporaryDirectory() as td:
        _df, f = read_metrics_day(_write(td, _mkzip(rows)))
        assert f["cadences"] >= 2, f


def t_parse_counts_nonpositive_oi():
    rows = [("2024-01-15 00:00:00", 10.0), ("2024-01-15 00:05:00", 0.0)]
    with tempfile.TemporaryDirectory() as td:
        _df, f = read_metrics_day(_write(td, _mkzip(rows)))
        assert f["n_nonpositive"] == 1, f


def t_parse_sorts_unsorted_input():
    with tempfile.TemporaryDirectory() as td:
        df, _f = read_metrics_day(_write(td, _mkzip(list(reversed(_day(6))))))
        assert df["timestamp"].is_monotonic_increasing


def t_parse_missing_column_raises():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("m.csv", "a,b\n1,2\n")
    with tempfile.TemporaryDirectory() as td:
        try:
            read_metrics_day(_write(td, buf.getvalue()))
        except ValueError as e:
            assert "create_time" in str(e)
            return
    raise AssertionError("missing column did not raise")


def t_ledger_header_written_once():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "l.csv"
        append_ledger(p, [b3_oi._row("A", date(2024, 1, 1), "NOT_PUBLISHED")])
        append_ledger(p, [b3_oi._row("A", date(2024, 1, 2), "NOT_PUBLISHED")])
        lines = p.read_text().strip().splitlines()
        assert sum(1 for l in lines if l.startswith("utc,")) == 1, lines


def t_ledger_only_terminal_states_resume():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "l.csv"
        append_ledger(p, [
            b3_oi._row("A", date(2024, 1, 1), "PRESENT_VERIFIED"),
            b3_oi._row("A", date(2024, 1, 2), "HTTP_RETRYABLE"),
            b3_oi._row("A", date(2024, 1, 3), "NOT_PUBLISHED")])
        done = read_ledger(p)
        assert ("A", "2024-01-01") in done and ("A", "2024-01-03") in done
        assert ("A", "2024-01-02") not in done, "retryable treated terminal"


def t_need_days_reproduces_frozen_rule():
    got = need_days([date(2024, 1, 10)])
    assert got == [date(2024, 1, 9), date(2024, 1, 10)], got


def t_need_days_forward_is_available_but_off():
    got = need_days([date(2024, 1, 10)], forward=1)
    assert date(2024, 1, 11) in got and len(got) == 3, got


def t_acquire_enumerated_absence_costs_zero_http():
    with tempfile.TemporaryDirectory() as td:
        h = _acq_env(["2024-01-15"])
        st = acquire_symbol("AAA", [date(2024, 1, 14), date(2024, 1, 15)],
                            Path(td) / "c", Path(td) / "z", Path(td) / "l.csv",
                            _http=h, max_workers=2, verbose=False)
        assert st["not_published"] == 1 and st["fetched"] == 1, st
        names = [c.rsplit("/", 1)[-1] for c in h.zip_calls()]
        assert not any("2024-01-14" in n for n in names), names


def t_acquire_resume_skips_terminal():
    with tempfile.TemporaryDirectory() as td:
        c, z, l = Path(td) / "c", Path(td) / "z", Path(td) / "l.csv"
        acquire_symbol("AAA", [date(2024, 1, 15)], c, z, l,
                       _http=_acq_env(["2024-01-15"]), max_workers=1,
                       verbose=False)
        h2 = _acq_env(["2024-01-15"])
        st = acquire_symbol("AAA", [date(2024, 1, 15)], c, z, l, _http=h2,
                            max_workers=1, verbose=False)
        assert st["already_terminal"] == 1, st
        assert h2.calls == [], "resume issued requests"


def t_acquire_output_schema_matches_frozen_contract():
    with tempfile.TemporaryDirectory() as td:
        c, z, l = Path(td) / "c", Path(td) / "z", Path(td) / "l.csv"
        acquire_symbol("AAA", [date(2024, 1, 15)], c, z, l,
                       _http=_acq_env(["2024-01-15"]), max_workers=1,
                       verbose=False)
        df = pd.read_parquet(c / "oi_AAA.parquet")
        assert list(df.columns) == ["timestamp", "oi"], list(df.columns)
        assert str(df["timestamp"].dtype) == "int64"
        assert str(df["oi"].dtype) == "float64"
        assert df["timestamp"].is_monotonic_increasing
        assert df["timestamp"].duplicated().sum() == 0


def t_acquire_merges_without_duplicating():
    with tempfile.TemporaryDirectory() as td:
        c, z, l = Path(td) / "c", Path(td) / "z", Path(td) / "l.csv"
        acquire_symbol("AAA", [date(2024, 1, 15)], c, z, l,
                       _http=_acq_env(["2024-01-15"]), max_workers=1,
                       verbose=False)
        n1 = len(pd.read_parquet(c / "oi_AAA.parquet"))
        acquire_symbol("AAA", [date(2024, 1, 16)], c, z, l,
                       _http=_acq_env(["2024-01-15", "2024-01-16"]),
                       max_workers=1, verbose=False)
        df = pd.read_parquet(c / "oi_AAA.parquet")
        assert len(df) > n1, (len(df), n1)
        assert df["timestamp"].duplicated().sum() == 0


def t_acquire_ledger_row_per_day():
    with tempfile.TemporaryDirectory() as td:
        c, z, l = Path(td) / "c", Path(td) / "z", Path(td) / "l.csv"
        acquire_symbol("AAA", [date(2024, 1, 14), date(2024, 1, 15)], c, z, l,
                       _http=_acq_env(["2024-01-15"]), max_workers=1,
                       verbose=False)
        led = pd.read_csv(l)
        assert len(led) == 2, led
        assert set(led["state"]) == {"NOT_PUBLISHED", "PRESENT_VERIFIED"}
        row = led[led["state"] == "PRESENT_VERIFIED"].iloc[0]
        for col in ("rows", "uniq", "dup_factor", "first_ts", "last_ts",
                    "cadences", "n_nonpositive", "sha256"):
            assert str(row[col]) not in ("", "nan"), (col, row[col])


def t_acquire_retains_zip_and_checksum():
    with tempfile.TemporaryDirectory() as td:
        c, z, l = Path(td) / "c", Path(td) / "z", Path(td) / "l.csv"
        acquire_symbol("AAA", [date(2024, 1, 15)], c, z, l,
                       _http=_acq_env(["2024-01-15"]), max_workers=1,
                       verbose=False)
        assert (z / "AAA-metrics-2024-01-15.zip").is_file()
        assert (z / "AAA-metrics-2024-01-15.zip.CHECKSUM").is_file()


def t_acquire_concurrency_does_not_change_result():
    with tempfile.TemporaryDirectory() as td:
        days = ["2024-01-15", "2024-01-16", "2024-01-17"]
        need = [date(2024, 1, 15), date(2024, 1, 16), date(2024, 1, 17)]
        c1, z1, l1 = Path(td) / "c1", Path(td) / "z1", Path(td) / "l1.csv"
        acquire_symbol("AAA", need, c1, z1, l1, _http=_acq_env(days),
                       max_workers=1, verbose=False)
        c8, z8, l8 = Path(td) / "c8", Path(td) / "z8", Path(td) / "l8.csv"
        acquire_symbol("AAA", need, c8, z8, l8, _http=_acq_env(days),
                       max_workers=8, verbose=False)
        a = pd.read_parquet(c1 / "oi_AAA.parquet")
        b = pd.read_parquet(c8 / "oi_AAA.parquet")
        assert a.equals(b), "worker count changed the result"


def t_output_consumed_by_frozen_oi_at():
    from oi_features import oi_at
    with tempfile.TemporaryDirectory() as td:
        c, z, l = Path(td) / "c", Path(td) / "z", Path(td) / "l.csv"
        acquire_symbol("AAA", [date(2024, 1, 15)], c, z, l,
                       _http=_acq_env(["2024-01-15"]), max_workers=1,
                       verbose=False)
        df = pd.read_parquet(c / "oi_AAA.parquet")
        t0 = int(df["timestamp"].iloc[0])
        assert oi_at(df, t0) == float(df["oi"].iloc[0])
        assert pd.isna(oi_at(df, t0 - 10 * 3600 * 1000))


def t_output_consumed_by_frozen_attach_oi_change():
    from oi_features import attach_oi_change
    with tempfile.TemporaryDirectory() as td:
        c, z, l = Path(td) / "c", Path(td) / "z", Path(td) / "l.csv"
        rows = _day(288, start="2024-01-15 00:00:00", oi=1000.0)
        h = _FakeHTTP(pages=[_page([_k("AAA", "2024-01-15")])],
                      files={"AAA-metrics-2024-01-15.zip": _spec(_mkzip(rows))})
        acquire_symbol("AAA", [date(2024, 1, 15)], c, z, l, _http=h,
                       max_workers=1, verbose=False)
        oi = pd.read_parquet(c / "oi_AAA.parquet")
        bars = pd.date_range("2024-01-15 00:00", periods=6, freq="4h", tz="UTC")
        feats = {"AAA": pd.DataFrame({
            "timestamp": (bars - pd.Timestamp(0, tz="UTC"))
            // pd.Timedelta(milliseconds=1)})}
        setups = pd.DataFrame({"symbol": ["AAA"], "bar": [1]})
        out = attach_oi_change(setups, feats, {"AAA": oi})
        assert "oi_change" in out.columns
        assert not pd.isna(out["oi_change"].iloc[0]), out


CHECKS = [
    ("LIST: paginates to exhaustion", t_listing_paginates),
    ("LIST: marker falls back to last key", t_listing_marker_fallback),
    ("LIST: malformed key quarantined", t_listing_quarantines_malformed_key),
    ("LIST: CHECKSUM keys ignored", t_listing_ignores_checksum_keys),
    ("LIST: non-200 is HTTP_RETRYABLE", t_listing_non200_is_retryable),
    ("FETCH: verifies then caches zip+CHECKSUM", t_fetch_verifies_then_caches),
    ("FETCH: cache hit issues no request", t_fetch_cache_hit_makes_no_request),
    ("FETCH: corrupt cache refetched once", t_fetch_corrupt_cache_refetches_once),
    ("FETCH: 404 -> NOT_PUBLISHED, nothing cached", t_fetch_404_is_not_published),
    ("FETCH: 500 -> HTTP_RETRYABLE, not absent", t_fetch_500_is_retryable_not_absent),
    ("FETCH: zip200/ck404 -> PRESENT_UNVERIFIED (M-021)", t_fetch_zip200_ck404_is_unverified_not_absent),
    ("FETCH: checksum mismatch never caches", t_fetch_checksum_mismatch_never_caches),
    ("FETCH: transport error is its own state", t_fetch_transport_error_distinct),
    ("PARSE: create_time exact, not substring", t_parse_exact_create_time_not_substring),
    ("PARSE: sum_open_interest not _value", t_parse_picks_oi_not_oi_value),
    ("PARSE: ms is resolution-independent", t_parse_ms_is_resolution_independent),
    ("PARSE: dup factor 2.00 collapses", t_parse_dup_factor_two_collapses),
    ("PARSE: conflicting duplicates RAISE", t_parse_conflicting_duplicates_raise),
    ("PARSE: span [00:00..23:55] -> spill False", t_parse_span_no_spill),
    ("PARSE: span [00:05..+1 00:00] -> spill True", t_parse_span_spill),
    ("PARSE: cadence irregularity counted", t_parse_counts_cadence_irregularity),
    ("PARSE: non-positive oi counted", t_parse_counts_nonpositive_oi),
    ("PARSE: unsorted input sorted", t_parse_sorts_unsorted_input),
    ("PARSE: missing column raises", t_parse_missing_column_raises),
    ("LEDGER: header written once", t_ledger_header_written_once),
    ("LEDGER: only terminal states resume", t_ledger_only_terminal_states_resume),
    ("NEED: default reproduces frozen {d, d-1}", t_need_days_reproduces_frozen_rule),
    ("NEED: forward available but off by default", t_need_days_forward_is_available_but_off),
    ("ACQ: enumerated absence costs zero HTTP", t_acquire_enumerated_absence_costs_zero_http),
    ("ACQ: resume skips terminal days", t_acquire_resume_skips_terminal),
    ("ACQ: output schema matches frozen contract", t_acquire_output_schema_matches_frozen_contract),
    ("ACQ: merge does not duplicate", t_acquire_merges_without_duplicating),
    ("ACQ: ledger row per day with per-file facts", t_acquire_ledger_row_per_day),
    ("ACQ: zip + CHECKSUM retained (E-1)", t_acquire_retains_zip_and_checksum),
    ("ACQ: worker count does not change result", t_acquire_concurrency_does_not_change_result),
    ("FROZEN-EQ: oi_at consumes the cache", t_output_consumed_by_frozen_oi_at),
    ("FROZEN-EQ: attach_oi_change consumes the cache", t_output_consumed_by_frozen_attach_oi_change),
]


def main() -> int:
    print("=" * 56)
    passed = 0
    for name, fn in CHECKS:
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            print(f"[FAIL]  {name}: {type(e).__name__}: {e}")
            continue
        print(f"[PASS]  {name}")
        passed += 1
    print("=" * 56)
    print(f"\n{passed}/{len(CHECKS)} tests passed")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
