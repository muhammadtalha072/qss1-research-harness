# QSS-1 · Research Roadmap — Edge Families
**Date:** 2026-07-10 · Living document; families enter batches only through
the charter-P5 feasibility gate. Priority = mechanism independence ×
feasibility on our infrastructure × prior strength. Nothing here is a
commitment to build — it is direction instead of random search.

**Guiding evidence from our own ledger:** price-only hypotheses are 0-for-7;
the single accepted hypothesis (H5) used positioning data. The roadmap
therefore weights flow/positioning/structural families over new price
patterns.

---

## Horizon 1 — current batch
**F1. Time-series momentum (compression breakout)** — LIVE as v3.2.0.
Status: incubation + B3-1 cross-sectional OOS. Known risk: possible
post-2022 decay; monitored via mechanism-health tripwire.

**F2. Funding carry (Track B)** — REGISTERED as B3-2.
Mechanism: leverage-demand imbalance pays the hedged side. Independence:
payment stream, not price continuation; expected near-zero correlation to
F1. Fastest kill already registered (phase-1, one session).

## Horizon 2 — candidates for Batch 4+ (in priority order)
**F3. Liquidation-cascade reversion.** Mechanism: forced deleveraging
(OI collapse + price spike + funding whipsaw) overshoots fair value;
short-horizon mean reversion follows. Independence: reversion vs
continuation, event-driven vs state-driven; reuses our OI infrastructure.
Feasibility concern to resolve at the gate: events likely demand 1H
resolution, where our measured cost floor is ~0.15R — but cascade moves are
multi-percent, so gross size may clear it. Fastest kill: event study —
mark OI-drop days ≥ X%, measure next-24h drift after costs; one session
with existing metrics data.

**F4. Cross-sectional relative momentum.** Mechanism: rank the alt universe
by trailing return; long top decile / short bottom decile, weekly
rebalance. Independence: cross-sectional (relative) vs our time-series
(absolute) signal — documented low overlap in the literature; different
failure modes. Synergy: requires exactly the point-in-time universe
infrastructure B3-1 builds. Fastest kill: frictionless decile-spread
backtest on the B3-1 universe; if the raw spread can't cover 2× weekly
rebalance costs, dead in one session.

**F5. Basis / term-structure.** Mechanism: quarterly-futures basis
mean-reverts to carry-arb bounds; cash-and-carry when rich. Closely related
to F2 (same leverage-demand root) → treated as an F2 phase-2 extension,
not an independent slot, to avoid double-counting one edge as two.

## Horizon 3 — parked (real priors, real infrastructure cost)
**F6. Volatility risk premium.** Mechanism: implied > realized vol
persistently; systematic short-vol with tail hedges harvests it.
Independence: vol as an asset, orthogonal to direction and carry. Cost:
options data (Deribit), new pricing/greeks infra — large build. Gate
question: does free-tier data quality permit honest evaluation?

**F7. On-chain / stablecoin flow.** Mechanism: exchange inflows and
stablecoin mint/burn lead spot pressure. Independence: off-market data
source. Concern: free data quality and timestamp integrity (lookahead risk
in most public feeds) — the falsification test is of the DATA before the
signal.

**F8. Calendar/microstructure seasonality** (funding settlement times,
weekend liquidity, month-end). Cheap to test, weak priors, extreme
forking-paths risk → only ever as a single pre-declared hypothesis, never
a sweep.

## Explicitly out of scope until the platform earns them
Cross-venue arbitrage and HFT-class microstructure (execution
infrastructure we cannot honestly simulate on free tooling); anything
requiring sub-minute latency; discretionary overlays (unfalsifiable).

## Portfolio logic
Target state: 2–4 DEPLOYED-FROZEN strategies spanning ≥ 2 mechanism classes
(directional / carry / event-reversion), correlation measured quarterly,
risk-weighted by inverse drawdown, each with its own retirement tripwires.
Research bandwidth (one researcher, free Colab) caps concurrent TESTED-stage
work at one family per quarter — over-diversifying half-validated
strategies is worse than one validated edge.

*Review checkpoint: after each batch closes, re-rank this document and log
the change.*
