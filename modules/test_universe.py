"""
QSS-1 · Universe module tests (B3-1)
Run: python test_universe.py
Everything runs OFFLINE on synthetic data — network functions are covered
via canned S3 XML; membership logic via constructed volume matrices.

Mandated by handoff §9: no-lookahead test · delisted-pair-included test ·
hysteresis test · exclusion-classes test. Extras pin Amendment 01
(proportional hysteresis, mechanical escalation, delisting liveness).
"""

import pandas as pd

from universe import (
    UniverseConfig,
    audit_symbol_classification,
    base_asset,
    build_membership,
    build_universe,
    classify_exclusion,
    membership_intervals,
    parse_s3_listing,
    select_probe_symbols,
    trailing_medians,
)

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name: str, fn):
    try:
        fn()
        results.append((PASS, name))
    except AssertionError as e:
        results.append((FAIL, f"{name} -> {e}"))
    except Exception as e:  # noqa: BLE001
        results.append((FAIL, f"{name} -> unexpected {type(e).__name__}: {e}"))


# ---------------------------------------------------------------- builders
def make_qv(spec: dict) -> pd.DataFrame:
    """spec: symbol -> list of (start, end_inclusive, daily_quote_usd).
    Days outside all segments are NaN (= no kline = not listed)."""
    cols = {}
    for sym, segs in spec.items():
        parts = []
        for a, b, v in segs:
            idx = pd.date_range(a, b, freq="D", tz="UTC")
            parts.append(pd.Series(float(v), index=idx))
        cols[sym] = pd.concat(parts)
    return pd.DataFrame(cols).sort_index()


def M(s: str) -> pd.Timestamp:
    return pd.Timestamp(s, tz="UTC")


# ---------------------------------------------------------------- exclusions
def t_exclusion_classes():
    # in-sample six
    for s in ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT",
              "PAXGUSDT"]:
        assert classify_exclusion(s) == "in-sample six", s
    # stablecoin / fiat
    for s in ["USDCUSDT", "BUSDUSDT", "TUSDUSDT", "USTUSDT", "FDUSDUSDT",
              "EURUSDT", "AEURUSDT", "AUDUSDT", "GBPUSDT"]:
        assert classify_exclusion(s) == "stablecoin/fiat", s
    # wrapped / pegged duplicates
    for s in ["WBTCUSDT", "WBETHUSDT", "BETHUSDT", "BNSOLUSDT"]:
        assert classify_exclusion(s) == "wrapped/pegged", s
    # leveraged tokens
    for s in ["BTCUPUSDT", "ETHDOWNUSDT", "EOSBULLUSDT", "XRPBEARUSDT",
              "BULLUSDT", "BEARUSDT"]:
        assert classify_exclusion(s) == "leveraged token", s
    # legitimate candidates must NOT be excluded
    for s in ["DOGEUSDT", "ADAUSDT", "ARBUSDT", "LINKUSDT", "1INCHUSDT",
              "1000SATSUSDT", "LUNCUSDT", "SUPERUSDT", "PENDLEUSDT"]:
        assert classify_exclusion(s) is None, s


def t_exclusion_whitelist():
    # bases that merely END in a reserved suffix are whitelisted (A4)
    assert classify_exclusion("JUPUSDT") is None
    assert classify_exclusion("SYRUPUSDT") is None
    # but the raw leveraged names still die
    assert classify_exclusion("SOLUPUSDT") == "leveraged token"


def t_exclusion_audit_table():
    tab = audit_symbol_classification(
        ["BTCUSDT", "JUPUSDT", "WBTCUSDT", "DOGEUSDT"])
    assert list(tab.columns) == ["symbol", "base", "excluded", "reason"]
    assert tab.set_index("symbol").loc["DOGEUSDT", "excluded"] == False  # noqa: E712
    assert tab.set_index("symbol").loc["WBTCUSDT", "excluded"] == True   # noqa: E712
    assert base_asset("DOGEUSDT") == "DOGE"


# ---------------------------------------------------------------- hysteresis
HYS_CFG = UniverseConfig(eval_start="2022-01-01", eval_end="2024-06-01")


