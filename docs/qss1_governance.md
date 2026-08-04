
# 0. Purpose, Scope, Precedence, Amendment, Roles

## 0.1 Purpose
qss1_governance.md is the operating law of the QSS-1 platform: it
implements Charter v4.0 (P1-P8) as enforceable mechanics - lifecycle
states (section 1), retirement tripwires (2), the design-assumptions
register (3), red-team and ledger accounting (4), ledger reconciliation
(5), document control (6). The charter states principles; this document
states procedures. Where a procedure cannot be traced to a principle,
the procedure is suspect, not the principle.

## 0.2 Scope
Governs: every strategy on the platform (currently v3.2.0, plus the
retired v1/v2 families as records), all canonical files under
MyDrive/qss1/, the registers, and every lifecycle decision from
hypothesis to retirement. Does not govern: the byte content of frozen
archives (v3_2_0_frozen/ is subject to retirement, never to edit),
exchange/broker terms, anything off-platform. Working copies (/content,
b3_drafts/) are outside canon rules by design (M2 exemption stands).

## 0.3 Precedence - R-SS0-1 [OWNER RULING REQUIRED]
Stack, highest first; lower yields wherever they conflict:
  1. Charter v4.0 (P1-P8) and its ratified charter amendments.
  2. The signed registration of a RUNNING batch, for that batch only:
     bars, caps, parameters, kill criteria are immutable mid-flight -
     by anyone, for any reason, including the Owner (see 0.4d).
  3. This governance document, as amended.
  4. Signed section drafts and ratified gate rulings not yet assembled.
  5. Hypothesis ledger and registers: canonical RECORD, not law - but
     where record and memory disagree, the record wins (M8).
  6. Handoffs, chat, working copies: navigation aids, zero authority
     (standing law: registration > handoff).
Alternative considered: governance amendments apply immediately to
running batches. REJECTED - mid-flight rule changes are the garden of
forking paths wearing a governance costume; a batch runs under the law
it registered under. Prospective application only.
Conflict handling: material conflicts are resolved at a gate and
recorded where the resolution binds (RT-5 pattern: state-changing ->
ledger; routine -> wire log).

## 0.4 Amendment procedure - R-SS0-2 [OWNER RULING REQUIRED]
(a) Signed text is never edited. Amendment is BY CITATION: quote the
    exact wording modified, state the replacement, sign at a gate
    (precedent: RT-1/RT-2, AMEND-SS5-1).
(b) Every amendment requires: argued-against red-team (P6; four-part
    form for artifact-level changes), Owner signature, append-only
    byte-verified record (M1-M11).
(c) The charter is amendable only by a charter amendment document,
    never from inside this file.
(d) Running-batch registrations are unamendable (0.3 item 2).
    Amendment power over bars, caps, and registered parameters is
    prospective only: it binds the NEXT registration, never the
    current one. The sole mid-flight discretion on the platform is
    the RATIFY-2 emergency stop, and it is retirement-only.
(e) Frozen strategy configs are not amendable at all; their only
    lifecycle transition is retirement.

## 0.5 Roles - R-SS0-3 [OWNER RULING REQUIRED]
STRATEGY OWNER (Talha; the platform has exactly one):
- Sole signature authority: nothing becomes law and no verdict is
  final without Owner signature at a gate.
- Sole executor: every canon write is run by the Owner (M9); every
  verification output is pasted by the Owner (M3).
- Ruling authority at every gate; pivot decisions; RATIFY-2 emergency
  stop under its signed terms.
- Bound, not just empowered: append-only binds the Owner; the Owner
  cannot un-retire, cannot waive a live bar, cannot keep a strategy
  the wires have retired, cannot edit signed text. This document
  exists to bind the Owner's weakest future moment, and says so here
  on purpose.
- Duties: run the registered eval cell at the C4 cadence (14d floor);
  contemporaneous rationale entries for any discretionary act.
- Absence never suspends tripwires: if the Owner is unavailable,
  wires execute as registered; WATCH capital policy (C3-B) is the
  unattended default. No unattended go-live, ever.
ASSISTANT (Claude instances; stateless, interchangeable):
- Drafts, computes, extracts mechanically, red-teams every proposal
  including its own (P6 has no off state).
- Never executes canon writes, never self-ratifies, never counts as
  a second signature. Assistant reassurance is not validation -
  founding lesson of the platform, on record since v1.
Enforcement honesty (disclosed limit): a sole-operator platform
cannot force its Owner to run anything. The 14d floor is enforced
only by the wire log making every gap visible as a dated hole. That
is the whole mechanism; it is disclosed rather than dressed up.

Gate: rulings R-SS0-1 (precedence), R-SS0-2 (amendment), R-SS0-3
(roles), then Owner signature.
SS1 LIFECYCLE STATE MACHINE (P8)
Status: FILLED v0.2 - awaiting sign-off. Both RATIFY items ruled
by Owner 2026-07-16 and folded in; no open proposals remain.
Delta from v0.1: RATIFY-2 adopted as v0.2 text verbatim;
RATIFY-1 ruled TESTED -> SS1.6 rewritten, TESTED exit and
INCUBATION entry criteria amended, transition edge 5 updated,
SS1.5 converted to a ratification record. NOTE: SS0 fill now
owes a Strategy Owner role definition (forward-referenced by
RATIFIED-2).

SS1.1 STATES (charter P8, verbatim chain)
IDEA -> REGISTERED -> TESTED -> INCUBATION (paper/micro) ->
DEPLOYED-FROZEN -> WATCH -> RETIRED

SS1.2 HARD RULES (restated)
- WATCH entry by tripwire only, never discretion.
- RETIRED is terminal; revival = a new registration at IDEA.
- Every transition, including automatic ones, gets a same-session
  byte-verified ledger entry.
- No state permits changes to a frozen strategy; a changed
  strategy is a new strategy, born at IDEA.
- No state may be skipped except the enumerated fail-fast edges,
  and every fail-fast edge terminates in RETIRED. There is no
  fail-fast toward capital.

SS1.3 STATE DEFINITIONS

STATE: IDEA
Definition: a candidate edge family or strategy concept, prior
  to registration; exists only as a logged proposal.
Entry: conception. Birth state; no criteria.
Exit: P5 feasibility gate PASS -> REGISTERED; FAIL -> RETIRED.
Allowed: P5 items (i)-(v): frequency derivation, power math,
  cost estimate, time-to-verdict, DESIGN of the fastest
  falsifying experiment. Priors and already-logged results only.
Forbidden: building before the gate (P5 verbatim: charter
  violation); any new performance-bearing data look. The kill
  experiment is designed here, executed under REGISTERED.
Artifacts: feasibility review (i)-(v) + ledger entry (pass or
  gate-kill; kills are logged per P5).

STATE: REGISTERED
Definition: rules, parameters, kill/pass bars signed before the
  data they govern is inspected. Registration text is law for
  the work (registration > handoff).
Entry: P5 pass + recorded P6 pass + Owner signature + ledger.
Exit: registered experiments complete, bars applied as written
  -> TESTED; a registered kill condition fires -> RETIRED.
Allowed: build code + tests per registration; execute registered
  experiments; amendments by the logged A-pattern (registered
  and signed BEFORE the analysis they affect).
Forbidden: threshold sweeps; parameter changes outside
  amendments; opening any metric the registration has not gated
  open; moving a bar after seeing a result (H2 precedent:
  +0.0534 vs +0.06 held).
Artifacts: registration (frozen at signature) + amendment log +
  green test suite + P7 look entries.

STATE: TESTED
Definition: verdict reached against registered bars, ACCEPTED or
  REJECTED. A holding state, not a destination. An accepted
  strategy may hold here indefinitely; holding accrues nothing
  toward promotion - no clock runs outside INCUBATION.
Entry: registered experiments complete; verdict ledger entry
  written and byte-verified same session (verdict law).
Exit: ACCEPTED -> INCUBATION only through the GO-LIVE GATE:
  frozen archive byte-verified + SS2 tripwires finalized and
  signed + journal apparatus live and verified logging + entry
  ledger entry + Owner sign-off. REJECTED -> RETIRED.
Allowed: pre-registered robustness verification only (v3.2.0
  precedent: criteria written before the run); freeze procedure
  (code + tests + trades + docs snapshot). Observation
  infrastructure (journal module) may be built in parallel as
  non-batch infra; infra build is not a strategy-state activity.
