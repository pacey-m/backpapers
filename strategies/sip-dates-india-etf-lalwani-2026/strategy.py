"""SIP-date effect on the NIFTY 50, traded through INDY.

Paper: Lalwani, A. (2026), "Scheduled Retail Flows and Index Returns: The
SIP-Date Effect on the NIFTY 50, 2016-2026", Zenodo (tietiy Working Paper
2026-01). doi:10.5281/zenodo.25542725

Rules (meta.json "rules"):
1. The portfolio is either 100% long INDY (weight 1.0) or entirely in cash
   (weight 0). There are no short positions, leverage or other instruments.
2. An NSE trading session is taken to be any Monday-to-Friday date except
   26 January, 14 April, 1 May, 15 August, 2 October, 25 December and Good
   Friday. These computable holidays stand in for the official NSE holiday list
   (our choice).
3. For every calendar month and each target day 1, 5, 10 and 15, the SIP session
   is the first NSE trading session on or after that day of the month. If two
   targets map to the same session, it counts once.
4. The holding session for a SIP session is the first NYSE session on or after
   its date (the same date unless New York is closed). If two SIP sessions map
   to the same NYSE session, it counts once (our choice).
5. Each holding session is held from the close of the NYSE session before it to
   its own close. Because orders fill at the next session's close, at the close
   of each NYSE session d set the weight to 1.0 if the second NYSE session after
   d is a holding session, and to 0 otherwise. Consecutive holding sessions keep
   the position open.
6. No trend filter, stop, volatility scaling or starting-year condition is
   applied: the calendar rule runs every month. It is expected to be invested on
   about one session in five and in cash about 80% of the time.

Implementation notes
* Both calendars are computed from the decision date alone; price values and
  future rows are not used.
* NYSE sessions are weekdays other than: New Year's Day (a Sunday holiday moves
  to Monday, a Saturday one is not observed), the third Monday of January and of
  February, Good Friday, the last Monday of May, 19 June (from 2022), 4 July,
  the first Monday of September, the fourth Thursday of November and
  25 December. 19 June, 4 July and 25 December are observed on the Friday or
  Monday when they fall on a weekend.
* One-off NYSE closures (2018-12-05, 2025-01-09) are not known in advance by
  this calendar and are ignored.
* NSE holidays are not shifted when they fall on a weekend.
* SIP dates of the previous, current and next month around d are considered, so
  month and year boundaries work.
* The target weight is returned on every decision date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDY"
SIP_DAYS = (1, 5, 10, 15)
NSE_FIXED_HOLIDAYS = ((1, 26), (4, 14), (5, 1), (8, 15), (10, 2), (12, 25))
SESSIONS_AHEAD = 2
JUNETEENTH_FIRST_YEAR = 2022
MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6
ONE_DAY = pd.Timedelta(days=1)


def _good_friday(year: int) -> pd.Timestamp:
    """Two days before Easter Sunday (Gregorian computus)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    offset = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * offset) // 451
    month, day = divmod(h + offset - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1) - 2 * ONE_DAY


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    shift = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + shift * ONE_DAY


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if holiday.day_of_week == SATURDAY:
        return holiday - ONE_DAY
    if holiday.day_of_week == SUNDAY:
        return holiday + ONE_DAY
    return holiday


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    last_of_may = pd.Timestamp(year=year, month=5, day=31)
    holidays = {
        _nth_weekday(year, 1, MONDAY, 3),
        _nth_weekday(year, 2, MONDAY, 3),
        _good_friday(year),
        last_of_may - last_of_may.day_of_week * ONE_DAY,
        _observed(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, MONDAY, 1),
        _nth_weekday(year, 11, THURSDAY, 4),
        _observed(pd.Timestamp(year=year, month=12, day=25)),
    }
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != SATURDAY:
        holidays.add(_observed(new_year))
    if year >= JUNETEENTH_FIRST_YEAR:
        holidays.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return holidays


def _is_nyse_session(day: pd.Timestamp) -> bool:
    return day.day_of_week < SATURDAY and day not in _nyse_holidays(day.year)


def _is_nse_session(day: pd.Timestamp) -> bool:
    if day.day_of_week >= SATURDAY or (day.month, day.day) in NSE_FIXED_HOLIDAYS:
        return False
    return day != _good_friday(day.year)


def _first_nse_session_from(day: pd.Timestamp) -> pd.Timestamp:
    while not _is_nse_session(day):
        day = day + ONE_DAY
    return day


def _first_nyse_session_from(day: pd.Timestamp) -> pd.Timestamp:
    while not _is_nyse_session(day):
        day = day + ONE_DAY
    return day


def _holding_sessions(date: pd.Timestamp) -> set[pd.Timestamp]:
    """Holding sessions from the SIP dates of the months around ``date``."""
    month_start = pd.Timestamp(year=date.year, month=date.month, day=1)
    sessions: set[pd.Timestamp] = set()
    for month_shift in (-1, 0, 1):
        month = month_start + pd.DateOffset(months=month_shift)
        for target_day in SIP_DAYS:
            target = pd.Timestamp(year=month.year, month=month.month, day=target_day)
            sip_session = _first_nse_session_from(target)
            sessions.add(_first_nyse_session_from(sip_session))
    return sessions


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = pd.Timestamp(year=ctx.date.year, month=ctx.date.month, day=ctx.date.day)
        ahead = date
        for _ in range(SESSIONS_AHEAD):
            ahead = _first_nyse_session_from(ahead + ONE_DAY)
        return {TICKER: 1.0 if ahead in _holding_sessions(date) else 0.0}
