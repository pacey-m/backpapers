"""Turn-of-month effect in non-equity futures.

Paper: Lakonishok, J. and Smidt, S. (1988), "Are Seasonal Anomalies Real? A
Ninety-Year Perspective", Review of Financial Studies 1(4), 403-425.
doi:10.1093/rfs/1.4.403

Rules (meta.json "rules"):
1. Trade ten futures, each with a target notional of +10% of NAV when the
   strategy is invested (100% gross in total): ZN=F, ZB=F, CL=F, GC=F, HG=F,
   ZC=F, ZS=F, LE=F, 6E=F, 6J=F.
2. The turn-of-month window is four NYSE sessions: the last session of a month
   (day -1) and the first three sessions of the following month (days +1, +2,
   +3). The strategy aims to earn the close-to-close returns of exactly these
   four sessions.
3. Number the sessions with the NYSE calendar, which is known in advance:
   weekdays excluding the regular exchange holidays. On each decision date d,
   find the session two sessions after d (call it e), because a trade decided at
   d fills at the close of d+1 and first earns the return of d+2.
4. The target is invested if e is the last session of its month or one of the
   first three sessions of its month. In calendar terms, d is then the
   third-to-last, second-to-last or last session of a month, or the first
   session of a month.
5. When the target is invested and no position is held, set each of the ten
   futures to +0.10. This normally happens at the decision on the third-to-last
   session of the month, so the trade fills at the close of the second-to-last
   session.
6. When the target is invested and positions are already held, make no change
   (no daily re-weighting inside the window).
7. When the target is not invested, set all weights to 0. This normally happens
   at the decision on the second session of the new month, so the exit fills at
   the close of the third session.
8. A market with no price on the decision date of entry gets weight 0; its 10%
   is not redistributed to the others.
9. No trend filter, stop or short positions. The strategy is expected to be out
   of the market about 80% of the time.

Implementation notes
* The NYSE calendar is built here, from the first day of d's month to the last
  day of the following month, because the price history stops at d.
* Holidays: New Year's Day (Monday if on Sunday, not observed if on Saturday),
  Martin Luther King Day, Presidents' Day, Good Friday, Memorial Day,
  Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and
  Christmas. Juneteenth, Independence Day and Christmas move to Friday if on
  Saturday and to Monday if on Sunday. The one-off closures 2018-12-05 and
  2025-01-09, announced in advance, are also treated as closed.
* "No position is held" means none of the ten futures is held. A market left out
  at entry for lack of a price therefore stays out for the rest of that window.
* If the first decision falls inside a window with no position, the basket is
  entered at once.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.10
SESSIONS_AHEAD = 2
FIRST_SESSIONS = 3
JUNETEENTH_FROM = 2022
SPECIAL_CLOSURES = [pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")]
MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6


def nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == SATURDAY:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == SUNDAY:
        return day + pd.Timedelta(days=1)
    return day


def easter_sunday(year: int) -> pd.Timestamp:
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
    return pd.Timestamp(year=year, month=month, day=day + 1)


def nyse_holidays(year: int) -> list[pd.Timestamp]:
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == SUNDAY:
        new_year = new_year + pd.Timedelta(days=1)
    may_end = pd.Timestamp(year=year, month=5, day=31)
    holidays = [
        new_year,
        nth_weekday(year, 1, MONDAY, 3),
        nth_weekday(year, 2, MONDAY, 3),
        easter_sunday(year) - pd.Timedelta(days=2),
        may_end - pd.Timedelta(days=(may_end.day_of_week - MONDAY) % 7),
        observed(pd.Timestamp(year=year, month=7, day=4)),
        nth_weekday(year, 9, MONDAY, 1),
        nth_weekday(year, 11, THURSDAY, 4),
        observed(pd.Timestamp(year=year, month=12, day=25)),
    ]
    if year >= JUNETEENTH_FROM:
        holidays.append(observed(pd.Timestamp(year=year, month=6, day=19)))
    return holidays


def in_window(date: pd.Timestamp) -> bool:
    """True if the session two sessions after ``date`` is in the turn-of-month window."""
    start = pd.Timestamp(year=date.year, month=date.month, day=1)
    end = start + pd.offsets.MonthEnd(2)
    closed = nyse_holidays(start.year) + SPECIAL_CLOSURES
    if end.year != start.year:
        closed = closed + nyse_holidays(end.year)
    weekdays = pd.bdate_range(start, end)
    sessions = weekdays[~weekdays.isin(closed)]

    target = sessions[sessions > date][SESSIONS_AHEAD - 1]
    month = sessions[(sessions.year == target.year) & (sessions.month == target.month)]
    position = month.get_loc(target)
    return position < FIRST_SESSIONS or position == len(month) - 1


class Strategy(BaseStrategy):
    universe = ["ZN=F", "ZB=F", "CL=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not in_window(ctx.date):
            return {t: 0.0 for t in self.universe}
        if ctx.holdings:
            return None
        last = prices.iloc[-1]
        return {t: (WEIGHT if pd.notna(last[t]) else 0.0) for t in self.universe}
