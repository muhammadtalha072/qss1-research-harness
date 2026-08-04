# QSS-1 · Design Amendment v2.0
**Date:** 2026-07-09
**Status:** Awaiting Talha's sign-off. No code until approved.
**Supersedes:** v1 strategy layer only. Architecture, risk framework (§4-5),
market filter (§6), backtest methodology (§13), metrics (§14), and change
protocol (§15) are UNCHANGED.

---

## 1. Why v2 exists (evidence from the v1 post-mortem)

v1 (1H trend-pullback) was rejected per §14 kill criteria:
expectancy −0.234R over 134 trades, PF 0.67, negative across all 3 symbols
and 4 of 5 years. The autopsy decomposed the failure:

| Finding | Evidence | v2 response |
|---|---|---|
| Cost tax structural: ~0.15R/trade at 1H stop sizes | frictionless −0.084R vs −0.234R with costs | Move to 4H entries: stops ~3x wider -> cost load ~0.04–0.06R |
| Target too ambitious for late entries: TP reached 24% | exit mix 81 SL / 32 TP / 21 time | Pre-registered exit variants (see §3) |
| Breakeven stop = wick food | BE variant: −0.240R, stole 8 winners | §12 breakeven hypothesis REJECTED, removed |
| Raw logic near-breakeven, not absurd | frictionless −0.08R | Same strategy family retained, one level up |

## 2. The v2 hypotheses (pre-registered)

**H1 — Timeframe shift.** Trend on 1D, setups + entries on 4H, stops on 4H
structure. Rationale: identical absolute costs against ~3x wider stops;
trend persistence is better documented on higher timeframes; fewer, slower
decisions suit manual execution.

**H2 — Exit geometry.** Two variants, declared NOW, tested walk-forward:
- **A (primary):** TP1 = impulse extreme (v1 logic on new timeframe).
- **B (secondary):** TP1 = entry + 1.5 × initial risk (fixed-R target).
Decision rule: whichever shows higher OOS expectancy becomes v2's exit,
PROVIDED it also passes §14. If both fail -> v2 rejected. No third variant
will be invented after seeing results.

**H3 — No breakeven management.** Exits are TP / SL / time stop only.
Time stop scales to timeframe: 18 four-hour bars (3 days).

All other detector logic (two-method trend agreement, 30–70% pullback into
EMA20/50 zone, rejection-class triggers, volume >= 1.0x, min RR 1.5,
swing k = 2.0) carries over UNCHANGED. No gate retuning.

## 3. Data plan (widen data, never gates)

- History extended to **2018-01-01** (adds 2018 bear, 2019 chop, 2020 crash
  + bull: three regimes v1 never saw).
- Symbols: BTC, ETH + **BNB, XRP** (liquid with 2018 history). SOL joins
  from its 2020 listing. Five symbols total.
- Viability gate: if the frozen detector yields **< 120 setups** on this
  pool, v2 stops for reassessment. We do not loosen gates to manufacture
  sample size.

## 4. Honesty register

- **Holdout contamination (mild):** aggregate v1 results through mid-2026
  have been seen. v2's changes derive from structural arguments (costs,
  geometry), not period-profitability peeking. Mitigation: strict
  walk-forward reporting; final 6 months still evaluated exactly once.
- **Correlation:** 5 crypto symbols ≈ fewer independent bets than 5 markets.
  The single-position rule (§4) already prices this in.
- **Multiple comparisons:** exactly 2 exit variants (H2). Both results will
  be reported, including the loser's.

## 5. Pass / kill criteria (identical to §14, restated)

- **Kill:** OOS expectancy ≤ 0 after costs, either exit variant -> that
  variant dead; both dead -> v2 rejected and the trend-pullback family is
  retired for good (v3, if any, must be a different strategy family).
- **Pass:** OOS expectancy ≥ +0.15R, PF ≥ 1.3, MC-95 drawdown < 20R,
  ≥ 120 OOS trades. Passing -> proceed to Module 5 (ML scorer) and §6
  market filter, then 3-month paper trading.

## 6. Build plan (one session)

1. Data layer: START=2018, add 1D resample target + tests.
2. Feature engine: 1D ATR-percentile window (90 entries) + tests.
3. Detector: timeframe pair (1D, 4H), time-stop 18 bars — config only.
4. Fetch BNB/XRP archives; run detection; check §3 viability gate.
5. Backtest both exit variants; verdict per §5.

*Sign-off line: approved by ______ on ______*
