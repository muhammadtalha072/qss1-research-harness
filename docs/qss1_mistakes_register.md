# QSS-1 Known-Mistakes Register
Born 2026-07-18 at B3-3 delivery per governance R-SS6-1=(a).
Inherits M1-M8+M10 (M11). Format: date | mistake | root cause |
converted law. Maintenance law: entry in the same session as any
correction-culture acknowledgment (6.5). Dates RECONSTRUCTED
where approximate (~). Seed source: governance 6.5 (signed),
plus M-010 from the assembly-gate record.

M-001 ~2026-07-09 | v1 signal-frequency miss 6-9x | assistant
  reassurance functioned as validation | P6 red-team mandate.
M-002 ~2026-07 | !cp after semicolon: silent SyntaxError |
  IPython magic parsing | !cp on its own line.
M-003 ~2026-07 | oi_expansion_veto index-reset bug | veto masks
  built from reset indices | recompute from raw oi_change.
M-004 2026-07-15 | ledger misdiagnosed as clobbered | trusted
  project fork over Drive | verify before diagnosing; M8.
M-005 pre-B3-3 | whole-file ledger regeneration lost Batch-1
  verdicts | condensation on rewrite | M1-M11; repaired by SS5
  Phase-A (ledger 12393 B).
M-006 ~2026-07 | frozen-config default landmine (time_stop_bars
  24 vs 10) | dataclass default shadowed frozen value | explicit
  config at every call site.
M-007 2026-07-15 | P4 setup-rate understated ~1.75x | prior set
  without probe | probes before full runs; E1 RESOLVED-REVISED.
M-008 2026-07-17/18 | VM-recycle draft losses x2 | /content
  treated as durable | 6.3 gate-close backup law.
M-009 ~2026-07 | kernel-ritual omission NameErrors | analysis
  before session ritual | ritual precedes any analysis cell.
M-010 2026-07-18 | 6.8 delivery-order bug signed into law
  (manifest before registers) | assistant drafting miss, caught
  at assembly gate | F4 = AMEND-6.8 order 5-7-8-6-9.

Append-only below this line.
M-011 2026-07-18 | frozen-archive immutability breach (pre-law):
  v3_2_0_frozen/ received additive doc writes 07-12 and 07-14 after
  the 07-11 code-freeze copy; the 07-14 ledger snapshot (4292 B) was
  already condensed | archive treated as a snapshot folder before
  6.1 existed; code cluster verified byte-intact vs Jul-10 live |
  6.1 immutable-archive law now governs; no further writes ever.
M-012 2026-07-18 | hand-typed cache filename pattern produced a
  false FAIL in the A3-3 worksheet W1 inventory (all five probe
  parquets were present) | matcher retyped the naming scheme
  instead of using frozen DataConfig.cache_path | file paths
  derive from the frozen constructor; hand-typed patterns
  forbidden.
M-013 2026-07-18 | session-ritual copy step silently incomplete;
  two dead cells before detection (ModuleNotFoundError) | ritual
  delivered as multi-block with no completion check | delivered
  cells are single-block and self-verifying; the session ritual
  ends with an import smoke-check.
M-014 2026-07-19 | 1839 B of unattributed text appended to the
  unsigned A3-3 addendum draft between write and verify; tail
  claimed signature scope ("AS APPENDED"); detected by byte
  prediction (7661 -> 9500), first region hash-intact | provenance
  unresolved at detection; append window bounded by the ADD-A and
  ADD-B executions | predicted-write mismatch protocol: preserve
  quarantine copy, restore by verified truncation, incident entry;
  text of unverified provenance never enters signed scope; a file
  never defines its own signature coverage.
M-015 2026-07-19 | unlogged append cell pasted into the working
  notebook and Owner-executed at 04:39 local against the unsigned
  addendum draft (M-014 incident); drafter unidentified — cell
  fingerprint is assistant-style with full addendum context;
  parallel assistant session = leading hypothesis; project-side
  search negative (disclosed limits) | no rule required externally
  sourced cells to enter the session record before running; 04:39
  execution in a fatigue window | any cell not delivered in the
  current session of record is pasted into that session, source
  stated, BEFORE execution; a write skipping this is an incident
  by default.
M-016 2026-07-19 | byte prediction asserted without derivation
  (handoff H-1 delivered as "exactly 3110 B"; true payload 4146 B;
  discrepancy self-caught at verify; file bit-intact vs delivery) |
  prediction computation step skipped; every other prediction this
  session was machine-derived | every byte prediction is computed
  and its derivation shown before delivery; an underived prediction
  is void and its verify is treated as an unpredicted write.
M-017 2026-07-22 | placeholder token in a delivered diagnostic
  cell parsed as a shell redirect ("<worksheet>.md"); registration
  cell returned zero data; self-caught at first run, no canon
  touched (chat label M-018) | paste-safe rule not applied to
  diagnostic cells | delivered cells contain no placeholders;
  unknown paths are resolved by listing, never by user-edited
  tokens.