Forbidden: post-hoc filter shopping on a passing result (the 60%
  WR arithmetic warning stands); re-running to flip a verdict;
  "improvements" - an improved strategy is a NEW strategy.
Artifacts: verdict entry with n and SE; frozen archive if
  accepted (v3_2_0_frozen pattern).

STATE: INCUBATION (paper/micro)
Definition: accepted, frozen strategy under FORWARD observation
  at zero or micro capital. Per H5-FINAL: forward incubation is
  the binding test. This state exists only where observation is
  actually occurring.
Entry: from TESTED through the go-live gate (see TESTED exit).
  INCUBATION entry = journal go-live; the incubation era for
  every SS2 wire window (e.g. T2 shadow+real pairs) begins at
  this ledger-entry timestamp. No dead zone, no retroactive era.
Exit: promotion to DEPLOYED-FROZEN only when ALL hold: wires
  armed and evaluating at registered cadence + registered
  minimum journal sample reached + no wire currently tripped +
  pre-registered promotion criteria met + Owner sign-off.
  Tripwire exits: -> WATCH, or -> RETIRED for halt-class wires
  (mapping finalized in SS2).
Allowed: signal + shadow-veto journal logging at generation
  time; wire evaluation at registered cadence. Forward journal
  metrics named in SS2 are open at that cadence - observing them
  is this state's purpose. Backtest-side looks remain P7-gated.
Forbidden: any parameter change; retroactive journal edits (the
  journal is append-only, same law as the ledger).
Artifacts: go-live entry; journal files at registered location;
  wire evaluation log; promotion registration on exit.

STATE: DEPLOYED-FROZEN
Definition: live capital, parameters immutable. Sizing and
  allocation belong to the portfolio layer, never the strategy
  (frozen-strategies / adaptive-portfolio separation).
Entry: promotion from INCUBATION only. No fast track exists.
Exit: -> WATCH by tripwire only; Owner emergency stop
  (SS1.5 RATIFIED-2) -> RETIRED.
Allowed: execution; portfolio-layer sizing; wire evaluation.
Forbidden: retuning of any kind. Discretionary WATCH entry is
  banned - concern without a tripped wire is handled by
  proposing a NEW wire via amendment, never ad-hoc demotion.
Artifacts: deployment ledger entry; ongoing wire log.

STATE: WATCH
Definition: probation. Entered by tripwire only, never
  discretion (charter verbatim). Review windows per SS2.
Entry: any SS2 wire mapped to WATCH, from INCUBATION or
  DEPLOYED-FROZEN. Automatic; ledger entry cites the wire and
  its measured value.
Exit: recovery - flagged metric back inside its bar for one full
  review window -> return to the state it came from (implied by
  the registered "two consecutive windows" escalation: a cleared
  first window must lead somewhere other than RETIRED).
  Escalation - two consecutive tripped windows -> RETIRED.
  Window length is an SS2 open item.
Allowed: evaluation only. Capital policy during WATCH is a
  portfolio-layer rule, set in SS2.
Forbidden: ANY parameter change - temptation peaks exactly here;
  "fixing" a watched strategy = a new IDEA.
Artifacts: entry, each window evaluation, and exit, all ledgered.

STATE: RETIRED
Definition: terminal. Leaving RETIRED is impossible; a revived
  idea is a new registration (charter verbatim).
Entry: gate-kill (IDEA), registered kill (REGISTERED), rejection
  (TESTED), halt wire (INCUBATION), WATCH escalation, or Owner
  emergency stop from any state (SS1.5 RATIFIED-2).
Exit: NONE.
Allowed: post-mortem analysis, logged as P7 looks; failure-
  library curation (P7: first-class research asset). Code stays
  in place, flagged (setup_detector.py precedent).
Forbidden: silent resurrection (handoff mistakes list binding);
  deletion of code or records.
Artifacts: retirement entry with cause + terminal marker.

SS1.4 TRANSITION TABLE
Edge / trigger type / authorization. Every row: mandatory
same-session byte-verified ledger entry.
1. IDEA -> REGISTERED / gate / P5 + P6 + signature.
2. IDEA -> RETIRED / gate / P5 fail, automatic once scored.
3. REGISTERED -> TESTED / registered criterion / bars as
   written, no discretion.
4. REGISTERED -> RETIRED / registered kill / automatic.
5. TESTED -> INCUBATION / gate / GO-LIVE GATE: freeze verified +
   SS2 wires finalized + journal live-verified + signature.
6. TESTED -> RETIRED / registered criterion / REJECTED verdict.
7. INCUBATION -> DEPLOYED-FROZEN / gate / promotion criteria +
   signature.
8. INCUBATION -> WATCH / tripwire / automatic.
9. INCUBATION -> RETIRED / tripwire, halt class / automatic.
10. DEPLOYED-FROZEN -> WATCH / tripwire / automatic.
11. WATCH -> prior state / registered criterion / recovery rule.
12. WATCH -> RETIRED / registered criterion / escalation rule.
13. ANY -> RETIRED / Owner emergency stop / contemporaneous
    reasoned entry per RATIFIED-2 text.
Fail-fast edges: 2, 4, 6, 9, 13. All terminate in RETIRED.

SS1.5 RATIFICATION RECORD (both items ruled by Owner 2026-07-16)
RATIFIED-1: v3.2.0 current state = TESTED. Full ruling,
  rationale, and provenance: SS1.6.
RATIFIED-2 (v0.2, adopted verbatim): Owner emergency stop.
  The Strategy Owner (role defined in SS0; currently Talha) may
  permanently retire any strategy from any state at any time.
  Execution requires a contemporaneous written rationale in a
  same-session, byte-verified ledger entry; retirement is
  irreversible (RETIRED is terminal). The entry must record the
  strategy's wire status at execution; if no registered wire is
  tripped, it must state explicitly: "Discretionary retirement -
  registered process would have retained this strategy."
  Expected grounds include capital preservation and operational
  risk; grounds are not exhaustive - the written rationale, not
  a category label, carries the audit burden. This authority is
  retirement-only: it cannot promote, modify, advance a strategy
  past any registered gate, or substitute for any registered
  step. Any successor registration reviving a retired idea must
  cite the retirement entry.
Grounded interpretations noted for the record (no ratification
  needed): WATCH is reachable from INCUBATION; WATCH has a
  recovery exit; the oscillation guard (N WATCH entries within M
  windows escalates regardless of consecutiveness) remains an
  SS2 open item.

SS1.6 RULED DECISION: v3.2.0 CURRENT STATE = TESTED
Ruling (Owner, 2026-07-16): v3.2.0 is in TESTED - verdict
2026-07-10, freeze completed within TESTED and byte-verified
2026-07-11. It has NOT entered INCUBATION. Entry occurs only
through the go-live gate, which requires SS2 finalization and a
live, verified journal - neither exists yet.
Consequences: no promotion clock is running; the incubation era
for all wire windows begins at the future go-live timestamp;
capital remains unreachable (DEPLOYED entry is from INCUBATION
only, no fast track).
Rationale (drafted by assistant, adopted by Owner at signature):
(i) Entry-criteria consistency: INCUBATION entry requires
  finalized wires and a functioning journal; neither existed on
  2026-07-10 or exists today. A machine born with its flagship
  strategy in a state it could not validly have entered is
  defective at birth.
(ii) Definitional honesty: INCUBATION is defined by forward
  observation; no observation apparatus exists, so nothing is
  being observed. TESTED - verdict reached, holding - describes
  reality exactly.
(iii) Epoch alignment: T2 is measured over incubation-era pairs;
  entry = go-live makes the state boundary and the data epoch
  coincide, eliminating a dead zone between nominal entry and
  first loggable pair.
(iv) The go-live gate is real added protection: the journal must
  be proven functioning BEFORE the state that presumes it, which
  the alternative (INCUBATION-since-freeze plus a promotion
  lock) never forced.
Record of reversal (honest-records standard): the assistant's
v0.1 recommendation was INCUBATION-since-freeze; the Owner
overruled. On re-examination two of the three original supports
failed: the handoff-precedence point over-weighted an outranked
informal document, and the claim that TESTED implies pre-freeze
activities remain open contradicted SS1.3's own TESTED
definition (freeze is a TESTED activity). The ruling is adopted
as better law, not deference.
Handoff conflict, recorded and closed: the master handoff
(2026-07-11) phrase "frozen, in incubation" is informal usage
predating this machine; the handoff's own precedence clause and
registration > handoff resolve the conflict in favor of this
signed section. Future sessions must NOT "correct" v3.2.0's
state to match that handoff sentence; this section governs.
H5-FINAL's "forward incubation is the binding test" is
consistent with this ruling: the binding test has not yet begun.

