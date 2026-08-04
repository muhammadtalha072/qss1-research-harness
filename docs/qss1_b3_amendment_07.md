# QSS-1 Batch 3 — Amendment 07 **v2.1** (OOS window, evaluation universe, deployability rule, disclosure set, diagnostic suite, resampling and power)
Status: DRAFT pending Owner signature; on signature this file births to
qss1/ root as canon and the registration acts in A7-16 execute.

**Supersession (R-A7-7, append-only versioning).** Draft lineage, each
file left untouched:

| version | bytes / sha256 | disposition |
|---|---|---|
| A-07 **v1**, `A-07_draft.md` | 20136 B / `d8da4c65b13335dd42de192316896d5eb312750809faff0c2f93692f5b36840b` | persisted to Drive, **UNSIGNED, never signed**; retained in `b3_drafts/` |
| A-07 **v2**, `qss1_b3_amendment_07_v2_DRAFT.md` | 31371 B / `a00a956f8dd17f9d0f9e17920ec815f4dd192219ff2551dd49b65bbbfe0cf034` | drafted and delivered 2026-07-28, **never persisted to Drive, never signed**; superseded by this file |
| A-07 **v2.1** (this file) | measured at delivery; confirm by `sha256sum` at install | signature candidate |

Each is a new file, not an edit. Every v1 section not marked CHANGED is
carried forward verbatim; section numbers are preserved so that all
existing cross-references remain valid, and new material is inserted at
**A7-2A** and **A7-14A** rather than by renumbering.

Changes in v2 (Owner ruling 2026-07-28):
1. **A7-2A** — the evaluation universe clause (NEW).
2. **A7-15 items 1 and 2** — STRUCK with measured evidence.
3. **A7-2A §5** — escalation verification recorded (R-U2-1).
4. Supersession of v1 by hash.

Additional changes in v2.1 (Owner ruling 2026-07-28, later same day):
5. **A7-14A** — the A-05 §A5-5 disclosure set transcribed verbatim from
   the Owner-designated sources (NEW).
6. **A7-15 item 3** — DISCHARGED; the blocking set is now empty.
7. **A7-2A §2** — holdout claim strengthened with the D-2 quarantine
   measurement.

Authority chain: qss1_b3_amendment_05.md (11678 B / f9531398b4633027,
canon 2026-07-27) which adopted the D-A/D-B pre-declaration verbatim ->
Pass B acquisition completed 2026-07-27 -> qss1_b3_amendment_06.md
(5583 B / dd9190c3c56b6f9a) DRAFTED and NEVER SIGNED, lost from Drive to
M-025, recovered as an unsigned artifact under Owner ruling A2 with its
provenance recorded in qss1_b3_amendment_06_RECOVERED_PROVENANCE.md ->
A-07 v1 (unsigned, superseded above) -> this amendment, which supersedes
A-06 clause by clause in A7-1.

**Declared BEFORE any r_net exists.** Pass C has not been run. No
backtest has been executed on the B3-1 need-set, no expectancy computed,
no verdict formed. Every figure below is a coverage or sample-size
measurement. None is an outcome. This is the last moment at which the
evaluation design can be recorded as a pre-declaration rather than as an
explanation of a result.

---

## A7-0 · Purpose

A-05 §A5-3 adopted diagnostic D-A: pooled expectancy reported separately
for setups with non-NaN `oi_change` (veto operative) and NaN `oi_change`
(veto inoperative). A-06 recorded that the D-A split was confounded and
pre-declared D-C to control for it.

Measurement between 2026-07-27 and 2026-07-28 has established that A-06
diagnosed the confound incorrectly and that D-C cannot function. This
amendment records the corrected measurement, retires D-A and D-C, and
pre-declares the evaluation design for B3-1 in full: the out-of-sample
window, the evaluation universe, the sample-admission rule, three
reported diagnostics, the resampling procedure, and the power analysis.

## A7-1 · Supersession of A-06, clause by clause

A-06 is superseded, not withdrawn. Its recovered text and provenance
note stand in `b3_drafts/`. Disposition of each clause:

| A-06 clause | disposition | basis |
|---|---|---|
| §A6-1 correction of v6's "5755 fetchable"; true absent count 1852 | **CARRIED FORWARD** | independently re-derived, PROBE-B1 §5 |
| §A6-2 three-population decomposition 27 / 53 / 67 | **CARRIED FORWARD** | independently re-derived, PROBE-B1 §4 |
| §A6-2 open question on the 27 | **CLOSED**, see A7-5 | PROBE-B2 and CELL D1 §6 |
| §A6-3 survivorship as the D-A confound | **REFUTED** | absence is 100% before 2021-12-01 across all 147 symbols including never-delisted survivors. A symbol-indexed process cannot produce a date-indexed wall. |
| §A6-4 D-C within-symbol paired split | **RETIRED, INOPERABLE** | 65 of 67 partial-coverage symbols have pure leading-prefix absence; 9 interior day-rows exist in the whole ledger. No within-symbol variation in OI availability is orthogonal to calendar time. |
| §A6-4 disclosed residual on D-C | **CARRIED FORWARD as vindicated** | the disclosed residual proved to be the entire effect |
| §A6-5 non-effects | **CARRIED FORWARD**, restated at A7-14 | — |
| §A6-6 registration acts | **VOID**, never executed | file was never signed |
| §A6-6 open debt on A-05 §A5-5 | **STILL LIVE**, restated at A7-15 | not discharged here |
| A-05 §A5-3 diagnostic D-A | **RETIRED**, superseded by D-F | A7-6 |
| A-05 §A5-3 diagnostic D-B | **UNALTERED** | — |