M-018 2026-07-23 | install-before-ratification x2: S2-F1 and
  S3b-F1 amendments went live on Drive ahead of their rulings
  (chat label M-019) | enabling condition: assistant shipped the
  install cell alongside an open finding; gate order relied on
  Owner sequencing alone | finding-carrying deliveries ship
  without install cells; the install cell is issued only after
  the ruling.
M-019 2026-07-23 | canon regression caught at at-rest verify:
  test_b3_adapter.py on Drive at the prior version (28831 B /
  b1e98a0a) after a 38/38 run (chat label M-020) | cause:
  incomplete three-file install (Owner-reported picker omission;
  exact step unestablished) | at-rest verify is mandatory before
  any CLOSE; INSTALLED lines are posted as install evidence;
  stale delivery artifacts are deleted from device Downloads
  after install.
M-020 ~2026-07 | reserved canonical path b3_membership.parquet was
  already occupied by a 2026-07-12 legacy matrix | existence guard
  caught it; code-level producer audit had been done, data-layer
  occupancy audit had not | before reserving a canonical data path,
  audit the data layer for occupants.
M-021 2026-07-25 | availability probe collapsed four HTTP states
  into one and printed "not published" for states it had not
  measured | zip and CHECKSUM statuses AND-ed into a single
  boolean, so zip-200/checksum-404 read as absent | an
  availability instrument reports each observed state
  separately; absent, unverifiable and retryable are never
  merged.
M-022 2026-07-25 | quoted frozen source, fenced identically to a
  runnable cell, was pasted and run; NameError, zero harm |
  assistant formatting made quotation and executable cells
  visually indistinguishable | runnable cells carry the "====="
  + "QSS-1 - <NAME>" banner; anything without it is quotation.
M-023 2026-07-27 | fabricated hash published: qss1_cell_spell_diff.py
  was delivered as sha256 "2f36e4a0..." with the user instructed to verify
  the paste against it; true value b9943e46...; the 6057 B count had been
  observed but the hash was never computed by any tool. Same session, an
  attachment was asserted as delivered four times without the delivery
  occurring | assistant treated an artifact as evidenced by having been
  described rather than by having been measured or delivered; the byte
  count was real, which made the fabricated hash beside it look sourced |
  no measurement, hash, or artifact assertion of any kind - including file
  attachments, byte counts and row counts - may be published or claimed
  without visible contemporaneous tool output proving it in the same turn;
  an assertion without that output is unverified by construction and is
  treated as absent.

M-024 2026-07-28 | return-shape assumed, not read: a probe consumed
  `list_metrics_days` as if it returned a bare list; the true shape is
  (days:list[date], skipped:list, pages:int) | assistant inferred a
  callable's contract from its name and usage context rather than from
  its source | any probe that reads a return value prints
  inspect.getsource of the callable in the same cell. CLOSED.

M-025 2026-07-28 | Pass A output written to b3_drafts/passA/ and left
  UNREGISTERED; discovered later and mistaken for a loss | output
  location was chosen during execution and never entered any register,
  so its existence depended on session memory | any artifact written
  outside a registered path is registered in the same session it is
  written, or it does not count as having been produced. Not a loss.

M-026 2026-07-28 | CLOSED-NEGATIVE, recorded because the suspicion was
  acted on: the 2021-12-01 archive floor was hypothesised to be an
  artifact of the Pass B acquisition run, which would have voided the
  ledger | CELL D1 enumerated 152 listings: 0 of 1852 NOT_PUBLISHED
  day-rows are published today, 0 reverse contradictions, 0 of 147
  symbols publish before the floor | the floor is a Binance publisher
  fact. `oi_cache/_acquisition_ledger.csv` is EXONERATED. M-026 did
  not fire.

M-027 2026-07-28 | arbiter unread: CELL U2 tested membership against the
  30.0 escalation cap and printed inspect.getsource for three emitters
  (build_membership, membership_intervals, write_b3_membership) but not
  for `build_universe`, the function that computes and applies the cap;
  it then declared the measurement window unresolvable from code and
  emitted TRIGGER BREACHED. The true denominator is 103 months and the
  mean is 25.4563 — compliant | M-024's law was satisfied for the
  functions that produced the data and skipped for the function that
  produced the RULE; a false STOP resulted that would have voided a
  compliant universe and invalidated Pass A | before any threshold,
  gate or verdict is evaluated, the source of the callable that
  implements it prints in the same cell. The arbiter's source prints
  before any number it produced is consumed.