SS2 G4 - SECTION HEADER, RULINGS RECORD, RED-TEAM RESOLUTIONS
v0.1. Status: awaiting Owner signature on SS2-COMPLETE.
Reading order note: wires appear in gate order (G2: T1/T3/T4;
G3: T2) to preserve signed bytes; numerical order is cosmetic.

RULINGS RECORD (Owner, 2026-07-16/17) - governs all tags below:
C1=A (15-trade windows, 180d force-close) / C2=A (oscillation
guard; re-denominated per RT-1) / C3=B (WATCH: no new
positions, in-flight trades complete) / C4=approved (state
wires every run, test wires at closes; registered evaluation
cell) / C5=confirmed (T1 INC; T2 INC+DEP; T3 DEP; T4 INC+DEP)
/ C6=WATCH-first / C7=contract ADOPTED + T4 broadening ADOPTED
/ T2-R1=Package A / T2-R2=LOWN disclosure-only /
T2-R3=delegated-instantiation. Any "(ruling needed)",
"pinned", or "awaiting" phrasing surviving in extracted or
signed component text is historical; this record governs.

SECTION RED-TEAM RECORD (whole-SS2 pass) + OPERATIVE
RESOLUTIONS. RT-1/RT-2/RT-5 amend or clarify signed G2 lines;
Owner signature on SS2-COMPLETE ratifies them explicitly.