## A7-2 · The archive floor is a publisher fact, measured not assumed

`futures/um/daily/metrics/` began publishing on **2021-12-01**. Measured
by full enumeration of 152 archive listings (CELL D1, 900 s, zero errors):

- Symbols listed on or before that date carry **1699 of a possible 1699**
  published days — unbroken, zero interior gaps, all beginning the same
  day. Observed for ANKR, BAT, CHR, DOT, HOT, MANA, RVN, RSR, 1000SHIB
  among others.
- Symbols listed later begin at their own listing date instead:
  APE 2022-03-17, APT 2022-10-19, ARB 2023-03-23, 1000SATS 2023-12-12.
- Of 1852 ledger day-rows recorded `NOT_PUBLISHED`, the number the
  archive publishes today is **zero**. Reverse contradictions
  (`PRESENT_VERIFIED` but no longer published) are also **zero**.

The hypothesis that the floor was an artifact of the Pass B acquisition
run was tested directly and **refuted**. The acquisition ledger
`oi_cache/_acquisition_ledger.csv` (1050411 B, 5902 rows, 147 symbols) is
exonerated. M-026 does not fire.

**CHANGED in v2 — the BTCUSDT question is closed.** v1 recorded as
unresolved that BTCUSDT publishes 2155 unbroken days from **2020-09-01**,
fifteen months before the rollout, while no symbol in the 147 has a first
published day before 2021-12-01. That is now resolved and the resolution
is a **scoping** fact, not a contradiction:

> The 2021-12-01 floor is **universe-scoped, not exchange-global.** The
> rollout was staged. BTCUSDT — an excluded in-sample base (A7-2A §2) —
> publishes from 2020-09-01. Within the 147 evaluated symbols absence
> before 2021-12-01 is 100%. A7-3's window rule governs only the
> evaluated universe and is therefore correct as written; what v1 left
> open was the *scope* of the claim, not its date.

The staged-rollout fact is disclosed rather than suppressed: any future
amendment that widens the universe to include a major must re-derive
`OOS_start`, because the floor for that symbol is earlier. See A7-15
items 1 and 2, STRUCK.

## A7-2A · The evaluation universe (NEW in v2)

The universe is constructed by `universe.py` — Drive canon at
**24099 B / sha256
`a0fde18f0a8673c3df87aef75830fc44b489589ce3d24dd1a99bd09b50f5b80e`**,
at-rest verified 2026-07-28 (CELL R1, 9/9 pins) and re-verified in the
same session by CELL U3. Its governing documents are
`qss1_batch3_registration.md` and `qss1_b3_amendment_01.md`. The clause
below is a record of the registered rule; it does not create rule.

**1 · Candidates.** All Binance USDT spot pairs present in the Vision
archive, **including delisted pairs**, so that survivorship is handled at
construction rather than corrected afterwards. Live build: 680
discovered -> 580 after exclusions.

**2 · Exclusions, naming the in-sample six.** Stablecoin and fiat-pegged
bases; leveraged tokens (UP/DOWN/BULL/BEAR, whitelist {JUP, SYRUP});
wrapped and pegged duplicates; tokenised equities; and the **in-sample
six**, which are excluded by registered rule at `universe.py:88,133`:

> `IN_SAMPLE_BASES = {BNB, BTC, ETH, PAXG, SOL, XRP}`

printed from Drive canon by CELL U3. **The absence of the majors from
B3-1 is the holdout working, not a defect.** Verified: zero of the 151
member symbols matches any of the six. `ETHFIUSDT` (Ether.fi) is a
distinct asset and is correctly a member.

**Holdout integrity under the D-2 quarantine, measured 2026-07-28.** The
ten legacy `data_cache/oi_*.parquet` quarantined on 2026-07-27 under D-2
were ADA, BNB, BTC, CHZ, DOGE, ETH, LTC, MATIC, SOL and XRP — **five of
the in-sample six**, being the v3.2.0 development-era OI cache. This is
recorded rather than passed over, because local possession of OI data for
holdout symbols is the shape a leak would take. It is not one, on three
measurements: (i) `b3_oi.py`, `b3_adapter.py` and `b3_eval.py` contain no
reference to `data_cache` at any path — `universe.py`'s only use is
`data_cache/daily` for quote volumes, a different subpath containing zero
`oi_`-prefixed files; (ii) the B3-1 OI path is `oi_cache/`, whose 120
artifacts map one-to-one onto member symbols with zero orphans and
contain none of the six; (iii) the quarantine move reconciles exactly at
4539177 B for the ten plus 264878 B for the pre-existing matrix =
4804055 B, with `oi_cache/` unchanged at 120 files / 17986306 B.
Incidentally corroborating A7-2: `oi_BTCUSDT_QUARANTINE_2026-07-27.parquet`
(436159 B) is local evidence of BTCUSDT's pre-rollout OI coverage.

