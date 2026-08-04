# QSS-1 Batch 3 — B3-1 VERDICT
Status: DRAFT pending Owner signature. On signature this file births to
`/qss1/qss1_b31_verdict.md` as canon and the acts in V-14 execute.

**Append-only.** Nothing in this document modifies
`qss1_b3_amendment_07.md` (A-07 v2.2, 38472 B / sha256
`9f022ec2b7f8dcc2abb158cf295cc7ecbb7a0bfe3ec5cade063436c7cf853660`) or
`qss1_b3_amendment_07_ERRATUM_01.md` (10124 B / sha256
`319b8880cb19045b0f135b4b37c86d285a0b425444353a86775b77411993fa9c`).
Both were re-verified at their signed hashes after execution and again
after an uncontrolled bulk sync on 2026-07-29; this verdict rests on
inputs confirmed unchanged.

Authority chain: B3-1 registration (`qss1_batch3_registration.md`) ->
A-05 §A5-3 diagnostics -> A-07 v2.2, Owner-signed 2026-07-28 ->
ERRATUM 01, Owner-signed 2026-07-29 -> Pass C execution (CELLS C1–C5,
V1) -> this verdict.

**Every figure below was produced by a cell whose output is in the
session record.** No figure is asserted from memory (M-023).

---

## V-0 · Purpose

B3-1 asked one question, fixed in advance at A7-11: **does v3.2.0
exhibit positive expectancy out of sample on the deployable universe?**
This document records the answer against the criteria registered before
any `r_net` existed, records four diagnostics that were always
reported and never gated, and records what the study cannot establish.

## V-1 · The registered decision rules, evaluated

The registration fixed a viability gate, three pass criteria and an
ambiguity zone. All four are evaluated. None was altered after results
existed.

| rule | registered | measured | outcome |
|---|---|---|---|
| viability gate | < 150 setups -> stop and log | 356 filled trades | **PASSES on count** |
| (i) pooled expectancy after costs | >= +0.05 R | **+0.03130 R** | **FAIL** |
| (ii) 2023-2026 subsample | > 0 | +0.02673 R, n=246, t=0.53 | **PASS, vacuously** |
| (iii)a symbols n>=10 positive | >= 60% | **4 of 8 = 50.0%** | **FAIL** |
| (iii)b leave-one-out best symbol | pooled > 0 | +0.02009 R, n=351 | PASS |
| (iii)b leave-one-out best year | pooled > 0 | +0.01464 R, n=292 | PASS |
| ambiguity zone | +0.03 to +0.05 R -> logged verdict, **not a re-run** | +0.03130 R **in zone** | **triggered** |

**The strategy does not meet the registered pass bar.** Criterion (i)
fails and lands in the ambiguity zone; criterion (iii) fails outright on
its breadth test. The registration's stated consequence for the
ambiguity zone — a logged verdict rather than a re-run — is honoured:
B3-1 is not re-run, and no gate was loosened.

**The viability gate was incapable of resolving the criterion it
gated.** At the realised sigma of 0.7866, the gate's own minimum of
N=150 implies MDE = **0.1799 R**, and the realised N=356 implies MDE =
**0.1168 R**. Resolving criterion (i)'s +0.05 R threshold at 80% power
requires **1,943 trades**. A count threshold of 150 would therefore have
certified as "viable" a test that could not distinguish a passing result
from a failing one by a factor of 3.6. This is recorded as the central
platform finding of Batch 3 and is the basis of V-12.

**Criteria (ii) and (iii) were also underpowered, and this was not
noticed at registration.** Criterion (ii) is a bare `> 0` test at
t = 0.53; a series with no edge passes it approximately half the time.
Criterion (iii)a was decided on **8 eligible symbols** — 78 symbols
carried fewer than 10 trades and were excluded — and a set of eight
symbols each independently 50/50 passes a `>= 60%` threshold
**36.3%** of the time. The single-position rule that starved the primary
test of trades starved the breadth criterion of symbols by the same
mechanism. **All three registered criteria were unresolvable, not only
the headline one.**

