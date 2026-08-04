# QSS-1 · Charter Amendment v4.0 — The Platform Principles
**Date:** 2026-07-10 · **Status:** drafted per Talha's approval; binding on sign-off.
**Supersedes:** charter v3.1 objectives section only. All prior rules
(pre-registration, paranoid costs, kill/pass bars fixed in advance,
no-lookahead tests, batch caps, all-results logging) remain in force.

## Restated objective (honesty first)
The platform's goal is NOT "the best trading system in the world" — that is
not a falsifiable target and chasing it is how systems get overfit to
backtests. The goal is: **sustained positive expectancy after honest costs,
across changing regimes, with survival guaranteed by pre-registered risk and
retirement rules.** Compounding a modest real edge beats displaying a large
fake one. Every principle below serves that goal.

## P1 — Strategy impermanence
Every deployed strategy is temporary. Edges are rented, never owned
(Grossman-Stiglitz; measured decay base rates in published anomalies).
Therefore: (a) retirement tripwires are written AT deployment time, before
the first live signal; (b) deployment of a strategy never pauses research;
(c) the pipeline must always hold candidates in earlier lifecycle stages.

## P2 — The pipeline is the product
The platform's asset is the validated-edge factory: data infrastructure,
test suites, cost model, ledger, and the failure library. Individual
strategies are inventory with shelf lives. Success metric: rate of
independently validated edges produced minus rate of edges retired.

## P3 — Frozen strategies, adaptive portfolio
Adaptation happens ONLY at the portfolio level (which strategies are live,
at what risk weight). Deployed strategies are never retuned. Any parameter
change = a NEW strategy version that re-enters the pipeline at REGISTERED
and must beat the incumbent out-of-sample before replacing it.

## P4 — Design-assumptions register (the v3 frequency lesson)
Every quantitative design claim — signal frequency, cost levels, data
availability, capacity, expected n — enters a register with four fields:
**value · written derivation · cheapest falsification test · checkpoint
date.** No number enters a design document without a derivation. Assumptions
are scored at their checkpoints like hypotheses; a falsified assumption is
logged, not quietly forgotten.

## P5 — Feasibility gate (kill weak directions early)
Every strategy proposal begins with an upfront feasibility review BEFORE
significant development: (i) expected signal frequency, derived not asserted;
(ii) statistical power at that frequency — trades needed to detect the
plausible edge size; (iii) implementation cost in sessions; (iv) likely
research time to verdict; (v) the fastest experiment that could falsify the
idea. Proposals failing (v) cheaply are killed at the gate with a ledger
entry. Building before the gate is a charter violation.

## P6 — Red-team rule
Every design document and registration receives a recorded adversarial pass
before sign-off: the assistant is required to argue against feasibility and
find failure modes, not ratify goals. Reassurance is not validation — this
rule exists because assistant agreement functioned as evidence during v1
design, and it wasn't.

## P7 — Global research accounting
One ledger governs all strategy families. Every look at data — hypothesis
tests, diagnostics, era splits — accrues to platform-wide multiple-testing
debt and is logged, including failures. The failure library is a first-class
research asset.

## P8 — Lifecycle states (formalized in B3-3 governance spec)
IDEA → REGISTERED → TESTED → INCUBATION (paper/micro) → DEPLOYED-FROZEN →
WATCH → RETIRED. Transition criteria are pre-registered per strategy.
Entering WATCH is triggered by tripwires, never by discretion; leaving
RETIRED is impossible (a revived idea is a new registration).

*Sign-off: approved by ______ on ______*
