"""Semi-monthly effect on Nasdaq-100 futures (first half of the month long).

Paper: Garg, A. K., Bodla, B. S. and Chhabra, S. (2010), "Seasonal Anomalies in
Stock Returns: A Study of Developed and Emerging Markets", IIMS Journal of
Management Science. doi:10.1177/ims.2010.1.2.165

Rules (meta.json "rules"):
1. Instrument: NQ=F only. Rebalance daily, with weights of either +1.0 or 0.
2. Define the window end for each month as the last NYSE session on or before
   the 15th calendar day of that month.
3. Target weight is +1.0 on the last session of each month (the entry decision;
   the engine fills at the next session's close).
4. Target weight stays +1.0 on every following session in the new month up to,
   but not including, the window-end session.
5. On the window-end session the target weight is 0 (the exit decision, filled
   at the next close).
6. From the session after the window end until the last session of the month,
   the weight is 0 (flat).
7. The strategy is flat about half of the time. There is no shorting and no
   leverage.

Implementation notes
* The month's last session comes from ctx.is_month_end (the NYSE calendar).
* A session t in the first half of the month is "before the window end" when a
  later NYSE session exists in the same month on or before the 15th. Future
  dates are not in ``prices``, so the next sessions are found from the published
  NYSE holiday rules that can fall on days 1-15: New Year's Day (observed),
  Martin Luther King Jr. Day and Washington's Birthday (third Monday, which can
  be the 15th), Good Friday, Independence Day (observed) and Labor Day.
  Unscheduled closures (e.g. national days of mourning) are not modelled; they
  only matter if one fell on the last weekday on or before the 15th.
* The weight (+1.0 or 0.0) is returned explicitly every session, as the rules
  state a target weight for every session; it depends only on the date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "NQ=F"
SPLIT_DAY = 15
LONG = 1.0


def _good_friday(year: int) -> pd.Timestamp:
    """Good Friday via the anonymous Gregorian Easter algorithm."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year, month, day) - pd.Timedelta(days=2)


def _nth_monday(year: int, month: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (0 - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _early_month_holidays(year: int) -> set[pd.Timestamp]:
    """NYSE holidays that can fall on calendar days 1-15."""
    hols: set[pd.Timestamp] = set()
    ny = pd.Timestamp(year, 1, 1)
    if ny.day_of_week == 6:
        hols.add(pd.Timestamp(year, 1, 2))
    elif ny.day_of_week < 5:
        hols.add(ny)
    hols.add(_nth_monday(year, 1, 3))   # Martin Luther King Jr. Day
    hols.add(_nth_monday(year, 2, 3))   # Washington's Birthday
    hols.add(_good_friday(year))
    jul4 = pd.Timestamp(year, 7, 4)
    if jul4.day_of_week == 5:
        hols.add(pd.Timestamp(year, 7, 3))
    elif jul4.day_of_week == 6:
        hols.add(pd.Timestamp(year, 7, 5))
    else:
        hols.add(jul4)
    hols.add(_nth_monday(year, 9, 1))   # Labor Day
    return hols


def _before_window_end(date: pd.Timestamp) -> bool:
    """True if a later session in date's month falls on or before the 15th."""
    if date.day > SPLIT_DAY:
        return False
    hols = _early_month_holidays(date.year)
    d = date + pd.Timedelta(days=1)
    while d.month == date.month and d.day <= SPLIT_DAY:
        if d.day_of_week < 5 and d not in hols:
            return True
        d = d + pd.Timedelta(days=1)
    return False


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = pd.Timestamp(ctx.date).normalize()
        long = ctx.is_month_end or _before_window_end(date)
        return {TICKER: LONG if long else 0.0}
