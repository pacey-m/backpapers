"""FOMC announcement-window long Magnificent Seven, hedged with SPY.

Paper: Ling, T.-H., Ooi, A.-Y. and Ab Wahab, S. N. A. (2026), "Federal Reserve
Monetary Policy Shocks and Stock Market Reactions: Evidence from the Magnificent
Seven", International Journal of Research and Innovation in Social Science
10(12), 5795-5807. doi:10.47772/ijriss.2026.101200389

Rules (meta.json "rules"):
1. Use the hard-coded list of scheduled FOMC decision dates (the last day of
   each meeting), 2018-2025 (see FOMC_DATES below).
2. Call D the FOMC decision date (day 0). The trade enters at the close of D-1
   and exits at the close of D+1, so it captures the day 0 and day +1 returns,
   which is the paper's [0;1] window.
3. Because trades fill at the next session's close, the strategy is invested as
   follows. On each decision date equal to D-2 (two sessions before D), D-1 or
   D, target weights are +1/7 in each of AAPL, MSFT, AMZN, GOOGL, META, NVDA and
   TSLA, and -1.0 in SPY. On every other decision date, all weights are 0 (cash).
4. Gross exposure is 2.0 while invested (1.0 long and 1.0 short). The strategy
   is in cash about 90% of the time.

Implementation notes
* Rule 3 is implemented literally: decision dates D-2, D-1 and D return the
  long/short targets, every other decision date returns all zeros. Note that
  with the engine's one-session execution lag, the zero weights decided on D+1
  fill at the close of D+2, so the realised holding runs from the close of D-1
  to the close of D+2. This differs from the window described in rule 2; the
  explicit schedule of rule 3 (also given in the extraction notes) is followed.
* "t is D-k" means there are k NYSE sessions after t up to and including D.
  Future sessions are not in ``prices``, so they are counted as weekdays with
  numpy's business-day calendar. For every listed FOMC date, no NYSE holiday
  falls between D-2 and D (all D are Wednesdays or Thursdays and none share a
  week with a Monday-to-Wednesday market holiday), so the weekday count equals
  the session count. All listed dates are weekdays (NYSE sessions).
* Only the nearest FOMC date on or after t matters, since meetings are weeks
  apart. After the last hard-coded date the strategy stays in cash.
* The targets are re-sent on D-1 and D, so the position is rebalanced back to
  +1/7 per stock and -1.0 SPY on those days, as rule 3 states.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STOCKS = ["AAPL", "MSFT", "AMZN", "GOOGL", "META", "NVDA", "TSLA"]
HEDGE = "SPY"
STOCK_WEIGHT = 1.0 / 7.0
HEDGE_WEIGHT = -1.0
SESSIONS_BEFORE = 2  # active on D-2, D-1 and D

FOMC_DATES = np.array(
    [
        "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13",
        "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
        "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19",
        "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
        "2020-01-29", "2020-04-29", "2020-06-10", "2020-07-29",
        "2020-09-16", "2020-11-05", "2020-12-16",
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
    ],
    dtype="datetime64[D]",
)


class Strategy(BaseStrategy):
    universe = ["AAPL", "MSFT", "AMZN", "GOOGL", "META", "NVDA", "TSLA", "SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        today = np.datetime64(pd.Timestamp(ctx.date).date(), "D")
        upcoming = FOMC_DATES[FOMC_DATES >= today]
        if upcoming.size == 0:
            return flat
        day0 = upcoming[0]
        one = np.timedelta64(1, "D")
        # Sessions after today up to and including D (0 when today is D).
        sessions_to_d = int(np.busday_count(today + one, day0 + one))
        if sessions_to_d > SESSIONS_BEFORE:
            return flat
        target = {t: STOCK_WEIGHT for t in STOCKS}
        target[HEDGE] = HEDGE_WEIGHT
        return target
