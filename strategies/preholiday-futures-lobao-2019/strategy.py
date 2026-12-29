"""Pre-holiday effect in commodity, bond and currency futures.

Paper: Lobão, J. (2019), "Seasonal anomalies in the market for American
depository receipts", Journal of Economics, Finance and Administrative Science
24(48), 241-265. doi:10.1108/jefas-09-2018-0088
The paper studies equity series only; applying its signal to futures is an
out-of-market test.

Rules (meta.json "rules"):
1. Universe (our choice; the paper applies the signal to ADR and US stock
   indices only): the futures CL=F, GC=F, HG=F, ZN=F, ZC=F, 6E=F and 6A=F, each
   with a notional weight of +1/7 (our choice) when the signal is on, for 100%
   gross exposure.
2. The signal uses the paper's eight US holidays: New Year's Day, Presidents'
   Day (third Monday of February), Good Friday (two days before Easter Sunday),
   Memorial Day (last Monday of May), Independence Day (4 July), Labor Day
   (first Monday of September), Thanksgiving (fourth Thursday of November) and
   Christmas Day (25 December).
3. A pre-holiday session is the last NYSE session before the date on which the
   holiday is observed. Independence Day and Christmas falling on a Saturday are
   observed on the Friday before, and on a Sunday on the Monday after. New
   Year's Day on a Sunday is observed on Monday 2 January, and on a Saturday the
   pre-holiday session is Friday 31 December (our choice of calendar
   conventions).
4. The position is held over exactly the pre-holiday session, from the previous
   session's close to that session's close. Because trades execute at the next
   session's close, on decision date d set every weight to +1/7 if the second
   NYSE session after d is a pre-holiday session.
5. On every other decision date set all weights to zero (cash). There are no
   other filters, stops or volatility scaling. The strategy is invested about 8
   sessions a year and out of the market about 97% of the time.

Implementation notes
* Future sessions are not in ``prices``, so the NYSE calendar is built from date
  rules. A session is a weekday that is not an observed NYSE holiday. To count
  sessions, the closures are the eight holidays plus Martin Luther King Day
  (third Monday of January) and, from 2022, Juneteenth (19 June; Saturday
  observed on Friday, Sunday on Monday). The two extra closures never trigger
  the signal.
* New Year's Day on a Saturday is left on 1 January, so the last session before
  it is Friday 31 December, which stays an open session.
* Holidays are generated for the decision year and the following year, so that
  late-December decision dates work.
* Unscheduled exchange closures are not anticipated.
* A future with no price on the decision date gets zero weight; the others stay
  at 1/7.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["CL=F", "GC=F", "HG=F", "ZN=F", "ZC=F", "6E=F", "6A=F"]
WEIGHT = 1.0 / 7.0
SESSIONS_AHEAD = 2
JUNETEENTH_FIRST_YEAR = 2022
MONDAY, THURSDAY, SATURDAY, SUNDAY = 0, 3, 5, 6
ONE_DAY = pd.Timedelta(days=1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _memorial_day(year: int) -> pd.Timestamp:
    last = pd.Timestamp(year=year, month=5, day=31)
    return last - pd.Timedelta(days=(last.day_of_week - MONDAY) % 7)


def _easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian Easter (Meeus/Jones/Butcher algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    month, day = divmod(h + m - 7 * n + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.day_of_week == SATURDAY:
        return day - ONE_DAY
    if day.day_of_week == SUNDAY:
        return day + ONE_DAY
    return day


def _signal_holidays(year: int) -> list[pd.Timestamp]:
    """Observed dates of the paper's eight holidays."""
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == SUNDAY:
        new_year = new_year + ONE_DAY
    return [
        new_year,
        _nth_weekday(year, 2, MONDAY, 3),
        _easter_sunday(year) - pd.Timedelta(days=2),
        _memorial_day(year),
        _observed(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, MONDAY, 1),
        _nth_weekday(year, 11, THURSDAY, 4),
        _observed(pd.Timestamp(year=year, month=12, day=25)),
    ]


def _closures(year: int) -> list[pd.Timestamp]:
    """Weekday NYSE holidays (a Saturday New Year's Day closes no weekday)."""
    closed = _signal_holidays(year)
    closed.append(_nth_weekday(year, 1, MONDAY, 3))
    if year >= JUNETEENTH_FIRST_YEAR:
        closed.append(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return closed


def _is_session(day: pd.Timestamp, closed: set[pd.Timestamp]) -> bool:
    return day.day_of_week < SATURDAY and day not in closed


def _is_pre_holiday_ahead(date: pd.Timestamp) -> bool:
    """True if the second NYSE session after ``date`` is a pre-holiday session."""
    years = (date.year, date.year + 1)
    closed = {day for year in years for day in _closures(year)}

    target = date
    for _ in range(SESSIONS_AHEAD):
        target = target + ONE_DAY
        while not _is_session(target, closed):
            target = target + ONE_DAY

    for year in years:
        for holiday in _signal_holidays(year):
            before = holiday - ONE_DAY
            while not _is_session(before, closed):
                before = before - ONE_DAY
            if before == target:
                return True
    return False


class Strategy(BaseStrategy):
    universe = ["CL=F", "GC=F", "HG=F", "ZN=F", "ZC=F", "6E=F", "6A=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if not _is_pre_holiday_ahead(ctx.date.normalize()):
            return {t: 0.0 for t in TICKERS}
        close = prices.iloc[-1]
        return {t: (WEIGHT if pd.notna(close[t]) else 0.0) for t in TICKERS}