## V-2 · Sample construction and integrity

| stage | count | pre-declared |
|---|---|---|
| Pass A artifact | 3899 | 3899 (A7-12 content pin `cd89d864…`) |
| after `dedup_per_symbol_per_day` | 3185 | 3185 |
| after Option 3 window (`OOS_start` 2021-12-02) | **2392** | 2392 (ERRATUM 01 E01-3) |
| admitted by Rule Z (`oi_change` non-NaN) | **2174** | bracket [2053, 2176] — **inside** |
| excluded cohort (D-G) | **218** | 216–339 (ERRATUM 01 E01-4) — **inside** |

**Positional alignment was proven before any `oi_change` was computed.**
CELL C1 verified `dt == feats[symbol]["timestamp"].iloc[bar]` across all
2392 candidates: **zero violations, zero rebuild failures**, with
`pad_bars = 2232` read from `b3_drafts/passA/run_params.json` rather
than assumed. The D-4 misindexing class — which silently corrupts 25.2%
of setups and which the A7-5 count gate structurally cannot detect —
did not occur. CELL C3 and CELL C4 re-verified the same invariant on the
**feature** frames, where `build_features` was confirmed to preserve row
count and order.

`enforce_single_position` semantics were preserved across per-spell
frames by keying `feats` on a composite `SYMBOL#spell` (Owner ruling
2026-07-29), so `run_backtest` executed as a **single global call** with
one `busy_until` spanning all symbols. No frozen code was modified and
no frozen logic reimplemented. CELL C4 confirmed Arm A reproduces the
primary run exactly on the filled set.

## V-3 · The primary result

`b31_backtest_config()` untouched: `taker_fee=0.0005`,
`slippage=0.0005`, `hot_atr_pct=80.0`, `hot_slippage_mult=2.0`,
`time_stop_bars=10`, `breakeven_at_R=None`, `exit_variant='A'`,
`enforce_single_position=True`. Frozen `compute_metrics`,
`n_mc=10000`, `seed=7`.

| metric | value |
|---|---|
| setups presented / filled | 1120 / **356** |
| skipped_concurrent | 764 (68.2%; A7-5 predicted 60–86%) |
| **expectancy_R** | **+0.03130** |
| win_rate | 0.5084 |
| avg_win_R / avg_loss_R | +0.7152 / −0.6760 |
| profit_factor | 1.094 |
| total_R | +11.14 |
| max_dd_R_hist / max_dd_R_mc95 | **19.82** / 19.36 |
| longest_loss_streak | 7 |
| avg_bars_held | 7.1 of 10 |
| exit_mix | time 154 · tp 118 · sl 83 · sl_pessimistic_bothtouch 1 |

Derived, over the 4.58-year OOS window: **77.7 trades/year, +2.43 R/year,
annualised Sharpe ≈ 0.35, max drawdown ÷ total return = 1.78.** The
strategy spent 1.78 times more in peak drawdown than it earned in total.
`max_dd_R_mc95` at 19.36 confirms the realised drawdown was not an
unlucky ordering but typical of this return distribution.

**Concentration.** OPUSDT contributed **+4.092 R from 5 trades** — 1.4%
of the trade count producing **36.7%** of total return. Removing it
drops pooled expectancy 35.8%, from +0.03130 to +0.02009. Criterion
(iii)b passes only because it asks `> 0`; it was never written to detect
magnitude, and the magnitude is the finding.

**Annual sign instability.** 2022 +0.031 · **2023 −0.095** · 2024 +0.107
· 2025 +0.061 · 2026 +0.031 — a **0.203 R spread** across years on a
claimed 0.031 R edge. The positive total is 2024 and 2025 offsetting a
losing 2023.

## V-4 · A7-10 obligation table — realised power

A7-10 pre-committed that realised `sigma_r`, `N_trades`, `n1_eff`,
`n2_eff` and both MDEs be reported **in the same table as every
result**. Discharged here.

