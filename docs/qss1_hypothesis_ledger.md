# QSS-1 · Hypothesis Ledger
**Opened:** 2026-07-10 · Governed by charter v3.1 §4.
Rule: every idea enters BEFORE testing (claim → mechanism → metric →
overfit risk). One at a time vs the champion. ALL results logged,
including failures — the failure log is the multiple-comparisons defense.

**Champion:** v3.1.0 — costs expectancy +0.021R (n=342, SE≈0.043),
frictionless +0.077R, PF 1.06. Era split: 2018-21 +0.114R / 2022-26
−0.038R (costs). Diagnosis: edge undetectable in the tradeable era;
time-exits (41% of trades, −0.19R avg) are the visible wound.

**Batch 1 cap:** exactly three challengers (below). If none passes the
double bar, the charter's three-strikes clause activates and the pivot
decision (Track B funding carry / platform-as-portfolio / signal-group
audit) is taken. No fourth challenger in this batch, no exceptions.

**Double acceptance bar (both required):**
(i) full-sample costs expectancy ≥ champion + 0.04R (i.e. ≥ +0.06R)
(ii) 2022-2026 costs expectancy > 0
Also reported every run: win rate, PF, MC-95 DD, trade count, era split.
Contamination note (on record): these hypotheses were formed AFTER seeing
the champion's era split; the recent era is both discovery and validation
data. Mitigation: the double bar, the batch cap, the untouched final
6-month holdout, and — if anything passes — mandatory paper-trading
confirmation before any live decision.

---

## H1 — Cut purgatory faster
- **Change:** time stop 10 → 6 bars (backtest config only).
- **Mechanism:** time-exit trades carry negative drift (−0.19R avg);
  momentum theses resolve fast — every extra held bar adds drift+cost
  without adding thesis.
- **Should move:** time-exit avg R toward 0; expectancy up.
- **Overfit risk:** low (single global parameter, monotone mechanism).
- **Result:** _pending_

## H2 — Conviction at ignition
- **Change:** breakout bar body ≥ 60% of range AND close beyond range
  by ≥ 0.25 × ATR (detector knobs min_body_pct=0.6, min_break_atr=0.25).
- **Mechanism:** marginal pokes over the line lack participation-backed
  intent; they populate the time-exit and stop-out buckets.
- **Should move:** TP share up, time-exit share down; trade count down
  (acceptable — quality over quantity).
- **Overfit risk:** medium (two thresholds; values chosen a priori from
  candle-anatomy convention, not swept).
- **Result:** _pending_

## H3 — Tighter coil
- **Change:** bbw_pct_max 25 → 15 (config only).
- **Mechanism:** tighter compression = more stored energy = stronger
  follow-through on release.
- **Should move:** win rate and TP share up; trade count down.
- **Overfit risk:** medium-low (one threshold, direction pre-stated).
- **Result:** _pending_

---
*Failures are results. Log them with the same care as wins.*

---

## H5 — OI expansion on ignition — FINAL (supersedes the pending stub above)
**Result (2026-07-10): ACCEPTED — first accepted hypothesis. Frozen as
v3.2.0.** Rule: veto setups whose breakout-bar OI change < +0.5%; NaN
(no data: pre-2020, gaps, PAXG) passes — veto requires evidence.
Full +0.1063R (bar >= +0.06 ok), 22-26 +0.0920R (bar > 0 ok), n=282,
WR 54.3%, PF 1.353, MC-DD95 12.24R.
Robustness (criteria pre-registered before the run; all pass):
- Symbols: 5/5 OI-covered positive (BTC +0.177, ETH +0.168, BNB +0.125,
  SOL +0.117, XRP +0.108). PAXG -0.103 (n=42, unfilterable, t~-0.8).
- Leave-one-out: drop 2022 -> +0.079R; drop BTC -> +0.089R.
- Direction: long +0.133 / short +0.076.
- Mechanism: vetoed setups backtest -0.2586R (n=84) vs kept +0.106R.
Exit mix 116 time / 114 tp / 52 sl (SL share 22.8% -> 18.4%).
Significance: full t=2.27, bootstrap 95% CI [+0.013, +0.198] — first
project result distinguishable from zero. 22-26 alone t=1.35 (n.s.).
Caveats on record: 2022 = ~75% of recent-era profit; 2023-26 +0.031R
over 116 trades; pre-2020 unfiltered by construction. Live expectation
+0.03-0.08R/trade. Forward incubation is the binding test.