def _hys_qv(scale: float = 1.0) -> pd.DataFrame:
    return make_qv({"HYSUSDT": [
        ("2022-01-01", "2022-06-30", 30e6 * scale),
        ("2022-07-01", "2022-12-31", 18e6 * scale),
        ("2023-01-01", "2023-06-30", 10e6 * scale),
        ("2023-07-01", "2023-12-31", 18e6 * scale),
        ("2024-01-01", "2024-06-30", 30e6 * scale),
    ]})


def t_amendment_02():
    from universe import TOKENIZED_EQUITY_BASES
    # A2-1 + A2-2: legacy OLD alias and audit-caught stables -> excluded
    for s in ["USDSOLDUSDT", "BFUSDUSDT", "BKRWUSDT"]:
        assert classify_exclusion(s) == "stablecoin/fiat", s
    # A2-3: complete verified bStocks enumeration, exactly 15, all excluded
    assert len(TOKENIZED_EQUITY_BASES) == 15
    for b in sorted(TOKENIZED_EQUITY_BASES):
        assert classify_exclusion(b + "USDT") == "tokenized equity/ETF", b
    # lookalikes ruled IN must survive (proves no *B pattern leakage)
    for s in ["AMBUSDT", "ARBUSDT", "BBUSDT", "CKBUSDT", "DGBUSDT",
              "MOBUSDT", "PHBUSDT", "SHIBUSDT", "TRBUSDT", "VIBUSDT",
              "YBUSDT"]:
        assert classify_exclusion(s) is None, s
    # A2-4: XAUT ruled KEEP (gold class intentional via PAXG)
    assert classify_exclusion("XAUTUSDT") is None


def t_hysteresis_band():
    """MANDATED: enter at floor, stay inside the band, exit below it,
    stay OUT inside the band, re-enter only at the full floor."""
    mem = build_membership(_hys_qv(), HYS_CFG)["HYSUSDT"]
    assert not mem[M("2022-06-01")], "age gate: 151d must not qualify"
    assert mem[M("2022-07-01")], "enter: med 30M >= 25M, age 181d"
    assert mem[M("2022-12-01")], "stay: med 18M in [12.5M, 25M) band"
    assert mem[M("2023-02-01")], "stay: mixed window median 18M"
    assert not mem[M("2023-03-01")], "exit: window median 10M < 12.5M"
    assert not mem[M("2023-05-01")], "still out at 10M"
    assert not mem[M("2023-12-01")], "18M < 25M entry: re-entry refused"
    assert not mem[M("2024-01-01")], "still refused inside the band"
    assert not mem[M("2024-02-01")], "median still 18M -> refused"
    assert mem[M("2024-04-01")], "re-enter: window median 30M >= 25M"


def t_proportional_hysteresis_escalated():
    """Amendment 01/A1 pinned in code: at a $50M entry floor the exit is
    $25M, NOT the fixed $12.5M. The 20M month distinguishes the two."""
    qv = _hys_qv(scale=2.0)  # 60 / 36 / 20 / 36 / 60
    mem = build_membership(qv, HYS_CFG, entry_floor=50e6)["HYSUSDT"]
    assert mem[M("2022-07-01")], "enter at 60M >= 50M"
    assert mem[M("2022-12-01")], "stay at 36M >= 25M exit"
    assert not mem[M("2023-04-01")], \
        "20M < 25M proportional exit MUST leave (a fixed 12.5M would stay)"
    assert not mem[M("2024-01-01")], "36M < 50M: re-entry refused"
    assert mem[M("2024-04-01")], "re-enter at 60M"


