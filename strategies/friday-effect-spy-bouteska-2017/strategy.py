"""Friday effect held only through Friday (SPY).

Paper: Bouteska, A. and Regaieg, B. (2017), "Financial market anomalies:
evidence from Tunisia stock market", Asian Journal of Empirical Research 7(9),
238-250. doi:10.18488/journal.1007/2017.7.9/1007.9.238.250

Rules (meta.json "rules"):
1. Decide every trading day (D). Trades fill at the next session's close, so
   the weight set on day t applies from the close of t+1.
2. To earn the Friday close-to-close return (Thursday close to Friday close),
   the position must be bought at Thursday's close. Therefore, on each
   Wednesday decision date, set the SPY target weight to +1.0.
3. On each Thursday decision date, set the target weight to 0 (the exit fills
   at Friday's close). On Monday, Tuesday and Friday decision dates, keep the
   weight at 0.
4. If a Wednesday is not a session, use the last session before Thursday. If
   Friday is a holiday, the trade is the session before the next weekday
   close; to keep it simple, enter on the decision day two sessions before the
   last session of the week and exit on the decision day one session before it.
5. Define the week's last session as the last NYSE session of the calendar
   week. Enter (weight 1.0) on the decision date two sessions before it and set
   the weight to 0 on the decision date one session before it. The rest of the
   capital is cash earning nothing.
6. The position is expected to be in the market roughly 20% of the time.

Implementation notes
* The general rule (5) is implemented: on decision date t, count the NYSE
  sessions left after t in t's calendar week (Monday-Friday). If exactly two
  remain, t is F-2 and the weight is 1.0; otherwise the weight is 0 (this
  covers the exit at F-1 and every other day). In a normal week this is
  "Wednesday enters, Thursday exits". A week with fewer than 3 sessions has no
  F-2 inside the week and is skipped.
* Future sessions are not in ``prices``, so the NYSE holiday calendar (which is
  published in advance) is computed from the exchange's standing rules: New
  Year's Day, Martin Luther King Jr. Day, Washington's Birthday, Good Friday,
  Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day,
  Thanksgiving and Christmas, with NYSE weekend observance (Saturday holidays
  move to Friday, except New Year's Day which is then not observed; Sunday
  holidays move to Monday). The two unscheduled closures in the backtest
  period (2018-12-05 and 2025-01-09, both announced days ahead) are listed as
  constants. Early-close days are full sessions.
* Explicit 0 is returned on non-entry days; when already flat this trades
  nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
ENTRY_WEIGHT = 1.0
SESSIONS_LEFT_AT_ENTRY = 2  # decision on F-2: two sessions left in the week
SPECIAL_CLOSURES = {pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")}
ONE_DAY = pd.Timedelta(days=1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    offset = (last.day_of_week - weekday) % 7
    return last - pd.Timedelta(days=offset)


def _easter(year: int) -> pd.Timestamp:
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
    return pd.Timestamp(year=year, month=month, day=day)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - ONE_DAY
    if day.day_of_week == 6:
        return day + ONE_DAY
    return day


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    hols = {
        _nth_weekday(year, 1, 0, 3),   # Martin Luther King Jr. Day
        _nth_weekday(year, 2, 0, 3),   # Washington's Birthday
        _easter(year) - 2 * ONE_DAY,   # Good Friday
        _last_weekday(year, 5, 0),     # Memorial Day
        _observed(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, 0, 1),   # Labor Day
        _nth_weekday(year, 11, 3, 4),  # Thanksgiving
        _observed(pd.Timestamp(year=year, month=12, day=25)),
    }
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == 6:
        hols.add(new_year + ONE_DAY)
    elif new_year.day_of_week < 5:
        hols.add(new_year)
    if year >= 2022:
        hols.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return hols | {d for d in SPECIAL_CLOSURES if d.year == year}


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = ctx.date.normalize()
        dow = today.day_of_week
        if dow > 4:
            return {TICKER: 0.0}
        friday = today + pd.Timedelta(days=4 - dow)
        holidays = _nyse_holidays(today.year) | _nyse_holidays(friday.year)
        sessions_left = sum(
            1
            for k in range(1, 5 - dow)
            if (today + pd.Timedelta(days=k)) not in holidays
        )
        if sessions_left == SESSIONS_LEFT_AT_ENTRY:
            return {TICKER: ENTRY_WEIGHT}
        return {TICKER: 0.0}
