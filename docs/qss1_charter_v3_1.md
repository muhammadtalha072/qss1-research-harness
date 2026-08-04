# QSS-1 · Charter v3.1 — Symmetric Momentum Family (SIGNED)
**Date:** 2026-07-10 · **Bar:** A (expectancy-anchored, evidence-driven)
**Mission statement (Talha, on record):** *The project's goal is to
discover the market's true edge — not to force the market to match our
expectations.*
**Continuation:** all platform modules, data (6 symbols, 2018–2026),
tests, and process are inherited. Mean-reversion charter v3.0 is SHELVED
(archived, buildable later as a separate track), not merged.

---

## 1. Strategy: momentum after volatility compression
Hypothesis: markets that compress (low volatility, narrow bands) and then
break out with participation follow through over short horizons. We trade
WITH the ignition, symmetric 1R target / 1R stop.

Mechanically distinct from retired trend-pullback (we catch ignition, not
established-trend pullbacks) and from mean reversion (we bet with the
burst, not against it).

## 2. Pre-registered rules (v3.1.0 — the champion to beat)
Timeframes: 4H setup/entry, 1D context. Symbols: existing six.

- **GATE 1 — COMPRESSION:** 4H ATR percentile < 25 AND Bollinger
  bandwidth (20, 2σ) in its bottom quartile (rolling 90d percentile < 25)
  for ≥ 10 consecutive 4H bars ending at the current bar's predecessor.
- **GATE 2 — IGNITION:** current 4H bar CLOSES beyond the compression
  range's high (long) / low (short) — range = highest high / lowest low
  of the compression window — with volume ≥ 1.3× 20-bar baseline.
  Volume strictness is part of the hypothesis (breakouts without
  participation are traps) and is NOT relaxable for sample size.
- **GATE 3 — GEOMETRY:** stop = 1.0 × ATR(14, 4H) beyond the breakout
  bar's origin side; target = entry + 1.0 × (entry − stop) [mirror for
  shorts] → symmetric 1:1 by construction. Time stop 10 × 4H bars.
- **ONE-SIGNAL-PER-DAY RULE (psychology, pre-registered):** if multiple
  setups fire on the same UTC day, take only the first in v3.1.0 (the
  ML scorer's calibrated confidence takes over the ranking in Module 5).
  Single position portfolio-wide, quarantine, and §6 filters unchanged.

## 3. Gates & criteria (Bar A)
- **Viability:** ≥ 250 setups on existing data, else stop and reassess
  (no rule-loosening — the unbroken law).
- **Kill:** OOS expectancy ≤ 0 after costs → family rejected. If this
  third family also dies, conclusion: our 4H/1D price-action universe
  holds no retail edge; pivot to Track B (funding carry) or platform-as-
  portfolio. Written before results, as always.
- **Pass:** OOS expectancy ≥ +0.10R after costs, PF ≥ 1.25, MC-95 DD
  < 25R, ≥ 200 OOS trades → walk-forward + holdout → Module 5 (ML) →
  3-month paper trading.
- Win rate is an OUTPUT: reported, celebrated, maximized by evidence —
  never a design target or pass condition.

## 4. The Optimization Engine (permanent, per Talha's refinement)
- **Dashboard (all tracked, every run):** expectancy (anchor), win rate,
  profit factor, max DD (hist + MC-95), calibration (once ML exists),
  robustness (walk-forward window dispersion), avg RR realized, trade
  count, longest streak.
- **Acceptance rule for any change:** improves OOS expectancy, OR
  improves ≥1 other dashboard metric with expectancy within −0.02R
  (non-inferiority margin). Anything else → rejected. Nothing stays
  because we like it.
- **Open Hypothesis Ledger:** any idea (from either of us) enters as a
  written hypothesis (claim → mechanism → metric it should move → how it
  could overfit). One change tested at a time vs the current champion,
  walk-forward OOS only. ALL results logged, including failures — the
  failure log is our multiple-comparisons defense.
- **Track R (standing): reward expansion.** Research whether the market
  pays asymmetric exits: 1.5–2R targets in high-ignition-quality setups,
  trailing after +1R, regime-conditional targets. Adopted only on
  evidence, per the acceptance rule.
- **Cadence:** optimization is continuous but versioned — champion
  v3.1.0 → challengers v3.1.x. The holdout (final 6 months) is spent
  once per major version, never per idea.

## 5. Build plan
| # | Task | Session |
|---|------|---------|
| 1 | Feature engine: SMA20/σ20, Bollinger bandwidth + rolling percentile, z-score (auto-covered by no-lookahead tests) | now |
| 2 | `momentum_detector.py` (Gates 1–3 + one-per-day) + full test suite | next |
| 3 | Detection on real data → viability gate ≥ 250 | Talha, Colab |
| 4 | Backtest verdict per §3 (costs + frictionless, full breakdowns) | next |

Signed: Talha (Bar A, 2026-07-10) · Claude (builder & honest witness)