## Batch 3 — opened 2026-07-10 under charter v4.0
B3-1 (cross-sectional OOS of frozen v3.2.0), B3-2 (funding-carry
feasibility), B3-3 (governance spec) pre-registered before any code or
data. Full terms: qss1_batch3_registration.md. Charter amendment v4.0
(platform principles) drafted same date. Cap 3, no exceptions.

---

## H5 — OI expansion on ignition — FINAL (supersedes the pending stub above)
**Result (2026-07-10): ACCEPTED — first accepted hypothesis. Frozen as
v3.2.0.** Rule: veto setups whose breakout-bar OI change < +0.5%; NaN
(no data: pre-2020, gaps, PAXG) passes — veto requires evidence.
Full +0.1063R (bar >= +0.06 ok), 22-26 +0.0920R (bar > 0 ok), n=282,
WR 54.3%, PF 1.353, MC-DD95 12.24R.
Robustness (criteria pre-registered before the run; all pass):
- Symbols: 5/5 OI-covered positive (BTC +0.177, ETH +0.168, BNB +0.125,
  SOL +0.117, XRP +0.108). PAXG -0.103 (n=42, unfilterable, t~-0.8).
- Leave-one-out: drop 2022 -> +0.079R; drop BTC -> +0.089R.
- Direction: long +0.133 / short +0.076.
- Mechanism: vetoed setups backtest -0.2586R (n=84) vs kept +0.106R.
Exit mix 116 time / 114 tp / 52 sl (SL share 22.8% -> 18.4%).
Significance: full t=2.27, bootstrap 95% CI [+0.013, +0.198] — first
project result distinguishable from zero. 22-26 alone t=1.35 (n.s.).
Caveats on record: 2022 = ~75% of recent-era profit; 2023-26 +0.031R
over 116 trades; pre-2020 unfiltered by construction. Live expectation
+0.03-0.08R/trade. Forward incubation is the binding test.

## Batch 3 — opened 2026-07-10 under charter v4.0
B3-1 (cross-sectional OOS of frozen v3.2.0), B3-2 (funding-carry
feasibility), B3-3 (governance spec) pre-registered before any code or
data. Full terms: qss1_batch3_registration.md. Charter amendment v4.0
(platform principles) drafted same date. Cap 3, no exceptions.
[RESTORED 2026-07-15: this block was appended 2026-07-10 and later
clobbered by a stale-copy cp; restored verbatim from notebook output.]

## B3-1 — pilot probe — VERDICT (2026-07-15): PIPELINE PASS
Five registered probe symbols (DOGE, MATIC, LTC, CHZ, ADA) through the
UNTOUCHED frozen v3.2.0 chain via Amendment-03 doors (b3_adapter,
6-bar evidenced whitelist, 10/10 tests). Integrity: spans exact vs
calendar; listings/delistings honest (MATIC ends 2024-09-09 = POL
migration); synthetic 1-16 bars/symbol; OI coverage on all five.
Setup rate (one/day per symbol): DOGE 12.67, MATIC 13.95, LTC 13.01,
CHZ 12.11, ADA 16.75 per sym-yr; mean 13.7. Kill bar (<3): CLEAR.
P4 register: assumed 7.8/sym-yr -> measured 13.7 (understated ~1.75x,
safe direction; register updated, zero parameter changes).
Logged, not acted on: alt veto keep-rate 57-75% vs 78% in-sample;
global-dedup 335 vs per-symbol 496 (heavy day clustering -> clustered
SEs binding at full run). r_net NOT computed anywhere.
Artifacts: b3_probe_setups.csv 137,278 B; amendments 01-03 FROZEN.
Next per registration: B3-3 governance doc. BLOCKING: A3-3 mechanical
spike-verification rule must be registered before the B3-1 full run.