RT-1 GUARD CLOCK (amends G2 shared machinery, line "3 WATCH
entries within any trailing 6 windows"): two window clocks
exist (standing 15-trade blocks; WATCH windows re-anchored at
entry per G2), so "trailing 6 windows" is not unique.
OPERATIVE RESTATEMENT: oscillation guard = 3 WATCH entries
within the trailing 90 kept journal trades -> RETIRED,
regardless of wire of origin. Quantity unchanged (6 x 15);
unit made invariant. Derivation: trades are the only clock
both regimes share.

RT-2 CONCURRENT EPISODES (adds to G2 shared machinery):
WATCH is a single state; wires generate EPISODES within it.
(a) Per wire, at most one open episode; a wire with an open
episode generates no new entries against itself. (b) Distinct
wires may open parallel episodes; each runs its own verdict
clock; each opening is a guard-countable entry. (c) Exit to
prior state requires every open episode resolved to recovery.
(d) Any single RETIRE verdict retires the strategy.

RT-3 STRIKE DOUBLE-COUNT (disclosure, no change): a T2
episode ending in strike contributes 2 guard entries (trip +
strike) - intended severity weighting. Healthy-path
trip->strike->trip death probability ~0.3 pct per 2 yr
(disclosed approximation, correlation caveats as in G3).

RT-4 DERIVED CONSEQUENCE (no new rule): SS1 promotion
criterion "wires armed and evaluating" + T2 arming (60 setups
post go-live) => minimum incubation ~12 months at ~58
setups/yr. The promotion registration inherits this; waiving
it would require an SS1 amendment, not a promotion-side
choice.

RT-5 LEDGER VS WIRE LOG (clarifies G2 line "every wire
event... ledger entry"): routine evaluations with no state
change -> wire-evaluation log only (append-only, byte-counted
per C4). State changes, WATCH verdicts, structural events,
and arming events -> hypothesis ledger, same-session,
byte-verified. The ledger records decisions; the wire log
records observations.

RT-6 EXTRACTION PROVENANCE: T2 operative text = mechanical
extraction from DRAFT_gov_ss2_g3.md (markers: "T2 - MECHANISM
HEALTH" to "RULING SHEET"); C7 contract = mechanical
extraction from DRAFT_gov_ss2_g1.md (markers: "C7 JOURNAL
INTERFACE CONTRACT" to "RULING SHEET"). Zero retyping; the
extraction cell fails loudly on marker absence.

CONSOLIDATED REGISTERS (C8 delivery)
Underived numbers (stand as registered, recorded honestly):
T3 multiplier 1.25; T1 floor -0.25R; T2 floor +0.10R; T2
window 60. Derived in-document (derivations at cited gates):
15-trade window + 180d close (G1/C1); 90-trade guard (RT-1);
T1 WATCH-first machinery (G2); T2 verdict machinery + 0.00R
retire bar + n_v floors 8/5 (G3); T4 2-of-10 and single-row
triggers (G2). False-trigger summary at healthy anchors:
T1 first-look 4.3-8.5 pct, year-one family ~5-12 pct;
T2 14.7 pct/look, 15-38 pct/yr entry, ~2-5 pct/yr
false-RETIRE; T3 <5 pct lifetime by construction (short-path
caveat recorded, early guard assigned to promotion
registration); T4 ~1.6 pct per transient scenario. Guard
interplay per RT-3. All under the common-SD assumption; arm
SDs logged forward as the standing check.

ASSEMBLY RECIPE (operative at document delivery):
SS2 := cat of, in order:
  /content/DRAFT_gov_ss2_g4.md   (this file)
  /content/DRAFT_gov_ss2_g2.md   (signed 8054 B)
  /content/DRAFT_gov_ss2_t2.md   (extracted, byte-registered
                                  at G4 verify)
  /content/DRAFT_gov_ss2_c7.md   (extracted, byte-registered
                                  at G4 verify)
Inventory and G1/G3 worksheets remain derivation records,
excluded from assembly, retained as files.
Drive discipline: no Drive write occurs at this gate; SS5
Phase A remains the only authorized mid-batch append; SS2
completion enters the batch delivery ledger entry.
SS2 G2 - T1/T3/T4 FILL TEXT v0.1
Status: DRAFT awaiting sign-off. Incorporates G1 rulings
C1-C7 (Owner, 2026-07-17): C1=A, C2=A, C3=B, C4=approve,
C5=confirm, C6=WATCH-first, C7=approve+broadening. T2 at G3.
Latitude note: no ruled item altered. One derived rule flagged
[GROUNDED-1] below; G2 signature confirms it explicitly.

SHARED MACHINERY (applies to every wire in this section)
- Windows (C1-A): consecutive blocks of 15 kept journal trades;
  forced close at 180 days if underfilled (n at close recorded,
  LOW-N flag). WATCH review windows are anchored at the WATCH-
  entry evaluation, not at pre-existing block boundaries.
- [GROUNDED-1] Journal continuity through WATCH: C3-B suspends
  NEW capital, not logging. During WATCH the journal continues
  to log and paper-resolve every setup under identical simulate
  rules and paranoid costs (C7). Derivation: windows are trade-
  counted (C1-A); WATCH verdicts require windows to fill; C7
  logs at generation regardless of capital state. Without this
  rule WATCH is an unmeasurable zombie state - no data, no
  recovery, no escalation, forever. Grounded in four ruled
  items; flagged because it is load-bearing.
- Oscillation guard (C2-A): 3 WATCH entries within any trailing
  6 windows -> RETIRED, regardless of wire of origin or
  consecutiveness. Counted platform-wide per strategy.
- Every wire event (trip, window verdict, exit) = same-session
  byte-verified ledger entry citing wire, measured value,
  window n. SS1 law restated once here, binding on all wires.
- Evaluation (C4): state wires (T3, T4) checked every run of
  the registered evaluation cell (each journal-append session,
  14-day floor); test wires (T1, T2) evaluated only at window
  closes. Evaluation cell = deterministic pure function,
  journal file -> wire statuses, output appended to the wire
  log with input journal byte count.

T1 - INCUBATION EXPECTANCY HALT (test wire; INCUBATION only)
Metric: running mean of r_net over ALL kept journal trades
  since go-live (cumulative; "running expectancy" per
  registered wording). Paper trades - identical simulate rules.
Arming: n >= 15 kept trades. No evaluation before arming; the
  gap is uninsured by design - INCUBATION is zero-capital and
  RATIFIED-2 exists for the catastrophic-start case.
Schedule: first check at n=15, then at each window close.
Trip: running expectancy < -0.25R at a scheduled check ->
  WATCH (C6 ruling: WATCH-first, altering the registered
  direct-RETIRED draft; derivation recorded below).
Escalation: at the WATCH review-window close, running
  expectancy still < -0.25R -> RETIRED. Recovery: running
  expectancy >= -0.25R at that close -> return to INCUBATION.
  Metric stays cumulative in WATCH (registered wording; the
  window mean is logged alongside for the record).
False-trigger honesty (C8):
  Single-look at n=15: SE = 0.79/sqrt(15) ~ 0.204R ->
  false-trip 4.3 pct (anchor +0.10R) to 8.5 pct (+0.03R).
  The registered "~4 pct" was the optimistic single-look edge.
  Year-one family-wise (checks at n=15/30/45, union bound):
  ~5 pct (+0.10) to ~12 pct (+0.03); true rates lower since
  cumulative statistics correlate across looks.
  False-RETIRE under WATCH-first: second breach needs the
  cumulative mean held below -0.25R through 15 more trades;
  illustrative conditional arithmetic (typical first-breach
  depth ~ -0.32R -> recovery window mean threshold ~ -0.18R):
  joint false-RETIRE ~ 0.4 pct (+0.10) to ~ 1.3 pct (+0.03),
  versus 4-8 pct under the registered direct kill. This is
  what C6 purchased; approximation status stated.
Stickiness property (disclosed, judged a feature): a very deep
  first window (e.g. -0.60R) requires a genuinely positive
  recovery window to clear - consistent with asymmetric-loss
  rationale; a marginal breach (-0.30R) clears on ~ -0.20R.

T3 - DEPLOYED DRAWDOWN (state wire; DEPLOYED only)
Definitions (the SS1 recovery defect, owed fix): SS1's
  "metric back inside its bar" is incoherent for a running-max
  statistic - max drawdown can never re-enter its bar. The wire
  is therefore defined on CURRENT drawdown: cum_t = cumulative
  journal r_net from deployment entry (starts 0; deployed era
  only); HWM_t = max of cum up to t; DD_t = HWM_t - cum_t.
  DD_t falls as equity recovers toward the high-water mark, so
  recovery is well-defined. Rejected alternative: recovery only
  at a NEW equity high - creates a potentially years-long state
  that neither recovers nor escalates (zombie WATCH), and the
  added strictness has no derivation.
Bar: DD_t > 15.3R (= 1.25 x MC-DD95 12.24R; the 1.25
  multiplier is a registered draft, recorded UNDERIVED - its
  derivation would need the MC upper tail, a new computation).
Trip: any evaluation with DD_t > 15.3R -> WATCH immediately
  (state wires trip fast; verdicts run on schedule).
Window verdicts: judged on DD at review-window close.
  Close with DD <= 15.3R -> recovery, return to DEPLOYED.
  Two consecutive closes with DD > 15.3R -> RETIRED.
  Boundary-hovering across the bar is not an escape: each
  re-trip is a WATCH entry and C2-A retires 3 entries within 6
  windows.
Short-path caveat (recorded): 12.24R is the DD95 of a FULL
  282-trade MC path; on a short young deployed path the same
  15.3R is far into the tail, so the wire under-trips early -
  conservative against false WATCH, weaker as early capital
  protection. Resolution: an early-deployment guard is NOT
  added here (registration enumerates T1-T4; a fifth wire is
  amendment territory) - it is ASSIGNED to the promotion
  registration, which SS1 already requires before DEPLOYED
  entry and which can derive an early bound from incubation-
  era evidence instead of a guess made today. Until then,
  RATIFIED-2 covers the catastrophic-early case, honestly
  labeled as the discretionary act it would be.

T4 - STRUCTURAL INTEGRITY (state wire; INCUBATION + DEPLOYED;
broadened per C7 ruling)
Failure class guarded: silent strategy replacement. A dead OI
  feed does not stop trading - NaN-pass converts v3.2.0 into
  unfiltered compression momentum, blend expectancy
  (282 x 0.1063 + 84 x -0.2586)/366 ~ +0.02R vs the filtered
  pipeline's 0.78 x 0.1063 ~ +0.08R per setup: ~0.06R/setup
  silent degradation. Config drift replaces it with an
  untested sibling (the time_stop=24 default landmine).
Trigger A - OI feed: signal-bar oi_change = NaN on a journal
  row is a STRUCTURAL EVENT row (warning; no state change).
  2 or more structural-NaN events within the trailing 10
  setups -> WATCH.
  Derivation: logged forward OI coverage on majors is ~full,
  so expected forward NaN ~ 0 and even one is anomalous; the
  1-event tolerance absorbs a transient API blip without a
  false trip (at even a 2 pct transient rate, P(2+ of 10)
  ~ 1.6 pct). Expected harm before trip is bounded:
  <= 2 unfiltered setups x ~0.06R ~ 0.12R. Scope: forward
  journal only; historical NaN (pre-2020, PAXG) is out of
  scope by construction.
  Rejected alternative: a daily feed heartbeat. It violates
  the C7 law that wires be computable from journal fields
  alone, and buys nothing - between setups no capital is
  exposed, so harm begins only at the first unfiltered setup,
  which the journal itself witnesses. Blind spot disclosed:
  detection latency during a quiet spell is unbounded in
  calendar time, bounded at ~0.12R in expected harm.
Trigger B - config fingerprint (C7 broadening): ANY single row
  whose config hash mismatches the registered frozen config ->
  immediate WATCH + investigation entry. Asymmetry vs Trigger
  A is deliberate: a missing snapshot has innocent transient
  causes; a wrong config has none - it is direct evidence the
  running system is not the registered system.
Recovery: one full review window with zero structural events
  AND a ledgered root-cause note -> return to prior state.
  Escalation: two consecutive review windows containing
  structural events -> RETIRED (a permanently dead OI source
  is a dead edge mechanism - the registered intent of "source
  discontinued").
T2 - MECHANISM HEALTH (test wire; INCUBATION + DEPLOYED)
Metric: over the trailing 60 journal setups (kept + vetoed,
  Reading A pinned): sep = mean r_net(kept) - mean
  r_net(vetoed). Both arms model-resolved under identical
  simulate rules and paranoid costs per C7 - kept trades use
  journal-resolved r_net even when live, so live-fill quality
  cannot flatter separation (fill-model symmetry by law).
  Trailing 60 may span the promotion boundary; homogeneous by
  identical cost resolution; disclosed.
Arming: first close at which 60 setups exist post go-live
  (~12 months). T2 is silent before arming; T1 owns the
  incubation-expectancy risk meanwhile.
Evaluation: at review-window closes only (C4 test wire).
  Verdict valid iff n_v >= 8 of trailing 60; else T2-LOWN is
  logged (n_k, n_v, keep rate; no verdict). LOWN is
  DISCLOSURE-ONLY [T2-R2]: every harmful path to veto silence
  is already a T4 trigger - NaN-pass (T4-A), config drift
  (T4-B). OI present + veto genuinely idle = no low-OI setups
  occurring = filter vacuously satisfied, NOT degradation; the
  -0.2586R pool exists only when low-OI setups occur and are
  taken, which requires a T4-class failure. A trigger here
  would false-alarm on benign OI regimes.
Trip: valid verdict with sep < +0.10R -> WATCH (registered
  threshold and window untouched). Ledger entry: sep, n_k,
  n_v, SE, arm SDs.
WATCH: two review windows; journal continuity per GROUNDED-1;
  capital per C3-B. Single verdict at second close, computed
  on since-entry setups only; trichotomy above; n_v_since >= 5
  else extend (max 3 windows, then LOW-N verdict).
False-trigger honesty (C8): healthy - 14.7 pct/look, 15-38
  pct/yr WATCH entry, ~2-5 pct/yr false-RETIRE; dead - median
  retirement 12-18 months; all under the common-SD assumption,
  arm SDs logged forward as the check.
SS1 relation [T2-R3]: escalation here is one since-entry
  verdict after two windows, not two trailing-60 breaches.
  Treated as an SS1-delegated instantiation ("window length is
  an SS2 open item" + G2 per-wire precedent), satisfying
  SS1's intent - sustained fresh-evidence breach - while
  departing its letter. Alternative: formal SS1 edit line.
C7 JOURNAL INTERFACE CONTRACT (spec here; build = non-batch
infra, currently UNREGISTERED - see horizon note)
Per-setup fields: setup_id; signal bar-close timestamp (UTC);
logging timestamp (audit law: logging ts >= bar-close ts, the
mechanical no-lookahead check); symbol; direction; kept or
vetoed; oi_change value or NaN flag; veto reason; entry/SL/TP
levels; resolved r_net for real AND shadow trades under
identical simulate rules and paranoid costs; config fingerprint
per row = hash of the exact frozen config (exit_variant A,
time_stop_bars 10) active at signal generation.
File law: append-only, byte-verified per write - ledger rules
apply verbatim. Every SS2 wire must be computable from these
fields alone.
PROPOSED BROADENING (ruling needed): T4 becomes the STRUCTURAL
INTEGRITY wire - (a) OI-feed death (mechanical rule at G2),
(b) config-fingerprint mismatch on any row -> immediate WATCH
+ investigation entry. Same failure class: silent strategy
replacement (a dead OI feed converts v3.2.0 to its unfiltered
~+0.02R cousin; a drifted config - e.g. the time_stop=24
default landmine - replaces it with an untested sibling).
HORIZON NOTE for SS6: journal build must be registered as the
next infra item after B3-3; SS3 entry 2's month-3 checkpoint
cannot fire without it, and no go-live gate is evaluable.
SS3 DESIGN-ASSUMPTIONS REGISTER (P4) - FILL v0.1
Status: DRAFT awaiting Owner rulings SS3-R1/R2/R3 + signature.
No new data look occurs in this section: every derivation
reproduces from already-logged constants; where reproduction
is approximate or fails, that is stated, not smoothed.

SS3.1 TEMPLATE
Fields: ID / assumption / value / derivation (or UNDERIVED,
honestly labeled) / cheapest falsification / checkpoint /
status + dated resolution lines.
Mechanics: original entry text never edited; resolutions
append as dated status lines citing the ledger entry carrying
the evidence. Status vocabulary: OPEN / RESOLVED-CONFIRMED /
RESOLVED-REVISED (planning value updated; original preserved)
/ RETIRED-MOOT (no live registration consumes it).

SS3.2 SEEDED ENTRIES

E1 alt setup-rate (cross-sectional)
Assumption: v3.2.0 setup frequency on alts ~7.8/sym-yr.
Derivation (reproduced, approximate): 282 in-sample kept /
(6 symbols x ~6 yr effective span) ~ 7.8. Note: E2's 45/yr
implies span ~6.3 yr - the two registered figures embed
slightly different roundings. Recorded, not harmonized (no
new look).
Cheapest falsification: the registered 5-symbol probe.
Checkpoint: B3-1 probe. STATUS: RESOLVED-REVISED 2026-07-15
- measured 13.7/sym-yr (probe verdict ledger entry);
understated ~1.75x, safe direction; planning value 13.7;
zero parameter changes.

E2 journal signal rate
Assumption: ~45 kept trades/yr, 6-symbol journal universe,
frozen config.
Derivation (reproduced): 282 kept / ~6.3 yr in-sample ~ 45.
Cheapest falsification: count kept journal trades against
expectation shortly after go-live.
Checkpoint [SS3-R1 re-anchor]: registered "month 3" is
re-anchored to 3 MONTHS POST JOURNAL GO-LIVE. Original
anchor was undefined; the incubation-since-freeze reading
died with RATIFIED-1; go-live is the only instrumented
origin. Derived alarm band: expected kept in 3 months
~11.25; alarm if <= 5 or >= 20 (Poisson(11.25): ~3 + ~1 pct
-> ~4-5 pct false-alarm). Purpose: gross-miss detector (the
v1 6-9x class), not a precision estimate. On alarm:
planning-figure revision + re-derivation of T1/T2 arming
times and the RT-4 ~12-month floor via logged amendment;
no threshold changes.
STATUS: OPEN - UNFIREABLE until the journal exists (build
unregistered; standing SS6 horizon obligation).

E3 funding gross-carry prior
Assumption: majors short-perp carry 5-15 pct/yr gross.
Derivation: registered prior from historical funding base
rates (~0.01 pct/8h eras) with post-2023 compression
acknowledged. A prior, not a measurement.
Cheapest falsification: registered B3-2 phase-1 naive rule.
Checkpoint: B3-2 phase 1; kill bar < 6 pct/yr (2023-26
BTC/ETH average, gross). STATUS: OPEN.

E4 alt slippage adequacy
Assumption: 0.05 pct/side covers alt execution.
Derivation: UNDERIVED - Owner-signed planning figure
(2026-07-11 registration). Honestly labeled.
Use-before-test gap (recorded): the B3-1 full run consumes
this value before any live fill can exist. Interim guard:
registered paranoid-cost machinery incl. HOT-doubling at the
B3-1 gate; standing pre-commitment (platform pass,
2026-07-17): a full-run pass that evaporates under cost
doubling gets no benefit of the doubt.
Cheapest falsification: live alt fills vs modeled cost.
Checkpoint: first 20 live alt fills (far; requires a future
alt-deployment registration). STATUS: OPEN.

E5 Colab/Drive capacity
Assumption: infra sustains the full member-universe fetch +
run. Derivation: capability claim, not statistical.
Cheapest falsification: the fetch itself.
Checkpoint: B3-1 full-run member-klines fetch.
STATUS: OPEN with interim evidence - 580-candidate volume
fetch clean, 151 ever-members built; registered checkpoint
not yet executed.

E6 common-SD assumption (NEW; consumed by SS2)
Assumption: SD(r_net) ~0.79R applies to BOTH T2 arms.
Derivation: 0.79R is the logged pooled figure; extension to
the vetoed arm is assumed - arm SDs were never separately
logged, and none are extracted now (that would be a look).
Cheapest falsification: empirical arm SDs, logged by the
evaluation cell at every T2 close (already law).
Checkpoint: first valid T2 evaluation (n_v >= 8).
On falsification: C8 disclosed false-rates re-derived via
logged amendment; thresholds unchanged. STATUS: OPEN.

E7 journal keep rate (NEW; consumed by SS2)
Assumption: ~78 pct of journal setups are kept (majors,
forward).
Derivation (approximate, logged numbers): 282/(282+84) =
77.0 pct vs the logged 78 - one-point residual unexplained;
not chased (no new look); recorded as-is.
Cheapest falsification: journal keep fraction at T2 arming.
Checkpoint: T2 arming evaluation (60 setups post go-live).
Consumed by: window fill times, T2 mix/SE, LOWN frequency,
RT-4 floor - all re-derived via amendment on material
deviation. Alt keep 57-75 pct (probe) is a DIFFERENT
population: logged context, not a resolution. STATUS: OPEN.

SS3.3 ENTRY-ADDITION RULE SCOPE [SS3-R2 - amends the signed
skeleton line "any underived number entering any project
document must land here first"]
Option A (RECOMMENDED): register rows are for EMPIRICAL
assumptions - world-facts a checkpoint can falsify. Policy
constants (thresholds chosen, not predicted) are recorded
UNDERIVED in their owning section's register, and SS3 holds
the MASTER INDEX of every such location. Protection intact:
no number exists in project law without a derivation or an
honest underived record findable from here.
Option B: literal - every underived number gets a full row
with n/a falsification fields. Rejected reasoning: n/a
fields rot the template's meaning.
MASTER INDEX (seeded): SS2 consolidated underived register
- T3 multiplier 1.25 / T1 floor -0.25R / T2 floor +0.10R /
T2 window 60. (E4's 0.05 pct is empirical-adequacy: full
row above.)

SS3.4 REGISTER RESIDENCE [SS3-R3]
Conflict caught: the skeleton's own update mechanics
(append status lines) collide with a signed, delivered
governance document - appending to it after signature
violates the signature.
Option A (RECOMMENDED): at batch delivery, create canonical
Drive file qss1_assumptions_register.md, seeded verbatim
from SS3.2 + SS3.3 index; append-only + byte-verified per
write, ledger laws verbatim; resolutions append THERE, each
citing its hypothesis-ledger evidence entry; SS3 in the
governance doc remains the frozen origin snapshot; Drive
file = living truth (fork law applies).
Option B: no separate file; resolutions exist only as
ledger entries; readers reconstruct current state. Rejected
reasoning: the fork incident is the standing proof that
reconstructed state diverges.

RULING SHEET
SS3-R1 (E2 re-anchor + alarm band): confirm / edit
SS3-R2 (scope): A / B
SS3-R3 (residence): A / B
SS4 RED-TEAM PROCEDURE (P6) + LEDGER ACCOUNTING (P7) - v0.1
Status: DRAFT awaiting Owner rulings SS4-R1..R4 + signature.
Scope: registration item 4 = P6 procedure + P7 global-ledger
accounting. Findings beyond that scope are ASSIGNED, not
legislated here.

SS4.1 P6 - RED-TEAM PROCEDURE
When required (recorded pass BEFORE signature): every
registration; every amendment; every design or governance
artifact; every verdict-interpretation text; every promotion
or go-live gate. Exempt: pure mechanics (byte verifies,
extractions, reruns of registered cells) - nothing
decision-bearing.
Form of a recorded pass - four parts, or incomplete:
(1) Strongest case against adoption, stated as an opponent
    would state it, not a weak version of it.
(2) Enumerated findings, each with a disposition:
    RESOLVED-IN-TEXT / RULED (sent to Owner with options) /
    RESIDUE (disclosed, accepted, direction of error stated).
(3) Approximations register: each approximation and the
    direction it likely errs.
(4) Scope boundary: what was NOT examined. A pass omitting
    this claims omniscience.
"No findings" is permitted ONLY with part (4) naming the
domains searched - absence must be auditable, not asserted.
Anti-quota note: a findings quota would manufacture trivial
catches (Goodhart). The standard is the four-part form, not
a count.
Anti-ratification test (operational): could this pass have
been written without reading the artifact? If yes, it is
reassurance, and reassurance is not validation (P6; lived
proof: v1).
Storage law: a pass lives WITH its artifact - in the
artifact file or its gate worksheet, byte-registered; never
chat-only. Chat dies at handoff; law does not. Platform-
level passes not tied to one artifact are summarized into
the batch delivery ledger entry.
Single-red-teamer limitation (honest record): drafter and
red-teamer are the same mind, same blind spots. Standing
mitigations: Owner rulings as second reader; arithmetic
that must reproduce from logged constants; forward
checkpoints that falsify (SS3); the Owner independent-audit
program. Lived proof of both weakness and mitigation this
batch: SS1's escalation grammar was signed by the drafter
and indicted by the drafter's own later arithmetic (G3
Part 2) - self-correction worked, one gate late.
Bootstrap note: SS4 was drafted under the procedure it
codifies; its own pass is recorded in this file and the
gate record.

SS4.2 P7 - LOOK DEFINITION AND CLASSES
A LOOK is any inspection of statistics derived from market
data that could influence a design or verdict decision.
Class A - performance-bearing: anything r_net-derived
  (expectancy, WR, PF, separations, drawdowns, t, CI).
  Full multiple-testing debt.
Class B - frequency/coverage/integrity: setup rates, keep
  rates, NaN and coverage spans, dedup counts. Logged;
  lighter debt but not free - frequency facts steer design
  (the probe's rates revised planning values).
Class C - mechanics: byte counts, test results, listings.
  Not looks.
Taxonomy status: the A/B/C split is interpretation layered
on charter P7 ("every look ... is logged"); signature
adopts it knowingly.
Authorization tags: REGISTERED (a signed gate opened it -
SS2 wire evaluations at cadence, probe deliverables) or
DISCRETIONARY (requires its own justification line).
Registered looks are still logged and still count;
registration confers legitimacy, not invisibility.

SS4.3 P7 - LOGGING FORMAT + COUNTS
One line per look: DATE / FAMILY (v3-momentum, funding-
carry, platform) / CLASS / DATASET+SPAN / STATISTIC(S)
OPENED / AUTHORITY (registration cite or DISCRETIONARY +
reason) / OUTCOME REF (ledger entry or worksheet).
Counts: per-family and platform-wide Class-A counts are
mechanical (grep -c) from the register.
Debt-disclosure law [SS4-R4]: every ACCEPTED verdict entry
states the platform-wide Class-A count at acceptance and
one honest family-wise sentence (template: "Nth Class-A
hypothesis; odds of at least one |t| >= T winner under a
global null across N: ~X pct"). Debt is mandatory context,
not a correction formula. Forward law; H5's entry predates
it and stands.

SS4.4 P7 - RESIDENCE + HISTORY
Residence [SS4-R1]:
A (RECOMMENDED): dedicated canonical qss1_look_register.md,
  created at batch delivery, append-only + byte-verified,
  ledger laws verbatim. Rationale: looks accrue at
  observation frequency; RT-5 already separated observations
  from decisions; same logic; mirrors SS3-R3-A.
B: ledger-embedded LOOK: lines. No new file, but inflates
  the decision record and ties counts to prose discipline.
File-proliferation disclosure: option A makes four canonical
append-only files (ledger, assumptions register, wire log,
look register). Each is fork surface. Mitigation: M10.
History seeding [SS4-R2]:
A (RECOMMENDED): seed with a coarse hypothesis-level
  reconstruction from the ledger (H1-H6, exit-variant A/B
  comparison, era-split diagnostics, robustness battery),
  flagged RECONSTRUCTED, plus the honest line: fine-grained
  pre-B3 look count is UNRECOVERABLE - early sessions did
  not log every look; the seed is a lower bound.
B: forward-only, zero seed. Rejected reasoning: the next
  acceptance's family-wise denominator is known history;
  discarding it flatters the next t-stat.

SS4.5 LEDGER MECHANICS (each law cites its incident so it
cannot be relitigated without its history)
M1 Canonical append-only files are written ONLY via
   %%writefile -a. No editors, no redirection, no cp onto
   canonical paths.
M2 !cp targeting the hypothesis ledger or any canonical
   register is forbidden in any cell, either direction.
   (2026-07-15 clobber scare: diagnosis wrong, law right.)
M3 wc -c + tail after EVERY canonical write, same session,
   output pasted into the gate record.
M4 Corrections are append-and-void only; the correction
   cites what it voids; voided text remains forever. R2 is
   binding precedent and template.
M5 Verdicts recorded same session as reached. (H5 sat
   unrecorded a day; the stale snapshot followed.)
M6 Unconditional cells: every delivered cell must be
   correct to run as-is in the state it is delivered for.
   Conditional run-instructions are forbidden - conditions
   live at chat gates, not in cells. (L2: a conditional
   cell was run regardless; the duplicate cost a
   correction entry.)
M7 Text promoted between files moves by mechanical
   extraction with loud failure on absent markers (RT-6).
   Retyping signed text is a fork generator.
M8 Fork law: Drive is sole truth for canonical files;
   project copies are labeled snapshots; divergence
   defaults to Drive. (The divergent project ledger caused
   the false clobber diagnosis.)
M9 Separation of drafting and execution: the assistant
   drafts cells; the Owner executes. No canonical write
   occurs except by Owner-run cell. Structural today, law
   now - future automation of canonical writes would
   require amending this line in the open.
M10 Manifest law [SS4-R3]: every batch delivery ledger
   entry lists every canonical file with byte count at
   delivery. Any session may re-verify; mismatch = fork
   alarm; work stops until reconciled.
M11 The assumptions register, wire evaluation log, and
   look register (if R1-A) inherit M1-M8 and M10 verbatim.

ASSIGNED (out of SS4 scope): the known-mistakes register
lives only in handoff documents, which supersede each
other - one omission silently deletes law. Residence
decision assigned to SS6 document control.

RULING SHEET
SS4-R1 (look register residence): A / B
SS4-R2 (history seeding): A / B
SS4-R3 (manifest law): confirm / edit
SS4-R4 (debt disclosure in ACCEPTED verdicts): confirm / edit

# 5. Ledger Reconciliation

## 5.0 Authority and scope amendment
R2 CORRECTION (Drive ledger, line 133) authorizes importing "the fork's
unique content"; its parenthetical ("if absent") was a hedge, not a
limit. Skeleton v0.1's Phase-A wording named a two-item scope (H6 stub
+ Standing refusals, "superseded"). The diff below proves that scope
arithmetically incomplete. AMEND-SS5-1 (5.3) amends the skeleton
wording by citation, RT-1/RT-2 pattern. Expanded scope is faithful
execution of R2, not new authority.

## 5.1 Established diff (2026-07-18)
Evidence: Cell B map (Drive 7760 B, 140 lines, no fork alarm), Cell D
(Drive lines 13-61), direct fork read (5298 B, offsets validated).
Finding: Drive preamble and H1/H2/H3 bodies equal the fork MINUS the
dated verdict blocks; line deltas (13/9, 16/11, 14/13) are exactly the
verdicts. Absent from Drive, present in fork (9 blocks):
  1. BATCH-1 three-strikes VERDICT        fork 1417:2162  745 B
  2. H1 verdict block (REJECTED)          fork 2193:2460  267 B
  3. H2 verdict block (REJECTED near-miss) fork 2879:3201  322 B
  4. H3 verdict line (REJECTED)           fork 3755:3822  67 B
  5. BATCH-2 header                       fork 4200:4341  141 B
  6. H4 entire entry (REJECTED inverted)  fork 4341:4788  447 B
  7. H5 pending stub                      fork 4788:4870   82 B
  8. H6 pending stub                      fork 4870:4952   82 B
  9. ORIGINAL Standing refusals+rationales fork 4952:5298  346 B
Consequence on record: before this append the canonical ledger recorded
ZERO Batch-1 outcomes, and H5-FINAL's "supersedes the pending stub
above" was a dangling reference. Root cause: whole-file regeneration
(condensation), now forbidden by M1-M11.

## 5.2 Scope ruling sheet - R-SS5-1 [OWNER RULING REQUIRED]
(a) minimal-as-skeleton (2 items): matches skeleton letter; leaves zero
    Batch-1 outcomes on canon; fails R2's operative clause. REJECT.
(b) TRUE-UNIQUE-SET (9 blocks, verbatim, provenance-labeled): canon
    becomes complete; selection is mechanical (complement of Drive
    content, exhaustively listed in 5.1, recomputable by anyone);
    largest mid-batch append (~4 KB) - mitigated by single-entry
    atomicity + exact byte arithmetic. RECOMMENDED.
(c) whole-fork-archival (append all 5298 B): zero selection judgment,
    but duplicates ~2.7 KB already on Drive, creating divergent copies
    of the same entries INSIDE one canonical file - a permanent
    intra-file fork; violates M8's spirit. REJECT.

## 5.3 AMEND-SS5-1 - R-SS5-2 [OWNER RULING REQUIRED]
Skeleton Phase-A scope wording is amended by citation to: "the fork's
true unique set per governance 5.1". The word "superseded" is struck:
the ORIGINAL Standing refusals (2026-07-10, with rationales) and the
Batch-3 registration's batch-scope RESTATEMENT are different documents;
both remain in force; both are preserved.

## 5.4 Append mechanism - R-SS5-3 [OWNER RULING REQUIRED]
Single %%writefile -a cell (M1) targeting the canonical ledger; cell
text mechanically extracted from the signed entry between the markers
below (M7); ships only AFTER SS5 signature, own message, unconditional
(M6); Owner executes (M9). Same-session verification (M3): wc -c must
equal EXACTLY 7760 + 4633 = 12393 B; tail; grep -c PROVENANCE must
return 9. Any other number = STOP, no second write, alarm here.
No other Drive canon write occurs at this gate.

## 5.5 Phase B (unchanged)
Project-knowledge copy swapped to the Drive version at batch delivery,
under the M10 manifest. Until then the project copy remains an
untrusted stale snapshot.

=== BEGIN PHASE-A APPEND ENTRY - 4633 B verbatim between markers ===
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
=== END PHASE-A APPEND ENTRY ===

Gate: rulings R-SS5-1 (scope), R-SS5-2 (amendment), R-SS5-3 (mechanism),
then Owner signature. Append cell ships only after signature (M6).

# 6. Document Control

## 6.1 Canonical inventory
Canon lives on Drive under MyDrive/qss1/ (M8). Files and write rules:
- qss1_governance.md: this document; append-only after delivery (6.4).
- qss1_hypothesis_ledger.md: append-only verdict record (M1-M11).
- qss1_assumptions_register.md: created at B3 delivery (SS3 R3=A).
- qss1_look_register.md: created at B3 delivery (SS4 R1=A).
- qss1_mistakes_register.md: created at B3 delivery (6.5, R-SS6-1).
- Charter v4.0 + charter amendment documents.
- Batch registrations (immutable once signed; 0.3 item 2).
- v3_2_0_frozen/: immutable archive; retirement is its only transition.
- Wire log: created at go-live (C4); append-only.
All registers inherit M1-M8+M10 (M11). Nothing else is canon; any file
claiming canon status outside this list is a fork alarm (M10).

## 6.2 Identification and verification
A canonical document is identified by filename + byte count + date;
byte count is the arbiter. M10 (delivery manifests, fork alarm on
mismatch) and M3 (same-session wc+tail, pasted) govern; not restated
here - duplicated law text is a divergence risk, so laws are cited by
ID everywhere outside their owning section.

## 6.3 Working-copy and backup law (lesson converted 2026-07-17/18)
Per-batch drafts directory MyDrive/qss1/bN_drafts/ holds working
backups. At every gate close, session drafts are backed up there via
the verify-then-copy pattern (Cell V precedent: size-check against the
signed register, then copy, alarm on same-size content divergence).
Backups are working copies, never canon; M2 does not apply to
bN_drafts. A VM recycle may cost at most one un-backed cell.

## 6.4 Post-delivery amendment mechanics
After delivery this file is never edited (M-laws bind it like any
canon). Amendments are APPENDED to this file as dated AMENDMENT
entries: by citation (0.4a), red-teamed (0.4b), Owner-signed,
byte-verified (M3). The body above an amendment entry stays untouched;
the current law = body as modified by the amendment chain, latest
citation wins within its scope. Without this clause the document would
be unamendable after birth; with it, the amendment history is the
audit trail.

## 6.5 Known-mistakes register - R-SS6-1 [OWNER RULING REQUIRED]
Residence options: (a) separate canonical file
qss1_mistakes_register.md (first-class, append-only, reviewable as a
curriculum - serves the Owner's independent-audit goal); (b) section
inside the assumptions register (muddies both; mistakes are not
assumptions); (c) tagged ledger entries (buried among verdicts,
unreviewable as a set). RECOMMENDED: (a), created at B3 delivery,
entry format: date | mistake | root cause | converted law. Seed
(dates RECONSTRUCTED from records where approximate, SS4 R2=A
precedent): v1 signal-frequency miss 6-9x (reassurance-as-validation
-> P6); !cp-after-semicolon silent SyntaxError (-> !cp own line);
oi_expansion_veto index-reset bug (-> recompute from raw oi_change);
clobber misdiagnosis (-> verify before diagnosing); whole-file ledger
regeneration/condensation (-> M1-M11, SS5 Phase-A repair);
frozen-config default landmine time_stop_bars 24 vs 10 (-> explicit
config at every call site); P4 setup-rate understated ~1.75x (->
probes before full runs, E1 RESOLVED-REVISED); VM-recycle draft
losses x2 (-> 6.3 backup law); kernel-ritual omission NameErrors (->
session ritual law). Maintenance is wired to an existing habit, not a
new one: whenever a correction-culture acknowledgment occurs, the
register entry is made in the same session (M5 analog).

## 6.6 DEPLOYED operational floor - R-SS6-2 [OWNER RULING REQUIRED]
Options: (a) descriptive floor only (states the minimum, no teeth);
(b) OPERATIONAL STAND-DOWN rule: while any strategy is DEPLOYED, if
no registered eval-cell run is recorded in the wire log for 21
consecutive days (14d C4 floor + 7d grace; 21 UNDERIVED, recorded in
the SS3 master index at delivery), the platform enters stand-down =
WATCH capital policy platform-wide (C3-B semantics: no new positions,
in-flight complete under registered exits) until an eval runs and is
logged. Stand-down is operational, not a strategy-health wire: it
implies nothing about edge, counts toward no guard, and exits on the
next logged eval. This operationalizes 0.5's "unattended default".
RECOMMENDED: (b). Failure mode disclosed: a stale wire-log clock can
stand-down a healthy strategy; the cost is bounded and points in the
safe direction.

## 6.7 Infrastructure queue
The trade journal build is registered here as the platform's next
infrastructure item: E2 is unfireable and the go-live gate is
unevaluable until the journal exists (C7 contract is the spec). It
does not jump the research queue (B3-2 remains next research item);
it must pass the charter's feasibility gate before build.

## 6.8 Delivery procedure - R-SS6-3 [OWNER RULING REQUIRED]
The B3-3 delivery sequence becomes law (currently it lives only in a
handoff, which 0.3 gives zero authority - the document's own birth
needs law): (1) assembly by cat in signed order: SS0, SS1, SS2 recipe
(g4+g2+t2+c7), SS3, SS4, SS5, SS6; worksheets excluded; (2)
whole-file wc; (3) whole-document P6 pass, four-part form, stored in
the file; (4) Owner signature; (5) single %%writefile of the NEW file
qss1_governance.md to Drive + verify (M3); (6) delivery ledger entry
with M10 manifest; (7) create + seed the three registers
(assumptions, look, mistakes); (8) capture platform-level red-team
summaries per SS4 storage law; (9) Phase B project-copy swap.
Deviation at any step = stop-on-ambiguity, gate ruling, recorded.

## 6.9 Open items
OPEN-SS6-1: succession/incapacity - the platform is bus-factor 1 by
design of 0.5; no succession law is invented here; to be addressed by
future amendment, and honestly flagged as a real gap for live capital.
Project-knowledge copies: untrusted stale snapshots at all times
except immediately after a delivery swap; refresh cadence = at
delivery only (M10 moment).

Gate: rulings R-SS6-1 (mistakes register), R-SS6-2 (ops floor),
R-SS6-3 (delivery law), then Owner signature. This closes section
drafting; next is assembly per 6.8.
=== qss1_governance.md v1.0 - DELIVERY BLOCK - 2026-07-18 ===

D1 COMPOSITION (assembly record, 2026-07-18)
Body = 10 signed drafts concatenated verbatim in signed order,
boundary marker lines stripped per F3-beta, zero bytes inserted:
62856 signed B - 506 marker B = 62350 body B. Backup verified
b3_drafts/GOV_BODY_v1.md (62350 both locations). Per-section
signed->kept: ss0 4962->4855 | ss1 12323->12302 | g4 4820->4796 |
g2 8054->8030 | t2 2227->2190 | c7 1358->1321 | ss3 6692->6671 |
ss4 7652->7631 | ss5 8554->8447 | ss6 6214->6107.

D2 HISTORICAL-ARTIFACTS DECLARATION
The body is a verbatim record of signed drafts. Lines of the form
"Status: DRAFT awaiting sign-off", "FILL v0.1", per-section Gate
instructions, and option sheets shown without outcomes are
historical artifacts of the drafting record: inert, non-operative,
retained because signed text is never edited (M-laws). The
authoritative outcome of every option sheet is recorded in D3. Any
conflict between an artifact line and D3 resolves to D3. Section
seams butt directly (zero inserted bytes); roughness is accepted
as the price of verbatim assembly.

D3 RULING RECORD (authoritative outcomes; full texts live at the
cited body sections)
- Skeleton v0.1 signed 2026-07-16 (5231 B).
- RATIFY-1: v3.2.0 = TESTED; INCUBATION entry = go-live gate
  (freeze verified + SS2 signed + journal live-verified +
  signature). Full text: SS1.
- RATIFY-2 v0.2: Owner emergency stop, retirement-only, any time,
  contemporaneous byte-verified rationale recording wire status.
  Full text: SS1.
- SS2 G1 (2026-07-17): C1=A, C2=A (became RT-1 guard), C3=B,
  C4=approved, C5=confirmed, C6=T1 WATCH-first, C7=approved +
  T4 config-mismatch broadening. Record: G4.
- SS2-COMPLETE (2026-07-17): RT-1..RT-6 ratified, including two
  amendments to signed G2 text. Record: G4.
- T2: Package A adopted, Reading A pinned; T2-R2 LOWN
  disclosure-only; T2-R3 delegated-instantiation. Record: T2 block.
- SS3 (2026-07-17): R1 re-anchor adopted (3 months post go-live,
  alarm kept <=5 or >=20); R2=A; R3=A.
- SS4 (2026-07-17): R1=A; R2=A (RECONSTRUCTED seed, lower bound);
  R3 = M10 manifest law; R4 confirmed. M1-M11 adopted as law.
- SS5 (2026-07-18): R-SS5-1=(b) true-unique-set; R-SS5-2 =
  AMEND-SS5-1; R-SS5-3 adopted. EXECUTED: ledger 7760 -> 12393 B,
  9 provenance blocks, byte-verified.
- SS0 (2026-07-18): R-SS0-1, R-SS0-2, R-SS0-3 adopted.
- SS6 (2026-07-18): R-SS6-1=(a) separate mistakes register;
  R-SS6-2=(b) operational stand-down (re-affirmed unambiguously at
  the assembly gate); R-SS6-3 adopted.
- ASSEMBLY GATE (2026-07-18): F1 adopt; F2 = AMEND-6.8/M1-BIRTH
  (birth write via registered deterministic assembly from
  byte-verified inputs, exact-sum verification); F3 = beta strip
  (506 B, disclosed in D1); F4 = AMEND-6.8 step order 5-7-8-6-9.

D4 WHOLE-DOCUMENT P6 PASS (four-part form, stored with artifact)
Part 1 - strongest case against this document: (i) enforcement is
voluntary - a sole-operator platform's law can only make violation
visible, never impossible; if the Owner stops caring, this is
62 KB of inert paper. (ii) Governance-to-edge ratio is extreme:
one strategy in TESTED, zero live capital, and by its own law
(RT-4 twelve-month incubation + journal unbuilt) the platform is
YEARS from live money - either discipline or a beautifully
documented way to never trade; the document cannot tell you which.
(iii) Every wire, window, and guard is untested against reality;
first contact will find bugs in the law itself, and amendment is
deliberately slow. (iv) Load-bearing constants are conventions
(Part 3), encoded with the same solemnity as derived results.
(v) The body's artifact lines are quotable against its authority
by a hostile reader; D2 mitigates, cannot eliminate.
Part 2 - findings and dispositions: F1-F4 raised and adopted at
the assembly gate; artifact lines -> D2; open option sheets -> D3;
presence of cited in-body records (RT-6, RATIFY texts) is verified
mechanically at birth via the grep set - a zero count there is a
loud finding, not a formality; seam roughness -> accepted, D2.
Part 3 - approximations register: UNDERIVED constants: T3
multiplier 1.25, T1 -0.25R, T2 +0.10R, T2 window 60, stand-down
21d. Honest single-look false-trip 4.3-8.5 pct across signed
anchors. RT-3 strike double-count ~0.3 pct/2yr, kept, disclosed.
Register seeds RECONSTRUCTED (lower bound). E4 slippage
UNDERIVED-OPEN with the HOT-doubling pre-commitment on record.
Part 4 - scope boundary: this document governs process and
records, not edge - nothing in it makes v3.2.0 profitable, and it
claims nothing about returns. It assumes the integrity of the
Google account holding canon; that dependency is real and out of
scope. Execution infrastructure, brokerage, tax, and security are
outside this law.

D5 SIGNATURE
This block plus the 62350 B body above constitute
qss1_governance.md v1.0. The in-file signature line below becomes
operative only upon the Owner's corresponding chat signature at
this gate; absent that, this draft is void.
Signed: Talha (Strategy Owner) - 2026-07-18 - body 62350 B.
=== END qss1_governance.md v1.0 ===


## POWER GATE — standing rule, all batches (entered 2026-07-29)
Cause: B3-1's registered viability gate was a COUNT threshold (N>=150)
standing in for a POWER threshold. At the realised sigma of 0.7866 it
would have certified a test whose MDE (0.1799 R) exceeded its own pass
criterion (+0.05 R) by 3.6x. A7-10 stated the MDE formula correctly and
never evaluated it, though every input was available before execution.
See qss1_b31_verdict.md V-12 and mistakes register M-029.

**No batch may execute an evaluation until its registration records, as
computed numbers and not as formulae:**
  1. the predicted admitted N for EACH declared criterion;
  2. the in-sample sigma of each criterion's target statistic;
  3. the effective N after any clustering adjustment, design inflation
     stated;
  4. the resulting MDE at 80 pct power, two-sided alpha = 0.05, for EACH
     criterion; and
  5. the smallest effect the hypothesis must produce to be worth
     deploying, declared explicitly and not implied.

**If the MDE of any criterion exceeds the effect that criterion is meant
to detect, the batch does not execute in that form.** The gate is
arithmetic, not judgement. A criterion that cannot resolve its own
threshold is struck or restated before execution, never carried as
decoration. Scope is ALL registered passing criteria (Owner ruling
2026-07-29), not the headline statistic alone.
