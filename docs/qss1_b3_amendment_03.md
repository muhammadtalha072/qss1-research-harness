# QSS-1 Batch 3 — Amendment 03
**Status: FROZEN — approved by Talha 2026-07-12 (review notes resolved in
A3-5). No frozen file is modified in any branch of this amendment.**
Scope: handling of the frozen data-layer spike check (`validate_ohlcv`,
40%/1h limit) on cross-sectional symbols, following probe finding #1.
Trigger: DOGEUSDT raised `DataIntegrityError: 2 bar(s) with >40%
single-bar move` at first B3-1 ingestion (2026-07-12).

---

## A3-0 · Finding of record
The frozen spike check encodes the assumption "hourly moves beyond 40%
are near-certainly corrupt" — calibrated on the in-sample six, where it
is true. On memecoin members it is false: real hourly moves exceed 40%
in mania episodes. The check performed correctly (flag + demand manual
inspection); the assumption, not the code, is what failed out-of-sample.
Logged as a P4-style assumption falsification.

## A3-1 · Registered spike whitelist (probe stage, manual, per-bar)
Evidence standard (all three required, applied per bar):
1. **Boundary continuity** — prior close ≈ bar open AND bar close ≈ next
   open (excludes decimal-shift / bad prints);
2. **Volume regime** — bar and neighbors at an extreme multiple of the
   trailing median (bad prints carry normal volume);
3. **Event identity** — timestamp matches a documented market episode.

Whitelisted bars (evidence reviewed by Talha, 2026-07-12):

| symbol | bar open (UTC) | ms timestamp | move | evidence summary |
|---|---|---|---|---|
| DOGEUSDT | 2021-01-28 04:00 | 1611806400000 | +48.6% | exact continuity both boundaries; 57× median volume; +452% at 24h; WSB squeeze ignition |
| DOGEUSDT | 2021-01-29 03:00 | 1611889200000 | +70.0% | exact continuity both boundaries; 144× median volume; blow-off top of same episode (subsequent crash is itself multi-bar, billion-volume) |

The retrace signal alone is explicitly NOT sufficient in either
direction; the conjunction above is the standard.

## A3-2 · `validate_b31` adapter (new file `b3_adapter.py`, tested)
Placement: used ONLY at the B3 ingestion door for cross-sectional
symbols. The frozen `data_layer.py` is not edited; the in-sample six and
the v3.2.0 archive continue through the untouched frozen path.

