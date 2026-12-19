"""Ramadan window long in emerging markets (Karachi Ramadan effect proxy).

Paper: Khan, K., Nasir, M. A. and Rossi, M. (2016), "The calendar anomalies on
performance and volatility of stock market: the effects of Ramadan on Karachi
Stock Exchange", Global Business and Economics Review.
doi:10.1504/gber.2017.080775

Rules (meta.json "rules"):
1. Use a hard-coded table of Ramadan start and end dates (Gregorian):
   2018-05-16 to 2018-06-14; 2019-05-06 to 2019-06-04; 2020-04-24 to
   2020-05-23; 2021-04-13 to 2021-05-12; 2022-04-02 to 2022-05-01; 2023-03-22
   to 2023-04-20; 2024-03-11 to 2024-04-09; 2025-03-01 to 2025-03-29;
   2026-02-18 to 2026-03-19; 2027-02-08 to 2027-03-09.
2. Rebalance daily. On each decision date, set the EEM weight to 1.0 if the
   date falls inside a Ramadan window, meaning on or after the start date and
   before the end date. Otherwise set it to 0 (cash).
3. Decisions are made on the session close, and execution happens at the next
   session's close under the engine's standard timing.
4. No shorting and no leverage. The strategy is in cash about 92% of the time.
   Cash earns nothing.

Implementation notes
* The test is start <= ctx.date < end on calendar dates. A window that starts
  on a non-session day therefore first triggers on the next session; the end
  date is exclusive, so the last decision inside the window is the last session
  before the end date.
* Dates outside the table (before 2018 or after the 2027 window) are cash.
* The target weight is returned on every decision date. Holding 100% EEM (or
  0%) does not drift away from the target, so re-sending it trades nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EEM"
WEIGHT_IN = 1.0

RAMADAN_WINDOWS = [
    ("2018-05-16", "2018-06-14"),
    ("2019-05-06", "2019-06-04"),
    ("2020-04-24", "2020-05-23"),
    ("2021-04-13", "2021-05-12"),
    ("2022-04-02", "2022-05-01"),
    ("2023-03-22", "2023-04-20"),
    ("2024-03-11", "2024-04-09"),
    ("2025-03-01", "2025-03-29"),
    ("2026-02-18", "2026-03-19"),
    ("2027-02-08", "2027-03-09"),
]
WINDOWS = [(pd.Timestamp(s), pd.Timestamp(e)) for s, e in RAMADAN_WINDOWS]


class Strategy(BaseStrategy):
    universe = ["EEM"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        day = pd.Timestamp(ctx.date).tz_localize(None).normalize() if pd.Timestamp(ctx.date).tzinfo else pd.Timestamp(ctx.date).normalize()
        in_ramadan = any(start <= day < end for start, end in WINDOWS)
        return {TICKER: WEIGHT_IN if in_ramadan else 0.0}