| cohort | N | mean r_net | sigma_r | MDE (80%, α=.05) | t | detectable |
|---|---|---|---|---|---|---|
| primary / Arm A | 356 | +0.03130 | 0.7866 | 0.1168 | 0.75 | **False** |
| Arm B (veto off) | 454 | +0.01818 | 0.8073 | 0.1062 | 0.48 | **False** |
| D-F unconstrained | 2174 | +0.02620 | 0.7887 | 0.0474 | 1.55 | **False** |

Two-sample, `MDE = 2.8016 · sigma · sqrt(1/n1_eff + 1/n2_eff)`:

| comparison | n1 / n2 | n1_eff / n2_eff | diff | MDE | detectable |
|---|---|---|---|---|---|
| D-F decile 0 vs 9 | 218 / 218 | **24.1 / 24.1** | +0.01935 | 0.59378 | **False** |
| veto-pass vs veto-reject | 1120 / 1054 | 123.8 / 116.5 | −0.04469 | 0.28520 | **False** |

**A7-10's pre-declared expectation is falsified.** A-07 recorded, in
advance and so it could not be adjusted later: *"the primary test at
331–959 trades is adequately powered to distinguish positive expectancy
from zero."* The study landed at 356 trades — inside that range — with
an MDE 3.7× the observed effect. **The test was not adequately powered,
and this was computable at registration time** from an in-sample sigma
and A7-5's own predicted N.

Sample sizes the observed effects would require at 80% power:
**4,957 trades** to resolve +0.0313 R; **7,136 setups** to resolve
+0.0262 R — approximately **15 years** of history at the realised rate
of 475 setups/year, against the 4.58 years available.

## V-5 · Diagnostics — reported, never gated

**D-F · `oi_change` decile profile (A7-6, primary diagnostic).**
Executed at `enforce_single_position=False` per R-A7-5, on all 2174
admitted setups. **Zero of ten deciles reaches its own MDE.** The largest
|t| anywhere in the profile is 1.69 (decile 3), below 1.96 uncorrected
and far below the ≈2.81 that ten simultaneous comparisons require. The
profile is **flat within noise** and carries no structure.

A7-6's pre-committed readings were three: monotone decline, flat except
top decile, or flat throughout. The observed profile is the third. **But
the finding recorded here is A7-10's, not A7-6's** — see V-10. The
extreme-decile comparison has an effective N of **24.1 per side**; it
could not have detected structure had structure existed.

**Binding constraint honoured:** the frozen `oi_change` threshold was
not re-tuned, under this profile shape or any other. It is recorded that
the veto-pass vs veto-reject point estimate is **−0.04469** — nominally
in the direction of "the veto excluded better setups" — and that this
estimate sits **6.4× below its own noise floor** of 0.28520. It is not a
finding and may not be reported as one.

**D-B · liquidity tercile split (A-05 §A5-3, verbatim spec).** Terciles
of trailing 20-bar median USD volume (volume × close on the 4h bar) at
the setup bar, computed over the pooled admitted set; expectancy from
the primary run.

| tercile | median USD / 4h bar | n | mean r_net | MDE |
|---|---|---|---|---|
| thin | 1,034,187 | 109 | +0.01979 | 0.2171 |
| mid | 2,088,888 | 114 | +0.05336 | 0.2012 |
| liquid | 5,031,622 | 133 | +0.02182 | 0.1920 |

No tercile approaches its MDE. There are no microcaps: the thin tercile
median is ~$1.03M per 4h bar. Not a cost diagnostic — cost drag was
measured flat at 0.030 R across all three terciles.

**D-E · unpaired portfolio counterfactual (A7-7).** Both arms under the
frozen config.

| metric | Arm A (veto on, v3.2.0) | Arm B (veto off, v3.1) |
|---|---|---|
| presented / filled | 1120 / 356 | 2174 / 454 |
| expectancy_R | +0.03130 | +0.01820 |
| profit_factor | 1.094 | 1.052 |
| total_R | +11.14 | +8.26 |
| max_dd_R_hist / mc95 | 19.82 / 19.36 | 19.96 / **24.47** |
| longest_loss_streak | 7 | 9 |
| Sharpe (annualised) | 0.351 | 0.224 |
| max_dd ÷ total_R | 1.78 | **2.42** |

