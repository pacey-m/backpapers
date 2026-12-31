"""Day-of-the-week effect in developed country stock markets (country ETFs).

Paper: Cinko, M., Avci, E., Aybars, A. and Oner, M. (2015), "Analyzing the
Existence of the Day of the Week Effect in Selected Developed Country Stock
Exchanges", International Journal of Economics and Finance 7(5), 96-108.
doi:10.5539/ijef.v7n5p96

Rules (meta.json "rules"):
1. Universe: one ETF for each country with at least one significant weekday
   coefficient in the paper (10% level or better): Italy EWI, Spain EWP, United
   Kingdom EWU, Norway ENOR, Finland EFNL, Ireland EIRL, Denmark EDEN, Canada
   EWC. Countries with two significant indices (Italy, UK, Norway) get one ETF
   (our choice).
2. A weekday's return is the return from the previous session's close to that
   day's close. A position 'for' a weekday is held over exactly that
   close-to-close interval. The set of days and signs below is fixed from the
   paper's 1999-2013 results and is never re-estimated.
3. Monday: short Italy (EWI) and Spain (EWP).
4. Wednesday: short the United Kingdom (EWU).
5. Thursday: long Norway (ENOR).
6. Friday: long Finland (EFNL), Ireland (EIRL), Denmark (EDEN), Norway (ENOR)
   and Canada (EWC).
7. Tuesday: no positions, as no index had a significant Tuesday return.
8. Sizing: each of the eight countries has a fixed slice of 12.5% of NAV (our
   choice). An active position is +12.5% (long) or -12.5% (short) and every
   other ETF is at 0. Gross exposure is therefore 25% for Monday, 12.5% for
   Wednesday and for Thursday, 62.5% for Friday and 0 for Tuesday. Norway stays
   long at 12.5% from Thursday into Friday.
9. Timing (our choice): the function runs every session. Because an order fills
   at the next session's close, on session t it returns the target weights for
   the weekday of the second NYSE session after t, determined from the NYSE
   holiday calendar. With no holidays, a decision on Thursday sets Monday's
   positions, Friday sets Tuesday's, Monday sets Wednesday's, Tuesday sets
   Thursday's and Wednesday sets Friday's. A weekday that is an exchange holiday
   gets no position of its own.

Implementation notes
* t is the last date in ``prices``. The two following sessions are found from the
  NYSE holiday rules below, never from later data.
* Holidays: New Year's Day (a Sunday holiday moves to Monday; a Saturday one is
  not observed), Martin Luther King Day, Washington's Birthday, Good Friday,
  Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day,
  Thanksgiving and Christmas. Juneteenth, July 4 and Christmas are observed on
  Friday if they fall on a Saturday and on Monday if they fall on a Sunday.
* One-off closures (for example 2018-12-05 or 2025-01-09) are not predicted.
* The full target is returned every session, with zeros for inactive ETFs.
  Prices are not used for any signal, so one row of history is enough.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.125
SESSIONS_AHEAD = 2
JUNETEENTH_FIRST_YEAR = 2022

MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY, SATURDAY, SUNDAY = range(7)

# Direction (+1 long, -1 short) of each active ETF, by weekday of the return.
POSITIONS = {
    MONDAY: {"EWI": -1.0, "EWP": -1.0},
    TUESDAY: {},
    WEDNESDAY: {"EWU": -1.0},
    THURSDAY: {"ENOR": 1.0},
    FRIDAY: {"EFNL": 1.0, "EIRL": 1.0, "EDEN": 1.0, "ENOR": 1.0, "EWC": 1.0},
}


def _date(year: int, month: int, day: int) -> pd.Timestamp:
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = _date(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian Easter computus (anonymous algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    return _date(year, month, day + 1)


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if holiday.day_of_week == SATURDAY:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == SUNDAY:
        return holiday + pd.Timedelta(days=1)
    return holiday


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    may_end = _date(year, 5, 31)
    holidays = {
        _nth_weekday(year, 1, MONDAY, 3),                      # Martin Luther King Day
        _nth_weekday(year, 2, MONDAY, 3),                      # Washington's Birthday
        _easter_sunday(year) - pd.Timedelta(days=2),           # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),      # Memorial Day
        _observed(_date(year, 7, 4)),                          # Independence Day
        _nth_weekday(year, 9, MONDAY, 1),                      # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),                   # Thanksgiving
        _observed(_date(year, 12, 25)),                        # Christmas
    }
    new_year = _date(year, 1, 1)
    if new_year.day_of_week != SATURDAY:
        holidays.add(_observed(new_year))
    if year >= JUNETEENTH_FIRST_YEAR:
        holidays.add(_observed(_date(year, 6, 19)))
    return holidays


def _next_session(date: pd.Timestamp) -> pd.Timestamp:
    day = date + pd.Timedelta(days=1)
    while day.day_of_week >= SATURDAY or day in _nyse_holidays(day.year):
        day = day + pd.Timedelta(days=1)
    return day


class Strategy(BaseStrategy):
    universe = ["EWI", "EWP", "EWU", "ENOR", "EFNL", "EIRL", "EDEN", "EWC"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = prices.index[-1].normalize()
        for _ in range(SESSIONS_AHEAD):
            target = _next_session(target)
        active = POSITIONS[target.day_of_week]
        return {t: SLICE * active.get(t, 0.0) for t in self.universe}