# ---------------------------------------------------------------- delisting
def t_delisted_included_and_liveness():
    """MANDATED: delisted pairs are candidates (survivorship handling),
    AND the liveness rule beats a still-high trailing median (A3)."""
    cfg = UniverseConfig(eval_start="2021-01-01", eval_end="2022-08-01")
    qv = make_qv({
        "DEADUSDT": [("2021-01-01", "2022-03-15", 40e6)],
        "LIVEUSDT": [("2021-01-01", "2022-12-31", 40e6)],
    })
    mem = build_membership(qv, cfg)
    assert "DEADUSDT" in mem.columns, "delisted pair must stay a candidate"
    d = mem["DEADUSDT"]
    assert d[M("2021-07-01")], "member while alive and above floor"
    assert d[M("2022-04-01")], "traded in March -> alive at April refresh"
    # THE TRAP: at 2022-05 the trailing-90d median (Feb-Apr live days,
    # all 40M) is far above the exit threshold — only the liveness rule
    # (no kline in April) removes it.
    assert not d[M("2022-05-01")], "no kline in M-1 -> out despite median"
    assert not d[M("2022-08-01")], "stays out"
    assert mem["LIVEUSDT"][M("2022-05-01")], "control symbol unaffected"
    spells = membership_intervals(mem)
    dead_spell = spells[spells["symbol"] == "DEADUSDT"]
    assert len(dead_spell) == 1 and dead_spell.iloc[0]["end"] == M("2022-04-01")


# ---------------------------------------------------------------- lookahead
def t_no_lookahead_spike_month():
    """MANDATED (membership-uses-only-past-data): a volume explosion IN
    month M must not create membership AT month M."""
    cfg = UniverseConfig(eval_start="2022-01-01", eval_end="2023-12-01")
    qv = make_qv({"SPKUSDT": [
        ("2022-01-01", "2023-03-31", 5e6),
        ("2023-04-01", "2023-12-31", 500e6),
    ]})
    mem = build_membership(qv, cfg)["SPKUSDT"]
    assert not mem[M("2023-04-01")], \
        "April explosion must be invisible to April membership"
    assert not mem[M("2023-05-01")], "window median (59d@5M vs 30d@500M) = 5M"
    assert mem[M("2023-07-01")], "fully in-window by July -> member"


def t_no_lookahead_truncation():
    """MANDATED (strong form): membership computed on FULL data equals
    membership computed on data truncated at C, for every month <= C."""
    cfg = UniverseConfig(eval_start="2022-01-01", eval_end="2024-06-01")
    qv = pd.concat([_hys_qv(), make_qv({"SPKUSDT": [
        ("2022-01-01", "2023-03-31", 5e6),
        ("2023-04-01", "2023-12-31", 500e6),
    ]})], axis=1).sort_index()
    C = M("2023-04-01")
    full = build_membership(qv, cfg)
    trunc = build_membership(qv[qv.index < C], cfg)
    pd.testing.assert_frame_equal(full.loc[:C], trunc.loc[:C])


# ---------------------------------------------------------------- age gate
def t_age_gate():
    cfg = UniverseConfig(eval_start="2023-01-01", eval_end="2023-12-01")
    qv = make_qv({"YNGUSDT": [("2023-01-01", "2023-12-31", 200e6)]})
    mem = build_membership(qv, cfg)["YNGUSDT"]
    assert not mem[M("2023-06-01")], "151 days: rich but too young"
    assert mem[M("2023-07-01")], "181 days: qualifies at the next refresh"


# ---------------------------------------------------------------- boundary
def t_window_boundary():
    """Window is [M-90d, M): a row dated exactly M is excluded; the last
    day of M-1 is included."""
    qv = make_qv({
        "EDGEUSDT": [("2022-03-31", "2022-03-31", 30e6)],
        "EDG2USDT": [("2022-04-01", "2022-04-01", 40e6)],
    })
    med = trailing_medians(qv, M("2022-04-01"), 90)
    assert med["EDGEUSDT"] == 30e6, "M-1's last day belongs to the window"
    assert pd.isna(med["EDG2USDT"]), "M itself must be outside the window"


# ---------------------------------------------------------------- escalation
def t_escalation_mechanical():
    """45 avg members at $25M -> mechanical step to $50M; exit becomes
    $25M (proportional); small symbols drop, large stay."""
    spec = {f"S{i:02d}USDT": [("2020-01-01", "2021-12-31", 30e6)]
            for i in range(35)}
    spec.update({f"B{i}USDT": [("2020-01-01", "2021-12-31", 80e6)]
                 for i in range(10)})
    cfg = UniverseConfig(eval_start="2021-01-01", eval_end="2021-12-01")
    res = build_universe(make_qv(spec), cfg)
    assert res.avg_by_floor[25e6] == 45.0, res.avg_by_floor
    assert res.entry_floor == 50e6 and res.exit_floor == 25e6
    assert res.avg_by_floor[50e6] == 10.0
    row = res.membership.loc[M("2021-06-01")]
    assert row["B3USDT"] and not row["S03USDT"]
    assert res.membership.shape[1] == 45, "all candidates stay in the matrix"


