# QSS-1 Batch 3 — Amendment 04 (A3-3 consolidation)
Status: DRAFT pending Owner signature; on signature this file births
to qss1/ root as canon and the registration acts in A4-8 execute.
Authority chain: qss1_a33_worksheet.md (8236 B, signed) +
qss1_a33_addendum_rt.md (9916 B, signed, incl. RT-6) -> this
amendment, per the addendum's registered next act ("A-04 drafting
consolidates both files"). Sources verbatim where marked; nothing
here creates law not already signed except the two A4-4/A4-8
signature acts explicitly reserved to the Owner.

## A4-0 · Purpose and finding of record
The A3-3 mechanical spike-verification rule was derived (worksheet
§1-§8), red-teamed over five converging rounds (addendum RT-1..RT-5),
frozen 2026-07-19, and implemented in slices S1-S4 with 40/40 tests
including the RS2-9 registry pin. This amendment consolidates the
two signed documents into one citable law, records the constants
resolved at implementation, and closes the two-doc-drift residue
disclosed in the addendum's own P6 pass.

## A4-1 · RULE SPEC v2 — verbatim from qss1_a33_addendum_rt.md
<<RS2-BEGIN>>
RS2-0 Scope: rule defined for 1h and 4h gates only; any other
timeframe is UNVERIFIABLE. Nothing in this spec alters frozen
v3.2.0 code or behavior; all logic lives behind b3_adapter.
RS2-1 Window scoping (F-1): at B3 ingestion each symbol's frame is
sliced to [member_start - PAD, member_end] per b3_membership.parquet
before validation. PAD = max(480 1h-bars, FROZEN_WARMUP_BARS), where
FROZEN_WARMUP_BARS is extracted mechanically from the frozen v3.2.0
config at implementation and pinned by a registry test; the resolved
value is recorded in A-04. Bars outside the slice are never
evaluated. The A3-2 "no bar altered, dropped, or synthesized" law is
scoped to the admitted slice; slicing the load range is not dropping.
RS2-2 Trigger: frozen validator DataIntegrityError spike branch;
count+limit parsed from the message and verified by recomputation
(A3-2 mechanics unchanged). Any other error: re-raise.
RS2-3 Admission order per flagged bar t: (L0) registered whitelist
(A3-1/6/7, symbol-scoped) -> admit. (L1) VISION: monthly 1h klines
file for (symbol, month(t)) from data.binance.vision via the
existing fetch path; the published .CHECKSUM MUST validate (SD-2);
file cached to Drive vision_cache/ on first verified fetch and
reused checksum-verified thereafter (determinism). Exact match of
(open,high,low,close,volume) at t after canonical decimal
normalization (string-equal, trailing zeros stripped) -> admit.
Field mismatch -> QUARANTINE reason SOURCE-DIVERGENT, both value
sets logged, NO adjudication (SD-1). File unavailable OR checksum
invalid -> ABSTAIN (SD-2a), fall to L2. 4h flagged bars are
verified via their four underlying 1h Vision bars.
RS2-4 (L2) TH fallback, per worksheet §7: gap_o<=0.015 AND
gap_c<=0.015 AND vmult>=20 (20d excl-current; 480/120 bars) AND
rfrac<0.90. Neighbor bar or full window absent within the slice ->
UNVERIFIABLE -> failing.
RS2-5 Frame admitted iff every flagged bar admits via L0/L1/L2.
Otherwise symbol QUARANTINED: loud log "[b3_adapter] QUARANTINE
<sym> <leg, reason, values>"; row in the run exclusion manifest
(CSV artifact); coverage reported admitted/attempted.
RS2-6 ESC-1: quarantined > ceil(0.10 x attempted) -> abort run.
attempted = symbols entering ingestion in this run (F-6). ESC-1
value UNDERIVED-OPEN pending A-04 ratification.
RS2-7 Verdict integrity (F-2): the B3-1 verdict ledger entry MUST
carry the quarantine manifest reference, coverage ratio, and an
explicit selection-bias statement; any PASS is read against the
attempted universe. Sensitivity-to-quarantine reporting: future
enhancement, report-only.
RS2-8 SD-3 divergence probe (pre-registered, runs before B3-1):
fetch checksum-verified monthly files covering all six registered
bars plus the five probe symbols' flagged months; compare EVERY bar
in each fetched file REST-vs-Vision. ANY mismatch -> STOP, Owner
rules before implementation proceeds to B3-1.
RS2-9 Threshold residence (A3-5 note 2): all constants above are
law in A-04, mirrored as frozen code constants, pinned by a
registry test asserting equality with A-04's registered values. No
config surface. Silently raising spike_limit remains forbidden in
every branch.
RS2-10 Required tests: six registered bars admit via EACH leg in
isolation (whitelist-off seam for L1/L2; Vision-off seam for L2);
synthetic decimal-shift print fails TH-1; normal-volume spike fails
TH-2; snap-back fails TH-3; paired-flag print quarantines; slice-
boundary spike quarantines (RS2-4); checksum-fail ABSTAINS (never
divergence); mocked field mismatch -> SOURCE-DIVERGENT; ESC-1 trip
aborts; F-6 denominator; whitelist symbol-scoping; 4h gate via load
path incl. 4h->1h Vision decomposition; quarantine log + manifest
row under test.
<<RS2-END>>

