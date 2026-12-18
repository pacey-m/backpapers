"""Ramadan window long in the Indonesia ETF (EIDO).

Paper: Arifin, S. R., Putri, R. A. S. I., Maridelana, V. P., Sibarani, E. F.
and Noviasari, T. P. (2026), "The Dynamics of Indonesian Food and Beverage
Sector Stocks during Holy Month of Ramadan using Markov Switch Approach",
International Journal of Business and Quality Research 4(4).
doi:10.63922/ijbqr.v4i04.8443

Rules (meta.json "rules"):
1. Use hard-coded Ramadan windows (first day of Ramadan to the day before Eid
   al-Fitr). 2015: 2015-06-18 to 2015-07-16. 2016: 2016-06-06 to 2016-07-05.
   2017: 2017-05-27 to 2017-06-24. 2018: 2018-05-16 to 2018-06-14.
   2019: 2019-05-06 to 2019-06-04. 2020: 2020-04-24 to 2020-05-23.
   2021: 2021-04-13 to 2021-05-12. 2022: 2022-04-02 to 2022-05-01.
   2023: 2023-03-23 to 2023-04-21. 2024: 2024-03-11 to 2024-04-09.
   2025: 2025-03-01 to 2025-03-30. 2026: 2026-02-18 to 2026-03-19.
   For later years, use the astronomical Ramadan dates, about 11 days earlier
   each year.
2. On each daily decision date, if the next session falls inside a Ramadan
   window, set the EIDO weight to +1.0. Otherwise set it to 0 (cash, earning
   nothing).
3. Because trades fill at the next session's close, the position is entered at
   the close of the first Ramadan session, which is the first session on or
   after the start date. It is exited at the close of the first session after
   the last Ramadan day.
4. The strategy is out of the market roughly 92% of the time. No shorts and no
   leverage.

Implementation notes
* "Next session" is approximated as the next weekday after the decision date
  (t + 1 business day). The strategy sees no exchange-holiday calendar, so if
  that weekday is an NYSE holiday at a window boundary, entry or exit can be
  one session early. This is the simplest reading available within the contract.
* Windows from 2027 to 2030 are hard-coded estimates of the astronomical dates
  (2030 has two windows, one in January and one starting in December). After
  that, the last window is shifted forward by whole lunar years (12 synodic
  months = 354.367 days, about 11 days earlier each calendar year) and keeps
  its length.
* EIDO is the only asset. A fully invested single position stays at weight
  1.0 between decisions, so returning +1.0 every day inside a window causes no
  extra trading.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
WEIGHT_IN = 1.0
LUNAR_YEAR_DAYS = 354.367

RAMADAN_WINDOWS: list[tuple[str, str]] = [
    ("2015-06-18", "2015-07-16"),
    ("2016-06-06", "2016-07-05"),
    ("2017-05-27", "2017-06-24"),
    ("2018-05-16", "2018-06-14"),
    ("2019-05-06", "2019-06-04"),
    ("2020-04-24", "2020-05-23"),
    ("2021-04-13", "2021-05-12"),
    ("2022-04-02", "2022-05-01"),
    ("2023-03-23", "2023-04-21"),
    ("2024-03-11", "2024-04-09"),
    ("2025-03-01", "2025-03-30"),
    ("2026-02-18", "2026-03-19"),
    # Astronomical estimates for later years.
    ("2027-02-08", "2027-03-08"),
    ("2028-01-28", "2028-02-25"),
    ("2029-01-16", "2029-02-13"),
    ("2030-01-06", "2030-02-04"),
    ("2030-12-26", "2031-01-24"),
]
EXTRAPOLATE_YEARS = 40


def _in_ramadan(day: pd.Timestamp) -> bool:
    day = day.normalize()
    for start, end in RAMADAN_WINDOWS:
        if pd.Timestamp(start) <= day <= pd.Timestamp(end):
            return True
    last_start = pd.Timestamp(RAMADAN_WINDOWS[-1][0])
    last_end = pd.Timestamp(RAMADAN_WINDOWS[-1][1])
    length = last_end - last_start
    if day <= last_end:
        return False
    for k in range(1, EXTRAPOLATE_YEARS + 1):
        start = last_start + pd.Timedelta(days=round(k * LUNAR_YEAR_DAYS))
        if start <= day <= start + length:
            return True
        if start > day:
            break
    return False


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        next_session = pd.Timestamp(ctx.date).normalize() + pd.offsets.BDay(1)
        return {TICKER: WEIGHT_IN if _in_ramadan(next_session) else 0.0}
