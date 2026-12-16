"""Pre-FOMC drift: hold E-mini S&P 500 futures only over scheduled Fed announcement days.

Paper: Lucca, D. O. and Moench, E. (2015), "The Pre-FOMC Announcement Drift",
Journal of Finance 70(1), 329-371. doi:10.1111/jofi.12196

Rules (meta.json "rules"):
1. Use the Federal Reserve's published calendar of scheduled FOMC meetings; the
   announcement day is the meeting's second day. Unscheduled meetings are left out.
2. Two weekdays before an announcement day, target 100% of NAV long the E-mini
   S&P 500 future (ES=F). The trade fills at the next session's settlement, the
   day before the announcement.
3. On the day before the announcement, target 0. That fills at the announcement
   day's settlement, so the position earns exactly one session: the
   announcement day, close to close.
4. Every other day: flat. Margin is idle cash, which earns nothing.

Weekdays are counted with numpy's business-day calendar; exchange holidays are
ignored (none has fallen next to a scheduled announcement since 2018).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# Second day of each scheduled meeting (federalreserve.gov/monetarypolicy/fomccalendars.htm,
# read 2026-12-16; the 2027 dates are tentative until confirmed at the preceding meeting).
FOMC_DATES = np.array([
    "2017-02-01", "2017-03-15", "2017-05-03", "2017-06-14", "2017-07-26", "2017-09-20", "2017-11-01", "2017-12-13",
    "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13", "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
    "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19", "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
    "2020-01-29", "2020-04-29", "2020-06-10", "2020-07-29", "2020-09-16", "2020-11-05", "2020-12-16",
    "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16", "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
    "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15", "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
    "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14", "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
    "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
    "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09",
    "2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28", "2027-09-15", "2027-10-27", "2027-11-17",
    "2028-01-26",
], dtype="datetime64[D]")


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        d = np.datetime64(prices.index[-1].date(), "D")
        ahead = FOMC_DATES[FOMC_DATES > d]
        if len(ahead) == 0:
            return {"ES=F": 0.0}
        # weekdays strictly between d and the announcement: 1 means the next session is the day before it
        between = int(np.busday_count(d + np.timedelta64(1, "D"), ahead[0]))
        return {"ES=F": 1.0 if between == 1 else 0.0}
