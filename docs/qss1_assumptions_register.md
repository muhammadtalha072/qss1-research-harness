# QSS-1 Assumptions Register
Born 2026-07-18 at B3-3 delivery per governance SS3-R3=A.
Inherits M1-M8+M10 (M11). Origin snapshot: governance SS3
(frozen). Status vocabulary: OPEN / RESOLVED-CONFIRMED /
RESOLVED-REVISED / RETIRED-MOOT (+ OPEN-UNFIREABLE,
UNDERIVED-OPEN qualifiers as recorded).

## UNDERIVED constants master index (SS3-R2=A; owning sections
hold context)
- T3 drawdown multiplier 1.25 (SS2/T3)
- T1 trip -0.25R (SS2/T1)
- T2 trip +0.10R (SS2/T2)
- T2 separation window 60 setups (SS2/T2)
- Operational stand-down 21d (governance 6.6; added at delivery
  per R-SS6-2(b))

## Entries (seed = origin snapshot restated as live rows per
SS3-R2=A; source governance SS3, signed 2026-07-17)
E1 setup rate: RESOLVED-REVISED - 13.7 setups/sym-yr (probe);
   registered P4 prior 7.8 understated ~1.75x.
E2 journal rate ~45/yr: OPEN-UNFIREABLE (journal unbuilt);
   R1 re-anchor 3 months post go-live; alarm kept <=5 or >=20.
E3 funding-carry prior: OPEN.
E4 slippage 0.05 pct/side alts: UNDERIVED-OPEN; pre-commitment
   on record - a full-run pass that dies under HOT-doubling gets
   no benefit of the doubt.
E5 capacity: OPEN with interim evidence.
E6 common-SD across both T2 arms: NEW-OPEN; arm SDs logged at
   each T2 close = the check.
E7 keep rate 78 pct: NEW-OPEN; alt 57-75 pct = different
   population, context only.

Append-only below this line.
A-ESC1 2026-07-23 | ESC-1 abort threshold = ceil(10% of attempted)
  (RS2-6) | UNDERIVED: no quarantine-rate evidence existed at
  derivation; value is an Owner clause, ratified at A-04 |
  first evidence source: B3-1 run coverage; revision only by
  front-door amendment.
A-ESC1 2026-07-25 EVIDENCE | B3-1 Pass A ingestion, 151 symbols
  attempted: 3 quarantined (BCC, LUNA, SUN), every one an A-H1
  data fault = 1.99% against the ceil(10% x 151) = 16 limit. The
  spike branch ESC-1 was written for produced ZERO quarantines:
  21 of 21 flagged symbols admitted, L0=2 / L1=19 / L2=0. First
  evidence per the A-ESC1 clause; the value is UNCHANGED and
  revision still requires a front-door amendment.

A-U2 universe guard window drift: DISCLOSED-ACCEPTED 2026-07-28. The
   escalation guard is measured over the registered 103-month window
   (mean 25.4563, cap 30.0 -> PASS, $25M floor at rung 1). B3-1
   evaluates 56 months, where mean monthly membership is 34.9107 --
   16 pct above the cap. The guard is NOT binding in the window
   actually evaluated. Universe UNCHANGED per R-U2-2: escalating after
   Pass A would be a post-hoc change with coverage visible, and would
   reduce power on an already power-constrained test. Carried into the
   B3-1 verdict as a disclosed limitation.

A-B31-1 out-of-population holdout: DISCLOSED-STANDING 2026-07-29. v3.2.0
   was developed on IN_SAMPLE_BASES (BTC ETH SOL BNB XRP PAXG) and
   validated on 151 alts from which those six are excluded by registered
   rule. A null on B3-1 is ambiguous between "no edge" and "edge does
   not transfer majors -> alts"; B3-1 cannot separate them. Applies
   symmetrically: a PASS would have been equally confounded. Any future
   batch validating on a population other than its development
   population records this confound at registration.

A-B31-2 in-sample selection noise: ADOPTED-NOT-MEASURED 2026-07-29. Owner
   ruling adopts selection noise as the official diagnosis of B3-1's
   result. The number of variants explored before v3.2.0 was frozen has
   never been counted; absent that count the hypothesis is
   consistent-with-evidence, not quantified. Recorded as adopted, not
   demonstrated, and may not be cited as measured.

A-B31-3 venue mispricing: MEASURED 2026-08-01. B3-1 priced every trade on
   SPOT 4h bars (fetch_binance_vision.py:38, universe.py:167) while its
   cost model is FUTURES-calibrated (taker_fee 0.0005 = the Binance
   perp taker rate; spot is 0.0010) and its OI feature comes from
   futures/um. Re-run on perp bars, same setups, same frozen config,
   100 pct symbol coverage: expectancy +0.03130 -> +0.02257 R (-27.9 pct).
   With funding applied: +0.01973 R (-37.0 pct total). t falls 0.75 ->
   0.47; the effect is 5.9x below its own MDE of 0.1168 R.
   STANDING RULE: no batch prices on a venue it does not execute on.

A-B31-4 queue path-dependence: MEASURED 2026-08-01. Perp and spot 4h bars
   differ by a MEDIAN of 0.019 pct, yet only 268 of 356 spot-filled
   trades (75.3 pct) matched a perp fill. Under enforce_single_position
   a one-bar exit shift frees the slot at a different moment and
   cascades into a different downstream trade set. B3-1's specific 356
   trades are therefore near-arbitrary. Wick-driven stop-outs did NOT
   occur (0 win->loss flips; 4 loss->win), so the damage is queue
   composition, not deeper perp lows.
   STANDING RULE: any design using a single-position queue reports its
   sensitivity to bar-level perturbation; it may not assume a stable
   trade set.