Unpaired difference +0.01310, SE 0.05633, **t = 0.23**. The arms are
indistinguishable.

**A7-7's non-subset claim, measured:** filled in A only **153**, in B
only **251**, in both **203**. A is **not** a subset of B. 43% of the
veto arm's trades are trades the no-veto arm never took. The arms differ
in trade *composition*, not by subtraction, exactly as pre-declared.
**D-E cannot attribute its own result**, and no paired statistic has
been computed on it.

**D-G · excluded-cohort expectancy (A7-8).** 218 Rule-Z-excluded setups
under v3.1 rules, frozen config: 152 filled, expectancy **+0.11809 R**,
sd 0.8215, **MDE 0.1867**, profit_factor 1.369, total_R +17.95,
max_dd_R_hist 6.84.

D-G is **not significant alone** (t = 1.77, below its own MDE) and **not
significantly different from the primary** (diff +0.08679, SE 0.07860,
t = 1.10). It ran through a different queue — fill rate 0.697 against
the primary's 0.318 — and its cohort is concentrated in the meme-class
and delisted names A7-4 disclosed. Three competing explanations, no
power to separate them. Per A7-8 this is **not** a case for readmitting
the excluded setups; they remain undeployable regardless of expectancy.

## V-6 · Resampling (A7-9) and E01-5 discharge

Cluster structure recomputed on the realised admitted sample, per
ERRATUM 01 E01-5, superseding A7-9's 12-01 figures:

| quantity | A7-9 (at 12-01) | realised (at 12-02) |
|---|---|---|
| K distinct UTC dates | 533 | **532** |
| max setups on one date | 33 | **33** |
| nominal N | 2176 | **2174** |
| Kish n_eff = N²/Σm² | ~241 | **240.3** |
| design inflation √(N/n_eff) | — | **3.01×** |

**(a) Date-cluster bootstrap**, B=10000, seed=7, resampling K dates with
replacement and taking all setups on each: D-F pooled expectancy
observed +0.02620 R, **95% CI [−0.04784, +0.09758]**, **CI excludes
zero: False**. The cluster interval is **2.19× wider** than the naive
±1.96 SE interval of [−0.00695, +0.05936]. Cluster-adjusted, the pooled
edge carries **t ≈ 0.51**.

**(b) Moving-block bootstrap** on the trade sequence, L = ceil(N^⅓) = 8,
B=10000, seed=7:

| arm | expectancy 95% | total_R 95% | max_dd_R 95% |
|---|---|---|---|
| A | [−0.0537, +0.0990] | **[−19.12, +35.23]** | [+6.15, +28.01] |
| B | [−0.0570, +0.0905] | [−25.89, +41.10] | [+7.95, +35.70] |

Arm A's total-return interval spans **−19.12 to +35.23 R**. A loss of
19 R over the OOS window is within the resampling distribution of the
observed +11.14 R.

Frozen `compute_metrics` remains authoritative for any gated figure;
these intervals are disclosure only, as A7-9 pre-declared.

## V-7 · Clause-by-clause against A-07's pre-declarations

