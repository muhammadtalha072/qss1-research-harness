# QSS-1 — a pre-registered research harness for systematic trading

**This repository documents a strategy that did not work.** That is what
it is for.

QSS-1 is a research pipeline for discovering, validating and retiring
systematic trading strategies on Binance USDT spot pairs. Across three
batches it tested six hypotheses against a frozen champion, accepted
one, froze it, tested that one out of sample against bars written before
the test existed, and retired it.

Nothing here has been traded with real money. The interesting artifact
is not a strategy — it is the apparatus that killed one.

---

## Headline

| | |
|---|---|
| Hypotheses formally tested | 6 |
| Accepted in sample | 1 (open-interest expansion) |
| Survived out of sample | 0 |
| Strategies currently deployed | 0 |

The accepted strategy, **v3.2.0**, returned **+0.1063 R** per trade in
sample. Out of sample on 147 previously unseen symbols it returned
**+0.03130 R** against a **+0.05 R** pass bar registered months earlier.
It was retired.

The out-of-sample study also established something more useful than its
own point estimate: **it never had the power to answer its own
question.** At the realised sigma of 0.7866, 356 trades gives a minimum
detectable effect of **0.1168 R** — 2.3x the threshold it was meant to
resolve. Resolving +0.05 R at 80% power needs **1,943 trades**, roughly
fifteen further years of history.

The verdict is recorded as **underpowered-positive**, not as a null. A
null claims a test was run and found nothing. This test could not have
told a passing result from a failing one.

---

## Results

Every figure below is traceable to a document in `docs/`.

### In sample — 6 symbols, 1h bars, 2018-2026

| hypothesis | n | expectancy | verdict |
|---|---|---|---|
| v3.1.0 champion | 342 | +0.0206 R | baseline |
| H1 faster time stop | 363 | +0.0002 R | REJECTED |
| H2 conviction at ignition | 243 | +0.0534 R | REJECTED |
| H3 tighter compression | 242 | +0.0372 R | REJECTED |
| H4 funding-crowding veto | — | mechanism inverted | REJECTED |
| H5 open-interest expansion | 282 | **+0.1063 R** | **ACCEPTED** |
| H6 event blackout | 338 | +0.0288 R | REJECTED |

H2 missed a +0.06 R bar by 0.0066 R and was not waved through. That
precedent is binding and is cited in later batches.

Across batches 0-2, price-only hypotheses went **0-for-7**. The single
acceptance used positioning data.

### Out of sample — study B3-1, 147 unseen symbols

| registered rule | bar | measured | outcome |
|---|---|---|---|
| pooled expectancy after costs | >= +0.05 R | **+0.03130 R** | FAIL |
| 2023-2026 subsample | > 0 | +0.02673 R, t=0.53 | pass, vacuously |
| symbols (n>=10) positive | >= 60% | **4 of 8 = 50.0%** | FAIL |
| leave-one-out best symbol | > 0 | +0.02009 R | pass |
| leave-one-out best year | > 0 | +0.01464 R | pass |

Signals co-occur across symbols, so naive standard errors are wrong.
Date-cluster bootstrap (B=10,000, seed 7) gives a 95% interval of
**[-0.04784, +0.09758]** — 2.19x wider than naive, spanning zero,
cluster-adjusted t ~ 0.51. Kish effective n is 240.3 against a nominal
2,174: a design inflation of **3.01x**.

Retirement was decided on deployability, not on the point estimate:
Sharpe 0.351, maximum drawdown 1.78x total return, 36.7% of return from
1.4% of trades on one symbol, and a bootstrap total-return interval of
**[-19.12, +35.23] R** around an observed +11.14 R.

---

## How it works

- **Pre-registration.** Pass bars, universe rules and diagnostics are
  fixed and signed before any net return exists. `docs/` contains the
  registration and every amendment, in order.
- **Append-only ledgers.** Hypotheses, mistakes, assumptions and data
  looks are recorded permanently. Failures are never deleted.
- **Every look is debt.** Each diagnostic accrues to platform-wide
  multiple-testing debt, including the ones that found nothing.
- **Power before execution.** The standing power gate, written *because*
  B3-1 failed to apply it, forbids executing any batch whose minimum
  detectable effect exceeds the effect it is meant to detect.
- **Frozen means frozen.** `frozen/v3_2_0/` is byte-verified against a
  signed SHA-256 manifest on every push. An improved strategy is a new
  strategy, not an edit.
- **Mistakes are first-class.** `docs/qss1_mistakes_register.md` records
  every error found, including ones that invalidated published figures
  and required an erratum.

## Costs

Modelled, not assumed away: 0.05%/side taker fees, 0.05%/side slippage
on alt pairs, slippage doubled in high-volatility regimes, and
simultaneous stop/target touches always resolved as the loss.

## Limitations

- Single venue, single data source, spot only.
- No live fills. Nothing here has been traded.
- The in-sample work used six liquid symbols; that is a small sample and
  the hypotheses were formed after seeing the champion's era split.
- The out-of-sample study is underpowered by its own measurement, as
  documented above.
- One accepted result out of six is not evidence of a working process,
  only of a process that reports its failures.

## Layout

```
frozen/v3_2_0/   immutable 2026-07-11 snapshot + signed manifest
modules/         current modules and 11 offline test suites
docs/            charter, registrations, amendments, ledgers, registers
results/         trade records and universe membership audit
```

Read `frozen/README.md` before comparing files across directories.

## Verify and run

```bash
cd frozen/v3_2_0 && sha256sum -c ../../FROZEN_MANIFEST.sha256
cd modules && for f in test_*.py; do python "$f"; done
```

Market data is not committed. `modules/fetch_binance_vision.py` pulls
1h klines from Binance's public archive; reproducing B3-1 end to end
requires rebuilding that cache for the full universe.

## Status

Research only. Backtested. Never traded live. No strategy is currently
deployed. Nothing here is financial advice.

MIT licensed.
