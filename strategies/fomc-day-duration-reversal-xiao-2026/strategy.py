"""FOMC announcement-day duration reversal (value minus growth).

Paper: Xiao, S. (2026), "Duration-Driven Returns and Institutional
Constraints", SSRN working paper. doi:10.2139/ssrn.7745098

Rules (meta.json "rules"):
1. Keep a hard-coded list of scheduled FOMC statement (announcement) dates, as
   given in notes_for_coder. Unscheduled or emergency meetings are excluded.
2. The aim is to be invested exactly over the announcement day: from the close
   of the session before the announcement to the close of the announcement
   session. Trades fill at the next session's close.
3. On each daily decision date t, look up the next NYSE session t+1 and the
   session after it, t+2.
4. If t+2 is a scheduled FOMC announcement date, target weights IWD = +1.0 and
   IWF = -1.0 (gross exposure 2). This order fills at the close of t+1, the
   session before the announcement.
5. If t+1 is a scheduled FOMC announcement date, target weights of 0 for both
   ETFs. This order fills at the close of the announcement day and closes the
   position.
6. On all other decision dates, also target 0 for both ETFs (flat, all capital
   in uninvested cash).
7. No other signal, filter or volatility scaling is applied.

Implementation notes
* Sessions t+1 and t+2 come from numpy's business-day calendar (Mon-Fri) with
  a hard-coded list of NYSE full-day closures (holidays plus the 2018-12-05
  and 2025-01-09 national days of mourning). This is deterministic and needs
  no data beyond the decision date. Closures after 2027 must be appended to
  NYSE_CLOSURES; until then later years fall back to plain weekdays.
* FOMC dates for 2027 and later must be appended to FOMC_DATES (marked spot
  below) once the Fed publishes them; without them the strategy stays flat.
* Explicit zero weights are returned on every non-entry day, so the position
  is always closed after the announcement session. Re-sending zeros while flat
  trades nothing.
* The price history is not used; lookback is kept small.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IWD"   # short-duration (value)
SHORT_TICKER = "IWF"  # long-duration (growth)
LEG_WEIGHT = 1.0

# Scheduled FOMC statement dates (unscheduled/emergency meetings excluded).
FOMC_DATES = frozenset([
    # 2015
    "2015-01-28", "2015-03-18", "2015-04-29", "2015-06-17",
    "2015-07-29", "2015-09-17", "2015-10-28", "2015-12-16",
    # 2016
    "2016-01-27", "2016-03-16", "2016-04-27", "2016-06-15",
    "2016-07-27", "2016-09-21", "2016-11-02", "2016-12-14",
    # 2017
    "2017-02-01", "2017-03-15", "2017-05-03", "2017-06-14",
    "2017-07-26", "2017-09-20", "2017-11-01", "2017-12-13",
    # 2018
    "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13",
    "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
    # 2019
    "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19",
    "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
    # 2020 (March 2020 actions were unscheduled and are excluded)
    "2020-01-29", "2020-04-29", "2020-06-10", "2020-07-29",
    "2020-09-16", "2020-11-05", "2020-12-16",
    # 2021
    "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16",
    "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
    # 2022
    "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15",
    "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
    # 2023
    "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14",
    "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
    # 2024
    "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12",
    "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
    # 2025
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
    "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
    # 2026
    "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17",
    "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09",
    # >>> APPEND 2027+ SCHEDULED FOMC DATES HERE ONCE THE FED PUBLISHES THEM <<<
])

# NYSE full-day closures that fall on weekdays.
NYSE_CLOSURES = np.array([
    # 2015
    "2015-01-01", "2015-01-19", "2015-02-16", "2015-04-03", "2015-05-25",
    "2015-07-03", "2015-09-07", "2015-11-26", "2015-12-25",
    # 2016
    "2016-01-01", "2016-01-18", "2016-02-15", "2016-03-25", "2016-05-30",
    "2016-07-04", "2016-09-05", "2016-11-24", "2016-12-26",
    # 2017
    "2017-01-02", "2017-01-16", "2017-02-20", "2017-04-14", "2017-05-29",
    "2017-07-04", "2017-09-04", "2017-11-23", "2017-12-25",
    # 2018
    "2018-01-01", "2018-01-15", "2018-02-19", "2018-03-30", "2018-05-28",
    "2018-07-04", "2018-09-03", "2018-11-22", "2018-12-05", "2018-12-25",
    # 2019
    "2019-01-01", "2019-01-21", "2019-02-18", "2019-04-19", "2019-05-27",
    "2019-07-04", "2019-09-02", "2019-11-28", "2019-12-25",
    # 2020
    "2020-01-01", "2020-01-20", "2020-02-17", "2020-04-10", "2020-05-25",
    "2020-07-03", "2020-09-07", "2020-11-26", "2020-12-25",
    # 2021
    "2021-01-01", "2021-01-18", "2021-02-15", "2021-04-02", "2021-05-31",
    "2021-07-05", "2021-09-06", "2021-11-25", "2021-12-24",
    # 2022
    "2022-01-17", "2022-02-21", "2022-04-15", "2022-05-30", "2022-06-20",
    "2022-07-04", "2022-09-05", "2022-11-24", "2022-12-26",
    # 2023
    "2023-01-02", "2023-01-16", "2023-02-20", "2023-04-07", "2023-05-29",
    "2023-06-19", "2023-07-04", "2023-09-04", "2023-11-23", "2023-12-25",
    # 2024
    "2024-01-01", "2024-01-15", "2024-02-19", "2024-03-29", "2024-05-27",
    "2024-06-19", "2024-07-04", "2024-09-02", "2024-11-28", "2024-12-25",
    # 2025
    "2025-01-01", "2025-01-09", "2025-01-20", "2025-02-17", "2025-04-18",
    "2025-05-26", "2025-06-19", "2025-07-04", "2025-09-01", "2025-11-27",
    "2025-12-25",
    # 2026
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25",
    "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25",
    # 2027
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31",
    "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24",
    # >>> APPEND LATER NYSE CLOSURES HERE <<<
], dtype="datetime64[D]")


def _next_sessions(date: pd.Timestamp) -> tuple[str, str]:
    """Return the NYSE sessions t+1 and t+2 after ``date`` as 'YYYY-MM-DD'."""
    day = np.datetime64(pd.Timestamp(date).strftime("%Y-%m-%d"), "D")
    t1 = np.busday_offset(day, 1, roll="forward", holidays=NYSE_CLOSURES)
    t2 = np.busday_offset(t1, 1, roll="forward", holidays=NYSE_CLOSURES)
    return str(t1), str(t2)


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t1, t2 = _next_sessions(ctx.date)
        if t2 in FOMC_DATES and t1 not in FOMC_DATES:
            return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
        return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