Specification:
- Calls frozen `validate_ohlcv(df, timeframe)` unchanged.
- On `DataIntegrityError`: parses BOTH the reported spike count and the
  limit from the frozen error message — the adapter defines no threshold
  constant of its own — recomputes the spike set with the identical
  frozen formula in frozen (sorted) order, then passes the frame ONLY IF
  all of:
  (a) the error message matches the spike-branch format ("single-bar
      move") AND its reported count equals the recomputed spike count —
      this guard exists because the spike check is the LAST frozen check;
      matching proves checks 1–4 already passed;
  (b) every recomputed spike timestamp ∈ the registered whitelist for
      THAT symbol;
  otherwise the original error re-raises unchanged.
- No bar is altered, dropped, or synthesized. Whitelisting admits the
  frame; it never edits it.
- Required tests (`test_b3_adapter.py`): clean pass-through; whitelisted
  spike passes with identical frame; non-whitelisted spike raises; mixed
  whitelisted+unlisted raises; earlier-check failure (gap) with a
  coincident whitelisted spike still raises the gap error; whitelist is
  symbol-scoped (DOGE entries never bless another symbol).

## A3-3 · Scalability commitment (blocking condition for the full run)
Manual whitelisting is a probe-stage tool only. BEFORE the B3-1 full run
(~151 members incl. memecoins, where real >40% bars are common), a
MECHANICAL verification rule operationalizing the A3-1 standard
(continuity + volume-multiple + non-instant-reversion) must be derived,
each threshold with a written P4 derivation, implemented behind the same
adapter, tested, and registered as its own amendment. Silently raising
`spike_limit` is forbidden in every branch (it is exactly the arbitrary
frozen-parameter change P3 prohibits).

## A3-4 · Non-effects (for the record)
No change to: MomentumConfig, veto law, costs, dedup, kill bars, pass
bars, probe scope (setup rate + integrity only; r_net still never
computed). The probe resumes at ingestion with `validate_b31` replacing
`validate_ohlcv` for probe symbols only.

## A3-5 · Sign-off record (2026-07-12)
Approved by Talha with three review notes, resolved as follows:
1. **Whitelist symbol-scoping** — already binding via a required test
   ("DOGE entries never bless another symbol"); kept as specified.
2. **Configurable spike threshold** — resolved MORE strictly than
   suggested: the adapter owns no threshold at all. Count and limit are
   parsed from the frozen error message and verified by recomputation;
   two sources of truth are structurally impossible, and any mismatch
   fails closed. Raising the limit therefore requires editing frozen law
   itself, which no amendment branch permits.
3. **Loud admission log** — adopted (`[b3_adapter] WHITELISTED SPIKE
   admitted: ...`); log emission is itself under test.
Implemented as `b3_adapter.py` + `test_b3_adapter.py` — 7/7 against the
real frozen data_layer. Status: FROZEN.

## A3-6 · 4h-frame whitelist extension (2026-07-15, evidence I2)
The frozen load path re-validates at EVERY timeframe: the 1h cache is
re-checked on load, then the resampled 4h frame is validated at the
frozen 55% limit. Defense-in-depth the A3-2 door must also cover:
`load_b31` (b3_adapter) mirrors frozen `DataLayer.load` exactly, routing
each checkpoint through `validate_b31`. Evidence I2 (saved cache only,
zero network) flagged exactly two 4h bars, both inside the registered
Jan 28-29 episode, both passing the A3-1 three-signal standard:

| symbol | 4h bar open (UTC) | ms | move | evidence |
|---|---|---|---|---|
| DOGEUSDT | 2021-01-28 20:00 | 1611864000000 | +64.7% | continuity 0.022167->0.022106 and 0.036499->0.036442; 82x median volume; evening leg of the registered squeeze |
| DOGEUSDT | 2021-01-29 00:00 | 1611878400000 | +128.2% | continuity both boundaries; 120x median volume; bucket contains the whitelisted 1h 03:00 bar; measured move matched the pre-declared prediction (~+128%) |

Cross-check on record: this bucket's OHLC exactly aggregates the I1 1h
bars (o 0.036442 / h 0.083320 / l 0.031300 / c 0.083287) — a live
correctness check of the frozen resampler on mania data.
Note: whitelist entries are (symbol, timestamp); 1h and 4h stamps share
one timestamp space, and both A3-6 stamps coincide with UNFLAGGED 1h
bars — harmless (those 1h moves sit far below 40%) and recorded here.
Tests extended to 9/9, including synthetic two-gate admission and a
4h-gate fail-closed case. Status: FROZEN, same authority as A3-1.

## A3-7 · Probe-set completion (2026-07-15, batch evidence I3)
All four remaining probe symbols inspected at BOTH frozen gates (1h 40%,
4h 55%) from freshly fetched frames. Results: LTCUSDT 0/0 flags,
ADAUSDT 0/0 flags. Two flagged bars, both passing the A3-1 standard:

| symbol | bar open (UTC) | tf | ms | move | evidence |
|---|---|---|---|---|---|
| MATICUSDT | 2019-12-10 01:00 | 1h | 1575939600000 | -49.3% | continuity 0.02791->0.02790 and 0.01414->0.01418; 91x median volume; documented 2019-12-10 flash crash; multi-bar recovery, +29.7% at 24h. First crash-direction entry -- the standard is direction-agnostic by construction. |
| CHZUSDT | 2021-02-19 00:00 | 1h | 1613692800000 | +45.8% | continuity 0.039697->0.039698 and 0.057866->0.057935; 56x median volume; ignition leg of the Feb-2021 fan-token mania; -13.4% at 24h (pullback, not reversion). |

Prediction scorecard (declared pre-run, kept honestly): MATIC 1-2 bars
near 2019-12-10 -> 1 hit; LTC clean -> hit; ADA clean -> hit; CHZ
"possible, ~Mar 2021" -> 1 bar, Feb 19 -- right mania, date missed by
weeks. Closure: every probe symbol now inspected at every gate; the
probe whitelist is complete at 6 bars (DOGE 4, MATIC 1, CHZ 1) and P1
can no longer stop on an unregistered spike. Suite extended to 10/10
incl. a registry test pinning the whitelist to A3-1/6/7 exactly.
Status: FROZEN, same authority and standard as A3-1.
