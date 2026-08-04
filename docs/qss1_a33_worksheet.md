# QSS-1 · A3-3 Derivation Worksheet — mechanical spike-verification rule
Status: DRAFT pending Owner signature; promotes to canon at Amendment 04
registration. Home: b3_drafts (6.3). Authority chain: amendment 03 §A3-3
(operative clause), M-007/E1 (derive from probe evidence), A3-5 note 2
(threshold residence), A3-6 (both gates), plan approved 2026-07-18.
Look-register: Class C, REGISTERED (Owner ruling 2026-07-18).

## 1 · Evidence anchors (W1-b PASS, 2026-07-18)
b3_probe_setups.csv 137278 B · b3_symbol_audit.csv 15372 B ·
binance_DOGE-USDT_1h.parquet 2389643 B · LTC 2131769 · ADA 2385809 ·
MATIC 1474493 · CHZ 2079194. Loads via registered door load_b31 with
explicit DataConfig(cache_dir=<Drive>/data_cache) seam. Frames (1h/4h
bars): DOGE 61572/15393 (2019-07-05..2026-07-13), LTC 74784/18696
(2018-01-01..), ADA 72236/18059 (2018-04-17..), MATIC 47124/11780
(2019-04-26..2024-09-10), CHZ 60068/15017 (2019-09-06..2026-07-13).

## 2 · Frozen facts governing the rule
Move formula: close.pct_change().abs() (data_layer.py:127) — CLOSE-TO-
CLOSE. Limits {15m:30, 1h:40, 4h:55, 1d:75}%. Resample: left/left,
complete buckets only. Consequence on record: an isolated bad print
flags TWO consecutive moves (entry+exit); a real move flags one —
paired-flag signature reserved for W4 test vectors, not a threshold.

## 3 · Reproduction of the signed six (Stage B: 6/6 PASS)
All six moves reproduce to 0.1pp; all three signed continuity
quadruples reproduce exactly (A3-6 DOGE 4h 20:00; A3-7 MATIC, CHZ).

## 4 · F5 — trailing-median window pin (Owner rulings on record)
Bar-count grid {12..2160}x{excl,incl}: NO PIN (best maxdiff 54.6).
R1 (signed): time-based window shared by both frames. C-2 grid
{10,14,20,21,28,30}d x {excl,incl}: T=20d UNIQUE, maxdiff 0.5 (next
best 21d at 5.8); both variants hit -> definitional ambiguity.
R-C2 (signed): V1 EXCL-CURRENT — baseline = prior 20-day state only;
conservatism belongs in explicit margins, not the denominator.
PINNED: 480 bars @1h / 120 bars @4h, excl-current.
Six multiples under pin: 57.24, 144.45, 81.52, 119.84, 91.30, 56.03
(signed targets 57/144/82/120/91/56).

## 5 · Measured distributions (Stage D, pinned window, pooled 5 syms)
1h: |boundary gap| p50 0.0108% · p90 0.0885% · p99 0.3901% ·
p99.9 0.8595% · max 6.4079%. vol_mult p50 1.0 · p90 3.1 · p99 10.7 ·
p99.9 41.0 · max 1336.7; bars >=10/20/30/50x: 3549/989/513/231.
|move| ex-six p99.9 10.25%, max 38.11% (limit 40%).
4h: gap p99 0.3998% · p99.9 0.8730% · max 6.4079%. vol_mult p99.9
34.8 · max 460.0; >=10/20/30/50x: 554/167/97/41. |move| ex-six p99.9
18.57%, max 52.66% (limit 55%). Note: gap_open and gap_close pool the
same boundary set from both sides (identical prints — structural, not
a bug); the per-bar rule still tests both boundaries of the bar.

## 6 · The six reals: gaps + retrace (Stage E)
gaps (open/close %): 0.0064/0.0009 · 0.1470/0.7167 · 0.2734/0.1575 ·
0.1575/0.7167 · 0.0358/0.2829 · 0.0025/0.1192. MAX REAL GAP 0.7167%.
retrace frac k1: -0.21, +0.55, -3.26, +0.69, +0.21, +0.12 (MAX REAL
k1 = +0.69). k6: -0.20, +1.36, -0.66, +1.10, +0.44, +0.17 — both
registered blow-off tops FULLY retrace by k6 (+1.36, +1.10): any
no-retrace rule with k>1 rejects signed real bars. Evidence kills
multi-bar reversion designs; k=1 only.

## 7 · Thresholds (Owner-approved 2026-07-18) with P4 derivations
TH-1 continuity: BOTH gaps <= 1.5%. P4: 2.1x max real gap (0.7167%),
above all-bar p99.9 (0.87%), ~27x under smallest registered move
(45.8%). Errs strict -> quarantine/manual.
TH-2 volume: 20d excl-current median multiple >= 20x. P4: 2.8x
headroom under min real (56.03x); 20x above print-normal (~1x);
all-bar p99.9 41x/34.8x context. n=6 residue: margin carries load.
TH-3 non-instant-reversion: (spike_close - next_close)/(spike_close -
prev_close) < 0.90, k=1 only. P4: print signature ~1.0; max real
+0.69; margins 0.21/0.10; §6 disqualifies k>1. Direction-agnostic.
Admission = TH-1 AND TH-2 AND TH-3 (or registered whitelist). Scope
per A3-3 parenthetical: continuity + volume-multiple + non-instant-
reversion; A3-1 event-identity remains the manual path.

