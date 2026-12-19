"""Pre-holiday effect in Indian equities (INDA).

Paper: Tadepalli, M. S., Jain, R. K. and Metri, B. A. (2021), "An Inquiry into
the Persistence of Holiday Effect on Stock Markets in India: Insights and
Perspectives on a Seasonal Anomaly", FIIB Business Review.
doi:10.1177/23197145211016894

Rules (meta.json "rules"):
1. Instrument: INDA, long only, weight 1.0 or 0. Cash earns nothing.
2. Holiday dates (assumed, from fixed-date Indian exchange holidays): Jan 26,
   Apr 14, May 1, Aug 15, Oct 2 and Dec 25 of each year. A date counts only if
   it falls on a weekday (Monday to Friday).
3. The pre-holiday day P is the weekday immediately before a holiday date. If
   that weekday is itself a holiday date, step back to the previous weekday.
4. Because orders fill at the next session's close, the position must be
   established at the close of the session before P and exited at the close
   of P.
5. Decision on date d: set the target weight to 1.0 if the second weekday after
   d is a pre-holiday day P. Otherwise set it to 0.
6. On the day after d, the decision date is P-1 itself and its target weight
   is 0. That exits the position at the close of P.
7. Expected time in the market is about 6 to 8 days a year, so the strategy is
   out of the market more than 95% of the time.

Implementation notes
* Everything uses a plain Monday-Friday weekday calendar, not the NYSE
  calendar. If the next session is not the next weekday (a US holiday), the
  small misalignment is accepted, as the meta says.
* Holiday dates are built for the decision year and its neighbours (rather than
  a fixed 2016-2026 list), so the rule keeps working in later years; the result
  is identical within 2016-2026.
* Weekend holiday dates do not count, so they are neither holidays to skip nor
  sources of a pre-holiday day.
* Prices are not needed for the signal; it depends on the calendar only.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
HOLIDAYS_MD = [(1, 26), (4, 14), (5, 1), (8, 15), (10, 2), (12, 25)]
DAYS_AHEAD = 2


def _is_weekday(day: pd.Timestamp) -> bool:
    return day.day_of_week < 5


def _prev_weekday(day: pd.Timestamp) -> pd.Timestamp:
    day = day - pd.Timedelta(days=1)
    while not _is_weekday(day):
        day = day - pd.Timedelta(days=1)
    return day


def _add_weekdays(day: pd.Timestamp, n: int) -> pd.Timestamp:
    for _ in range(n):
        day = day + pd.Timedelta(days=1)
        while not _is_weekday(day):
            day = day + pd.Timedelta(days=1)
    return day


def _pre_holiday_days(years: range) -> set[pd.Timestamp]:
    holidays = set()
    for y in years:
        for m, d in HOLIDAYS_MD:
            day = pd.Timestamp(year=y, month=m, day=d)
            if _is_weekday(day):
                holidays.add(day)
    pre = set()
    for h in holidays:
        p = _prev_weekday(h)
        while p in holidays:
            p = _prev_weekday(p)
        pre.add(p)
    return pre


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        d = pd.Timestamp(ctx.date).normalize()
        if d.tzinfo is not None:
            d = d.tz_localize(None)
        target = _add_weekdays(d, DAYS_AHEAD)
        pre = _pre_holiday_days(range(d.year - 1, d.year + 2))
        return {TICKER: 1.0 if target in pre else 0.0}
