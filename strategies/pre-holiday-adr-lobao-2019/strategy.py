"""Day-of-the-week effect in ADRs, traded through EEM and EFA.

Paper: Lobão, J. (2019), "Seasonal anomalies in the market for American
depository receipts", Journal of Economics, Finance and Administrative Science
24(48), 241-265. doi:10.1108/jefas-09-2018-0088

Rules (meta.json "rules"):
1. The portfolio has two independent sleeves of 50% of NAV each (equal split is
   our choice): EEM for emerging-market ADRs and EFA for developed-market ADRs.
   Positions are long only.
2. EEM sleeve: hold 50% in EEM for the close-to-close returns of Wednesday,
   Thursday and Friday sessions, the days that earned significantly more than
   Monday in the emerging-market ADR index. Hold nothing in EEM over Monday and
   Tuesday sessions, so this sleeve is out about 40% of the time.
3. EFA sleeve: hold 50% in EFA for the close-to-close return of Thursday
   sessions only, the one day that earned significantly more than Monday in the
   developed-market ADR index. Hold nothing in EFA over other sessions, so this
   sleeve is out about 80% of the time.
4. Timing: decide daily. A decision at the close of session d trades at the
   close of the next session and therefore first earns the return of the second
   NYSE session after d. Set each sleeve's target from the weekday of that
   second session, using the NYSE holiday calendar known in advance. If that
   weekday is a holiday, no other day takes its place (our choice).
5. Capital not invested in a sleeve stays in cash and is not moved to the other
   sleeve. No trend filter, stop or volatility scaling is applied.

Implementation notes
* The full target, zeros included, is returned on every decision date, so a held
  sleeve is reset to 50% of NAV each session.
* The NYSE calendar is built from the exchange's published holiday rules: New
  Year's Day, Martin Luther King Day, Presidents' Day, Good Friday, Memorial
  Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and
  Christmas. A fixed-date holiday on a Sunday is observed on Monday, and on a
  Saturday on the preceding Friday, except New Year's Day, which is then not
  observed. The one-off closures 2018-12-05 and 2025-01-09 are included.
* No price history is needed; the signal depends only on the calendar.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLEEVE = 0.50
EEM_WEEKDAYS = (2, 3, 4)  # Wednesday, Thursday, Friday (Monday = 0)
EFA_WEEKDAYS = (3,)       # Thursday
SESSIONS_AHEAD = 2
JUNETEENTH_FROM = 2022
ONE_OFF_CLOSURES = (pd.Timestamp(2018, 12, 5), pd.Timestamp(2025, 1, 9))


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    if holiday.day_of_week == 5:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == 6:
        return holiday + pd.Timedelta(days=1)
    return holiday


def _good_friday(year: int) -> pd.Timestamp:
    # Gregorian computus for Easter Sunday, less two days.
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
    return pd.Timestamp(year, month, day + 1) - pd.Timedelta(days=2)


def _holidays(year: int) -> set[pd.Timestamp]:
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == 6:
        new_year = new_year + pd.Timedelta(days=1)
    last_of_may = pd.Timestamp(year, 5, 31)
    days = {
        new_year,
        _nth_weekday(year, 1, 0, 3),   # Martin Luther King Day
        _nth_weekday(year, 2, 0, 3),   # Presidents' Day
        _good_friday(year),
        last_of_may - pd.Timedelta(days=last_of_may.day_of_week),  # Memorial Day
        _observed(pd.Timestamp(year, 7, 4)),
        _nth_weekday(year, 9, 0, 1),   # Labor Day
        _nth_weekday(year, 11, 3, 4),  # Thanksgiving
        _observed(pd.Timestamp(year, 12, 25)),
    }
    if year >= JUNETEENTH_FROM:
        days.add(_observed(pd.Timestamp(year, 6, 19)))
    days.update(ONE_OFF_CLOSURES)
    return days


def _session_after(date: pd.Timestamp, count: int) -> pd.Timestamp:
    day = date.normalize()
    found = 0
    while found < count:
        day = day + pd.Timedelta(days=1)
        if day.day_of_week < 5 and day not in _holidays(day.year):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["EEM", "EFA"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = _session_after(ctx.date, SESSIONS_AHEAD).day_of_week
        return {
            "EEM": SLEEVE if weekday in EEM_WEEKDAYS else 0.0,
            "EFA": SLEEVE if weekday in EFA_WEEKDAYS else 0.0,
        }
