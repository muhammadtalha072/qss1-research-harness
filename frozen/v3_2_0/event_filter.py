"""
QSS-1 · Batch 2 · H6 — Event blackout (FOMC + halvings edition)
================================================================
Hypothesis (design doc §6, finally built): setups triggered on high-impact
macro event days behave like coin flips with extra slippage; standing
aside improves expectancy.

SCOPE HONESTY: this edition embeds only (a) FOMC decision days 2019-2026
(public, stable, verified schedule — including the Fed's pre-published
2026 calendar) and (b) the two Bitcoin halvings. CPI/NFP and other
releases are ~170 monthly dates that will NOT be recited from memory;
supply them via CSV (columns: date,label — ISO dates, UTC) and they are
merged in. Results must be labeled 'FOMC+halving blackout' until then.

Rule: veto any setup whose bar falls on an event's UTC DATE (whole-day
blackout — deliberately simple/conservative for 4H bars).
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

FOMC_DECISION_DAYS = [
    # 2019
    "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19", "2019-07-31",
    "2019-09-18", "2019-10-30", "2019-12-11",
    # 2020 (incl. the two emergency cuts)
    "2020-01-29", "2020-03-03", "2020-03-15", "2020-04-29", "2020-06-10",
    "2020-07-29", "2020-09-16", "2020-11-05", "2020-12-16",
    # 2021
    "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16", "2021-07-28",
    "2021-09-22", "2021-11-03", "2021-12-15",
    # 2022
    "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15", "2022-07-27",
    "2022-09-21", "2022-11-02", "2022-12-14",
    # 2023
    "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14", "2023-07-26",
    "2023-09-20", "2023-11-01", "2023-12-13",
    # 2024
    "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31",
    "2024-09-18", "2024-11-07", "2024-12-18",
    # 2025
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30",
    "2025-09-17", "2025-10-29", "2025-12-10",
    # 2026 (Fed schedule published in advance)
    "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29",
    "2026-09-16", "2026-10-28", "2026-12-09",
]

HALVINGS = ["2020-05-11", "2024-04-20"]


def load_event_dates(extra_csv: str | None = None) -> set[date]:
    """Built-in FOMC + halvings, optionally extended by a user CSV with
    columns (date,label)."""
    days = {pd.Timestamp(d).date() for d in FOMC_DECISION_DAYS + HALVINGS}
    if extra_csv and Path(extra_csv).exists():
        ext = pd.read_csv(extra_csv)
        days |= {pd.Timestamp(x).date() for x in ext["date"]}
    return days


def event_blackout_veto(setups: pd.DataFrame,
                        event_days: set[date] | None = None) -> pd.DataFrame:
    """Drop setups whose bar falls on an event UTC date."""
    if setups.empty:
        return setups
    days = event_days if event_days is not None else load_event_dates()
    d = pd.to_datetime(setups["dt"], utc=True).dt.date
    return setups.loc[~d.isin(days)].reset_index(drop=True)
