"""Lunar Moon Festival effect in East Asian equities.

Paper: Kuo, J.-M., Coakley, J. and Wood, A. (2010), "The lunar moon festival and
the dark side of the moon", Applied Financial Economics.
doi:10.1080/09603107.2010.507172

Rules (meta.json "rules"):
1. Mid-Autumn Festival dates (15th day of the 8th lunar month) are a fixed
   table, 2015 to 2035 (FESTIVAL_DATES below).
2. The event window of each year runs from 7 calendar days before the festival
   date to 7 calendar days after it, both ends included (about two weeks, or
   roughly 10 trading sessions).
3. The check is made at every daily close. Because a trade fills at the next
   session's close and first earns a return in the session after that, take the
   date two business days (Monday to Friday) after the decision date and test
   whether it lies inside an event window.
4. If that date is inside a window and no position is held, sell short FXI, EWT
   and EWY with a weight of -1/3 each (100% of NAV short in total).
5. While that date stays inside the window and the short is already open, make
   no change.
6. If that date is outside every window and a position is held, close all three
   positions.
7. Otherwise hold nothing. The strategy is therefore out of the market for about
   96% of the year.

Implementation notes
* "Position held" means any ticker appears in ctx.holdings. The three positions
  are opened and closed together.
* Business days are Monday to Friday; exchange holidays are ignored, as the rule
  states, so a trade can be off by one session.
* "No change" and "hold nothing while flat" both return None, so nothing is
  traded. The open short drifts with prices and is not rebalanced.
* Years outside the date table have no event window.
* The rules use no price history, so lookback is only a small positive number.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FESTIVAL_DATES = tuple(
    pd.Timestamp(day)
    for day in (
        "2015-09-27", "2016-09-15", "2017-10-04", "2018-09-24", "2019-09-13",
        "2020-10-01", "2021-09-21", "2022-09-10", "2023-09-29", "2024-09-17",
        "2025-10-06", "2026-09-25", "2027-09-15", "2028-10-03", "2029-09-22",
        "2030-09-12", "2031-10-01", "2032-09-19", "2033-09-08", "2034-09-27",
        "2035-09-16",
    )
)
WINDOW_DAYS = 7          # calendar days either side of the festival
BUSINESS_DAYS_AHEAD = 2  # first session in which a new trade earns a return
SHORT_WEIGHT = -1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["FXI", "EWT", "EWY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = ctx.date + pd.offsets.BDay(BUSINESS_DAYS_AHEAD)
        in_window = any(abs((target - day).days) <= WINDOW_DAYS for day in FESTIVAL_DATES)
        held = any(ticker in ctx.holdings for ticker in self.universe)

        if in_window and not held:
            return {ticker: SHORT_WEIGHT for ticker in self.universe}
        if not in_window and held:
            return {ticker: 0.0 for ticker in self.universe}
        return None
