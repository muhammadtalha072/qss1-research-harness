# QSS-1 · Batch 3 Registration — Platform Batch
**Opened:** 2026-07-10 · **Cap:** 3 items, no exceptions · Governed by
charter v4.0. All numbers below are fixed BEFORE any data is downloaded or
any code is run. Deviations require a logged charter-amendment entry.

---

## B3-1 — Cross-sectional out-of-sample validation of frozen v3.2.0

**Question.** Does the frozen v3.2.0 rule set (compression momentum + OI
veto, exactly as accepted) carry positive expectancy on symbols it has
never seen? Secondary: does the unseen universe replicate the
strong-2018-22 / flat-2023-26 pattern (decay evidence) or show recent-era
edge (noise evidence)?

**Frozen configuration (no changes permitted in any branch):**
MomentumConfig defaults as accepted · OI veto: oi_change < +0.005 vetoed,
NaN passes · exit variant A · time_stop_bars=10 · dedup one-signal-per-
UTC-day **per symbol** (evaluation-mode choice made now, blind: per-symbol
dedup measures signal quality; the global one-per-day portfolio simulation
is reported as a secondary diagnostic only).

**Point-in-time universe rule (volume data only, no performance peeking):**
- Candidates: all Binance USDT spot pairs in the Vision archive, INCLUDING
  delisted pairs (survivorship handling).
- Exclusion classes, fixed now: stablecoin pairs; leveraged tokens
  (UP/DOWN/BULL/BEAR); wrapped/pegged duplicates (e.g. WBTC, BETH); the six
  in-sample symbols (BTC, ETH, SOL, BNB, XRP, PAXG).
- Entry: listing age ≥ 180 days AND trailing-90-day median daily quote
  volume ≥ **$25M**, refreshed monthly. Exit: delisting, or trailing median
  < $12.5M (hysteresis). If average monthly membership exceeds 30, raise
  the floor stepwise to $50M then $100M — mechanical rule, applied blind.
- Setups are only taken while a symbol is a member (no-lookahead: membership
  at month M uses data through M−1 only).

**Costs (paranoid-alt assumption, registered now):** fee 0.05%/side
unchanged; slippage **0.05%/side** base (vs 0.03% on majors), doubled in
HOT regime; both-touch = SL. OI veto applies where a USDT perp exists;
otherwise NaN passes (frozen law, PAXG precedent).

**Feasibility review (charter P5, applied to this item itself):**
- Signal-rate derivation: measured 400 setups / 51 symbol-years in-sample
  ≈ 7.8/symbol-year. ~25 symbols × ~5.5 yr (2020+ listings) ≈ 140
  symbol-years → expected n ≈ 500–1,500 (wide: alt compression behavior
  unknown).
- Power: same-day alt signals are correlated → day-clustered SEs required.
  At n≈600, clustered SE ≈ 0.05R → decisive (t≥2) only for true edge
  ≥ +0.10R; edges of +0.03–0.05R will remain ambiguous. This ambiguity zone
  is declared now; results inside it produce a logged "underpowered-
  positive/negative" verdict, not a re-run.
- Cost: ~3–4 Colab sessions (universe module + tests, klines fetch,
  targeted OI fetch, run, report).
- **Fastest kill (pilot probe, run first):** the 5 largest qualifiers by
  2023-01-01 trailing volume. Probe checks ONLY: (a) pipeline integrity on
  unseen symbols, (b) setup rate. If setup rate < 3/symbol-year → full test
  underpowered → stop, log, done in half a session. Probe rules: r_net is
  NOT computed or inspected at probe stage; probe symbols remain in the
  final pool (probe = engineering + rate check, not a peek).

**Viability gate:** < 150 total setups on the full universe → underpowered
→ stop and log. Gates are never loosened to manufacture sample size.

**Pass criteria (all required):**
(i) pooled expectancy after costs ≥ **+0.05R**;
(ii) 2023–2026 subsample expectancy > 0;
(iii) distribution: ≥ 60% of symbols with n ≥ 10 positive; leave-one-out on
best symbol AND best year keeps pooled expectancy > 0.
Always reported, never gated: day-clustered t and 95% CI, era split, exit
mix, veto counts, daily-P&L correlation vs the in-sample six.

**Pre-registered interpretation map:**
- PASS → breadth expansion becomes a registrable deployment change
  (separate entry, with re-derived concurrency caps and MC-DD); recent-era
  positivity on unseen symbols shifts the decay-vs-noise weight toward
  noise.
