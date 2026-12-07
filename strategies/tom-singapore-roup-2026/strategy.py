"""Singapore turn-of-the-month window (EWS).

Paper: Roup, A. (2026), "The Turn of the Month Is at the End of the Month in
Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and
Decay, 2000-2026", Zenodo. doi:10.5281/zenodo.24680410

Rules (meta.json "rules"):
1. Universe: EWS only. The rest of the capital is held in cash, which earns
   nothing.
2. Define the turn-of-month (TOM) window on the trading calendar: the last
   trading session of each calendar month (day -1) and the first three trading
   sessions of the next calendar month (days +1, +2, +3).
3. The engine fills a weight decided at the close of session t at the close of
   session t+1. That weight therefore first earns the close-to-close return of
   session t+2.
4. Accordingly, on each session t, look ahead two trading sessions to session
   t+2. Set the EWS weight to 1.0 if session t+2 falls in the TOM window, and
   to 0.0 otherwise.
5. Effect of this timing: EWS is bought at the close of the second-to-last
   trading session of the month and held through the close of the third
   trading session of the next month. This captures the four window-day returns.
6. Future sessions are projected on the NYSE calendar: weekdays excluding NYSE
   holidays.
7. There is no leverage and no shorting. Gross exposure is either 1.0 or 0.

Implementation notes
* The NYSE calendar is rebuilt from its published holiday rules: New Year's Day,
  MLK Day, Presidents' Day, Good Friday (anonymous Gregorian Easter algorithm),
  Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day,
  Thanksgiving and Christmas. Saturday holidays are observed on the Friday
  before (except New Year's Day, which is then not observed), Sunday holidays
  on the Monday after. The announced special closures 2018-12-05 and 2025-01-09
  are included; both were announced before any decision that projects onto
  them. Future unscheduled closures cannot be known and are not modelled.
* Session t+2 is in the window if the next session after it falls in a
  different month (day -1), or if its 1-based rank among its month's sessions
  is at most 3 (days +1..+3).
* The same rule applies at the engine's forced first decision, with no special
  case. The weight (1.0 or 0.0) is returned every session; a fully invested
  position stays at 100% of NAV, so re-sending 1.0 trades nothing.
* Prices are not needed for the signal; lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWS"
WINDOW_FIRST_DAYS = 3
SPECIAL_CLOSURES = ["2018-12-05", "2025-01-09"]
PROJECTION_DAYS = 45


def _observed(day: pd.Timestamp, allow_friday: bool = True) -> pd.Timestamp | None:
    dow = day.day_of_week
    if dow == 5:
        return day - pd.Timedelta(days=1) if allow_friday else None
    if dow == 6:
        return day + pd.Timedelta(days=1)
    return day


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)
    offset = (last.day_of_week - weekday) % 7
    return last - pd.Timedelta(days=offset)


def _easter(year: int) -> pd.Timestamp:
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year, month, day)


def _holidays(year: int) -> set[pd.Timestamp]:
    days = [
        _observed(pd.Timestamp(year, 1, 1), allow_friday=False),
        _nth_weekday(year, 1, 0, 3),               # MLK Day
        _nth_weekday(year, 2, 0, 3),               # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),      # Good Friday
        _last_weekday(year, 5, 0),                 # Memorial Day
        _observed(pd.Timestamp(year, 7, 4)),       # Independence Day
        _nth_weekday(year, 9, 0, 1),               # Labor Day
        _nth_weekday(year, 11, 3, 4),              # Thanksgiving
        _observed(pd.Timestamp(year, 12, 25)),     # Christmas
    ]
    if year >= 2022:
        days.append(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    out = {d for d in days if d is not None}
    out |= {pd.Timestamp(s) for s in SPECIAL_CLOSURES if pd.Timestamp(s).year == year}
    return out


def _sessions(start: pd.Timestamp, end: pd.Timestamp) -> pd.DatetimeIndex:
    days = pd.bdate_range(start, end)
    hols: set[pd.Timestamp] = set()
    for year in range(start.year, end.year + 1):
        hols |= _holidays(year)
    return days[~days.isin(sorted(hols))]


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t = pd.Timestamp(ctx.date)
        if t.tzinfo is not None:
            t = t.tz_localize(None)
        t = t.normalize()

        start = pd.Timestamp(t.year, t.month, 1)
        sessions = _sessions(start, t + pd.Timedelta(days=PROJECTION_DAYS))
        future = sessions[sessions > t]
        t2 = future[1]
        after_t2 = future[2]

        same_month = (sessions.year == t2.year) & (sessions.month == t2.month)
        rank = int((same_month & (sessions <= t2)).sum())
        is_last = after_t2.month != t2.month
        in_window = is_last or rank <= WINDOW_FIRST_DAYS

        return {TICKER: 1.0 if in_window else 0.0}
