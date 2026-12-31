"""Pre-holiday effect in South African equities.

Paper: Lobão, J. (2018), "Are African Stock Markets Inefficient? New Evidence on
Seasonal Anomalies", Scientific Annals of Economics and Business 65(3), 283-301.
doi:10.2478/saeb-2018-0023

Rules (meta.json "rules"):
1. South African public holidays for each year are: 1 January, 21 March, Good
   Friday, Easter Monday (the Monday after Easter Sunday), 27 April, 1 May,
   16 June, 9 August, 24 September, 16 December, 25 December and 26 December.
   A fixed-date holiday that falls on a Sunday is also observed on the following
   Monday. Add the specially declared holidays 2004-04-14, 2006-03-01,
   2008-05-02, 2009-04-22, 2011-05-18, 2011-12-27, 2014-05-07, 2016-08-03,
   2016-12-27, 2019-05-08, 2021-11-01, 2022-12-27, 2023-12-15, 2024-05-29 and
   2026-11-04.
2. A pre-holiday session is the last weekday before a holiday that is not itself
   a South African holiday. Consecutive holidays, or holidays separated only by a
   weekend, share a single pre-holiday session. If that date is not an NYSE
   session, there is no trade for that holiday (our choice).
3. Hold EZA at 100% of NAV for exactly the pre-holiday session's return, from the
   close of the NYSE session before it to the close of the pre-holiday session.
   Because orders fill at the next close, on decision date t set the target to
   1.0 if the second NYSE session after t is a pre-holiday session.
4. On every other decision date set the target to 0, so the portfolio is in cash
   (our choice of trading form). Back-to-back pre-holiday sessions keep the
   position open. The strategy is expected to be out of the market about 95% of
   the time.

Implementation notes
* Both holiday calendars are computed from dates alone; prices are not used.
* A holiday that falls on a Saturday (or a Sunday) is still a holiday under
  rule 1, so the last business day before it is a pre-holiday session.
* SA holidays are generated for the year of t and the following year, so the
  pre-holiday session at the end of December is found.
* NYSE holidays: New Year's Day (Sunday moves to Monday; not observed when it is
  a Saturday), MLK Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth
  (from 2022), Independence Day, Labor Day, Thanksgiving, Christmas, and the
  extra closures 2018-12-05 and 2025-01-09. Juneteenth, Independence Day and
  Christmas move from Saturday to Friday and from Sunday to Monday.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# (month, day) of the fixed-date South African holidays.
SA_FIXED = (
    (1, 1), (3, 21), (4, 27), (5, 1), (6, 16), (8, 9),
    (9, 24), (12, 16), (12, 25), (12, 26),
)
SA_DECLARED = (
    "2004-04-14", "2006-03-01", "2008-05-02", "2009-04-22", "2011-05-18",
    "2011-12-27", "2014-05-07", "2016-08-03", "2016-12-27", "2019-05-08",
    "2021-11-01", "2022-12-27", "2023-12-15", "2024-05-29", "2026-11-04",
)
NYSE_EXTRA_CLOSURES = ("2018-12-05", "2025-01-09")
JUNETEENTH_FIRST_YEAR = 2022

MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6
ONE_DAY = pd.Timedelta(days=1)


def easter_sunday(year: int) -> pd.Timestamp:
    """Anonymous Gregorian computus."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    j = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * j) // 451
    month, day = divmod(h + j - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def sa_holidays(year: int) -> set[pd.Timestamp]:
    easter = easter_sunday(year)
    holidays = {easter - 2 * ONE_DAY, easter + ONE_DAY}
    for month, day in SA_FIXED:
        holiday = pd.Timestamp(year=year, month=month, day=day)
        holidays.add(holiday)
        if holiday.day_of_week == SUNDAY:
            holidays.add(holiday + ONE_DAY)
    declared = (pd.Timestamp(text) for text in SA_DECLARED)
    holidays.update(date for date in declared if date.year == year)
    return holidays


def pre_holiday_sessions(year: int) -> set[pd.Timestamp]:
    """Last weekday that is not an SA holiday before each holiday of year and year + 1."""
    holidays = sa_holidays(year) | sa_holidays(year + 1)
    sessions = set()
    for holiday in holidays:
        date = holiday - ONE_DAY
        while date.day_of_week >= SATURDAY or date in holidays:
            date -= ONE_DAY
        sessions.add(date)
    return sessions


def nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def observed(date: pd.Timestamp) -> pd.Timestamp:
    """NYSE weekend rule: Saturday moves to Friday, Sunday to Monday."""
    if date.day_of_week == SATURDAY:
        return date - ONE_DAY
    if date.day_of_week == SUNDAY:
        return date + ONE_DAY
    return date


def nyse_holidays(year: int) -> set[pd.Timestamp]:
    may_end = pd.Timestamp(year=year, month=5, day=31)
    new_year = pd.Timestamp(year=year, month=1, day=1)
    holidays = {
        nth_weekday(year, 1, MONDAY, 3),                          # MLK Day
        nth_weekday(year, 2, MONDAY, 3),                          # Presidents' Day
        easter_sunday(year) - 2 * ONE_DAY,                        # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),         # Memorial Day
        observed(pd.Timestamp(year=year, month=7, day=4)),        # Independence Day
        nth_weekday(year, 9, MONDAY, 1),                          # Labor Day
        nth_weekday(year, 11, THURSDAY, 4),                       # Thanksgiving
        observed(pd.Timestamp(year=year, month=12, day=25)),      # Christmas
    }
    # A Saturday New Year's Day is not observed.
    if new_year.day_of_week != SATURDAY:
        holidays.add(observed(new_year))
    if year >= JUNETEENTH_FIRST_YEAR:
        holidays.add(observed(pd.Timestamp(year=year, month=6, day=19)))
    holidays.update(pd.Timestamp(text) for text in NYSE_EXTRA_CLOSURES)
    return holidays


def next_nyse_session(date: pd.Timestamp) -> pd.Timestamp:
    session = date + ONE_DAY
    while session.day_of_week >= SATURDAY or session in nyse_holidays(session.year):
        session += ONE_DAY
    return session


class Strategy(BaseStrategy):
    universe = ["EZA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t = ctx.date.normalize()
        second_session = next_nyse_session(next_nyse_session(t))
        # A pre-holiday date that is not an NYSE session never matches here.
        hold = second_session in pre_holiday_sessions(t.year)
        return {"EZA": 1.0 if hold else 0.0}