| clause | pre-declared | outcome |
|---|---|---|
| A7-2 archive floor 2021-12-01, universe-scoped | staged rollout, 100% absence within the 147 | **HELD** |
| A7-2A §2 in-sample six excluded | zero of 151 member symbols matches | **HELD** — holdout intact |
| A7-2A §5 escalation, 103-month window | mean 25.4563 ≤ 30.0, $25M rung 1 | **HELD** |
| A7-2A §6 guard-drift disclosed, universe unchanged | universe not regenerated | **HELD** |
| A7-3 `OOS_start` = 2021-12-02, derived not chosen | applied; rationale retracted by E01-2 | **HELD as a rule** |
| A7-4 Rule Z, per setup, no threshold | 2174 admitted on computed `oi_change` | **HELD** |
| A7-4 veto operative on 100% of evaluated setups | 0 NaN in the admitted sample | **HELD** |
| A7-5 admitted count in [2053, 2176] | 2174 | **HELD** |
| A7-5 saturation 60–86% | 68.2% | **HELD** |
| A7-5 trades 331–959 | 356 | **HELD** |
| A7-6 D-F primary, threshold not re-tuned | reported; threshold untouched | **HELD** |
| A7-7 D-E not a paired test | no paired statistic computed | **HELD** |
| A7-7 v3.2.0's trade set not a subset of v3.1's | measured: 153 A-only | **HELD, measured** |
| A7-8 D-G predicted 216–339 (as corrected) | 218 | **HELD** |
| A7-9 resampling procedures | executed as specified, untuned | **HELD** |
| **A7-10 "primary test adequately powered"** | MDE 3.7× the effect | **FALSIFIED** |
| A7-11 scope limitation | honoured; see V-9 | **HELD** |
| A7-12 artifact pins | re-verified post-sync | **HELD** |
| A7-14 no frozen code modified | `sha256sum -c` 7/7 OK on the frozen archive | **HELD** |
| A7-14A disclosure set | carried into this verdict | **HELD** |

**One pre-declaration failed: A7-10's power expectation.** Every other
clause held. The pre-registration machinery worked; the power analysis
inside it was never evaluated numerically.

## V-8 · The out-of-population confound — formally recorded

**v3.2.0 was developed on the six in-sample bases {BTC, ETH, SOL, BNB,
XRP, PAXG} and validated on 151 alts from which those six are excluded
by registered rule.** These are different liquidity regimes, different
microstructure and different volatility populations.

**Consequence, recorded so it is not discovered later:** a null result
on B3-1 is ambiguous between *"the strategy has no edge"* and *"the
edge does not transfer from majors to alts."* B3-1 was never designed to
separate these, and it cannot. A7-11 records that B3-1 cannot speak to
the majors; it does not record that this **confounds the interpretation
of the null itself**. That gap is closed here.

This confound applies symmetrically: a *passing* result would have been
equally confounded, and would have licensed no claim about deployment on
majors. It is recorded now, with a null in hand, on the same terms it
would have been recorded with a pass.

**Owner-adopted diagnosis, recorded as adopted and not as measured.**
The Owner has adopted in-sample selection noise as an official diagnosis
(ruling 2026-07-29): v3.2.0 = v3.1 + a veto, both arrived at through
in-sample exploration on six symbols, and an OOS expectancy
indistinguishable from zero is what selection noise predicts. **This is
a hypothesis consistent with the evidence, not a measurement.** The
number of variants explored before v3.2.0 was frozen has never been
counted, and without that count the selection hypothesis cannot be
quantified. It is recorded as the Owner's adopted reading, so labelled.

## V-9 · What B3-1 does not establish

1. **It does not establish that the OI veto is worthless.** The
   veto-attribution test had an effective N of 24 per side at the decile
   extremes and 124/117 at the veto boundary. **The veto was not tested
   and found empty; it was untestable at this sample size.**
2. **It does not establish that compression momentum has no edge.** It
   establishes that any edge is smaller than 0.047 R and that the study
   could not resolve it. The cluster-adjusted interval
   [−0.04784, +0.09758] is consistent with a real edge of +0.09 R and
   with a real loss of −0.05 R.
3. **It says nothing about the in-sample six**, which are excluded by
   construction, nor about the 2018–2021 regime, which A7-3 removes,
   nor about behaviour at a different universe breadth (A7-2A §6).
4. **It does not validate any exit or cost parameter.** The observation
   that `avg_win_R = 0.7152` against a structure target with 43.3% of
   exits at the 40-hour time stop is a structural lead, **not a finding
   of this study**, and acting on it inside B3-1 would be post-hoc
   tuning of a frozen parameter on the study's own OOS data.

