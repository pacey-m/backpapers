"""Pre-FOMC week long Treasuries (TLT).

Paper: Xiao, S. (2026), "Duration-Driven Returns and Institutional
Constraints", SSRN working paper 7745098. doi:10.2139/ssrn.7745098

Rules (meta.json "rules"):
1. Use a hard-coded list of scheduled FOMC announcement dates (the second day
   of each scheduled meeting), given in notes_for_coder. Unscheduled or
   emergency meetings are excluded.
2. On each decision date d, find the next scheduled announcement date t that
   is strictly after d.
3. Let k be the number of weekdays (Monday to Friday, holidays ignored) from d
   to t, counting t but not d. For example, if d is the Monday before a
   Wednesday announcement, k = 2.
4. If 3 <= k <= 7, set the TLT target weight to 1.0 (100% of NAV). Otherwise
   set it to 0 and hold cash, which earns nothing.
5. Trades fill at the next session's close. The position is therefore bought
   at the close about six sessions before the announcement and sold at the
   close of the session before the announcement. It earns roughly the five
   close-to-close returns from t-5 to t-1 and never holds TLT over the
   announcement-day return.
6. No leverage, no shorting and no other signals.

Implementation notes
* k = numpy.busday_count(d + 1 day, t + 1 day), the weekdays in (d, t];
  exchange holidays are ignored, as the rules say.
* The full target weight is returned on every decision date (never "no
  change"); the engine only trades when the target differs from the holding.
* The calendar runs from 2017 to the last 2026 meeting (2026-12-09). The
  Federal Reserve's 2027 schedule is not included here because it could not
  be confirmed; once the last listed date has passed there is no known next
  announcement and the weight is 0, as the extraction notes instruct. The
  2027 dates must be appended (a new code version) for the strategy to keep
  trading in 2027.
* The March 2020 scheduled meeting is omitted (cancelled; replaced by
  emergency actions).
* The signal uses only the decision date, so lookback is minimal.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

K_MIN = 3
K_MAX = 7
WEIGHT = 1.0

FOMC_DATES = np.array(
    [
        # 2017
        "2017-02-01", "2017-03-15", "2017-05-03", "2017-06-14",
        "2017-07-26", "2017-09-20", "2017-11-01", "2017-12-13",
        # 2018
        "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13",
        "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
        # 2019
        "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19",
        "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
        # 2020 (March meeting omitted)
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
    ],
    dtype="datetime64[D]",
)


class Strategy(BaseStrategy):
    universe = ["TLT"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        d = np.datetime64(ctx.date.strftime("%Y-%m-%d"), "D")
        future = FOMC_DATES[FOMC_DATES > d]
        if future.size == 0:
            return {"TLT": 0.0}
        t = future.min()
        one_day = np.timedelta64(1, "D")
        k = int(np.busday_count(d + one_day, t + one_day))
        return {"TLT": WEIGHT if K_MIN <= k <= K_MAX else 0.0}
