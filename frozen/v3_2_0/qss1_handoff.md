# QSS-1 · MASTER HANDOFF — Batch 3 Kickoff
**Date:** 2026-07-11 · **Supersedes** all prior handoffs (freeze-time copy
preserved in `v3_2_0_frozen/`). Read top-to-bottom before writing any code.
**Sign-off state:** Charter v4.0 + Batch 3 registration + four proposal
numbers SIGNED by Talha 2026-07-11. Registration terms are now frozen;
changes require a logged charter amendment.

---

## 0. WHAT THIS PROJECT IS NOW
A quantitative research **platform**, not a single strategy. The pipeline
(data → features → detectors → vetoes → paranoid-cost backtest → ledger)
is the product; strategies are temporary inventory with pre-registered
retirement rules. One validated strategy exists (v3.2.0, frozen, in
incubation). Batch 3 is open: validate breadth, open a second edge family,
formalize governance.

## 1. CURRENT STATE — 30-SECOND VERSION
- Champion: **v3.2.0** = compression momentum + OI-expansion veto.
  ACCEPTED 2026-07-10. +0.1063R, n=282, WR 54.3%, PF 1.353, MC-DD95 12.24R,
  t=2.27, bootstrap CI [+0.013,+0.198]. Live expectation set at
  **+0.03–0.08R/trade** (recent era is the honest anchor).
- Immutable archive: `MyDrive/qss1/v3_2_0_frozen/` (code+tests+trades+docs,
  byte-verified). NEVER modified.
- Batch 3 registered & signed: B3-1 cross-sectional OOS, B3-2 funding-carry
  feasibility, B3-3 governance spec. Full terms:
  `qss1_batch3_registration.md` — that document is LAW for this batch.
