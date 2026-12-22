"""Ramadan window: Indonesia (Muslim-majority) minus US equities.

Paper: Hassan, H. and Kayser, M. S. (2019), "Ramadan effect on stock market
return and trade volume: Evidence from Dhaka Stock Exchange (DSE)", Cogent
Economics & Finance. doi:10.1080/23322039.2019.1605105

Rules (meta.json "rules"):
1. Use a hard-coded table of Ramadan start and end dates (Gregorian):
   2016 Jun 6-Jul 5; 2017 May 27-Jun 24; 2018 May 16-Jun 14; 2019 May 6-Jun 4;
   2020 Apr 24-May 23; 2021 Apr 13-May 12; 2022 Apr 2-May 1; 2023 Mar 22-Apr 20;
   2024 Mar 11-Apr 9; 2025 Mar 1-Mar 29; 2026 Feb 18-Mar 19.
2. On each daily decision date, if the date falls inside a Ramadan window
   (inclusive of start and end), set target weights EIDO = +1.0 and SPY = -1.0.
3. Outside Ramadan windows hold no position: all weights are 0 and capital
   stays in cash earning nothing.
4. Because trades fill at the next session's close, the position effectively
   runs from the first session after the window opens, and exits are likewise
   one session late. Expected to be invested about 8% of the time.

Implementation notes
* Window membership is checked on the calendar date of the decision date
  (ctx.date, normalised to midnight), inclusive at both ends.
* A full target-weight dict is returned every day, as the rules state target
  weights for each decision date. Inside a window this resets the legs to
  +1/-1 daily (the engine charges costs on the small drift trades).
* Dates after the last tabled window (2026 Mar 19) are treated as outside any
  window, so the strategy holds cash until the table is extended.
* Prices are not used for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0

RAMADAN_WINDOWS: tuple[tuple[pd.Timestamp, pd.Timestamp], ...] = tuple(
    (pd.Timestamp(start), pd.Timestamp(end))
    for start, end in (
        ("2016-06-06", "2016-07-05"),
        ("2017-05-27", "2017-06-24"),
        ("2018-05-16", "2018-06-14"),
        ("2019-05-06", "2019-06-04"),
        ("2020-04-24", "2020-05-23"),
        ("2021-04-13", "2021-05-12"),
        ("2022-04-02", "2022-05-01"),
        ("2023-03-22", "2023-04-20"),
        ("2024-03-11", "2024-04-09"),
        ("2025-03-01", "2025-03-29"),
        ("2026-02-18", "2026-03-19"),
    )
)


def _in_ramadan(date: pd.Timestamp) -> bool:
    day = pd.Timestamp(date).normalize()
    if day.tzinfo is not None:
        day = day.tz_localize(None)
    return any(start <= day <= end for start, end in RAMADAN_WINDOWS)


class Strategy(BaseStrategy):
    universe = ["EIDO", "SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if _in_ramadan(ctx.date):
            return {"EIDO": LONG_WEIGHT, "SPY": SHORT_WEIGHT}
        return {"EIDO": 0.0, "SPY": 0.0}