**3 · Entry and exit.** Entry requires listing age >= 180 days **AND**
trailing-90-day **median** daily quote volume >= the active entry floor,
refreshed monthly. Exit occurs on delisting (no daily kline in month
M-1) or when the trailing median falls below **50% of the active entry
floor** — proportional hysteresis per Amendment 01/A1, so the band
scales with the floor rather than being pinned to the base value.

**4 · No-lookahead law.** Membership at month M is computed from data
strictly **before** M. First-kline dates are computed globally, which is
provably identical to cutoff-limited computation wherever it matters: a
symbol whose first kline is >= M has no data before M, its trailing
median is NaN, and every gate fails. Where the archive is missing a
symbol's earliest months, age is *understated*, entry is *later*, and the
error is conservative — never anti-conservative.

**5 · Escalation ladder, and its verification (R-U2-1).** The registered
rule: if mean monthly membership over the full eval window exceeds 30,
the entry floor steps $25M -> $50M -> $100M, mechanically and blind. The
ladder ends at the last registered floor; if the mean still exceeds the
cap there, that floor stands and the condition is logged loudly.

The measurement window is **not** a matter of reading. It is fixed by
`build_universe`, whose source was printed from Drive canon in the same
cell that consumed its numbers (M-024 law): the mean is
`membership.sum(axis=1).mean()` over the **entire** `build_membership`
index, which is `pd.date_range(cfg.eval_start, cfg.eval_end, freq="MS")`.
Printed from the canon module:

| quantity | value |
|---|---|
| `eval_start` .. `eval_end` | 2018-01-01 .. 2026-07-01 |
| registered months (the denominator) | **103** |
| `max_avg_membership` | 30.0 |
| `escalation_floors` | (25e6, 50e6, 100e6) |

Recomputed from the pinned membership artifact `b3_membership.parquet`
(**5921 B / `a4e7b47f779771fdb56ba0cd65c3a17caa5648412285a8911faca0cc3b8d90aa`**
— the same file `b3_drafts/passA/run_params.json` records as
`membership_sha`):

| quantity | value |
|---|---|
| spells / symbols | 203 / 151 |
| symbol-months (expansion vs `months` column) | 2622 / 2622 — reconciles |
| **mean over the registered 103-month grid** | **25.4563** |
| cap | 30.0 |
| **verdict** | **PASS — no escalation; the $25M floor stands at ladder rung 1** |
| in-sample leak | NONE |

This is consistent with the contemporaneous record of the live build
(Handoff v4 §1: floor $25M held at the first rung, avg 25.5, 203 spells /
151 symbols). **The universe as built is compliant with the registered
escalation rule.**

**6 · Disclosed limitation — measurement-window drift (R-U2-2).** The
guard is measured over 103 months; B3-1 evaluates 56 (A7-3). Over the
evaluated window alone, mean monthly membership is **34.9107** — 16%
above the cap the guard exists to enforce. The 30 near-empty months of
2018–2020 (1–2 members) pull the 103-month mean down by roughly nine
members.

This is **not a breach.** The registered rule was followed exactly and
the compliant floor is $25M. It is a design limitation: the guard's
measurement window and the evaluation window have drifted apart, so the
guard is not binding where the strategy is actually evaluated.

**The universe is NOT changed, and the reason is recorded so it cannot
be re-litigated after results exist.** Changing the floor now would be a
post-hoc universe change made after coverage figures are visible; it
would re-hash `b3_membership.parquet` and invalidate the Pass A artifact
pinned at A7-12. It is further recorded that escalation would *shrink*
the universe and *reduce* power on a test A7-5 already shows to be
severely power-constrained — which is a reason to distrust any argument
for escalating, not a reason to escalate. **A construction rule must
never be selected by its effect on the result.** Disclosed, registered in
the assumptions register, carried into the B3-1 verdict; universe
unchanged.

## A7-3 · Option 3 — the out-of-sample window

**Rule, not date.** The window start is derived mechanically and is not
a free parameter:

> `OOS_start = archive_floor + back` where `archive_floor = 2021-12-01`
> and `back = 1` day, the frozen `need_days` default.
> **`OOS_start = 2021-12-02`.**

Rationale. Before the floor, `oi_change` is NaN for every symbol without
exception, and NaN passes the veto by frozen law. Pre-floor setups
therefore execute **v3.1**, not v3.2.0. Evaluating them inside a v3.2.0
test would register one strategy while running two, with the switch date
set by Binance's publishing schedule — exogenous, non-economic, and
unrelated to any market state.

