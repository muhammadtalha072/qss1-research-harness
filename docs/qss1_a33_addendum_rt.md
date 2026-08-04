# QSS-1 · A3-3 Red-Team & Architecture Addendum — authoritative record
Status: FROZEN by Owner ruling 2026-07-19: "Freeze the design. Write
the authoritative addendum. Implement exactly as specified. SD-3 and
implementation tests become the next source of evidence. Reopen only
if empirical results contradict assumptions." Home: b3_drafts (6.3);
promotes with the worksheet at A-04 registration. Companion:
qss1_a33_worksheet.md (8236 B) — §1-§6 evidence UNCHANGED and load-
bearing; this file's RS v2 SUPERSEDES the worksheet <<RS-BEGIN/END>>
block in full. One signature covers both files (sign-off below).

## Review trail (5 rounds, converging finding classes)
RT-1 structural: F-1 whole-life validation vs membership-window
trading (min_periods mass-quarantine of listing pumps); F-2
quarantine selection bias -> verdict must disclose; F-3 TH-3 weakest
leg (falsification on record); F-4 second-source check available on
disk; F-5 20d window = bookkeeping fidelity, TH-2 pass/fail invariant
10-30d (min real multiple 42.3x across grid); F-6 ESC-1 denominator
ambiguity. RT-2 architectural: 5-design search; hybrid AR-1 adopted
(whitelist -> Vision -> TH -> quarantine); pure-TH demoted. RT-3
definitional: Vision independence decomposed (Q-pipeline vs
Q-reality); SD-1 divergence semantics; SD-2 checksum; weighted-
evidence rejected (underivable parameters, unauditable decisions);
AR-2 rejected pending SD-3 evidence. RT-4 freeze audit: SD-2a
(checksum-fail = ABSTAIN, never divergence) — sole Critical, spec-
completion only; Recommended set adopted (SD-3 full-file power,
vision_cache determinism, RS-8 leg isolation). RT-5 first-principles:
blank-sheet derivation reproduces the design; zero findings; further
generic review declared net-negative; evidence-triggered reopen only.
Correction on record (6.5, chat-level): assistant's RT-2 claim
"divergence proves corruption" was WRONG — divergence proves
divergence; no adjudication permitted (SD-1).

## Owner rulings consolidated (all 2026-07-18/19, chat source)
F-1 Y (window scoping) · F-2 Y (verdict bias clause) · F-6 Y ·
AR-1+SD-1/2/2a/3 Y · D1=V-A + Owner escalation clause · F5 pin 20d ·
R-C2 V1 excl-current · TH-1/2/3 approved · FREEZE 2026-07-19.
TH-3 constant: 0.90 is the Owner-approved baseline; the proposed
0.95 revision was never signed and dies unless separately ratified
before A-04. ESC-1 = 10% remains UNDERIVED-OPEN, ratified at A-04.

## RULE SPEC v2 (extract to Amendment 04 by M7 — supersedes RS v1)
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

## P6 pass on this addendum (four-part, stored with artifact)
(1) Against: the spec now spans two documents (drift surface until
A-04 consolidates); the Vision leg adds network, parsing, and cache
state to a previously closed system; PAD ships symbolic, resolved
only at implementation; five review rounds risk freeze-by-fatigue
rather than freeze-by-evidence. (2) Findings: two-doc spread ->
RESOLVED-IN-TEXT (A-04 consolidation is the registered next act;
RS v2 marked supersession); network surface -> RESOLVED-IN-TEXT
(SD-2/2a fail-to-ABSTAIN, vision_cache determinism, TH fallback
preserves offline operation); PAD symbolic -> RULED (mechanical
extraction + registry pin, A-04 records value); fatigue risk ->
RESIDUE, mitigated by RT-5 independent derivation reproducing the
design and by the evidence-triggered reopen clause. (3)
Approximations: decimal normalization as string-equality (errs
strict -> divergent -> quarantine); 4h-via-1h decomposition assumes
frozen left/left buckets (verified frozen fact, worksheet §2). (4)
Not examined: live Vision endpoint drift, non-USDT quotes, 15m/1d
gates, funding/OI integrity, the 151-member frames themselves.

## Sign-off
Owner signature covers qss1_a33_worksheet.md (8236 B) + this file.
Signature: ____________  date: __________
Next acts on signature: implementation behind b3_adapter + RS2-10
tests; SD-3 probe; A-04 drafting consolidates both files.

## RT-6 FRONT-DOOR APPEND 2026-07-19 (Owner-ruled; M-014/M-015)
Provenance statement, Owner-ruled wording: the 2026-07-18 23:39 UTC
append (quarantined at b3_drafts/quarantine/, 9500 B, sha256
89c4f4ab73d9cd966725a71045a0cf60262c4b637c96150907f7f633aa9c868e)
has UNKNOWN PROVENANCE. Established mechanically: executed by the
Owner's account from the notebook of record (Drive revision trail +
cell-261 source); drafter unestablished; in-project assistant
sessions excluded by two independent searches; out-of-project
drafting can be neither confirmed nor denied. The M-015 hypothesis
remains a hypothesis. Technical merits were adjudicated separately,
below, and adoption attributes to THIS review, not to the
quarantined text.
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
Signature scope (supersedes any in-file scope claim; the
quarantined text's "AS APPENDED" clause is void): the Owner
signature covers qss1_a33_worksheet.md at 8236 B and this file at
its post-RT-6 byte-verified size, exactly as defined in the
session chat of record.
Owner signature: ____________  date: __________