## A4-2 · RT-6 spec-law additions — verbatim from the signed append
TN-1 (adopted on merits, restated): the platform's 4h object is
frozen resample() over the 1h cache, so L1 verification of a
flagged 4h bar authenticates its four 1h inputs (T..T+3h, one
monthly file, left/left buckets 00/04/../20 UTC); the frozen
aggregation carries the rest by construction. Comparing to
Binance's NATIVE 4h candle is the wrong standard and would import
an unadjudicable false-divergence class. Complete-buckets law
means a flagged 4h bar cannot lack a 1h input. Review additions:
(i) the dual failure (phantom EXTRA 1h row in a bucket) is covered
by the frozen grid/duplicate checks upstream; (ii) Vision monthly
publication lag means recent months resolve as file-unavailable ->
ABSTAIN (SD-2a) — coverage reality, not new law.
RS2-3a (adopted as spec law): a row absent at the looked-up
open-time inside a checksum-VALID Vision file is an existence-
level contradiction -> QUARANTINE, reason SOURCE-DIVERGENT/
ROW-ABSENT, both facts logged, NO adjudication — distinct from
file-unavailable/checksum-invalid -> ABSTAIN (SD-2a). For a 4h
bar, ANY of the four 1h rows absent -> ROW-ABSENT; the reason
string logs WHICH row(s). RS2-10 adds: mocked ROW-ABSENT ->
divergent-quarantine test.

## A4-3 · Constants resolved at implementation (registry of record)
FROZEN_WARMUP_BARS = 2232 (1h bars). Owner-signed 2026-07-23.
Derivation (S4a mechanical measurement, synthetic frames, both
gates): percentile columns first valid at base + window − 1; 1h
gate bbw_pct = 19 + 2160 − 1 = 2178; 4h gate bbw_pct = 19 + 540 −
1 = 558 buckets -> 558 x 4 = 2232 1h bars, binding. Binding column
bbw_pct (not atr_pct); binding gate 4h (not 1h) — both corrections
to the pre-measurement estimate. 2232 % 4 == 0 preserves 4h-grid
alignment of slice starts. PAD_1H_BARS = max(480, 2232) = 2232.
Full registry (mirrored in code; pinned by the RS2-9 registry
test, suite item "S4: registry pins match signed law"):
TH_GAP_MAX 0.015 · TH_VMULT_MIN 20.0 · TH_RFRAC_MAX 0.90 (0.95 was
never signed and is dead) · TH_WINDOW_BARS {1h:480, 4h:120} ·
PAD_1H_BARS_FLOOR 480 · ESC1_FRACTION 0.10 · FROZEN_WARMUP_BARS
2232 · PAD_1H_BARS 2232; production default of ingest_b31.pad_bars
is the pinned constant (no config surface).

## A4-4 · ESC-1 ratification (Owner signature act)
ESC-1 = 10% of attempted (RS2-6) was Owner-ruled with the
UNDERIVED-OPEN label: no probe evidence on quarantine rates existed
at derivation. On signature of this amendment ESC-1 = 10% is
RATIFIED as standing law; the UNDERIVED basis remains disclosed via
the assumptions-register entry below; B3-1 produces the first
quarantine-rate evidence and any revision goes through the front
door. Assumptions-register entry (verbatim, appended at A4-8):
A-ESC1 2026-07-23 | ESC-1 abort threshold = ceil(10% of attempted)
  (RS2-6) | UNDERIVED: no quarantine-rate evidence existed at
  derivation; value is an Owner clause, ratified at A-04 |
  first evidence source: B3-1 run coverage; revision only by
  front-door amendment.

## A4-5 · Forward note for the B3-1 verdict standard (R-1, signed)
Flagged 4h buckets containing repaired 1h inputs (frozen
repair_small_gaps synthesis: OHLC = prev close, volume 0) will
quarantine as SOURCE-DIVERGENT/ROW-ABSENT by design — an expected
quarantine mode, to be read as such in coverage. Evidence anchor:
SD-3 PASS 2026-07-23 (2159 rows, zero A-mismatches; B-1 = CHZUSDT
2021-02-11 04:00, Vision-absent, cache bar law-conformant
synthesis, confirmed by inspection).

## A4-6 · Supersession and promotion
RS v1 (worksheet <<RS-BEGIN/END>>) was superseded in full by RS v2
at the addendum's signing and remains superseded. On registration
of this amendment, qss1_a33_worksheet.md (8236 B) and
qss1_a33_addendum_rt.md (9916 B) PROMOTE from b3_drafts/ to qss1/
root unchanged, byte-verified at their signed sizes; worksheet
§1-§6 evidence remains load-bearing. This amendment is thereafter
the single citable spec; the two source documents are its signed
evidence trail.

## A4-7 · Non-effects (for the record)
Nothing here modifies frozen v3.2.0 code, the v3_2_0_frozen/
archive, the in-sample six, the registered spike whitelist
(A3-1/6/7), or any register except the appends executed at A4-8.
No threshold gains a config surface.

## A4-8 · Sign-off and registration acts
Owner signature line: ____________  date: __________
On signature, in order, each byte-verified: (1) this file births to
/qss1/qss1_b3_amendment_04.md; (2) worksheet + addendum promote to
root per A4-6; (3) assumptions-register append per A4-4; (4)
delivery-ledger entry for A-04; (5) queue advances to the live
membership build.
