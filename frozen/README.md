# frozen/v3_2_0 — immutable snapshot, 2026-07-11

This directory is a **snapshot**, not the current state of the project.
It records the compression-momentum strategy v3.2.0 exactly as it stood
when it was frozen for out-of-sample testing on 2026-07-11.

Nothing in here is edited, ever. That is the point of it.

## Read this before comparing files

The snapshot carries its own copies of documents and modules that also
appear, in newer form, under `docs/` and `modules/`. Where the two
differ, **the top-level directories are current and this directory is
history**. Divergences measured 2026-08-04:

| file | here (2026-07-11) | current copy |
|---|---|---|
| `qss1_hypothesis_ledger.md` | v3.2.0 ACCEPTED | v3.1 and v3.2.0 RETIRED |
| `fetch_binance_vision.py` | as at freeze | differs |
| `universe.py` | as at freeze | differs |

The seven manifest-covered modules and `data_layer.py` are
byte-identical between this directory and `modules/`, verified by `cmp`
on 2026-08-04. The cause of the two module divergences is deliberately
not asserted here; both versions are published and can be diffed
directly.

The strategy in this directory was subsequently tested out of sample
(study B3-1) and retired. The snapshot is preserved unchanged because a
frozen artifact that gets updated to match later findings is not a
frozen artifact.

## Verification

`FROZEN_MANIFEST.sha256` at the repository root records SHA-256 hashes
for the seven behaviour-defining modules:

    backtest_engine.py    event_filter.py       feature_engine.py
    funding_features.py   momentum_detector.py  oi_features.py
    setup_detector.py

Verify from inside this directory:

    cd frozen/v3_2_0 && sha256sum -c ../../FROZEN_MANIFEST.sha256

CI runs exactly this check on every push.

## Coverage disclosure

The signed manifest covers 7 of the 28 files in this directory. It does
**not** cover `data_layer.py`, `fetch_binance_vision.py`, `universe.py`,
the eight test files, the nine documents, or `trades_h5.csv`.

`ARCHIVE_INVENTORY_2026-08-04.sha256` at the repository root lists
hashes for all 28 files. It was generated on 2026-08-04, long after the
freeze, and is therefore **disclosure only**: it establishes that the
published copy matches the archive as read on that date. It is not a
signed manifest and carries no authority over the seven files above.