A-B31-5 funding magnitude: MEASURED 2026-08-01. Realised funding over the
   356 trades averaged 0.39 bp per 8h settlement, 4.31 settlements per
   trade, -0.01702 pct per trade = -0.00284 R at the p50 stop. That is
   12.6 pct of the perp expectancy, NOT the 27-266 pct the assistant's
   pre-measurement scenarios projected. BOTH directions paid (longs
   -0.00318 R, shorts -0.00239 R): funding was negative while shorts
   were open. Recorded because the assistant's mechanism priors were
   wrong in magnitude on funding and wrong in DIRECTION on wicks, while
   the measurement was correct in both cases.

A-B31-6 F1 mechanism defect: ADOPTED 2026-08-01. Under the forced-
   counterparty test - who loses, and are they compelled to be there -
   F1 compression breakout has NO forced participant; breakout
   counterparties are voluntary speculators. This is a mechanism-level
   account of B3-1's null that no statistical finding supplies. Applies
   equally to F4 cross-sectional momentum. F2 funding carry (longs must
   pay by contract) and F3 liquidation cascade (the margin engine force-
   sells) DO have forced counterparties.
   STANDING RULE: every future registration names its forced
   counterparty at registration time, or states plainly that it has none.

A-F9-1 IS window burnt: 2026-08-01. 2021-12-01..2023-12-31 across 86
   USDT-M symbols is BURNT for the funding-extreme family and for any
   funding-derived directional signal. 59,352 symbol-days were read
   across a 7-bucket x 4-horizon grid. The EMBARGO (2024-01-01..
   2024-03-30) and OOS (2024-03-31..2026-06-30) were not read.

A-F9-2 constraint audit: 2026-08-01. Of 8 strategy families closed to date,
   4 were killed by MEASUREMENT (F1, F3, F9, stop-runs), 3 by OWNER
   CONSTRAINT (F2 and F5 on the no-spot rule; perp-perp carry on the
   single-position rule), and 1 by an untested HEURISTIC (F4, on the
   forced-counterparty filter). Recorded so the search-space boundary is
   visible: constraints have retired as many candidates as evidence has,
   and constraints are choices rather than findings. No constraint is
   changed by this entry.

A-F9-1 IS window burnt: 2026-08-01. 2021-12-01..2023-12-31 is BURNT for the
   funding-extreme family (86 symbols, 59,352 symbol-days, 7x4 grid) and
   for the intraday exhaustion family (8 symbols, 5m, 88,162 triggers).
   EMBARGO and OOS were not read by either.

A-F9-2 constraint audit: 2026-08-01. Of the families closed to date, 5 were
   killed by MEASUREMENT (F1, F3, F9, F10, stop-runs), 3 by OWNER
   CONSTRAINT (F2 and F5 on no-spot; perp-perp on single-position), 1 by
   an untested HEURISTIC (F4, forced-counterparty filter). Recorded so
   the search-space boundary stays visible: constraints have retired as
   many candidates as evidence has, and constraints are choices rather
   than findings. No constraint is changed by this entry.

A-F10-1 cluster inflation as a platform constant: 2026-08-01. Measured
   independently three times -- 3.01x (B3-1, daily setups), 2.85x (F9,
   symbol-days), 3.93x (F10, 5m intraday events). Treat ~3x as the
   working prior for date-clustered crypto panels pending a fourth
   observation; naive t must be divided by roughly this before it counts.

A-F10-2 maker-fill adverse selection: 2026-08-01. MEASURED at 25.8 pct
   no-fill on 88,162 fade triggers. A resting limit at the trigger price
   fills only when the move continues against it. Any future design using
   resting orders on a mean-reversion entry states this and models it.

A-F11-1 mechanism precondition test: 2026-08-01. F11 was proposed and coded
   before checking whether the fee being avoided exceeded the cost of
   avoiding it. It did not, at 99 pct of observed funding levels, and
   that was computable from the funding distribution alone. STANDING
   RULE: every proposed mechanism states, AT PROPOSAL TIME, the
   arithmetic that makes the counterparty's action RATIONAL -- what they
   pay by acting versus by not acting. A mechanism whose participants
   would be irrational to enact is not a mechanism. This applies to
   assistant-originated ideas with no exemption; F11 was one. Joins the
   pattern behind M-024, M-027, M-030 and M-031.

A-F11-2 placebo baselines adopted: 2026-08-01. The settlement-vs-placebo
   design produced an unambiguous read in one cell on cached data with no
   distributional assumption, directly fixing the defect recorded at
   M-031. PLACEBO CONTROLS are adopted as the DEFAULT baseline for all
   future event studies, in preference to demeaning or median-adjustment.

A-F11-3 persist before analyse: 2026-08-01. CELL F11-PROBE-1 wrote its
   event table in its final section, AFTER the analysis, so a crash in an
   earlier section destroyed the computed work. STANDING RULE: a cell
   persists expensive computation IMMEDIATELY on completion, before any
   analysis or reporting that could fail. The cross-cell version of this
   rule (per-symbol checkpoints) was already in force; it was not applied
   within a single cell.
