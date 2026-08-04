# QSS-1 Batch 3 — Amendment 06 (survivorship confound in D-A; OI coverage of record)
Status: DRAFT pending Owner signature; on signature this file births to
qss1/ root as canon and the registration acts in A6-6 execute.
Authority chain: qss1_b3_amendment_05.md (11678 B / f9531398b4633027,
canon 2026-07-27) which adopted the D-A/D-B pre-declaration verbatim ->
Pass B acquisition completed 2026-07-27 -> this amendment.

**Declared BEFORE any r_net exists.** Pass B acquired data only; no
backtest has been run, no expectancy computed, no verdict formed. This
is the last moment at which the confound below can be recorded as a
pre-declaration rather than as an explanation of a result.

## A6-0 · Purpose
A-05 §A5-3 adopted diagnostic D-A: pooled expectancy reported separately
for setups with non-NaN `oi_change` (veto operative) and NaN `oi_change`
(veto inoperative). Pass B has now measured OI availability for the first
time. The measurement shows the D-A split is **confounded with symbol
survivorship**. This amendment records that confound, and pre-declares one
additional reported diagnostic that partially controls for it.

## A6-1 · Correction of record — v6 §1's fetchable count is refuted
`qss1_handoff_v6_2026-07-26.md` §1 records the B3-1 need-set as **5902
need-days of which 5755 fetchable**, implying 147 absent (2.5%).

Measured 2026-07-27 by full acquisition, ledger
`oi_cache/_acquisition_ledger.csv`, 5902 rows, every row TERMINAL:

    PRESENT_VERIFIED   4050   68.62%
    NOT_PUBLISHED      1852   31.38%
    RETRYABLE             0
    UNCLASSIFIED          0

The true absent count is **1852, not 147** — 12.6x the recorded figure.
Whatever produced 5755 was not a measurement of this need-set. v6 is a
non-canon handoff and no canon document carried 5755 forward, so this
records the correction rather than amending anything.

## A6-2 · The structure of the absence — three populations, not one
Per-symbol decomposition of the same 5902 need-days:

| population | symbols | need-days | absent |
|---|---|---|---|
| zero coverage | 27 | 586 | 586 (100%) |
| full coverage | 53 | 1441 | 0 |
| partial coverage | 67 | 3875 | 1266 (32.7%) |

147 symbols carry setups; 120 symbol caches were written. The difference
of 27 is exactly the zero-coverage population. Absences split 586 (31.6%)
from zero-coverage symbols and 1266 (68.4%) from partial ones.

**Open at signature, not resolved here:** whether the 27 zero-coverage
symbols reflect genuine archive absence or a symbol-naming lookup failure.
The four largest — SHIBUSDT (145 days), PEPEUSDT (52), BONKUSDT (46),
FLOKIUSDT (43) — are tokens Binance lists under a `1000` prefix, and this
universe already contains `1000SATSUSDT` at 17/17 coverage, so the prefix
convention is present but applied inconsistently. A `list_metrics_days`
probe settles it. If it is a lookup failure, `NOT_PUBLISHED` was recorded
for a state that was never measured — M-021's failure shape one layer up.
This amendment does not presume the outcome.

## A6-3 · The confound
OI availability is **not random with respect to symbol identity**. It is
absent for whole symbols, and the zero- and partial-coverage populations
are enriched in delisted and old-history names (BCHABCUSDT, EPSUSDT,
RENUSDT, XEMUSDT, WRXUSDT, LUNCUSDT among them).

Therefore:

> Setups with non-NaN `oi_change` are drawn preferentially from symbols
> that survived. The D-A arms differ in **survivorship as well as in veto
> operativeness**, and any difference between them cannot be attributed to
> the OI veto without further control.

This does not weaken D-A; D-A remains reported exactly as adopted. It
records that D-A alone cannot carry a causal reading.

## A6-4 · D-C — PRE-DECLARED ADDITIONAL DIAGNOSTIC
**D-C  WITHIN-SYMBOL PAIRED SPLIT.** Report the D-A contrast a second
time, restricted to the **partial-coverage symbols only** — those
contributing setups to BOTH arms. Within such a symbol, survivorship,
listing venue, tick size and liquidity regime are held constant by
construction, so the arm difference is attributable to OI availability
rather than to symbol identity.

Reported, never gated. It alters no pass criterion, no ambiguity zone and
no gate. A PASS is not withheld nor a FAIL overturned on D-C.

**D-C's own residual confound, disclosed in advance:** within a symbol,
OI availability correlates with calendar time — early setups are likelier
to lack OI than late ones. D-C therefore controls for symbol identity but
not for regime. It is an improvement on D-A, not a clean causal test, and
must not be reported as one.

## A6-5 · Non-effects
Nothing here modifies frozen v3.2.0 code, the `v3_2_0_frozen/` archive,
any threshold, the spike whitelist, or the in-sample six. D-A and D-B are
unaltered. No gate is loosened or tightened. `oi_expansion_veto`'s law —
NaN passes, the veto requires evidence — is untouched. No acquired data is
refetched or modified.

## A6-6 · Sign-off and registration acts
Owner signature line: ____________  date: __________

On signature, in order, each byte-verified: (1) this file births to
/qss1/qss1_b3_amendment_06.md; (2) D-C becomes a reported-not-gating
diagnostic for B3-1 alongside D-A and D-B; (3) a delivery-ledger entry for
A-06 is recorded in qss1_delivery_ledger.md; (4) the queue advances to the
pre-Pass-C diagnostics.

**Deliberately still open:** A-05 §A5-5 adopts four §6 disclosures by
reference to v6 §6, a non-canon handoff. Transcribing their verbatim text
into canon requires the Owner to supply that text and is not done here.
