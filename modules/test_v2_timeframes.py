"""QSS-1 · v2 timeframe tests: 1d resample, 1d features, (4h,1d) detector pair."""
import numpy as np, pandas as pd
from data_layer import TIMEFRAME_MS, COLUMNS, resample
from feature_engine import build_features, build_swings
from setup_detector import SetupConfig, detect_setups, last_completed_4h_index
from test_data_layer import make_clean_1h

PASS, FAIL = "PASS", "FAIL"; results=[]
def check(name, fn):
    try: fn(); results.append((PASS,name))
    except AssertionError as e: results.append((FAIL,f"{name} -> {e}"))
    except Exception as e: results.append((FAIL,f"{name} -> {type(e).__name__}: {e}"))

def t_1d_resample():
    df = make_clean_1h(n=24*10, start="2024-01-01")
    d = resample(df, "1d")
    assert len(d) == 10, f"expected 10 daily bars, got {len(d)}"
    g = df.iloc[0:24]
    assert np.isclose(d.loc[0,"open"], g.iloc[0]["open"])
    assert np.isclose(d.loc[0,"high"], g["high"].max())
    assert np.isclose(d.loc[0,"low"],  g["low"].min())
    assert np.isclose(d.loc[0,"close"],g.iloc[-1]["close"])
    assert np.isclose(d.loc[0,"volume"],g["volume"].sum())

def t_1d_partial_dropped():
    df = make_clean_1h(n=24*3+7, start="2024-01-01")
    d = resample(df, "1d")
    assert len(d) == 3, f"partial day not dropped: {len(d)}"

def t_1d_features():
    df = make_clean_1h(n=24*200, seed=5)
    fd = build_features(resample(df,"1d"), "1d")
    tail = fd["atr_pct"].iloc[150:].dropna()
    assert len(tail)>0 and tail.between(0,100).all(), "1d atr_pct broken"

def t_alignment_4h_1d():
    t0 = int(pd.Timestamp("2024-01-01", tz="UTC").timestamp()*1000)
    ts_d = np.array([t0 + k*TIMEFRAME_MS["1d"] for k in range(5)])
    # 4h bar closing at day1 20:00 -> last completed daily = day0
    close_4h = t0 + TIMEFRAME_MS["1d"] + 20*3600*1000
    assert last_completed_4h_index(close_4h, ts_d, "1d") == 0
    # 4h bar closing exactly at day1 00:00 -> day0 just completed
    assert last_completed_4h_index(t0 + TIMEFRAME_MS["1d"], ts_d, "1d") == 0
    # closing at day2 00:00 -> day1 completed
    assert last_completed_4h_index(t0 + 2*TIMEFRAME_MS["1d"], ts_d, "1d") == 1

def _pipeline_v2(df1h, cfg):
    f4 = build_features(resample(df1h,"4h"), "4h")
    fd = build_features(resample(df1h,"1d"), "1d")
    s4 = build_swings(f4, k=cfg.swing_k)
    sd = build_swings(fd, k=cfg.swing_k)
    return detect_setups(f4, fd, s4, sd, cfg, start_bar=60)

def t_v2_pair_runs_and_geometry():
    from test_setup_detector_helpers import make_market
    cfg = SetupConfig(tf_low="4h", tf_high="1d", max_bars_since_impulse=18)
    df = make_market(n=24*400, drift=0.0004, seed=7)   # 400 days uptrend
    st = _pipeline_v2(df, cfg)
    assert len(st) > 0, "v2 pair produced zero setups on 400-day uptrend"
    for _, s in st.iterrows():
        if s["direction"]=="long": assert s["sl"]<s["entry"]<s["tp1"], s.to_dict()
        else: assert s["tp1"]<s["entry"]<s["sl"], s.to_dict()
        assert s["rr"]>=1.5

def t_v2_no_lookahead():
    from test_setup_detector_helpers import make_market
    cfg = SetupConfig(tf_low="4h", tf_high="1d", max_bars_since_impulse=18)
    tested = 0
    for seed in (7, 17, 27):
        df = make_market(n=24*400, drift=0.0004, seed=seed)
        st = _pipeline_v2(df, cfg)
        f4_full = build_features(resample(df,"4h"),"4h")
        for _, s in st.head(2).iterrows():
            b = int(s["bar"])
            # truncate the 1H source at the END of 4h bar b
            end_ts = int(f4_full["timestamp"].iloc[b]) + TIMEFRAME_MS["4h"]
            part = df[df["timestamp"] < end_ts].copy()
            st_part = _pipeline_v2(part, cfg)
            match = st_part[st_part["bar"]==b]
            assert len(match)==1, f"setup at 4h-bar {b} (seed {seed}) vanished"
            for col in ["direction","entry","sl","tp1","rr"]:
                assert match.iloc[0][col]==s[col], f"LOOKAHEAD {col} @bar {b}"
            tested += 1
    assert tested >= 4, f"only {tested} v2 setups available to test"

if __name__ == "__main__":
    check("1d resample: aggregation correct", t_1d_resample)
    check("1d resample: partial day dropped", t_1d_partial_dropped)
    check("1d features: atr_pct valid", t_1d_features)
    check("(4h,1d) alignment: forming day invisible", t_alignment_4h_1d)
    check("v2 pair: setups + sane geometry", t_v2_pair_runs_and_geometry)
    check("v2 pair: NO-LOOKAHEAD truncation", t_v2_no_lookahead)
    w=max(len(n) for _,n in results); print("\n"+"="*(w+8))
    for s,n in results: print(f"[{s}]  {n}")
    print("="*(w+8)); f=sum(1 for s,_ in results if s==FAIL)
    print(f"\n{len(results)-f}/{len(results)} tests passed")
    raise SystemExit(1 if f else 0)