def t_escalation_ladder_exhausted():
    """>30 average even at $100M: the last registered floor stands and the
    condition is logged loudly (A2) — never an improvised floor."""
    spec = {f"X{i:02d}USDT": [("2020-01-01", "2021-12-31", 200e6)]
            for i in range(35)}
    cfg = UniverseConfig(eval_start="2021-01-01", eval_end="2021-12-01")
    res = build_universe(make_qv(spec), cfg)
    assert res.entry_floor == 100e6 and res.exit_floor == 50e6
    assert set(res.avg_by_floor) == {25e6, 50e6, 100e6}
    assert any("LOUD" in line for line in res.log)


# ---------------------------------------------------------------- S3 parse
PAGE1 = """<?xml version="1.0" encoding="UTF-8"?>
<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">
  <Name>data.binance.vision</Name>
  <Prefix>data/spot/monthly/klines/</Prefix>
  <IsTruncated>true</IsTruncated>
  <NextMarker>data/spot/monthly/klines/BBBUSDT/</NextMarker>
  <CommonPrefixes><Prefix>data/spot/monthly/klines/AAAUSDT/</Prefix></CommonPrefixes>
  <CommonPrefixes><Prefix>data/spot/monthly/klines/BBBUSDT/</Prefix></CommonPrefixes>
</ListBucketResult>"""

PAGE2 = """<?xml version="1.0" encoding="UTF-8"?>
<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">
  <Prefix>data/spot/monthly/klines/</Prefix>
  <IsTruncated>false</IsTruncated>
  <CommonPrefixes><Prefix>data/spot/monthly/klines/CCCBTC/</Prefix></CommonPrefixes>
</ListBucketResult>"""

KEYPAGE = """<?xml version="1.0" encoding="UTF-8"?>
<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">
  <Prefix>data/spot/monthly/klines/AAAUSDT/1d/</Prefix>
  <IsTruncated>true</IsTruncated>
  <Contents><Key>data/spot/monthly/klines/AAAUSDT/1d/AAAUSDT-1d-2021-01.zip</Key></Contents>
  <Contents><Key>data/spot/monthly/klines/AAAUSDT/1d/AAAUSDT-1d-2021-01.zip.CHECKSUM</Key></Contents>
</ListBucketResult>"""


def t_s3_parse_pagination():
    p1, k1, nm1 = parse_s3_listing(PAGE1)
    assert "data/spot/monthly/klines/AAAUSDT/" in p1
    assert nm1 == "data/spot/monthly/klines/BBBUSDT/"
    p2, k2, nm2 = parse_s3_listing(PAGE2)
    assert nm2 is None, "complete listing -> no marker"
    assert any(p.endswith("CCCBTC/") for p in p2)
    # truncated page WITHOUT NextMarker: marker falls back to last item
    p3, k3, nm3 = parse_s3_listing(KEYPAGE)
    assert nm3 == k3[-1]
    assert any(k.endswith(".zip") for k in k3)


# ---------------------------------------------------------------- zip parse
def t_zip_parse_variants():
    """Offline check of the archive-file parser: header-row variant and
    the 2025+ MICROsecond timestamp variant both normalize correctly."""
    import io
    import zipfile
    from universe import _parse_kline_zip

    def zip_of(csv_text: str) -> bytes:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("x.csv", csv_text)
        return buf.getvalue()

    # 12 Binance kline columns; quote_vol is column 8 (index 7).
    ms_row = ("1609459200000,29000,29500,28800,29400,100,"
              "1609545599999,2940000,500,50,1470000,0")
    us_row = ("1735689600000000,95000,96000,94000,95500,50,"
              "1735775999999999,4775000,400,25,2380000,0")
    header = ("open_time,open,high,low,close,volume,close_time,"
              "quote_volume,count,taker_buy_volume,taker_buy_quote_volume,"
              "ignore")

    plain = _parse_kline_zip(zip_of(ms_row + "\n" + us_row))
    assert list(plain.columns) == ["timestamp", "quote_vol"]
    assert plain["timestamp"].tolist() == [1609459200000, 1735689600000], \
        "microseconds must normalize to milliseconds"
    assert plain["quote_vol"].tolist() == [2940000.0, 4775000.0]

    with_hdr = _parse_kline_zip(zip_of(header + "\n" + ms_row))
    assert len(with_hdr) == 1 and with_hdr["timestamp"].iloc[0] == 1609459200000