## 8 · D1 ruling (Owner-signed): V-A QUARANTINE
Failing flagged bar -> symbol quarantined: loud log with reason,
exclusion manifest artifact, coverage N/attempted reported. Escalation
(Owner clause): systemic corruption -> HARD-STOP. Operationalized as
ESC-1: quarantines > ceil(10% of attempted universe) aborts the run.
ESC-1 = 10% is UNDERIVED-OPEN (no probe evidence exists on quarantine
rates); ratified or amended at A-04; assumptions-register entry due at
A-04 registration.

## RULE SPEC (extract to Amendment 04 by M7 — verbatim between markers)
<<RS-BEGIN>>
RS-1 Trigger: frozen validator DataIntegrityError matching the spike
branch, count+limit parsed from the message and verified by
recomputation (A3-2 mechanics unchanged). Any other error: re-raise.
RS-2 Per flagged bar t (frozen sorted order), at the flagging
timeframe: gap_o=|open_t/close_{t-1}-1|; gap_c=|open_{t+1}/close_t-1|;
vmult=volume_t / trailing-median(volume, W bars, EXCLUDING t), W=480
@1h, 120 @4h; rfrac=(close_t-close_{t+1})/(close_t-close_{t-1}).
RS-3 Bar verified iff gap_o<=0.015 AND gap_c<=0.015 AND vmult>=20
AND rfrac<0.90. Any required neighbor bar or full window absent
(frame edge, min_periods) -> UNVERIFIABLE -> treated as failing.
RS-4 Frame admitted iff EVERY flagged bar is verified OR in the
registered whitelist (A3-1/6/7 entries grandfathered, symbol-scoped).
No bar is altered, dropped, or synthesized. Admission only.
RS-5 Non-admitted frame at B3 ingestion -> symbol QUARANTINED: loud
log "[b3_adapter] QUARANTINE <sym> <reason incl. failing leg(s) and
values>"; row appended to run exclusion manifest (CSV artifact);
final coverage reported as admitted/attempted.
RS-6 ESC-1: quarantined symbols > ceil(0.10 x attempted) -> abort
run (hard-stop). ESC-1 UNDERIVED-OPEN pending A-04.
RS-7 Threshold residence (A3-5 note 2 spirit): values above are law
in Amendment 04; code mirrors them as frozen constants pinned by a
registry test asserting equality with A-04's registered values. No
config surface. Silently raising spike_limit remains forbidden in
every branch (A3-3).
RS-8 Required tests: six registered bars auto-verify under TH-1/2/3
(whitelist disabled seam); synthetic decimal-shift print fails TH-1;
synthetic normal-volume spike fails TH-2; synthetic snap-back fails
TH-3; paired-flag print quarantines; frame-edge spike quarantines
(RS-3); ESC-1 trip aborts; whitelist symbol-scoping preserved; 4h
gate exercised via load path; quarantine log + manifest row under
test (A3-5 note 3 pattern).
<<RS-END>>

## P6 pass on this worksheet (four-part, stored with artifact)
(1) Against: thresholds derived one-sided from n=6 positives on five
hand-picked symbols; false-admit boundary on unseen corruption modes
is unquantified; the 20d window was reverse-engineered to match
signed integers; margins (1.5%/20x/0.90) are judgment dressed as
derivation; k=1 reversion leaves multi-bar corruption to two legs.
(2) Findings: F-A n=6 -> RESIDUE, direction unknown-but-bounded by
three-leg conjunction (prints break continuity AND carry ~1x volume).
F-B window search was match-seeking -> RESOLVED-IN-TEXT: grids and
pin rule pre-declared, two STOPs honored, uniqueness required. F-C
ESC-1 underived -> RULED (Owner clause) + UNDERIVED-OPEN label, A-04
gate. F-D k=1-only residue -> disclosed; multi-bar corruption must
fail TH-1 or TH-2 to be caught; direction: admissive for exotic
multi-bar corruption with continuity+volume mimicry (no observed
instance). (3) Approximations: margin choices err strict/quarantine;
grid granularity (days-integer) could hide a fractional-day window —
implausible for a human-set parameter; gap pooling double-counts
boundaries (disclosed §5). (4) Not examined: the 151-member frames,
non-probe corruption modes in the wild, live/edge ingestion beyond
RS-3, non-USDT quotes, 15m/1d gates, funding/OI integrity.

## Sign-off
Owner signature line: ____________  date: __________
On signature: this file promotes at A-04 registration; ESC-1 and
assumptions-register entry ride the A-04 gate; next step = impl
behind b3_adapter + tests per RS-8.