**The cost is recorded honestly and is not zero.** Option 3 discards 790
of 3185 deduped setups (24.8%) and removes the 2020–21 regime from the
sample entirely. A compression-momentum strategy's behaviour in a
melt-up is therefore **untested** by B3-1 and no claim about it may be
made from this study. The alternative — certifying a strategy that is
not one strategy — was judged worse. It is not a free trim.

Under Rule Z (A7-4) the evaluated sample is invariant to the choice
between 2021-12-01 and 2021-12-02, because Z independently requires the
`d-1` day. The date is declared explicitly regardless, so that the
window is derived and not chosen.

**Scope note added in v2:** the floor is universe-scoped (A7-2). The rule
above is correct for the evaluated universe; a universe that admitted a
major would require `archive_floor` to be re-derived per symbol.

## A7-4 · Rule Z — setup-level OI completeness (the deployability rule)

> **A setup is admitted to B3-1 if and only if `oi_change` is non-NaN at
> evaluation time.** Applied per setup, never per symbol. No threshold,
> no tuning parameter, no researcher discretion.

This is a **deployability** rule before it is a data rule. v3.2.0 cannot
be executed on an instrument whose open interest is unavailable: the veto
has no input. Including such setups measures a strategy that could not
have been traded.

Consequence: within B3-1, **v3.2.0 is v3.2.0 on 100% of evaluated
setups.** The structural break that Option 3 reduced from 31.8% to 9.1%
is closed to 0%.

**Z is operationally defined on the measured feature, not on a ledger
proxy.** `PRESENT_VERIFIED` in the acquisition ledger is necessary but
not sufficient for non-NaN `oi_change`: frozen `oi_at` returns NaN when
the nearest snapshot exceeds its staleness bound, and frozen
`attach_oi_change` returns NaN when the base observation is not strictly
positive. Admission is decided by the feature build, not by this
document. See A7-5.

**Disclosed composition effect.** Z is not a neutral filter. The setups
it excludes are concentrated in the zero-coverage cohort — predominantly
high-volatility meme-class names (SHIB, PEPE, BONK, FLOKI) and delisted
or re-listed legacy names. Z therefore changes the composition of the
evaluated universe, not merely its size. This is measured, not assumed
away, by D-G (A7-8).

## A7-5 · Sample of record — predicted, to be reconciled

Measured on `b3_drafts/passA/b31_setups_pre_oi.parquet` (3899 rows) with
`b3_eval.dedup_per_symbol_per_day` applied per registration L18-19:

| stage | setups |
|---|---|
| raw artifact | 3899 |
| after primary dedup | 3185 |
| after Option 3 window | 2395 |
| ledger-strict OI on `{d-1, d}` | 2176 |
| ledger-strict **and** free of `uniq<288` / `n_nonpositive>0` / `cadences>1` | 2053 |

**The admitted sample is therefore predicted to fall in [2053, 2176].**
The figure 2176 is an upper bound derived from a ledger proxy and is
**not canonised**. The exact count is whatever Rule Z admits when
`oi_change` is computed, and A7-16 obliges that count to be recorded and
reconciled against this bracket before any result is reported. Asserting
2176 as fact here would repeat M-016.

**Position saturation is the binding constraint on statistical power,
and it is severe.** The frozen `b31_backtest_config()` carries
`enforce_single_position=True` and `time_stop_bars=10` on 4h bars, so one
position is held across all symbols for up to 40 hours. Greedy occupancy
bounds on the 2395 post-floor candidates give **331 to 959 actual
trades**; the remainder resolve to `status="skipped_concurrent",
r_net=0.0` and carry no information. Between 60% and 86% of admitted
setups will never trade.

Zero-coverage cohort, fully classified (CELL D1 §6, 147 symbols, zero
errors): 5 resolve under a `1000` futures alias (SHIB, PEPE, BONK,
FLOKI, LUNC); 5 have never been listed on USDⓈ-M futures under any name
(BCHABC, EPS, TFUEL, WIN, WRX); 17 publish metrics but not on our
need-days, being pre-floor setups or post-need re-listings. 137 of 147
symbols publish. The accounting closes exactly.

**Registered cost parameters, printed from frozen canon 2026-07-28** so
that no downstream figure is computed against a misremembered value:
`b31_backtest_config()` = `taker_fee=0.0005`, **`slippage=0.0005`**,
`hot_atr_pct=80.0`, `hot_slippage_mult=2.0`, `time_stop_bars=10`,
`breakeven_at_R=None`, `exit_variant='A'`, `fixed_r_target=1.5`,
`enforce_single_position=True`. Two notes are recorded because both were
misstated in non-canon documents: (i) `slippage` is **0.0005**, not the
`0.0003` dataclass default — Handoff v6's cost passage understates it,
and the code is canon (Owner ruling 2026-07-28); (ii) `fixed_r_target`
is **inert** under `exit_variant='A'`, being read only in the `"B"`
branch at `backtest_engine.py:70`.