## V-10 · VERDICT

> **B3-1 VERDICT: UNDERPOWERED-POSITIVE.**

Recorded exactly as the registration's ambiguity zone specifies. Pooled
expectancy after costs is **+0.03130 R**, inside the pre-declared
+0.03–0.05 R band. Per the registration this produces a logged verdict
and **not a re-run**; B3-1 is not re-run and no gate has been loosened.

The verdict is qualified by three facts, all measured:

1. **Criterion (i) fails** (+0.03130 < +0.05) and **criterion (iii)
   fails outright** (4 of 8 symbols positive = 50.0% against a 60%
   threshold). The strategy does not meet the registered pass bar on any
   reading.
2. **The result is not statistically distinguishable from zero** —
   t = 0.75 naive on the primary, t ≈ 0.51 cluster-adjusted on the
   pooled unconstrained sample, with a 95% cluster interval spanning
   zero.
3. **All three registered criteria were unresolvable at the available
   sample size**, so neither the failures nor the pass carry evidential
   weight proportional to their labels.

**This verdict is not recorded as a null result.** A null asserts that a
test was run and found nothing. The pre-registered category for this
number is *underpowered-positive*, and the measured power establishes
that the study could not have distinguished a passing result from a
failing one. Recording it as a null would claim more than the rule
permits and more than the data shows.

## V-11 · Retirement — Owner decision, distinct from the verdict

**The compression-momentum family — v3.1 and v3.2.0 — is RETIRED.**

This is an Owner decision recorded under Charter principle P1 (strategy
impermanence), taken on **deployability** grounds and explicitly **not**
as a claim that the strategy was shown to have no edge:

- annualised Sharpe **0.351** (v3.2.0) and **0.224** (v3.1);
- max drawdown ÷ total return **1.78** and **2.42** — both arms spent
  more in peak drawdown than they earned;
- Arm A's bootstrap total-return interval spans **[−19.12, +35.23] R**;
- 36.7% of total return from 1.4% of trades on a single symbol;
- annual expectancy spread of 0.203 R with a losing 2023;
- and no realistic path to resolution — ~15 years of additional history
  would be required.

Retirement is a decision about capital, not a finding about the
hypothesis. The hypothesis record remains **underpowered-positive**.

On signature the hypothesis ledger records v3.1 and v3.2.0 as RETIRED
with this verdict as the citation. The `v3_2_0_frozen/` archive is
**not** deleted, altered or unfrozen; it remains immutable canon and was
verified `sha256sum -c` 7/7 OK on 2026-07-29.

## V-12 · THE POWER GATE — new standing rule, all future batches

**Cause.** B3-1's registered viability gate was a *count* threshold
(N ≥ 150) standing in for a *power* threshold. At the realised sigma it
would have certified a test whose MDE (0.1799 R) exceeded its own pass
criterion (+0.05 R) by 3.6×. A7-10 stated the MDE formula correctly and
**never evaluated it**, though every input — in-sample sigma and A7-5's
predicted N — was available before execution.

> **POWER GATE (standing, binding on every batch).** No batch may
> execute an evaluation until its registration records, as computed
> numbers and not as formulae:
>
> 1. the predicted admitted N for **each** declared criterion;
> 2. the in-sample sigma of each criterion's target statistic;
> 3. the effective N after any clustering adjustment, with the design
>    inflation stated;
> 4. the resulting MDE at 80% power, two-sided α = 0.05, for **each**
>    criterion; and
> 5. the smallest effect the hypothesis must produce to be worth
>    deploying — declared explicitly, not implied.
>
> **If the MDE of any criterion exceeds the effect that criterion is
> meant to detect, the batch does not execute in that form.** The gate
> is arithmetic, not judgement. A criterion that cannot resolve its own
> threshold is struck or restated before execution, never carried as
> decoration.

