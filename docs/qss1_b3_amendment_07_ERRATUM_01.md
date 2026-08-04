# QSS-1 Batch 3 — Amendment 07, ERRATUM 01
Status: DRAFT pending Owner signature. On signature this file births to
`/qss1/qss1_b3_amendment_07_ERRATUM_01.md` as canon.

**Append-only. `qss1_b3_amendment_07.md` (A-07 v2.2, 38472 B / sha256
`9f022ec2b7f8dcc2abb158cf295cc7ecbb7a0bfe3ec5cade063436c7cf853660`,
Owner-signed 2026-07-28) is NOT modified by this erratum.** Corrections
are recorded here and read alongside it, per R-A7-7. A reader of A-07
must read this file with it.

**Declared BEFORE any r_net exists.** CELL C2 has not been run. No
backtest has been executed, no expectancy computed, no verdict formed.
Every figure below is a count. This erratum is issued now, ahead of the
primary run, precisely because a correction made after a result exists
is indistinguishable from an adjustment made to fit one.

---

## E01-0 · Purpose

A-07 declares `OOS_start = 2021-12-02` (A7-3). Several of its downstream
figures were computed at the **2021-12-01** boundary instead. The
discrepancy is three setups. This erratum records the measurement,
retracts one rationale that the measurement falsifies, and corrects the
affected counts. **The declared boundary does not change.**

## E01-1 · The measurement

CELL C1 and CELL C1b, 2026-07-28, read-only, against canon
`b3_drafts/passA/b31_setups_pre_oi.parquet` (3899 rows, content pin
`cd89d864…`) with `pad_bars = 2232` read from
`b3_drafts/passA/run_params.json` and frozen `attach_oi_change`.

| quantity | 2021-12-01 | 2021-12-02 (declared) |
|---|---|---|
| candidates after dedup + window | **2395** | **2392** |
| admitted by Rule Z | **2176** | **2174** |
| excluded (D-G cohort) | 219 | **218** |

The three setups in the one-day band, and their frozen `oi_change`:

| symbol | spell | bar | dt (UTC) | direction | `oi_change` | admitted by Z |
|---|---|---|---|---|---|---|
| FETUSDT | 0 | 1845 | 2021-12-01 12:00 | long | NaN | no |
| SNXUSDT | 0 | 2212 | 2021-12-01 16:00 | short | 0.021667 | **yes** |
| YFIUSDT | 0 | 2212 | 2021-12-01 16:00 | short | 0.056723 | **yes** |

**Positional alignment was proven before any of the above was computed.**
CELL C1 verified `dt == feats[symbol]["timestamp"].iloc[bar]` for all
2392 candidates: **zero violations, zero symbol rebuild failures.** The
D-4 misindexing class — which would silently corrupt 25.2% of the sample
and which the A7-5 count gate cannot detect — did not occur.

## E01-2 · A7-3 · the invariance rationale is RETRACTED

A-07 §A7-3 states:

> "Under Rule Z (A7-4) the evaluated sample is invariant to the choice
> between 2021-12-01 and 2021-12-02, because Z independently requires
> the `d-1` day."

**This is false, and is retracted in full.** The sample is not invariant:
2174 at 12-02 against 2176 at 12-01, a difference of two admitted
setups.

**Mechanism, from the frozen source printed by CELL C0.**
`attach_oi_change` computes `bar_open_t = f["timestamp"].iloc[bar]` and
`bar_close_t = bar_open_t + TIMEFRAME_MS["4h"]`, then calls `oi_at` on
each. `oi_at` requires only a snapshot at or before `t` within its 3-hour
staleness bound. For a 4h bar opening at 16:00 on 2021-12-01, **both the
open and the close (20:00) fall inside 2021-12-01**, whose metrics the
archive publishes — the floor is inclusive of that date. No `d-1` day is
required. The premise that Z "independently requires the `d-1` day" holds
only for bars opening early enough that a preceding day is consulted; it
does not hold generally, and both admitted band setups open at 16:00.

That the band splits **2 admitted / 1 not** is itself evidence against
any uniform invariance claim: admission at the boundary turns on
per-symbol OI cache coverage, not on a rule that applies to the date as a
whole. Why FETUSDT is NaN despite holding an OI file has not been
measured and is not needed for any conclusion here.

**The boundary is NOT changed, and the reason is recorded so it cannot be
re-litigated once results exist.** A7-3 derives the window as a rule, not
a date: `OOS_start = archive_floor + back`, `back = 1` day, the frozen
`need_days` default, giving 2021-12-02. That derivation is untouched by
this erratum and carries the boundary on its own. What is lost is only a
supplementary comfort argument. It is further recorded that moving to
2021-12-01 would *add* two admitted setups, and that adding setups is
exactly the kind of effect that must never be permitted to select a
window. **The declared boundary stands at 2021-12-02 and the operative
admitted sample is 2174.**

## E01-3 · A7-5 · stage table and derived figures

The stage table in A7-5 is corrected at the declared boundary:

| stage | A-07 v2.2 (at 12-01) | CORRECTED (at 12-02) |
|---|---|---|
| raw artifact | 3899 | 3899 (unchanged, confirmed) |
| after primary dedup | 3185 | 3185 (unchanged, confirmed) |
| after Option 3 window | ~~2395~~ | **2392** |
| ledger-strict OI on `{d-1, d}` | ~~2176~~ | **2174** (implied) |
| ledger-strict **and** clean | ~~2053~~ | 2051–2053, **not measured** |

