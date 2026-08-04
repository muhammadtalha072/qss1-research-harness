# QSS-1 · Hypothesis Ledger
**Opened:** 2026-07-10 · Governed by charter v3.1 §4.
Rule: every idea enters BEFORE testing (claim → mechanism → metric →
overfit risk). One at a time vs the champion. ALL results logged,
including failures — the failure log is the multiple-comparisons defense.

**Champion:** v3.1.0 — costs expectancy +0.021R (n=342, SE≈0.043),
frictionless +0.077R, PF 1.06. Era split: 2018-21 +0.114R / 2022-26
−0.038R (costs). Diagnosis: edge undetectable in the tradeable era;
time-exits (41% of trades, −0.19R avg) are the visible wound.

**Batch 1 cap:** exactly three challengers (below). If none passes the
double bar, the charter's three-strikes clause activates and the pivot
decision (Track B funding carry / platform-as-portfolio / signal-group
audit) is taken. No fourth challenger in this batch, no exceptions.

**Double acceptance bar (both required):**
(i) full-sample costs expectancy ≥ champion + 0.04R (i.e. ≥ +0.06R)
(ii) 2022-2026 costs expectancy > 0
Also reported every run: win rate, PF, MC-95 DD, trade count, era split.
Contamination note (on record): these hypotheses were formed AFTER seeing
the champion's era split; the recent era is both discovery and validation
data. Mitigation: the double bar, the batch cap, the untouched final
6-month holdout, and — if anything passes — mandatory paper-trading
confirmation before any live decision.

---

## H1 — Cut purgatory faster
- **Change:** time stop 10 → 6 bars (backtest config only).
- **Mechanism:** time-exit trades carry negative drift (−0.19R avg);
  momentum theses resolve fast — every extra held bar adds drift+cost
  without adding thesis.
- **Should move:** time-exit avg R toward 0; expectancy up.
- **Overfit risk:** low (single global parameter, monotone mechanism).
- **Result:** _pending_

## H2 — Conviction at ignition
- **Change:** breakout bar body ≥ 60% of range AND close beyond range
  by ≥ 0.25 × ATR (detector knobs min_body_pct=0.6, min_break_atr=0.25).
- **Mechanism:** marginal pokes over the line lack participation-backed
  intent; they populate the time-exit and stop-out buckets.
- **Should move:** TP share up, time-exit share down; trade count down
  (acceptable — quality over quantity).
- **Overfit risk:** medium (two thresholds; values chosen a priori from
  candle-anatomy convention, not swept).
- **Result:** _pending_

## H3 — Tighter coil
- **Change:** bbw_pct_max 25 → 15 (config only).
- **Mechanism:** tighter compression = more stored energy = stronger
  follow-through on release.
- **Should move:** win rate and TP share up; trade count down.
- **Overfit risk:** medium-low (one threshold, direction pre-stated).
- **Result:** _pending_

---
*Failures are results. Log them with the same care as wins.*

---

## H5 — OI expansion on ignition — FINAL (supersedes the pending stub above)
**Result (2026-07-10): ACCEPTED — first accepted hypothesis. Frozen as
v3.2.0.** Rule: veto setups whose breakout-bar OI change < +0.5%; NaN
(no data: pre-2020, gaps, PAXG) passes — veto requires evidence.
Full +0.1063R (bar >= +0.06 ok), 22-26 +0.0920R (bar > 0 ok), n=282,
WR 54.3%, PF 1.353, MC-DD95 12.24R.
Robustness (criteria pre-registered before the run; all pass):
- Symbols: 5/5 OI-covered positive (BTC +0.177, ETH +0.168, BNB +0.125,
  SOL +0.117, XRP +0.108). PAXG -0.103 (n=42, unfilterable, t~-0.8).
- Leave-one-out: drop 2022 -> +0.079R; drop BTC -> +0.089R.
- Direction: long +0.133 / short +0.076.
- Mechanism: vetoed setups backtest -0.2586R (n=84) vs kept +0.106R.
Exit mix 116 time / 114 tp / 52 sl (SL share 22.8% -> 18.4%).
Significance: full t=2.27, bootstrap 95% CI [+0.013, +0.198] — first
project result distinguishable from zero. 22-26 alone t=1.35 (n.s.).
Caveats on record: 2022 = ~75% of recent-era profit; 2023-26 +0.031R
over 116 trades; pre-2020 unfiltered by construction. Live expectation
+0.03-0.08R/trade. Forward incubation is the binding test.

## Batch 3 — opened 2026-07-10 under charter v4.0
B3-1 (cross-sectional OOS of frozen v3.2.0), B3-2 (funding-carry
feasibility), B3-3 (governance spec) pre-registered before any code or
data. Full terms: qss1_batch3_registration.md. Charter amendment v4.0
(platform principles) drafted same date. Cap 3, no exceptions.
