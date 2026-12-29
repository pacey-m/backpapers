"""Ramadan holding window on Indonesian stocks (EIDO).

Paper: Arifin, S. R., Putri, R. A. S. I., Maridelana, V. P., Sibarani, E. F. and
Noviasari, T. P. (2026), "The Dynamics of Indonesian Food and Beverage Sector
Stocks during Holy Month of Ramadan using Markov Switch Approach",
International Journal of Business and Quality Research 4(4), 1140-1152.
doi:10.63922/ijbqr.v4i04.8443

Rules (meta.json "rules"):
1. Trade one instrument, EIDO, as a proxy for the Indonesian food and beverage
   stocks of the paper.
2. Ramadan is defined by the official Indonesian (Ministry of Religious Affairs)
   calendar: it runs from 1 Ramadan through the day before Eid al-Fitr
   (1 Syawal), both ends included.
3. Hold EIDO at 100% of NAV so that the position earns the daily close-to-close
   return of every session dated within Ramadan (our choice of long direction
   and full weight). Because an order fills at the next session's close, the
   decision on session t targets 100% if the second weekday after t falls within
   Ramadan.
4. On all other decision dates the target weight is 0 and the capital stays in
   cash (our choice). The strategy is expected to be out of the market about 92%
   of the time.

Implementation notes
* The calendar is a fixed table of (1 Ramadan, Eid al-Fitr) pairs; a date d is in
  Ramadan if first <= d < eid. Dates from 2027 on are astronomical estimates and
  may be off by a day.
* The table covers 2017 to 2035. Dates outside it count as not Ramadan.
* The "second weekday after t" counts Monday to Friday only and ignores exchange
  holidays, as the rule states, so a holiday can shift an entry or exit by a day.
* The calendar is known in advance, so looking two weekdays ahead uses no future
  market data. Prices are not used by the signal.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
WEIGHT = 1.0
WEEKDAYS_AHEAD = 2

# (1 Ramadan, Eid al-Fitr). The Eid day itself is outside the window.
RAMADAN_WINDOWS = (
    ("2017-05-27", "2017-06-25"),
    ("2018-05-17", "2018-06-15"),
    ("2019-05-06", "2019-06-05"),
    ("2020-04-24", "2020-05-24"),
    ("2021-04-13", "2021-05-13"),
    ("2022-04-03", "2022-05-02"),
    ("2023-03-23", "2023-04-22"),
    ("2024-03-12", "2024-04-10"),
    ("2025-03-01", "2025-03-31"),
    ("2026-02-19", "2026-03-21"),
    # Estimates from here on.
    ("2027-02-08", "2027-03-10"),
    ("2028-01-28", "2028-02-27"),
    ("2029-01-16", "2029-02-15"),
    ("2030-01-06", "2030-02-05"),
    ("2030-12-26", "2031-01-25"),
    ("2031-12-15", "2032-01-14"),
    ("2032-12-04", "2033-01-03"),
    ("2033-11-23", "2033-12-23"),
    ("2034-11-12", "2034-12-12"),
    ("2035-11-01", "2035-12-01"),
)


class Strategy(BaseStrategy):
    universe = ["EIDO"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        decision_day = ctx.date.to_datetime64().astype("datetime64[D]")
        target_day = np.busday_offset(decision_day, WEEKDAYS_AHEAD, roll="backward")
        in_ramadan = any(
            np.datetime64(first) <= target_day < np.datetime64(eid)
            for first, eid in RAMADAN_WINDOWS
        )
        return {TICKER: WEIGHT if in_ramadan else 0.0}
