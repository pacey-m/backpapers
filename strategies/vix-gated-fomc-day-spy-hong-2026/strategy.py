"""VIX-gated long SPY on FOMC announcement days.

Paper: Hong, S. Y., Seo, W.-K. and Seong, D. (2026), "Testing for
Predictability in Functional Responses: An Application to the Pre-FOMC Drift",
arXiv:2612.31923. (The paper proposes no trading rule; this rule is the
library's own derivation from its findings.)

Rules (meta.json "rules"):
1. Use a hard-coded list of scheduled FOMC announcement dates (the announcement
   day is the session on which the statement is released); the dates are given
   in the notes for the coder.
2. For each announcement day t, find the session t-2 (two NYSE sessions before
   the announcement day) and the session t-1.
3. On session t-2 (daily decision at the close), compute the ^VIX close on that
   date and the median of the ^VIX closes over the previous 250 sessions up to
   and including that date.
4. If the ^VIX close on t-2 is above that median, set the SPY target weight to
   +1.0 on the decision at t-2. It fills at the t-1 close and is held through
   the announcement-day close.
5. On session t-1 (decision at the close), set the SPY weight to 0, so the
   position is closed at the announcement-day close. If the t-2 condition was
   not met, the weight stays 0.
6. On all other days the SPY weight is 0 and the ^VIX weight is always 0. Cash
   earns nothing.
7. The strategy is expected to be invested about 8 days a year and in cash the
   rest of the time, and only on the subset of those days with elevated VIX.

Implementation notes
* Timing: orders fill at the close of the next session. The +1.0 decided at the
  t-2 close fills at the t-1 close; the 0 decided at the t-1 close fills at the
  t close. SPY is therefore held exactly over the announcement-day return
  (t-1 close to t close).
* Session t-2 is found by stepping back two weekdays from each announcement day
  (numpy business days). No NYSE holiday falls between t-2 and t for any listed
  date (checked by hand: MLK, Presidents', Memorial, Juneteenth, Independence,
  Labor Day and Good Friday never fall in those windows), so this equals two
  NYSE sessions.
* Every day returns explicit weights (SPY at its rule weight, ^VIX at 0). When
  the target equals the current holding nothing is traded, so this costs nothing.
* The median uses the last 250 ^VIX closes including t-2 (lookback = 250).
  "Above" is strict. A missing (NaN) VIX value means no position.
* Unscheduled (emergency) meetings are not in the list and are ignored.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MEDIAN_WINDOW = 250
LONG_WEIGHT = 1.0
SESSIONS_BEFORE = 2

FOMC_DATES = [
    "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13",
    "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
    "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19",
    "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
    "2020-01-29", "2020-03-18", "2020-04-29", "2020-06-10",
    "2020-07-29", "2020-09-16", "2020-11-05", "2020-12-16",
    "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16",
    "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
    "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15",
    "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
    "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14",
    "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
    "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12",
    "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
    "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
    "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17",
    "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09",
]

# Session t-2 for each announcement day t (two weekdays earlier).
ENTRY_DECISION_DATES = frozenset(
    pd.Timestamp(d)
    for d in np.busday_offset(
        np.array(FOMC_DATES, dtype="datetime64[D]"), -SESSIONS_BEFORE, roll="forward"
    )
)


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "D"
    lookback = MEDIAN_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spy = 0.0
        if ctx.date.normalize() in ENTRY_DECISION_DATES:
            vix = prices["^VIX"].iloc[-MEDIAN_WINDOW:]
            vix_close = float(vix.iloc[-1])
            vix_median = float(vix.median())
            if np.isfinite(vix_close) and np.isfinite(vix_median) and vix_close > vix_median:
                spy = LONG_WEIGHT
        return {"SPY": spy, "^VIX": 0.0}