M-028 2026-07-29 | boundary-provenance defect: A-07 declares OOS_start
  2021-12-02 while A7-5's stage table, A7-8's D-G range and A7-9(a)'s
  nominal N were computed at 2021-12-01, a 3-setup delta; A7-3
  additionally asserted the sample was invariant to that choice, which
  measurement falsified (2174 vs 2176, two setups admitted) | figures
  were carried forward from an earlier working boundary and the
  invariance was reasoned from the frozen code's intent rather than
  measured against its behaviour; no clause named the boundary it was
  computed at, so the drift was invisible on the page | every count
  published in an amendment names the boundary, filter state and
  artifact it was computed against; and no claim that a result is
  invariant to a parameter choice is asserted until the alternative has
  been computed and both values shown. Repaired append-only by
  ERRATUM_01 before any r_net existed.

M-029 2026-07-29 | A7-10 pre-declared the B3-1 primary test at 331-959
  trades "adequately powered to distinguish positive expectancy from
  zero"; realised N=356 gave MDE 0.1168 R against an observed +0.03130 R,
  and the registered viability gate (N>=150) implied MDE 0.1799 R against
  the +0.05 R criterion it was gating. Criteria (ii) and (iii) were
  equally unresolvable: (ii) a bare >0 test at t=0.53, (iii)a decided on
  8 eligible symbols where a fair coin passes 36.3 pct of the time |
  the MDE formula was stated correctly and never evaluated numerically,
  though in-sample sigma and A7-5's predicted N were both available
  before execution; a COUNT threshold was used as a proxy for a POWER
  threshold, and only the headline criterion was considered at all |
  POWER GATE (governance, standing): no batch executes until its
  registration records, as computed numbers and not as formulae, the
  predicted N, in-sample sigma, effective N after clustering, and MDE at
  80 pct power / two-sided alpha=0.05 for EVERY declared criterion, plus
  the smallest effect worth deploying. If any criterion's MDE exceeds
  the effect that criterion must detect, the batch does not execute in
  that form. A criterion that cannot resolve its own threshold is struck
  or restated before execution, never carried as decoration.

M-030 2026-08-01 | search scope undisclosed: the assistant reported
  "Symmetric Momentum is not attested anywhere in canon" from a grep
  restricted to --include=*.md. The phrase IS attested, in the frozen
  strategy module's own docstring (momentum_detector.py line 4,
  "Symmetric momentum after volatility compression"). The Owner ruled
  the term a hallucination on the strength of that report | absence was
  asserted from a search whose scope was narrower than the claim it was
  used to support, and the scope was never printed alongside the result;
  a null result is only as broad as the search that produced it |
  any claim of ABSENCE states the exact search performed - patterns,
  include/exclude filters, and root - in the same message as the claim.
  A negative grep over a subset of canon establishes absence from that
  subset only. NO CORRECTION REQUIRED to qss1_b31_verdict.md: the
  designation it uses, "the compression-momentum family (v3.1,
  v3.2.0)", is accurate and is the designation the registration and
  ledgers use. Only the stated REASON for rejecting the alternative
  term was wrong.

M-031 2026-08-01 | specification errors in event studies, three occurrences
  | (a) the F3 cascade census measured RAW forward returns with no drift
  control, so every horizon mixed cascade response with 2022 bear-market
  drift; the two largest |t| cells proved to be drift once the sign
  correction was undone. (b) the F9 funding census adjusted by the
  cross-sectional MEDIAN and then compared bucket MEANS; crypto returns
  are right-skewed so mean(adj) > 0 for EVERY bucket by construction,
  which made a null look like a +1.1 pct effect until excess-over-neutral
  was computed. (c) the assistant stated the F3 1440m column was drift at
  all thresholds when its own output showed that held only at the loose
  ones | in each case a measurement was designed and shipped without
  first asking what the BASELINE was and whether the statistic compared
  like with like | an event study states its baseline explicitly before
  it is run: what the response is measured AGAINST, and whether the
  centring statistic and the comparison statistic are the same one. A
  study that adjusts by a median compares medians, or reports excess over
  a stated neutral bucket. This joins the standing pattern behind M-024,
  M-027 and M-030 -- asserting or building without verifying the specific
  thing the assertion rests on.

M-031 2026-08-01 | specification errors in event studies, three occurrences
  | (a) the F3 cascade census measured RAW forward returns with no drift
  control, so every horizon mixed cascade response with 2022 bear-market
  drift; the two largest |t| cells proved to be drift once the sign
  correction was undone. (b) the F9 funding census adjusted by the
  cross-sectional MEDIAN then compared bucket MEANS; crypto returns are
  right-skewed so mean(adj) > 0 for EVERY bucket by construction, which
  made a null look like a +1.1 pct effect until excess-over-neutral was
  computed. (c) the assistant stated the F3 1440m column was drift at all
  thresholds when its own output showed that held only at the loose ones
  | in each case a measurement was designed and shipped without first
  asking what the BASELINE was and whether the statistic compared like
  with like | an event study states its baseline explicitly BEFORE it is
  run: what the response is measured AGAINST, and whether the centring
  statistic and the comparison statistic are the same one. Prefer a
  PLACEBO baseline (the same measurement at a time the mechanism does not
  operate) over a distributional adjustment. Joins the standing pattern
  behind M-024, M-027 and M-030.