## CORRECTION (2026-07-15) — duplicate block above is VOID
The 2026-07-15 block marked "[RESTORED ... clobbered ...]" duplicating
H5-FINAL and the Batch-3 opening is void: the original 2026-07-10
entries were intact on Drive throughout (verified: pre-append file
ended with them at 4,292 B). The clobber diagnosis was an assistant
error caused by a divergent project-synced fork of this ledger that
lacks H5-FINAL. The restoration annotation inside the duplicate is
retracted. Nothing in the original entries changes. Per append-only
law this correction is recorded rather than the duplicate erased.
Reconciliation of the fork's unique content (H6 stub wording and the
standing-refusals section, if absent from this file) is assigned to
the B3-3 governance document.
## 2026-07-18 - SS5 PHASE-A: RECONCILIATION APPEND (fork unique-set import)
Authority: R2 CORRECTION above (operative clause: "the fork's unique
content") + governance SS5 scope ruling R-SS5-1 = true-unique-set.
Source: project-knowledge fork qss1_hypothesis_ledger__2_.md, 5298 B,
read and offset-verified 2026-07-18. Every block below is imported
VERBATIM at the stated fork byte offsets. Imported blocks are records
of the 2026-07-10 session results as preserved in the fork - provenance
labels, not re-validation. For the record: pre-B3-3 ledger practice
included whole-file regeneration; the condensation that practice caused
is why these blocks were missing from canon. M1-M11 (governance SS4)
now forbid regeneration; this entry is the append-only repair.

[PROVENANCE fork 1417:2162 = 745 B verbatim - BATCH-1 THREE-STRIKES VERDICT - batch verdict block; absent from Drive entirely]
## BATCH 1 VERDICT (2026-07-10) — recorded up front for the reader
0 of 3 accepted (details in each entry below). Per the batch cap and
charter §3: **THREE-STRIKES CLAUSE ACTIVATED.** Cumulative finding across
v1 (trend-pullback 1H), v2 (trend-pullback 4H), v3 (compression momentum
4H) and one capped optimization batch: *no currently-living,
retail-extractable price-action edge at 4H/1D in this six-symbol universe
under honest costs.* The 2018-2020 profitability of v3 suggests such
edges existed and decayed. Pivot options (charter): (a) Track B funding
carry — funding-rate history exists in the same Binance archive, so
infra cost is moderate; (b) signal-group audit (Module A); (c)
platform-as-portfolio freeze. Decision: Talha's.

[PROVENANCE fork 2193:2460 = 267 B verbatim - H1 VERDICT COMPLETION - completes Drive H1 (lines 29-37), which ends 'Result: _pending_']
**Result (2026-07-10): REJECTED — mechanism falsified.** Full +0.0002R,
22-26 −0.062R. Shortening to 6 bars converted TP exits (125→94) into time
exits (139→214): the "purgatory" population contains slow winners, not
dead weight. Valuable negative knowledge.

[PROVENANCE fork 2879:3201 = 322 B verbatim - H2 VERDICT COMPLETION - completes Drive H2 (lines 38-48), which ends 'Result: _pending_']
**Result (2026-07-10): REJECTED — near miss, bar holds.** Full +0.0534R
(bar ≥ +0.06), 22-26 −0.000 (bar > 0). WR 51.4%, PF 1.168, n=243.
Mechanism directionally confirmed; terminal value is zero edge in the
tradeable era. Near-misses do not pass pre-registered bars, especially
under the contamination noted above.

[PROVENANCE fork 3755:3822 = 67 B verbatim - H3 VERDICT COMPLETION - completes Drive H3 (lines 49-61), which ends 'Result: _pending_']
**Result (2026-07-10): REJECTED.** Full +0.0372R, 22-26 −0.035R.

[PROVENANCE fork 4200:4341 = 141 B verbatim - BATCH-2 HEADER - absent from Drive entirely]
## BATCH 2 — Orthogonal Data (opened 2026-07-10, cap: 3)
Bars unchanged: (i) full-sample costs exp >= +0.06R, (ii) 2022-26 costs exp > 0.

[PROVENANCE fork 4341:4788 = 447 B verbatim - H4 ENTIRE ENTRY (funding-crowding veto, REJECTED mechanism-inverted) - absent from Drive entirely]
## H4 — Funding crowding veto
Skip longs at funding_pct > 85, shorts at < 15. Mechanism: breakouts into
crowded positioning fail more.
**Result (2026-07-10): REJECTED — mechanism inverted.** 52 setups vetoed;
full +0.0179R (below champion's +0.0206), 22-26 −0.079R (worse than
champion's −0.038). Crowding in crypto tends to PERSIST with trend, not
reverse against it. Orthogonal data confirmed orthogonal — and unhelpful
in this form.

[PROVENANCE fork 4788:4870 = 82 B verbatim - H5 PENDING STUB - repairs H5-FINAL's dangling 'supersedes the pending stub above' (Drive line 62)]
## H5 — OI expansion on ignition
Pending metrics fetcher. Prior after H4: LOW.

[PROVENANCE fork 4870:4952 = 82 B verbatim - H6 PENDING STUB - absent from Drive entirely]
## H6 — Event blackout
Pending user-sourced calendar CSV. Prior: LOW-MODERATE.

[PROVENANCE fork 4952:5298 = 346 B verbatim - ORIGINAL STANDING REFUSALS WITH RATIONALES (2026-07-10) - preserved ALONGSIDE the Batch-3 registration's batch-scope restatement; neither supersedes the other (AMEND-SS5-1)]
## Standing refusals (recorded so they cannot be re-litigated ad hoc):
- No ML scorer on a family that failed Bar A (charter: ML filters edges,
  it does not create them; filtering zero yields zero).
- No open-ended "final pushes" outside registered batches — the garden of
  forking paths is how zero-edge systems get published as profitable.

End of import: 9 blocks. This entry adds no new judgments; it restores
recorded ones. The canonical ledger now records all Batch-1 outcomes.
## 2026-07-18 - B3-3 DELIVERY: qss1_governance.md v1.0 + registers (M10)
qss1_governance.md v1.0 born 67484 B per AMEND-6.8/M1-BIRTH (body
62350 B = 10 signed drafts, 506 B markers stripped, + 5134 B delivery
block w/ in-file four-part P6 pass, ruling record, Owner signature).
Registers born: assumptions 1367 B, look 807 B, mistakes 1736 B
(seeds signed). SS5 Phase-A executed earlier this session (entry
above; ledger 7760 -> 12393 B). Delivery order followed AMEND-6.8:
5-7-8-6-9; this entry is step 6; Phase B swap (step 9) closes B3-3.

M10 MANIFEST (live-scanned 2026-07-18, bytes are the arbiter):
67484 qss1_governance.md | 12393 qss1_hypothesis_ledger.md (pre-this-
append) | 1367 qss1_assumptions_register.md | 807 qss1_look_register
.md | 1736 qss1_mistakes_register.md (pre-M-011) | 4636 qss1_charter
_v3_1.md | 3929 qss1_charter_amendment_v4.md | 8374 qss1_batch3_
registration.md | 3171 qss1_b3_amendment_01.md | 4454 qss1_b3_
amendment_02.md | 8174 qss1_b3_amendment_03.md.
v3_2_0_frozen/ (28 files): 10370 backtest_engine.py | 13787 data_
layer.py | 3001 event_filter.py | 12117 feature_engine.py | 3985
fetch_binance_vision.py | 6308 funding_features.py | 6580 momentum_
detector.py | 5742 oi_features.py | 4041 qss1_amendment_v2.md | 3171
qss1_b3_amendment_01.md | 4454 qss1_b3_amendment_02.md | 8374 qss1_
batch3_registration.md | 3929 qss1_charter_amendment_v4.md | 4636
qss1_charter_v3_1.md | 17063 qss1_handoff.md | 4292 qss1_hypothesis_
ledger.md | 4252 qss1_research_roadmap.md | 9603 setup_detector.py |
9695 test_backtest_engine.py | 5898 test_data_layer.py | 11158 test_
feature_engine.py | 8635 test_momentum_detector.py | 8415 test_setup
_detector.py | 912 test_setup_detector_helpers.py | 16804 test_
universe.py | 4638 test_v2_timeframes.py | 46008 trades_h5.csv |
21519 universe.py.
Expected divergences, not alarms: frozen universe.py 21519 and test_
universe.py 16804 are the Jul-10/11 revisions; live copies evolved
Jul-12. Non-canon at top level (6.1): qss1_handoff.md, qss1_research
_roadmap.md.

PLATFORM-LEVEL P6 SUMMARIES (SS4 storage law; chat-only passes
captured at delivery; summarized-from-chat, dates cited; this block
records what the red-team layer CAUGHT and what it cost)
P6-0 ledger completeness (2026-07-17/18) [lead finding]:
  stop-on-ambiguity + byte arithmetic exposed that canon recorded
  ZERO Batch-1 outcomes (condensation loss, M-005); skeleton's
  2-item import scope proven arithmetically incomplete; repaired by
  SS5 Phase-A 9-block provenance import (7760 -> 12393 B). Cost:
  one stopped gate. Catch mechanism: arithmetic, not memory.
P6-1 universe/adapter build (2026-07-15): leading findings only
  (full pass chat-resident, pre-storage-law; truncation disclosed) -
  stablecoin under-enumeration risk from memory-sourced exclusions
  (depeg wobble can pass compression on a symbol's own scale);
  control = name-only audit table, read fully; residual =
  unrecognized 2025-26 stables. Whitelist {JUP, SYRUP}
  memory-sourced. 15/15 tests passed from Drive; enumeration itself
  is not test-exercised.
P6-2 lifecycle SS1 (2026-07-16/17): drafter recommended INCUBATION;
  Owner overruled to TESTED; drafter re-examination confirmed the
  overrule as better law. RATIFY-2 v0.1 -> v0.2: category label
  replaced by written-rationale audit burden. Precedent kept on
  record: SS1 escalation grammar signed by drafter, indicted by
  drafter's own later arithmetic (G3) - self-correction worked, one
  gate late.
P6-3 SS2 wires: RT-1..RT-6 in-doc (G4); cited, not restated.
P6-4 delivery-session residues (2026-07-18): registration-error
  lock-in accepted (kill, don't repair); Owner-binding clauses
  enforceable by visibility only; bus-factor 1 = OPEN-SS6-1;
  stand-down 21d UNDERIVED; register seeds authored from session
  record, Owner body-read = divergence check; F1-F4 raised and
  adopted at assembly gate (M-010).
P6-5 whole-document pass: D4, in-file (cited).
P6-6 frozen-archive provenance - RESOLVED at entry: mtimes show
  three write clusters (07-11 16:26 code-freeze copy, all code/test/
  csv bytes matching Jul-10 live; 07-12 12:37 +amendment_v2; 07-14
  23:42 +8-doc snapshot). Additive immutability breach, pre-law ->
  M-011. Corroboration greps 0/0: the 07-14 ledger snapshot (4292 B)
  ALREADY lacked Batch-1 verdicts -> condensation window narrowed to
  07-10..07-14; the fork remains SOLE SOURCE for the imported
  verdict text, as its provenance labels state.
Gate-integrity note: this session a latitude delegation was declined
  per 0.5 and converted to explicit signed rulings; a one-character
  ruling ambiguity (R-SS6-2 "A") held the gate until resolved. The
  system's value is what it does under fatigue; both events are the
  evidence.
Scope boundary: pre-B3 passes coarsely seeded only; drafter and
  summarizer are the same mind - single-red-teamer limitation
  stands; Owner review is the second reader.

B3-3 status: DELIVERED. Next per registration order: A3-3 mechanical
spike rule (unblocks B3-1 full run); B3-2 phase-1; journal build
queued as infra (6.7). Phase B swap is the final act of this batch.

---
**FORWARD POINTER — appended 2026-07-27 by Owner ruling.**
This section is the authoritative delivery record for every delivery dated
BEFORE 2026-07-27. For any delivery dated 2026-07-27 or later, see
`qss1_delivery_ledger.md` (born 2026-07-27, 8493 B / 277b1f21ddd0b6ca),
which is authoritative from that date forward.

Neither file supersedes the other; the boundary is the date. This pointer is
a plain-text append INSIDE this section rather than a new "## " heading, so
that the delivery record remains a single section and this file remains
append-only.

### B3-1 — VERDICT 2026-07-29
v3.2.0 (compression momentum + OI-expansion veto) and v3.1 (compression
momentum): **RETIRED**. Citation: qss1_b31_verdict.md (25695 B /
dce1f5b246ce0905112487c0f2f43359be647ab4ede7c99ea342f66008a1333b).
Verdict: **UNDERPOWERED-POSITIVE**. Pooled expectancy after costs
+0.03130 R on 356 filled trades, inside the registered ambiguity zone
(+0.03-0.05 R) -> logged verdict, NOT a re-run. Criterion (i) FAIL
(+0.03130 < +0.05). Criterion (ii) PASS, vacuously (t=0.53). Criterion
(iii) FAIL (4 of 8 symbols positive = 50.0 pct vs 60 pct threshold).
Not distinguishable from zero: t=0.75 naive, t~0.51 cluster-adjusted,
95 pct cluster CI [-0.04784, +0.09758].
RETIREMENT is an Owner decision on deployability (Sharpe 0.351,
maxDD/totalR 1.78, bootstrap total-R [-19.12, +35.23] R, 36.7 pct of
total return from 1.4 pct of trades on one symbol), explicitly NOT a
finding that the strategy has no edge. The OI veto was NOT tested and
found empty; it was untestable at this sample size (effective N 24.1 per
side at the decile extremes).
v3_2_0_frozen/ remains immutable; verified sha256sum -c 7/7 OK.
Time-stop structural lead (avg_win 0.7152 R against a structure target,
43.3 pct of exits at the 40h stop) is QUEUED as a NEW hypothesis
requiring its own pre-registration on untouched data. It is not carried
into any existing registration.

### H-B31-S — SHORT-SIDE ASYMMETRY (candidate, NOT actionable) 2026-08-01
Observed in B3-1's perp re-run: long 207 trades mean -0.00423 R;
short 149 trades mean +0.08066 R. The entire measured edge sits in
shorts.
**UNDERPOWERED AND BANNED FROM RESCUING BATCH 3.** Shorts do not reach
their own MDE (+0.08066 vs 0.1805 required, t=+1.25). The long-short
difference is +0.08489, SE 0.08451, t=1.00 - indistinguishable. The
window 2021-12..2026-06 contains the 2022 bear market, so a short-only
edge is what a regime artifact looks like.
Acting on this inside Batch 3 would be selecting a sub-population after
seeing its returns - the same trap refused for the D-F decile band
under A7-6. It may NOT be used to revive v3.1 or v3.2.0, which are
RETIRED per qss1_b31_verdict.md V-11.
DISPOSITION: logged as a candidate hypothesis for a future batch with
its own pre-registration, its own Power Gate arithmetic, and data this
one has not burnt. The 2021-2026 window is burnt for directional
designs.

### F9 FUNDING POSITIONING-EXTREME — CLOSED-NEGATIVE 2026-08-01
Hypothesis: extreme perp funding marks a positioning extreme; fade the
crowd (negative funding -> long, positive -> short). Class: POSITIONING
EXTREME, explicitly NOT forced-counterparty (funding is a cost, not a
compulsion: even at -0.20 pct/8h a short bleeds 4.2 pct/week, ~1.2 weeks
to equal a single 5 pct adverse move).
Census: 86 symbols, 59,352 symbol-days, 716 dates, IS 2021-12-01..
2023-12-31, drift-adjusted by cross-sectional median, horizons 1/3/7/14d.
FAILS ALL FOUR PRE-DECLARED CRITERIA:
 1 SEVERITY GRADIENT: the NEUTRAL bucket (p20-80, +1.109 pct at d7) beats
   the extreme bucket (p<1, +0.989 pct). p5-20 (+1.201 pct) beats both.
   No gradient.
 2 SYMMETRY: fails. Excess over neutral at d7 -- p<1 LONG -0.120 pct,
   p>99 SHORT -1.916 pct. The fade loses in BOTH directions.
 3 CLUSTERED t: p<1 d7 t=1.24 (naive 3.5); p>99 d7 t=-1.54 (naive -7.8).
   LARGEST clustered t in the table is 3.31, in the NEUTRAL bucket --
   the artifact signature. Design inflation 2.85x (B3-1 was 3.01x).
 4 LEFT TAIL: p<1 d7 p5 = -13.21 pct, worst -59.31 pct. p>99 d7 p5 =
   -24.25 pct, worst -189.81 pct. A -190 pct 7-day short ends a single-
   position account at any leverage. Liquidity split: the effect appears
   ONLY in the mid tercile (+2.240 pct) vs thin (+0.504) and liquid
   (+0.221); thin tercile median liquidity $0.0M = dead coins.
POWER GATE: MDE +2.2426 pct on n_eff=246 vs a +0.9890 pct effect. Not
detectable. At 10-15 trades/month over 27 OOS months, MDE 1.75-2.14 pct.
Unbuildable even if the effect were real.
RETIRED. OOS window 2024-03-31..2026-06-30 was NEVER READ.

### H-F9-M — FUNDING MOMENTUM (candidate, NOT actionable) 2026-08-01
Observed in the same census: excess return over neutral rises MONOTONELY
with funding -- p<1 -0.120 pct, neutral 0.000, p80-95 +0.859, p95-99
+1.388, p>99 +1.916 (d7). High funding predicts HIGHER forward returns:
the crowd was right, and the reversion hypothesis is inverted.
**BANNED FROM RESCUING F9.** Funding rises BECAUSE price rose, so this is
almost certainly a lagged momentum proxy -- i.e. F1/F4, no forced
counterparty, already retired. Acting on it would be selecting a
direction after seeing which one paid (the D-F decile trap, third
occurrence). Logged only; requires its own pre-registration and data
this census has not burnt.

### F9 FUNDING POSITIONING-EXTREME — CLOSED-NEGATIVE 2026-08-01
Hypothesis: extreme perp funding marks a positioning extreme; fade the
crowd. Class: POSITIONING EXTREME, explicitly NOT forced-counterparty
(funding is a cost, not a compulsion; even at -0.20 pct/8h a short bleeds
4.2 pct/week, ~1.2 weeks to equal one 5 pct adverse move).
Census: 86 symbols, 59,352 symbol-days, 716 dates, IS 2021-12-01..
2023-12-31, drift-adjusted by cross-sectional median, horizons 1/3/7/14d.
FAILS ALL FOUR PRE-DECLARED CRITERIA:
 1 SEVERITY GRADIENT: the NEUTRAL bucket (p20-80, +1.109 pct at d7) beats
   the extreme bucket (p<1, +0.989 pct); p5-20 (+1.201 pct) beats both.
 2 SYMMETRY: excess over neutral at d7 -- p<1 LONG -0.120 pct, p>99 SHORT
   -1.916 pct. The fade LOSES in both directions.
 3 CLUSTERED t: p<1 d7 t=1.24 (naive 3.5); p>99 d7 t=-1.54 (naive -7.8).
   The LARGEST clustered t in the table is 3.31, in the NEUTRAL bucket --
   the artifact signature. Design inflation 2.85x.
 4 LEFT TAIL: p<1 d7 p5 -13.21 pct worst -59.31 pct; p>99 d7 p5 -24.25 pct
   worst -189.81 pct. Liquidity split: the effect appears ONLY in the mid
   tercile (+2.240 pct) vs thin (+0.504) and liquid (+0.221); thin tercile
   median liquidity $0.0M = dead coins.
POWER GATE: MDE +2.2426 pct on n_eff 246 vs a +0.9890 pct effect. Not
detectable. RETIRED. OOS 2024-03-31..2026-06-30 NEVER READ.

### H-F9-M — FUNDING MOMENTUM (candidate, NOT actionable) 2026-08-01
Excess return over neutral rises MONOTONELY with funding: p<1 -0.120,
neutral 0.000, p80-95 +0.859, p95-99 +1.388, p>99 +1.916 (d7). High
funding predicts HIGHER forward returns; the reversion hypothesis is
inverted. This is the ONLY monotone severity gradient observed in eight
families. BANNED FROM RESCUING F9: funding rises BECAUSE price rose, so
this is likely a lagged momentum proxy (F1/F4, retired). Logged; requires
its own pre-registration on data this census has not burnt.

### F10 STATISTICAL EXHAUSTION — CLOSED-NEGATIVE (DETECTABLE) 2026-08-01
Hypothesis: fade 2-4 SD intraday exhaustion with a >3x volume spike;
TP +0.955 pct maker, SL -2.148 pct taker, R:R 0.445, maker limit entry.
Probe: 8 symbols (incl. BTCUSDT/ETHUSDT, Owner ruling pending), 5m bars,
IS window, 88,162 triggers, 65,400 filled under the Owner's pessimistic
fill model (entry and TP require a bar CLOSE beyond the level; SL fills
on intrabar touch; SL checked before TP).
RESULT: DETECTABLY NEGATIVE. k=3.0 expectancy -0.2314 R against MDE
+0.0839 R on n_eff 555 -- 2.8x the MDE. FIRST family in the programme
closed with statistical support rather than for want of it.
 1 SEVERITY GRADIENT INVERTED: k=4.0 worst on both sides (45.5/36.8 pct
   win, -0.3258/-0.4302 R).
 2 BREAKEVEN 69.2 pct required; observed 36.8-53.6 pct. Best symbol
   LTCUSDT 53.6 pct, 15.6 points short. A DRIFTLESS RANDOM entry on these
   barriers yields 69.2 pct; the fade underperforms a coin flip by ~19pp.
 4 PER-SYMBOL: all 8 negative, -0.156 to -0.330 R.
 5 SYMMETRY: both sides fail, both degrade at high k.
DISCLOSED LIMITATION: the fill model is pessimistic on BOTH sides. A live
limit fills on TOUCH; this model required a bar CLOSE beyond the level,
including for the TP, so wins are undercounted by an unmeasured amount.
-0.2314 R and ~50 pct are FLOORS. Unaffected: the severity inversion
(uniform across k), per-symbol uniformity, and the no-fill rate.
GENERALISABLE: 22,762 of 88,162 triggers (25.8 pct) NEVER FILLED. A
resting limit at the trigger price fills only when the move continues
against you, so immediate bouncers are systematically excluded. ANY FADE
EXECUTED WITH RESTING MAKER ORDERS SELECTS AGAINST ITSELF. Constrains
every future design using resting orders.
NOT KILLED BY THIS: that some mechanic can produce a high win rate at
sub-1.0 R:R. F10 tested the R:R profile paired with a mean-reversion
trigger; the channel that motivated it published a SCALP LONG in an
uptrend, and its actual entry mechanic remains unknown and untested.

### F11 FUNDING-SETTLEMENT FLOW — CLOSED-NEGATIVE 2026-08-01
Mechanism (assistant-originated): funding settles at 00/08/16 UTC
(MEASURED from the archive, not assumed). Holders of the paying side
face a known contractual cost at a known instant; some flatten before
and reopen after. Prediction: pre-settlement pressure against the paying
side, post-settlement reversal, BOTH scaling with |funding|.
Design: PLACEBO baseline at 04/12/20 UTC -- the same measurement where no
settlement occurs. This replaced the distributional adjustment that
caused M-031 and it worked exactly as intended.
Probe: 6 symbols (ADA, AVAX, DOGE, LINK, LTC, MATIC; BTC and ETH lacked
a funding cache), 20,133 events -- 6,450 settlement, 13,683 placebo --
IS window, cached data only, under one minute, zero acquisition.
CRITERION 1 PARTIALLY PASSES. Settlement-minus-placebo gap, sign-
corrected, in percent: T-60..T-30 -0.0090, T-30..T-10 -0.0039, T-10..T
-0.0041, T..T+10 +0.0072, T+10..T+30 -0.0039, T+30..T+60 -0.0086. All
three PRE windows negative and the immediate POST window positive: 4 of
6 match the prediction. The flow may genuinely exist.
CRITERION 3 KILLS IT. Largest gap 0.0090 pct against a maker round trip
of 0.0400 pct = 0.22x the cheapest possible execution cost. The largest
raw settlement cell (-0.0185 pct) is also below maker cost.
ECONOMIC KILL, computable WITHOUT ANY PROBE: measured |funding| on this
universe is p50 1.00 bp, p90 1.58 bp, p99 4.77 bp per 8h -- pinned at the
Binance 0.01 pct baseline across most of the distribution. Dodging costs
4.00 bp (maker both legs) to 10.00 bp (taker both legs). The fee avoided
is SMALLER than the cost of avoiding it at every level up to the 99th
percentile. The mechanism has no economic precondition here.
RETIRED. Would become live only on a universe where funding routinely
exceeds ~5 bp per settlement -- a different universe, not a different
rule. OOS 2024-03-31..2026-06-30 NEVER READ.
NOTE: the severity gradient (criterion 2) was never computed. The probe
crashed at section 5/6 on a pd.qcut label bug before persisting its
events, and the closure does not depend on it -- criterion 3 and the
economic precondition are each independently decisive.

### H-F11-S — STALE FUNDING (killed on inspection, never coded) 2026-08-01
Proposed: the settling funding rate is computed from a premium index
averaged over the preceding interval, so it is backward-looking and
mis-prices current positioning; trade the divergence. KILLED WITHOUT A
PROBE by F11's own measurement: funding on this universe is ~1 bp, so a
mispricing OF a 1 bp quantity is sub-basis-point and cannot clear any
execution cost. Recorded as an idea correctly killed by arithmetic
rather than by a batch.