- FAIL replicating strong-early/flat-late → decay evidence strengthened by
  replication; v3.2.0 remains a 5-symbol incubation strategy.
- FAIL flat everywhere → symbol-level overfit evidence; logged as such.
In every branch: **zero parameter changes.** Failure is a result.

---

## B3-2 — Track B funding-carry: feasibility + design (no code yet)

**Mechanism.** Perp funding transfers cash to the side opposite crowded
leverage. Delta-neutral carry (long spot / short perp, or reverse) collects
the stream while price-hedged. Edge source is structural leverage-demand
imbalance — a payment stream, not price continuation → mechanically
independent of momentum (target: daily-P&L correlation with v3.2.0 near 0,
to be measured).

**Feasibility review (charter P5):**
- Prior base rates: BTC/ETH baseline funding historically ≈ 0.01%/8h
  (~11%/yr gross) with mania spikes; post-2023 institutional basis-trade
  crowding has compressed it. Honest prior: 5–15%/yr gross on majors,
  higher on alts with worse liquidity/blowup risk.
- Evaluation unit differs from momentum: not per-trade R but a daily carry
  P&L series (n ≈ 2,000+ days, autocorrelated) → annualized Sharpe with
  HAC/Newey-West errors. Power is NOT the constraint here; costs and tail
  risks (basis divergence, perp-leg liquidation, exchange risk) are.
- Implementation cost: funding history infra exists (funding_features.py).
  Carry-mode backtester (multi-week holds, funding accrual, margin) ≈ 2–3
  sessions — built ONLY if phase 1 passes.
- **Fastest kill (phase-1 experiment, one session, existing data):**
  compute gross annualized carry 2020–2026 for BTC and ETH under a naive
  pre-declared rule — hold short-perp carry while trailing-30d mean funding
  > 0, flat otherwise. **Kill bar: if 2023–2026 gross carry (BTC/ETH
  average, before costs) < 6%/yr → majors thesis dead**; a logged decision
  point then chooses between an alt-funding extension (new registration) or
  family kill. No backtester is built before phase 1 passes and the design
  doc is signed off.

**B3-2 deliverables:** phase-1 numbers + full design doc (mechanism, cost
model incl. both legs, margin/liquidation policy, kill/pass bars,
capacity), red-teamed per P6.

---

## B3-3 — Platform governance specification

**Deliverable:** `qss1_governance.md` containing:
1. Lifecycle state machine (charter P8) with transition criteria per state.
2. **v3.2.0 retirement tripwires, concrete numbers** (drafts to finalize):
   - Incubation halt: running expectancy < −0.25R after ≥ 15 journal trades
     (~4% false-halt if true edge +0.10R).
   - Mechanism-health: journal shadow-logs VETOED setups alongside taken
     ones; if forward (kept − vetoed) separation < +0.10R over the trailing
     60 shadow+real pairs → WATCH. (Backtest separation was +0.36R; its
     collapse is detectable ~20× faster than net-expectancy decay.)
   - Deployed-stage: trailing drawdown > 1.25 × the strategy's own MC-95
     band → WATCH; two consecutive review windows in WATCH → RETIRED.
   - Structural: OI data source discontinued → WATCH automatically.
3. Design-assumptions register template (value · derivation · cheapest
   falsification · checkpoint) seeded with live entries: alt setup-rate
   7.8/sym-yr (checkpoint: B3-1 probe); journal signal rate ~45/yr
   (checkpoint: month 3); funding gross-carry prior 5–15%/yr (checkpoint:
   B3-2 phase 1); alt slippage 0.05% adequacy (checkpoint: first 20 live
   fills); Colab/Drive capacity for 30-symbol universe (checkpoint: B3-1
   fetch).
4. Red-team procedure (P6) and global-ledger accounting rules (P7).

---

## Standing refusals (restated, batch-scope)
No parameter changes to v3.2.0 in any B3-1 branch · no threshold sweeps ·
no universe re-selection after seeing performance · no ML scorers on
unproven families · probe stages never inspect expectancy · all results
logged including failures.

**Execution order after sign-off:** B3-1 pilot probe (half session) →
B3-3 governance doc (parallel, no compute) → B3-2 phase-1 carry numbers →
B3-1 full run. Incubation journal for v3.2.0 proceeds in parallel as
non-batch infrastructure.

*Sign-off: approved by ______ on ______*