**Scope note requiring Owner ruling before signature:** the gate above
is written to bind **every declared criterion**, not only the headline
expectancy. B3-1's criteria (ii) and (iii) were as unresolvable as (i) —
(ii) a bare `> 0` test at t = 0.53, (iii)a decided on 8 symbols where a
fair coin passes 36.3% of the time — and a registration power-checked
only on its headline statistic would have passed while carrying two
criteria incapable of discriminating. **If the Owner prefers the gate
scoped to the primary criterion alone, this clause must be amended
before signature.**

## V-13 · Artifact pins

| artifact | pin |
|---|---|
| `qss1_b3_amendment_07.md` | 38472 B / `9f022ec2b7f8dcc2abb158cf295cc7ecbb7a0bfe3ec5cade063436c7cf853660` |
| `qss1_b3_amendment_07_ERRATUM_01.md` | 10124 B / `319b8880cb19045b0f135b4b37c86d285a0b425444353a86775b77411993fa9c` |
| `b3_drafts/passA/b31_setups_pre_oi.parquet` | 3899 rows; content pin `cd89d8640a83e7742b672736ccfab73bafcc7a89fb0541bc1b085b7033ea1845` |
| `b3_membership.parquet` | 5921 B / `a4e7b47f779771fdb56ba0cd65c3a17caa5648412285a8911faca0cc3b8d90aa` |
| `universe.py` | 24099 B / `a0fde18f0a8673c3df87aef75830fc44b489589ce3d24dd1a99bd09b50f5b80e` |
| `backtest_engine.py` | 10370 B / `27fa04b1c9ce85e78eeca50e38904b4c958d6e26325f051e7ebc7b4983785e81` (== frozen archive) |
| `b3_drafts/passC/c1_admitted.parquet` | 2174 rows / sha256 prefix `ae5e5eb73772801f` |
| `b3_drafts/passC/c1_excluded.parquet` | 218 rows / sha256 prefix `165f2ae8b0572dd8` |
| `b3_drafts/passC/c2_trades.parquet` | 40735 B |
| `b3_drafts/passC/c3_df_trades.parquet` | 118070 B |
| `b3_drafts/passC/c3_dg_trades.parquet` | 17300 B |
| `b3_drafts/passC/c3_liquidity.parquet` | 34763 B |
| `b3_drafts/passC/c4_armA_trades.parquet` | 40735 B |
| `b3_drafts/passC/c4_armB_trades.parquet` | 53411 B |
| `b3_drafts/passC/c5_cluster_boot.parquet` | 98787 B |

Full sha256 digests for the Pass C artifacts are recorded at V-14 act
(4) and must be captured by `sha256sum` at install; the 16-character
prefixes above are the values measured in session and are not sufficient
as governing pins.

## V-14 · Sign-off and registration acts

Owner signature line: ____________  date: __________

On signature, in order, each byte-verified: (1) this file births to
`/qss1/qss1_b31_verdict.md`; (2) the hypothesis ledger records B3-1 =
**UNDERPOWERED-POSITIVE** and v3.1 / v3.2.0 = **RETIRED**, citing this
verdict; (3) a delivery-ledger entry is recorded in
`qss1_delivery_ledger.md`; (4) the nine Pass C artifacts at V-13 are
pinned by full `sha256sum` and byte count; (5) the assumptions register
records the out-of-population confound (V-8) and the Owner-adopted
selection-noise diagnosis, labelled as adopted rather than measured;
(6) the mistakes register records the A7-10 power-expectation failure at
the register slot the Owner assigns; (7) **the Power Gate (V-12) is
entered into `qss1_governance.md` as a standing rule binding on all
future batches**, and no batch — including B3-2 funding-carry — opens
until its registration satisfies it; (8) the Option 3 time-stop
structural lead is queued as a **new hypothesis requiring its own
pre-registration on untouched data**, and is explicitly not carried into
any existing registration.

**Standing obligation.** This verdict reports what was measured. Where a
figure was not measured it is labelled unmeasured, and where a diagnosis
was adopted rather than demonstrated it is labelled adopted. No claim in
this document may be strengthened by later citation beyond the label it
carries here.
