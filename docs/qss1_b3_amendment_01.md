# QSS-1 · Batch 3 · Amendment 01 — Interpretive Locks (pre-data)

**Date:** 2026-07-11 · **Status:** SIGNED by Talha in-session, before any
membership or volume data was downloaded or inspected. Amends the semantics
of signed number #1 and freezes four operationalizations of the B3-1
universe rule. `qss1_batch3_registration.md` remains authoritative for
everything not listed here.

---

## A1. Proportional hysteresis (amends signed number #1)

The exit threshold is mechanically tied to the ACTIVE entry floor at
exactly 50%:

| entry floor | exit threshold |
|---|---|
| $25M | $12.5M |
| $50M | $25M |
| $100M | $50M |

The registration's literal "$12.5M" is hereby read as "50% of the $25M
base floor", scaling with escalation. Frozen as `hysteresis_ratio = 0.5`
in `UniverseConfig`; never a second free number.

## A2. Escalation measurement (mechanical, blind)

Average monthly membership = mean of monthly member counts over the FULL
B3-1 evaluation window (2018-01 … 2026-07) at the current floor. If
> 30 → rebuild at the next floor on the registered ladder
($25M → $50M → $100M). The ladder ends at $100M; if the average still
exceeds 30 there, $100M stands and the condition is logged loudly (no
improvised floors). Zero-member early months are included in the mean
(deflates the average → conservative toward the larger universe; noted,
accepted).

## A3. Delisting operationalized

A symbol is DELISTED at month M iff it has **no daily kline in calendar
month M−1**. Derivation: Binance emits a daily kline for every day a pair
is listed (24/7 market, zero-volume days still produce klines), so kline
existence ≡ listing status; the monthly refresh cadence sets the check
granularity. This closes a hole in the naive volume rule: a symbol
delisted mid-window can still show a trailing-90d median above the exit
threshold from its live days; the liveness check removes it at the first
monthly refresh after its final full-or-partial month of trading.

## A4. Exclusion enumeration procedure

The registration fixes exclusion CLASSES. The concrete enumeration
(symbol lists + name patterns) is frozen inside `universe.py` at code
sign-off. A one-time NAME-ONLY audit of the discovered symbol list
(no volume, no prices, no performance) is permitted before membership
construction, solely to verify name classification; any change it
produces is logged here as a further amendment line. Leveraged-token
rule = base ends in UP/DOWN/BULL/BEAR, with a whitelist for legitimate
bases that merely end in a reserved suffix: **{JUP, SYRUP}**.

## A5. Evaluation window

No start-date restriction beyond the mechanics of the rule itself
(180-day age + 90-day volume history are self-limiting). Membership
months evaluated: 2018-01 through 2026-07. Daily volume data fetched
from archive start (2017-08) so early windows are computable.

## A6. OI NaN-pass unchanged

Frozen law preserved exactly: the OI veto requires evidence; missing OI
(no USDT perp, pre-2020, gaps) → setup PASSES. Nothing in B3-1 touches
this.

---

*Registered by the Batch-3 execution instance, 2026-07-11. All locks
fixed before first data download, per charter P4/P5.*