# ---------------------------------------------------------------- probe
def t_probe_selection():
    """Registered probe: the 5 largest MEMBERS at 2023-01-01 by trailing
    median. Below-floor symbols never appear; a whitelisted base (JUP)
    participates like any candidate. Volume-only by construction."""
    spec = {
        "AAAUSDT": [("2022-01-01", "2023-06-30", 200e6)],
        "BBBUSDT": [("2022-01-01", "2023-06-30", 150e6)],
        "CCCUSDT": [("2022-01-01", "2023-06-30", 90e6)],
        "DDDUSDT": [("2022-01-01", "2023-06-30", 60e6)],
        "JUPUSDT": [("2022-01-01", "2023-06-30", 55e6)],
        "EEEUSDT": [("2022-01-01", "2023-06-30", 40e6)],
        "GGGUSDT": [("2022-01-01", "2023-06-30", 20e6)],  # below floor
    }
    cfg = UniverseConfig(eval_start="2022-01-01", eval_end="2023-01-01")
    qv = make_qv(spec)
    res = build_universe(qv, cfg)
    assert res.entry_floor == 25e6, "no escalation on this small universe"
    probe = select_probe_symbols(qv, res)
    assert list(probe["symbol"]) == \
        ["AAAUSDT", "BBBUSDT", "CCCUSDT", "DDDUSDT", "JUPUSDT"], \
        list(probe["symbol"])
    assert "GGGUSDT" not in set(probe["symbol"]), "below-floor never probed"
    assert probe["trailing_median_usd"].iloc[0] == 200e6


# ---------------------------------------------------------------- run
if __name__ == "__main__":
    check("EXCLUSIONS: all four classes classified", t_exclusion_classes)
    check("EXCLUSIONS: suffix whitelist (JUP/SYRUP)", t_exclusion_whitelist)
    check("EXCLUSIONS: name-only audit table", t_exclusion_audit_table)
    check("AMENDMENT 02: stables + tokenized equities + lookalikes",
          t_amendment_02)
    check("HYSTERESIS: enter/stay/exit/refuse/re-enter", t_hysteresis_band)
    check("HYSTERESIS: proportional at escalated floor (A1)",
          t_proportional_hysteresis_escalated)
    check("DELISTED: included + liveness beats median (A3)",
          t_delisted_included_and_liveness)
    check("NO-LOOKAHEAD: spike month invisible to itself",
          t_no_lookahead_spike_month)
    check("NO-LOOKAHEAD: truncation equivalence", t_no_lookahead_truncation)
    check("AGE GATE: 180 days enforced", t_age_gate)
    check("WINDOW: [M-90d, M) boundary exact", t_window_boundary)
    check("ESCALATION: mechanical $25M->$50M step", t_escalation_mechanical)
    check("ESCALATION: ladder exhausted -> loud log",
          t_escalation_ladder_exhausted)
    check("S3: listing parse + pagination + fallback marker",
          t_s3_parse_pagination)
    check("ZIP: header-row + microsecond variants parsed",
          t_zip_parse_variants)
    check("PROBE: top-5 members by trailing median", t_probe_selection)

    w = max(len(n) for _, n in results)
    print("\n" + "=" * (w + 8))
    for s, n in results:
        print(f"[{s}]  {n}")
    print("=" * (w + 8))
    f = sum(1 for s, _ in results if s == FAIL)
    print(f"\n{len(results) - f}/{len(results)} tests passed")
    raise SystemExit(1 if f else 0)