**Provenance of the bracket [2053, 2176].** Both endpoints were derived
from the 2395-candidate set and are therefore 12-01 artifacts. Their
12-02 equivalents are each lower by the number of band setups meeting the
respective criterion: two for ledger-strict, and between zero and two for
the stricter variant, which has not been measured. The realized count
**2174 is inside the bracket on either reading**, so the A7-5
reconciliation obligation is discharged on canon's own stated terms and
is not reopened by this erratum.

**Recorded as an observation, not canonised.** A7-5 declined to canonise
2176, calling it "an upper bound derived from a ledger proxy". At the
12-01 boundary the realized Rule Z count is exactly 2176, and the implied
ledger-strict count at 12-02 (2176 − 2 = 2174) is exactly the realized
Rule Z count of 2174. The proxy was not merely an upper bound; it was
exact at both boundaries. This is an empirical observation about this
sample only. A7-4's law — that admission is decided by the feature build
and never by the ledger — is unchanged and remains binding.

**Position-saturation figures.** A7-5's greedy occupancy bounds of
**331 to 959 actual trades** were computed on the 2395 candidate set and
are likewise 12-01 artifacts. The three-setup change is immaterial to a
range of that width, but the provenance is recorded rather than left
implicit, and the realized trade count supersedes the bound when C2
produces it.

## E01-4 · A7-8 · the D-G predicted range

A-07 §A7-8 predicts the Rule Z exclusion cohort at **219 to 342**. That
range is exactly the complement of [2053, 2176] against 2395 — confirming
A7-8 was derived at the 12-01 boundary as well.

Corrected against the declared 2392-candidate set:

> D-G predicted range: ~~219 to 342~~ → **216 to 339**.
> **Realized: 218**, inside the corrected range.

Against the uncorrected range, the realized 218 would have fallen one
below the floor. The A7-8 range is predictive framing rather than a
gate, so this is a correction and not an incident; had it been a gate it
would have fired spuriously, in the same way U2's escalation trigger did.

**Assistant error recorded.** In delivering CELL C1b the assistant stated
the corrected range as "218 to 339". The lower bound is wrong:
2392 − 2176 = **216**. Caught by recomputation before this erratum was
drafted, and recorded here rather than silently fixed.

## E01-5 · A7-9(a) · resampling structure figures

A7-9(a) records the cluster structure as K = 533 distinct UTC dates,
maximum 33 setups on a single date, and Kish effective N ≈ 241 **against
a nominal N of 2176**. That nominal is the 12-01 count; the declared
boundary gives 2174, and K, the per-date maximum and the Kish figure were
all computed on the 12-01 set.

**Obligation.** These figures are illustrative of record and are **not
pinned**. CELL C5 recomputes K, the per-date maximum and `n_eff` on the
realized admitted sample of 2174 and reports the recomputed values
alongside the A7-10 MDEs, per A7-10's pre-committed obligation that
realized `sigma_r`, `N_trades`, `n1_eff`, `n2_eff` and both MDEs appear
in the same table as every result. The A7-9 procedures themselves —
date-cluster bootstrap, moving-block bootstrap, `B = 10000`, `seed = 7`,
`L = ceil(N_trades ** (1/3))` — are unchanged and remain pre-declared.

## E01-6 · Not changed by this erratum

Nothing here modifies frozen v3.2.0 code, the `v3_2_0_frozen/` archive,
any threshold, the spike whitelist, the in-sample six, `b3_oi.py`, or the
universe. `b3_membership.parquet` is not regenerated. Rule Z (A7-4) is
unchanged in law and in operation. The declared `OOS_start` is unchanged.
The diagnostic set — D-B, D-E, D-F, D-G, with D-F primary and D-E
secondary with its queue confound disclosed — is unchanged, as are R-A7-4
and R-A7-5. The A7-12 artifact pins are unchanged and were confirmed at
A-07 install. A7-2A and A7-14A are untouched. No acquired data is
refetched, modified or deleted. **A-07 v2.2 itself is not edited.**

## E01-7 · Sign-off and registration acts

Owner signature line: ____________  date: __________

On signature, in order, each byte-verified: (1) this file births to
`/qss1/qss1_b3_amendment_07_ERRATUM_01.md`; (2) a delivery-ledger entry
is recorded in `qss1_delivery_ledger.md`; (3) a mistakes-register entry
is appended recording the defect class — *figures published at a boundary
other than the one the document declares, with a rationale asserting an
invariance that was never measured* — at the register slot the Owner
assigns; (4) the C1 artifacts `b3_drafts/passC/c1_admitted.parquet`
(2174 rows) and `c1_excluded.parquet` (218 rows) are pinned by byte count
and sha256; (5) `b3_drafts/passC/` is confirmed registered as a draft
write location per M-025; (6) the queue advances to CELL C2.

**Standing obligation.** Any figure in A-07 v2.2 not explicitly corrected
above, and not independently reconfirmed by measurement, is to be treated
as carrying the same boundary risk until checked. This erratum corrects
the defects that have been found; it does not certify that none remain.