## A7-6 · D-F — PRIMARY REPORTED DIAGNOSTIC

**D-F  `oi_change` DECILE PROFILE.** Partition the admitted sample into
deciles of `oi_change` and report mean `r_net`, trade count, and
dispersion per decile.

Executed with `enforce_single_position=False` (Owner ruling R-A7-5), so
that the profile measures signal, not queue occupancy. The primary B3-1
run uses `b31_backtest_config()` untouched.

Rationale. The veto binarises a continuous variable at a frozen
threshold, discarding nearly all of the information in it. The decile
profile answers the prior question — does `oi_change` carry any
relationship to forward return — on the full admitted sample rather than
on the vetoed subset alone, which is roughly an order of magnitude more
observations.

**Binding constraint, pre-declared:** the frozen threshold is **not
re-tuned**, under any profile shape, at any time, for any reason.
Without this clause D-F is a threshold-optimiser and would void the
v3.2.0 freeze. Reported, never gated. No PASS is withheld and no FAIL
overturned on D-F.

Interpretation is pre-committed:
- monotone decline across deciles → the feature carries signal and the
  veto is a crude instrument for it;
- flat except the top decile → the veto captures a genuine tail effect;
- flat throughout → the veto's premise is unsupported and reversion of
  v3.2.0 to v3.1 becomes the parsimonious position.

## A7-7 · D-E — SECONDARY REPORTED DIAGNOSTIC, CONFOUND DISCLOSED

**D-E  UNPAIRED PORTFOLIO COUNTERFACTUAL.** Run the admitted sample
twice under the frozen `b31_backtest_config()`, once with the OI veto
active and once with it disabled, and report both portfolio metric sets.

**Queue-mechanics confound, disclosed in advance and non-removable:**
because `enforce_single_position=True`, rejecting a setup frees the
position slot and admits a later setup that the unvetoed arm discarded as
`skipped_concurrent`. The two arms therefore differ in trade
**composition**, not by subtraction. v3.2.0's trade set is **not** a
subset of v3.1's.

Two consequences follow and both are recorded:
1. D-E is **not a paired test**. No paired statistic may be computed on
   it and no variance reduction may be claimed from pairing.
2. The veto can improve portfolio outcomes purely by altering slot
   occupancy, with no requirement that `oi_change` predict anything.
   **D-E cannot attribute its own result.**

D-E answers what a trader experiences. D-F answers whether the feature
works. Neither substitutes for the other. Reported, never gated.

## A7-8 · D-G — EXCLUSION-COHORT DIAGNOSTIC

**D-G  EXCLUDED-SETUP EXPECTANCY.** Report expectancy, trade count and
dispersion for the setups Rule Z excludes (predicted 219 to 342),
evaluated under v3.1 rules since the veto cannot be computed for them.

Rationale. Rule Z is correct as a deployability constraint but is not
composition-neutral (A7-4). If the excluded cohort's expectancy differs
materially from the admitted sample's, then Z is doing work to the
headline result and that work must be visible rather than inferred.
D-G makes the composition effect a measurement.

Reported, never gated. D-G is explicitly **not** a case for readmitting
the excluded setups; they remain undeployable regardless of their
historical expectancy.

## A7-9 · Resampling specification

Two procedures, for two different objects. Both pre-declared in full;
neither is tunable after the fact.

**(a) D-F and all per-setup statistics — cluster bootstrap on dates.**
Setups are not independent: crypto cross-correlation is high and
compression setups cluster on market-wide dates. On the admitted sample
the observed structure is K = 533 distinct UTC dates, maximum 33 setups
on a single date, Kish effective N ≈ 241 against a nominal N of 2176 —
a t-statistic inflation of roughly **2.0x** if independence is assumed.

Procedure: resample K dates with replacement from the K observed dates,
take **all** setups on each sampled date, recompute the statistic.
`B = 10000`, `seed = 7`. Report percentile confidence intervals.

**(b) Portfolio metrics — moving-block bootstrap on the trade sequence.**
The single-position rule already enforces at least 40 hours between
trades, so the traded series is near-unclustered by construction and
date resampling is the wrong instrument. Serial dependence in the equity
path is preserved instead by blocks.

Procedure: moving-block bootstrap over the time-ordered trade sequence,
block length `L = ceil(N_trades ** (1/3))`, `B = 10000`, `seed = 7`.
L is a formula, never a chosen integer.

**Interaction with frozen code.** `backtest_engine.compute_metrics`
already carries its own Monte Carlo (`n_mc=10000, seed=7`). It is
retained unchanged and remains authoritative for any gated figure. The
procedures above are **additional and reported separately**. Where the
two address the same quantity, the frozen procedure governs the gate and
the bootstrap is disclosure only. No frozen code is modified.

## A7-10 · Pre-declared power analysis

Recorded **before** any result exists, so that an inconclusive outcome
cannot later be read as support.

