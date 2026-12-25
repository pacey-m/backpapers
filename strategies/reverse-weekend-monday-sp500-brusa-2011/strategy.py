"""Reverse weekend effect: long S&P 500 stocks over Mondays.

Paper: Brusa, J., Hernández, R. and Liu, P. (2011), "Reverse weekend effect,
trading volume, and illiquidity", Managerial Finance.
doi:10.1108/03074351111153212

Rules (meta.json "rules"):
1. Universe: S&P 500 members as of each decision date.
2. Decision on each Thursday session (the Friday close is the next session's
   close, where the order fills): set target weight 1/N for every current
   member, with N the number of members, so gross exposure is 1.0 and all
   weights are long.
3. Decision on each Friday session: set all weights to 0, which fills at
   Monday's close and so ends the position after the Monday return.
4. On all other days return no change (positions stay as they are, flat from
   Tuesday to Thursday).
5. If the Friday is not a session, use the last session before the weekend as
   the 'Friday' and the session before it as the 'Thursday'.
6. The position therefore captures the close-to-close return from Friday close
   to Monday close. Expected time in the market is about 20%.

Implementation notes
* "Friday" is the last session of the week (ctx.is_week_end). "Thursday" is
  the session just before it: the decision date t whose week has exactly one
  session left after t. Telling that apart on t needs the rest of the week's
  calendar, which the Context does not give. So the code rebuilds the NYSE
  full-day holidays from the published rules, which are known in advance:
  New Year's Day (no Friday observance), MLK Day, Presidents' Day, Good
  Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day,
  Thanksgiving, Christmas, plus the known special closures 2018-12-05 and
  2025-01-09. A closure announced at short notice can therefore be missed;
  any position still open is then closed at the next week-end session.
* Early-close days (for example the day after Thanksgiving) are full sessions.
* N counts the members with a valid, positive close on the Thursday decision
  date. Members without a price that day are skipped, as the extraction notes
  say.
* The "Friday" decision returns {}, which sets every weight to 0. Every other
  day returns None. That includes the engine's forced first decision unless it
  falls on a "Thursday" or a "Friday".
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

GROSS = 1.0
SPECIAL_CLOSURES = [pd.Timestamp(2018, 12, 5), pd.Timestamp(2025, 1, 9)]


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


def _observed(day: pd.Timestamp, saturday_to_friday: bool = True) -> pd.Timestamp | None:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1) if saturday_to_friday else None
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _good_friday(year: int) -> pd.Timestamp:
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


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    days = [
        _observed(pd.Timestamp(year, 1, 1), saturday_to_friday=False),
        _nth_weekday(year, 1, 0, 3),    # Martin Luther King Jr. Day
        _nth_weekday(year, 2, 0, 3),    # Presidents' Day
        _good_friday(year),
        _last_weekday(year, 5, 0),      # Memorial Day
        _observed(pd.Timestamp(year, 6, 19)) if year >= 2022 else None,
        _observed(pd.Timestamp(year, 7, 4)),
        _nth_weekday(year, 9, 0, 1),    # Labor Day
        _nth_weekday(year, 11, 3, 4),   # Thanksgiving
        _observed(pd.Timestamp(year, 12, 25)),
    ]
    holidays = {d for d in days if d is not None}
    holidays.update(d for d in SPECIAL_CLOSURES if d.year == year)
    return holidays


def _sessions_left_in_week(t: pd.Timestamp) -> int:
    """NYSE sessions after t up to and including that week's Friday."""
    dow = t.day_of_week
    if dow >= 4:
        return 0
    friday = t + pd.Timedelta(days=4 - dow)
    holidays = _nyse_holidays(t.year) | _nyse_holidays(friday.year)
    days = pd.date_range(t + pd.Timedelta(days=1), friday, freq="D")
    return sum(1 for d in days if d not in holidays)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.is_week_end:
            return {}  # "Friday": close everything, fills at Monday's close
        t = pd.Timestamp(ctx.date).normalize()
        if _sessions_left_in_week(t) != 1:
            return None  # not the "Thursday": no change
        last = prices.iloc[-1]
        valid = sorted(c for c in last.index if pd.notna(last[c]) and float(last[c]) > 0.0)
        if not valid:
            return None
        w = GROSS / len(valid)
        return {c: float(w) for c in valid}