- Next build (this chat's job): **B3-1 universe module + tests + pilot
  probe**, exactly as registered. Probe NEVER computes r_net.

## 2. ARCHITECTURE
Environment: Google Colab (free) + Drive at `MyDrive/qss1/` as source of
truth. Claude project holds read-only copies for reasoning.

Data flow:
Binance Vision archive (spot 4h klines 2018+; futures OI/funding 2020+)
→ `fetch_binance_vision.py` (zips → parquet in `data_cache/`)
→ `data_layer.py` (DataConfig/DataLayer, UTC, gap handling, `synthetic` flag)
→ `feature_engine.py` (ATR, BBW, percentile ranks, vol_ratio_20, regime)
→ detector: `momentum_detector.py` (v3 champion family) |
  `setup_detector.py` (retired v1/v2 trend family, kept for reproducibility)
→ veto layers: `oi_features.py` (H5, ACTIVE) · `funding_features.py`
  (H4, rejected, kept) · `event_filter.py` (H6, rejected, kept)
→ `backtest_engine.py` (simulate_trade, run_backtest, compute_metrics,
  metrics_by; costs baked into r_net)
Tests: 7 pytest files, ~60 green tests incl. no-lookahead tests.

Colab session ritual (EVERY new kernel — skipping this caused a NameError
incident):
```
from google.colab import drive; drive.mount('/content/drive')
!cp -r /content/drive/MyDrive/qss1/* .
!rm -rf __pycache__
!pip install pandas pyarrow requests -q
```
Then rebuild state (imports → feats → setups) before any analysis cell.
Backup after creating/altering files: `!cp <files> /content/drive/MyDrive/qss1/`
— `!cp` ALWAYS on its own line (semicolon-after-Python caused a silent
zero-output SyntaxError incident).

## 3. FROZEN STRATEGY v3.2.0 — EXACT SPEC (never change)
Detector `MomentumConfig` (all defaults): atr_pct_max=25 · bbw_pct_max=25 ·
min_compression_bars=10 · max_compression_lookback=100 · **vol_trigger=1.3**
· stop_atr=1.0 · quarantine_bars=30 · H2 knobs OFF (min_body_pct=0,
min_break_atr=0).
Selection: `apply_one_per_day` (one signal per UTC day, global across the
in-sample six).
Veto: `oi_expansion_veto` — skip if breakout-bar oi_change < **+0.005**;
**NaN passes** (veto requires evidence; PAXG/pre-2020 unfilterable).
Backtest: `BacktestConfig(exit_variant="A", time_stop_bars=10)` — note the
override; the dataclass default is 24 but the FROZEN value is **10**.
Other defaults live: taker_fee=0.0005/side, slippage=0.0003/side (majors),
HOT regime = atr_pct>80 → slippage×2, both-touch=SL,
enforce_single_position=True.
In-sample universe: BTC, ETH, SOL, BNB, XRP, PAXG /USDT, 2018→2026-07.
Trade record: `trades_h5.csv` (282 filled).
Acceptance caveats ON RECORD: 2022 ≈ 75% of recent-era profit; 2023–26
subsample +0.031R (n=116, n.s.); pre-2020 unfiltered by construction;
decay-vs-noise UNRESOLVED (era difference t≈1.3 — do not overclaim either
direction).

## 4. VERDICT HISTORY (full, so nothing is retried)
- v1 trend-pullback 1H: **REJECTED** −0.234R. Autopsy: costs ≈0.15R/trade
  at 1H = structural floor; textbook price action carried no edge.
- v2 trend-pullback (amendment v2, 4H/1D, k=2.0, vol_trigger=1.0):
  **REJECTED** −0.12 to −0.22R. Trend-pullback family RETIRED.
- v3.1.0 compression momentum: champion at +0.021R (n=342) — kept as base.
- Batch 1 (price-only refinements): H1 cut-purgatory-faster REJECTED
  (mechanism falsified; slow winners need the 10 bars). H2 conviction
  REJECTED near-miss (+0.0534 vs bar +0.06 — bar HELD; precedent). H3
  tighter coil REJECTED (recent era negative).
- Batch 2 (orthogonal data): H4 funding-crowding veto REJECTED (mechanism
  inverted — crowding persists). **H5 OI-expansion ACCEPTED → v3.2.0.**
  H6 event blackout REJECTED (only 7 calendar overlaps; below bar).
- Pattern the roadmap is built on: price-only ideas 0-for-7; the one
  accept used positioning data.

## 5. CHARTER v4.0 (P1–P8, binding; full text on Drive)
P1 strategy impermanence (retirement rules written at deployment; research
never pauses). P2 pipeline-is-product. P3 frozen strategies / adaptive
portfolio (changes = new version through full pipeline). P4
design-assumptions register (value·derivation·cheapest falsification·
checkpoint — no underived numbers in design docs). P5 feasibility gate
before any build (freq, power, cost, time, fastest kill). P6 red-team rule
(assistant must argue against, not ratify — reassurance is not validation).
P7 global research accounting (one ledger, all looks logged, failures are
assets). P8 lifecycle: IDEA→REGISTERED→TESTED→INCUBATION→DEPLOYED-FROZEN→
WATCH→RETIRED; tripwires trigger WATCH, never discretion.
Objective (preamble): sustained positive expectancy after honest costs +
survival. "Best in the world" is explicitly NOT a target.

## 6. BATCH 3 — SIGNED TERMS (summary; registration doc is authoritative)
**Four signed numbers (LOCKED 2026-07-11):**
1. Universe floor **$25M** trailing-90d median daily quote volume, monthly
   refresh, **$12.5M** hysteresis exit; escalate $50M→$100M only if avg
   membership >30 (mechanical, blind).
2. Alt slippage **0.05%/side** base (HOT doubling retained; fees unchanged).
3. B3-1 pass bars: pooled ≥ **+0.05R** · 2023–26 subsample > 0 · ≥ **60%**
   of symbols (n≥10) positive · leave-one-out (best symbol AND best year)
   stays > 0.
4. B3-2 phase-1 kill bar: 2023–26 gross carry (BTC/ETH avg) < **6%/yr**
   → majors thesis dead.

**B3-1** cross-sectional OOS of frozen v3.2.0. Universe: all Binance USDT
spot pairs incl. DELISTED (survivorship); exclusions fixed: stablecoins,
leveraged tokens (UP/DOWN/BULL/BEAR), wrapped/pegged (WBTC, BETH…), the
in-sample six. Entry: listing age ≥180d AND floor above; membership at
month M uses data through M−1 only (no lookahead). Dedup for B3-1:
one-per-UTC-day **per symbol** (registered blind; global one-per-day
portfolio sim = secondary diagnostic only). Day-clustered SEs mandatory.
Viability gate: <150 setups → stop, log. Declared ambiguity zone: test is
decisive only for |edge| ≥ ~+0.10R at n≈600 clustered; +0.03–0.05 results
get logged as underpowered, NOT re-run.
**Pilot probe (FIRST):** 5 largest qualifiers by 2023-01-01 trailing
volume. Checks pipeline integrity + setup rate ONLY. Kill: rate
<3/symbol-yr. **r_net is never computed at probe stage** — probe symbols
stay in the final pool; peeking would contaminate.
Interpretation map (pre-registered): PASS → breadth expansion becomes a
separately registered deployment change (re-derived concurrency + MC-DD);
recent-era positive on unseen symbols → decay-vs-noise shifts toward
noise. FAIL replicating early-strong/late-flat → decay evidence
strengthened. FAIL flat → symbol-overfit evidence. ALL branches: zero
parameter changes. Failure is a result.

**B3-2** funding carry: phase-1 ONLY (one session, existing
funding_features infra): naive rule = hold short-perp carry while
trailing-30d mean funding > 0, flat otherwise; compute gross annualized
carry BTC+ETH 2020–26. Apply kill bar #4. No backtester before phase-1
pass + design-doc sign-off. Evaluation unit is daily P&L Sharpe with
HAC errors, not per-trade R.

**B3-3** governance spec → `qss1_governance.md`: P8 state machine;
v3.2.0 tripwires to finalize (drafts: incubation halt exp<−0.25R after
≥15 journal trades; mechanism-health WATCH if forward kept-vs-vetoed
separation <+0.10R over trailing 60 — journal shadow-logs vetoed setups
for this; deployed WATCH if trailing DD >1.25×MC-95; two consecutive WATCH
windows → RETIRED; OI feed discontinued → WATCH); design-assumptions
register (template + seeds below); red-team procedure; global-ledger rules.

**Execution order:** B3-1 probe → B3-3 governance doc (no compute, can
parallel) → B3-2 phase-1 → B3-1 full run. Incubation journal for v3.2.0 =
parallel NON-batch infrastructure (signals logged at generation time, demo
execution; 3 months validates EXECUTION not expectancy — ~10–15 trades;
statistical confirmation needs 60+ trades ≈ 12–16 months at ~45
setups/yr; micro-live 0.25–0.5% is a pre-registered review gate at ~25
trades, not a default).

## 7. DESIGN-ASSUMPTIONS REGISTER — SEED (P4)
| assumption | value | derivation | falsification | checkpoint |
|---|---|---|---|---|
| alt setup rate | 7.8/sym-yr | 400 setups/51 sym-yr in-sample | probe rate | B3-1 probe |
| journal signal rate | ~45/yr | measured, 6 symbols | count | month 3 |
| funding gross carry | 5–15%/yr | historical funding levels | phase-1 calc | B3-2 p1 |
| alt slippage adequacy | 0.05%/side | paranoid prior, thin books | live fills | first 20 fills |
| Colab capacity 30 syms | OK | extrapolate 6-sym RAM/time | B3-1 fetch | B3-1 fetch |

## 8. RESEARCH ROADMAP (full doc on Drive)
H1(now): F1 momentum (live) · F2 funding carry (B3-2). H2(Batch 4+): F3
liquidation-cascade reversion (top candidate; reuses OI infra; 1H cost
floor is the gate question) · F4 cross-sectional relative momentum (needs
B3-1 universe infra) · F5 basis = F2 phase-2, not a separate slot.
H3(parked): F6 vol risk premium (Deribit infra) · F7 on-chain flow (data
integrity first) · F8 seasonality (single pre-declared hypothesis only).
Out of scope: cross-venue arb, HFT, sub-minute, discretionary overlays.
Portfolio target: 2–4 frozen strategies, ≥2 mechanism classes, one family
in TESTED per quarter max.

## 9. CODING STANDARDS (observed conventions — keep them)
- Python, type hints, `@dataclass` configs with explicit defaults;
  frozen values passed EXPLICITLY at call sites (see time_stop_bars=10).
- Pure functions on DataFrames in; trade-record DataFrames out. Validate
  required columns up front (`REQUIRED_COLS`, raise ValueError).
- All timestamps UTC. Deterministic seeds for anything stochastic
  (rng 7/42 precedent). Parquet caching under `data_cache/`.
- Tests first: every new module ships with a pytest file; MANDATORY
  no-lookahead test for anything time-indexed (B3-1 universe module needs:
  membership-uses-only-past-data test + delisted-pair-included test +
  hysteresis test + exclusion-classes test).
- One concern per module; keep rejected-hypothesis code in place, flagged,
  for reproducibility.
- Numbers reported with n and SE; era split 18-21/22-26 is the standard
  cut; day-clustered SE when signals can co-occur.

## 10. FOLDER STRUCTURE + FILE INVENTORY
`MyDrive/qss1/` (source of truth): 9 modules — backtest_engine ·
data_layer · event_filter · feature_engine · fetch_binance_vision ·
funding_features · momentum_detector · oi_features · setup_detector; 7
test files (test_backtest_engine, test_data_layer, test_feature_engine,
test_momentum_detector, test_setup_detector, test_setup_detector_helpers,
test_v2_timeframes); `trades_h5.csv`; `data_cache/`; docs:
qss1_charter_v3_1.md · qss1_charter_amendment_v4.md ·
qss1_batch3_registration.md · qss1_research_roadmap.md ·
qss1_hypothesis_ledger.md (4,292 B post-acceptance version) ·
qss1_amendment_v2.md · qss1_handoff.md (this file) ·
`v3_2_0_frozen/` (immutable snapshot, byte-verified 2026-07-11).
Note: legacy `fetch_data.py` (v1 ccxt) exists only in the Claude project;
superseded — do not resurrect.
B3-1 will ADD: `universe.py` + `test_universe.py` (+ a daily-klines cache
under `data_cache/daily/`). Name them exactly that.

## 11. KNOWN MISTAKES — DO NOT REPEAT (Batches 0–2)
1. **Underived design number** (the ~1/day signal goal): conjunction
   fallacy + goal-as-forecast + no cheap falsification + assistant
   reassurance standing in for derivation. Fix = P4+P5+P6. Delivered
   45/yr vs 260/yr target.
2. **Holdout contamination:** the 6-month "pristine" holdout was consumed
   by era-split diagnostics. Diagnostics are looks. Forward data is the
   only clean OOS; B3-1's unseen SYMBOLS are the one legitimate shortcut.
3. **`!cp` after a semicolon** → parse-time SyntaxError → entire cell
   produced ZERO output (nearly issued a verdict on nonexistent tables).
4. **Index-reset bug:** `oi_expansion_veto` resets index; an
   `isin(h5.index)` veto-accounting selected the WRONG 87 rows. Recompute
   masks from data, never from reset indices.
5. **Fresh-kernel NameError:** analysis cells run only after the session
   ritual + setup rebuild.
6. **Ledger lag:** H5 acceptance sat unrecorded on Drive for a day; the
   snapshot briefly contained the stale ledger. Update ledger + backup in
   the SAME session as any verdict; byte-check (`wc -c`, `ls -la`) after
   every Drive write — this audit caught 3 real gaps.
7. **Overclaiming decomposition:** "88% of edge is pre-2023" is a point
   estimate; the era DIFFERENCE is t≈1.3. State both, always.
8. **Near-miss temptation:** H2 at +0.0534 vs +0.06 bar was NOT waved
   through. Bars hold. That precedent is binding.
9. Retired ideas that must not silently return: breakeven stops (v1 §12),
   1H entries for this family (cost floor 0.15R), trend-pullback family,
   funding-crowding-as-contrarian, wider event blackouts, ADX/confidence/
   session/regime filters on v3.2.0 (all rejected at Batch-3 gate — a
   session filter may enter a FUTURE batch as ONE pre-declared hypothesis).

## 12. NEVER CHANGE (hard list)
- Anything in `v3_2_0_frozen/`.
- v3.2.0 parameters (§3) in any B3-1 branch or "improvement" discussion.
- Signed Batch 3 numbers (§6) — amendment = logged charter change only.
- Kill/pass bars after registration; universe rule after first download;
  probe's no-r_net rule; NaN-passes veto law; paranoid cost floors
  (fees 0.05%/side, both-touch=SL, HOT doubling).
- The ledger: append-only. Failures are logged, never deleted.

## 13. STATISTICAL CONSTANTS (carry these)
SD(r_net) ≈ 0.79R → SE ≈ 0.79/√n (unclustered). Detecting true +0.08R at
80% power ≈ 600 trades ≈ 13 yrs at 45/yr → single-strategy P&L is
un-monitorable; monitor MECHANISM (backtest kept-vs-vetoed separation
+0.36R; collapse detectable ~20× faster). Cost floor ~0.15R/trade at 1H.
Champion SD context: avg win ~0.8R, avg loss ~−0.66R. 60% WR at this
geometry ⇒ +0.22R — treat any filter "achieving" it in-sample as
selection bias by arithmetic.

## 14. WORKING STYLE (Talha)
Mobile-friendly, focused, step-by-step numbered cells; honest numbers with
n/SE over reassurance; red-team before sign-off; verify every Drive write
with ls/wc; reference Drive filenames instead of re-pasting code; explicit
sign-off gates before implementation; failure is an acceptable, loggable
outcome. Talha runs cells and pastes outputs; Claude audits outputs
line-by-line before proceeding.

## 15. NEXT TASKS — IN ORDER (new chat starts at #1)
1. Confirm file access; restate §3 frozen spec + §6 signed numbers from
   memory of THIS document (sanity handshake).
2. Build `universe.py`: monthly point-in-time membership from daily
   quote-volume parquets (fetch via Vision daily klines, incl. delisted);
   implements floor/hysteresis/exclusions/age exactly per §6. Plus
   `test_universe.py` (no-lookahead, delisted-included, hysteresis,
   exclusions). Red-team pass recorded, then Talha sign-off.
3. Run pilot probe: derive the 5 qualifiers at 2023-01-01, fetch their 4h
   klines, run FROZEN detector, report setup rate + pipeline integrity.
   NO r_net. Kill bar: <3/sym-yr.
4. If probe passes → B3-3 governance doc (parallel-friendly) → B3-2
   phase-1 carry numbers → B3-1 full fetch + run → score against §6 bars →
   ledger entry (any branch).
5. Parallel, non-batch: incubation journal module for v3.2.0
   (signal+shadow-veto logging at generation time; tripwires per B3-3).

*Handoff generated 2026-07-11 by the Batch-2/Batch-3-registration Claude
instance. The registration document outranks this summary wherever they
could be read to differ.*