Minimum detectable effect, 80% power, two-sided α = 0.05:

> primary, one-sample: `MDE = 2.8016 * sigma_r / sqrt(N_trades)`
> D-F, two-sample:     `MDE = 2.8016 * sigma_r * sqrt(1/n1_eff + 1/n2_eff)`

where `n_eff` is the Kish effective N from A7-9(a), not the nominal
count. `sigma_r` is the realised dispersion of `r_net` and is not
assumed here.

Pre-committed obligations:
1. Realised `sigma_r`, `N_trades`, `n1_eff`, `n2_eff` and both MDEs are
   reported **alongside** every result, in the same table.
2. **An inconclusive D-F is not evidence that the veto works.** If the
   realised MDE exceeds any plausible effect size, the finding to report
   is that the veto is untestable at this sample size, and the
   parsimonious response is reversion to v3.1 rather than retention of
   an unmeasurable component.

Expectation on present figures, stated in advance so it cannot be
adjusted later: the primary test at 331–959 trades is adequately powered
to distinguish positive expectancy from zero. The veto-attribution test
is **not** expected to be adequately powered, because the effective
sample for it is the date-clustered subset the veto actually rejects.

## A7-11 · Scope limitation

B3-1 as designed can answer: **does v3.2.0 exhibit positive expectancy
out of sample on the deployable universe?**

B3-1 as designed cannot answer: **is the OI veto why?** D-F and D-E are
evidence toward that question and are not a test of it. A PASS on the
primary result **does not validate the veto** and may not be reported as
doing so.

Added in v2, following from A7-2A: B3-1 also cannot answer anything about
the in-sample six, which are excluded by construction, nor about the
2018–2021 regime, which A7-3 removes, nor about behaviour at a universe
breadth different from the one measured in A7-2A §6.

## A7-12 · Artifact pins

| artifact | pin |
|---|---|
| `b3_drafts/passA/b31_setups_pre_oi.parquet` | 3899 rows; content sha256 `cd89d8640a83e7742b672736ccfab73bafcc7a89fb0541bc1b085b7033ea1845` |
| same, file bytes | 289752 B; file sha256 `1ea56b28335056ce1eaccd36879e2ef574813a663d03793edc6c954fe40c083d` — **advisory only** |
| `oi_cache/_acquisition_ledger.csv` | 1050411 B, 5902 rows, 147 symbols |
| `b3_oi.py` | 17213 B / `8ae0388343b713aaeda9bad807a05fcfb92e9a68fec604ee68cd3942b5505d17` |
| `universe.py` (added v2) | 24099 B / `a0fde18f0a8673c3df87aef75830fc44b489589ce3d24dd1a99bd09b50f5b80e` |
| `b3_membership.parquet` (added v2) | 5921 B / `a4e7b47f779771fdb56ba0cd65c3a17caa5648412285a8911faca0cc3b8d90aa`; 203 spells / 151 symbols / 2622 symbol-months |

**Content pin governs (Owner ruling R-C1-1).** It is computed as: sort by
`(symbol, dt)`, serialise `dt` as `%Y-%m-%dT%H:%M:%SZ`, write CSV with
`float_format='%.10g'` and no index, sha256 the bytes. Parquet file bytes
are not stable across pyarrow versions; the file sha is retained as a
secondary signal and its drift is a finding, not a stop.

**Note on the two `universe.py` / `b3_membership.parquet` pins:** the
16-hex prefixes were measured directly by CELL U3; the full digests above
are transcribed from the R1 pin block and Handoff v6 §1 respectively and
must be confirmed at install by `sha256sum` before this pin table is
treated as governing.

## A7-13 · Deferred, not rejected — the alias map (Y)

A `1000`-prefix spot→futures symbol map would recover 292 of 358
post-floor zero-coverage need-days across SHIB, PEPE, BONK, FLOKI and
LUNC, at 100% recovery on all five.

**Declined for B3-1** on three grounds: it introduces a new join key
between a spot-derived universe and a futures metrics archive, changing
the data a frozen strategy's veto observes; it requires re-acquisition;
and given position saturation of 60–86%, the marginal effect of roughly
160 additional highly-correlated setups on the traded series is close to
zero. **Deferred for future universe expansion**, to be taken up as its
own amendment with its own pre-declaration, not folded into B3-1.

## A7-14 · Non-effects

Nothing in this amendment modifies frozen v3.2.0 code, the
`v3_2_0_frozen/` archive, any threshold, the spike whitelist, the
in-sample six, or `b3_oi.py`. `oi_expansion_veto`'s law — NaN passes, the
veto requires evidence — is untouched; Rule Z operates upstream by
deciding admission, never by altering the veto. D-B is unaltered. No
acquired data is refetched, modified or deleted. `b31_backtest_config()`
is used unmodified for the primary run; `enforce_single_position=False`
is authorised for D-F only and for no gated figure.

**Added in v2:** A7-2A is a *record* of the registered universe rule, not
an amendment to it. No floor, hysteresis ratio, age gate, exclusion class
or escalation threshold is changed by this document, and
`b3_membership.parquet` is not regenerated. The universe stands exactly
as built.

