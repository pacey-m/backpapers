"""Czech PX day-of-the-week pattern, traded on a Polish ETF proxy (EPOL).

Paper: Deev, O. and Linnertová, D. (2013), "Intraday and intraweek trade
anomalies on the Czech stock market", Acta Universitatis Agriculturae et
Silviculturae Mendelianae Brunensis 60(4), 79-88. doi:10.11118/actaun201260040079

Rules (meta.json "rules"):
1. Target weights per session whose return is earned (weekday of the return
   day): Monday 0, Tuesday -1, Wednesday +1, Thursday +1, Friday -1.
2. Because trades execute at the close of the session after the decision date,
   the weight decided on date d must be the weight for the session two sessions
   after d. That session's weekday determines the weight, so the position is
   held over the close-to-close return of that session.
3. Concretely, the engine should be at -1 from Monday's close to Tuesday's
   close, +1 from Tuesday's close to Thursday's close, -1 from Thursday's close
   to Friday's close, and 0 from Friday's close to Monday's close.
4. Use the actual next trading sessions (holidays shift the mapping). Rebalance
   daily. Weight is a single position in EPOL, gross exposure at most 1.

Implementation notes
* On decision date d the order fills at the close of session d+1 and earns the
  close-to-close return of session d+2, so the weight follows the weekday of
  d+2.
* The next sessions are found with the published NYSE holiday calendar, which
  is computed here: New Year (Sunday -> Monday, Saturday not observed), MLK
  Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022),
  Independence Day, Labor Day, Thanksgiving and Christmas (Saturday -> Friday,
  Sunday -> Monday). The two one-off closures in the test period (2018-12-05
  and 2025-01-09, each announced in advance) are listed too. Future one-off
  closures are not known. As a consistency check, when ctx.is_week_end says d
  is the last session of its week, the next session is placed in the next week.
* The target weight is sent every session (daily rebalance), as the rules say.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EPOL"
# weekday of the return session (0 = Monday ... 4 = Friday) -> weight
WEEKDAY_WEIGHT = {0: 0.0, 1: -1.0, 2: 1.0, 3: 1.0, 4: -1.0}
SPECIAL_CLOSURES = {pd.Timestamp(2018, 12, 5), pd.Timestamp(2025, 1, 9)}
ONE_DAY = pd.Timedelta(days=1)


def _observed(ts: pd.Timestamp) -> pd.Timestamp:
    dow = ts.day_of_week
    if dow == 5:
        return ts - ONE_DAY
    if dow == 6:
        return ts + ONE_DAY
    return ts


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _easter(y: int) -> pd.Timestamp:
    a = y % 19
    b, c = divmod(y, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    month = (h + l_ - 7 * m + 114) // 31
    day = (h + l_ - 7 * m + 114) % 31 + 1
    return pd.Timestamp(y, month, day)


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    hol: set[pd.Timestamp] = set()
    jan1 = pd.Timestamp(year, 1, 1)
    if jan1.day_of_week == 6:
        hol.add(jan1 + ONE_DAY)
    elif jan1.day_of_week != 5:
        hol.add(jan1)
    hol.add(_nth_weekday(year, 1, 0, 3))   # MLK Day
    hol.add(_nth_weekday(year, 2, 0, 3))   # Presidents' Day
    hol.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    may31 = pd.Timestamp(year, 5, 31)
    hol.add(may31 - pd.Timedelta(days=may31.day_of_week % 7))  # Memorial Day
    if year >= 2022:
        hol.add(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    hol.add(_observed(pd.Timestamp(year, 7, 4)))
    hol.add(_nth_weekday(year, 9, 0, 1))   # Labor Day
    hol.add(_nth_weekday(year, 11, 3, 4))  # Thanksgiving
    hol.add(_observed(pd.Timestamp(year, 12, 25)))
    return hol | {s for s in SPECIAL_CLOSURES if s.year == year}


def _is_session(ts: pd.Timestamp) -> bool:
    return ts.day_of_week < 5 and ts not in _nyse_holidays(ts.year)


def _next_session(day: pd.Timestamp, week_end: bool = False) -> pd.Timestamp:
    if week_end:
        cand = day + pd.Timedelta(days=7 - day.day_of_week)  # next Monday
    else:
        cand = day + ONE_DAY
    while not _is_session(cand):
        cand = cand + ONE_DAY
    return cand


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        d = pd.Timestamp(ctx.date.year, ctx.date.month, ctx.date.day)
        s1 = _next_session(d, week_end=bool(ctx.is_week_end))  # execution session
        s2 = _next_session(s1)                                  # return session
        return {TICKER: float(WEEKDAY_WEIGHT[int(s2.day_of_week)])}