## A7-14A · Disclosure set — the A-05 §A5-5 debt, discharged (NEW in v2.1)

A-05 §A5-5 adopted four disclosure items and stated that "their operative
text is as recorded in v6 §6". v2 recorded that this cross-reference was
defective for three of the four. **Owner ruling 2026-07-28** designated
the operative source for each. **Three of the four are transcribed
verbatim; item 2 is transcribed as amended by a second Owner ruling of
the same date, with the change and its derivation recorded beneath it.**
The debt is discharged. These are disclosure items: they are reported
with the B3-1 verdict and **none of them gates**.

**1 · E-2** — operative source: `qss1_handoff_v4_ERRATUM_01.md`, item E-2.

> ## E-2 · A-C3 RESOLVED — closed-negative
> **[F]** `v3_2_0_frozen/` holds 28 entries including **18 .py files**.
> The hypothesis that frozen-ness might be documentary only is
> **falsified**. **[F]** Stronger result: every module on the v3.2.0
> strategy path is byte-identical between archive and working copy —
> `data_layer`, `feature_engine`, `momentum_detector`, `setup_detector`,
> `backtest_engine`, `oi_features`, `event_filter`, plus their tests.
> **The v3.2.0 strategy code has not drifted.** **[F]** Three divergences,
> all outside the strategy path: `fetch_binance_vision.py` (archive 3985
> / d5d759d0 vs working 9419 / f5d23328), `universe.py` (21519 /
> 01471ca0 vs 24099 / a0fde18f), `test_universe.py` (archive 16804 /
> 6d7c7914). **[F]** `b3_adapter.py` and `test_b3_adapter.py` are
> correctly absent (B3-era, post-freeze).

*Editorial note, not part of the verbatim text:* the `universe.py`
working-copy pin quoted above (24099 / a0fde18f) is independently
confirmed by CELL R1 and CELL U3 and by A7-12.

**2 · HOT-window inertia** — operative source:
`qss1_handoff_v6_2026-07-26.md` §1, **as amended by Owner ruling
2026-07-28**. This block is the one exception to verbatim transcription
in this section; the amendment and its derivation are recorded
immediately below it.

> - **HOT slippage multiplier is INERT: 3/3899 = 0.1%.** `hot_atr_pct=80`
>   cannot fire for a compression-breakout strategy — compression requires
>   low atr_pct and one ignition bar cannot move a 540-bar percentile past
>   the 80th. The cost model is effectively a flat 0.20% round trip
>   throughout, in-sample as well. Disclosure candidate.

**Amendment record (M-016 derivation shown).** The source text reads
"0.16% round trip". That figure is `taker_fee=0.0005` plus
`slippage=0.0003` = 0.0008 per side, 0.0016 round trip = 0.16%. **0.0003
is the `BacktestConfig` dataclass default, not the registered B3-1
value.** `b31_backtest_config()`, printed from frozen canon 2026-07-28
and recorded at A7-5, carries `slippage=0.0005`:

> 0.0005 fee + 0.0005 slippage = 0.0010 per side
> 0.0010 × 2 = 0.0020 round trip = **0.20%**

Owner ruling 2026-07-28 directs that the amended figure stand in canon
and the 0.16% reference be removed from the adopted text. The inertia
claim itself is unaffected — a flat cost is flat at either value; only
the magnitude changes. **The source document
`qss1_handoff_v6_2026-07-26.md` is not amended by this act and still
reads 0.16%**; the divergence between canon and that non-canon handoff
is recorded here deliberately rather than resolved by editing a document
this amendment has no authority over.

**3 · Criterion (iii) weakness under the observed concentration** —
operative source: `qss1_handoff_v6_2026-07-26.md` §1.

> - Concentration mild: top 10 symbols hold 26.0%, best single symbol 3.2%
>   — so criterion (iii)'s leave-one-out-on-best-symbol is a WEAK test at
>   this breadth. Disclosure candidate.

**4 · A-C7 L1 independence** — operative source:
`qss1_handoff_v6_2026-07-26.md` §6, item 5.

> 5. **A-C7 L1 independence — NOW QUANTIFIED: 19 of 21 spike-branch
>    admissions came through L1**, which re-reads the same zips the caches
>    were built from. A PASS must not be read as second-source-corroborated.

**Standing of this section.** These four join, and do not replace, the
disclosure set carried at §6 of the handoff lineage and the RS2-7
obligations. Transcription here moves them from a non-canon pointer into
canon; it does not alter their content, with the single exception of
item 2's cost figure, amended on Owner ruling and recorded as such.
Where a source text conflicts with canon code, **the code governs**
(R-C1-1 reasoning, extended by Owner ruling 2026-07-28 on `slippage`).

## A7-15 · Open, and blocking signature

1. ~~**BTCUSDT.** Absent from the 147-symbol evaluation universe while
   publishing 2155 unbroken days from 2020-09-01. Stage of exclusion
   unknown.~~ — **STRUCK in v2.** The exclusion is neither accidental nor
   a stage artifact: it is the registered `IN_SAMPLE_BASES` rule at
   `universe.py:88,133`, printed from Drive canon by CELL U3 as
   `{BNB, BTC, ETH, PAXG, SOL, XRP}`. Verified in the same cell: zero of
   the 151 member symbols matches any of the six; the holdout is intact.
   **The universe is not wrong and the figures above are not
   provisional.** See A7-2A §2.

2. ~~**Pre-rollout coverage for other majors.** Whether ETH, BNB, SOL and
   others also carry pre-2021-12-01 metrics is unmeasured.~~ — **STRUCK
   in v2, on scope rather than on measurement, and the distinction is
   recorded honestly.** The premise that a major publishing early would
   make the floor "per-symbol rather than global" is granted: BTCUSDT
   *does* publish from 2020-09-01, so the rollout **was** staged and the
   floor is **not** an exchange-global fact. It does not follow that
   A7-3 requires restatement, because A7-3 governs only the evaluated
   universe, from which every major is excluded by A7-2A §2. Within the
   147, absence before 2021-12-01 is 100%. Pre-rollout coverage for ETH,
   BNB and SOL remains **unmeasured and moot**; it becomes live again if
   and only if a future amendment admits a major, and A7-2 now carries
   that condition explicitly.

3. ~~**A-05 §A5-5 debt, inherited from A-06 §A6-6 and STILL
   UNDISCHARGED.**~~ — **DISCHARGED in v2.1.** A-05 §A5-5 adopts four
   disclosure items and states their operative text "is as recorded in
   v6 §6". v2 recorded that this cross-reference is **defective for three
   of the four**: only *A-C7 L1 independence* is in v6 §6 (item 5);
   *HOT-window inertia* and *criterion (iii) weakness* are in v6 **§1**,
   the latter marked only "Disclosure candidate"; *E-2* is in neither.
   The defect is recorded here rather than erased, because A-05 is signed
   canon and its reference remains wrong on its face. Owner ruling
   2026-07-28 designated the operative source for each — v6 §1 for the
   two, `qss1_handoff_v4_ERRATUM_01.md` for E-2, v6 §6 item 5 for A-C7 —
   and all four are transcribed at **A7-14A** — three verbatim, item 2
   as amended by the cost ruling of the same date. The debt is
   discharged. **No longer blocking.**

4. **`spill` semantics.** 1193 of 4050 present day-rows carry
   `spill=True` (29.5%). The field has never been interpreted. Not
   blocking, but it should not remain unexamined indefinitely.

## A7-16 · Sign-off and registration acts

Owner signature line: ____________  date: __________

On signature, in order, each byte-verified: (1) this file births to
`/qss1/qss1_b3_amendment_07.md`; (2) A-07 **v1** (20136 B /
`d8da4c65…`) and A-06 are marked superseded in place in `b3_drafts/`,
their text untouched; (3) D-A and D-C are retired and D-F, D-E, D-G
become reported-not-gating diagnostics for B3-1 alongside D-B; (4) the
content pin of A7-12 becomes the governing pin for the Pass A artifact,
and the two pins added in v2 are confirmed by `sha256sum` at install;
(5) a delivery-ledger entry for A-07 v2 is recorded in
`qss1_delivery_ledger.md`; (6) **CHANGED in v2** — the mistakes register
is brought current per the Owner numbering ruling of 2026-07-28: the
register stands at M-023, the three unwritten chat-label entries take
slots **M-024, M-025, M-026**, and the arbiter-source rule ("the
arbiter's source prints before any number it produced is consumed") is
registered as **M-027**; all four are confirmed present in
`qss1_mistakes_register.md` before this act completes; (7) the
assumptions register carries the A7-2A §6 measurement-window-drift entry
(R-U2-2); (8) the queue advances to the feature build and Pass C.

**Reconciliation obligation (A7-5).** The realised admitted-sample count
under Rule Z is recorded against the predicted bracket [2053, 2176] in
the same session in which it is first computed, before any expectancy is
reported. A count outside the bracket is an incident, not a footnote.

**State of the blocking set at delivery of v2.1.** A7-15 item 1 STRUCK,
item 2 STRUCK, item 3 DISCHARGED, item 4 explicitly non-blocking. **The
blocking set is empty.** This is a statement of fact about the four
items, not a recommendation to sign: whether the amendment is adequate
is the Owner's determination and no part of this document may be read as
the assistant ratifying it.

**Two open matters carried forward, neither blocking, both recorded so
they cannot be discovered later as surprises.** (i) A7-15 item 4,
`spill` semantics, remains uninterpreted. (ii) Handoff v6's cost passage
and A-05 §A5-5's cross-reference are both defective as written and both
remain uncorrected **in their own files**; this amendment records the
defects and supplies the governing values, but does not amend those
documents, and no act in A7-16 does either.
