"""Lunar New Year window long on the Hong Kong ETF (EWH).

Paper: McGuinness, P. B. and Harris, R. D. F. (2011), "Comparison of the
'turn-of-the-month' and lunar new year return effects in three Chinese markets:
Hong Kong, Shanghai and Shenzhen", Applied Financial Economics.
doi:10.1080/09603107.2010.548782

Rules (meta.json "rules"):
1. Hard-code the first day of the Lunar New Year (D) for each year: 2018-02-16,
   2019-02-05, 2020-01-25, 2021-02-12, 2022-02-01, 2023-01-22, 2024-02-10,
   2025-01-29, 2026-02-17. Also include 2017-01-28 for warm-up.
2. For each year, the entry session is the third NYSE session strictly before D
   (the buy is at that session's close). The exit session is the first NYSE
   session whose date is on or after D + 4 calendar days. This approximates the
   first session after Hong Kong reopens (the holiday covers D to D+2 and the
   market reopens at D+3).
3. The strategy is long EWH with weight 1.0 from the entry session's close
   through the exit session's close. Otherwise it is fully in cash (weight 0).
   It never shorts.
4. Decide daily. Because trades execute at the next session's close, the target
   weight is 1.0 on the decision date one session before the entry session, so
   the fill lands at the entry-session close. It is set to 0 on the decision
   date one session before the exit session, so the fill lands at the
   exit-session close.
5. The strategy is in the market about 6 sessions per year, so it is out of the
   market about 97% of the time.

Implementation notes
* On decision date t the fill happens at the next NYSE session n. The target is
  1.0 exactly when entry <= n < exit for some year's window, which gives a 1.0
  decision on the session before entry and a 0 decision on the session before
  exit (rule 4).
* Dates covered by the ``prices`` window (from its first row up to t) use the
  sessions in ``prices.index``. Dates outside it (after t, or before the window
  starts) use a small NYSE calendar: weekdays minus New Year's Day (Sunday ->
  Monday), Martin Luther King Day (third Monday of January), Presidents' Day
  (third Monday of February), Good Friday and the one-off closure of 2025-01-09.
  This covers every holiday that can fall near the hard-coded windows
  (late January to late February).
* While in the window and already long, EWH is kept as is (``None``) rather
  than re-sent at 1.0 every day, so the position is not rebalanced daily.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWH"
LUNAR_NEW_YEAR = [
    "2017-01-28", "2018-02-16", "2019-02-05", "2020-01-25", "2021-02-12",
    "2022-02-01", "2023-01-22", "2024-02-10", "2025-01-29", "2026-02-17",
]
SESSIONS_BEFORE = 3
EXIT_CALENDAR_DAYS = 4
WEIGHT = 1.0
SPECIAL_CLOSURES = {pd.Timestamp("2025-01-09")}
ONE_DAY = pd.Timedelta(days=1)


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (anonymous algorithm)."""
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
    day = ((h + l - 7 * m + 114) % 31) + 1
    return pd.Timestamp(year=year, month=month, day=day)


def _calendar_session(day: pd.Timestamp) -> bool:
    """Approximate NYSE session test for dates outside the ``prices`` window."""
    dow = day.day_of_week
    if dow >= 5 or day in SPECIAL_CLOSURES:
        return False
    if day.month == 1 and (day.day == 1 or (day.day == 2 and dow == 0)):
        return False
    if day.month in (1, 2) and dow == 0 and 15 <= day.day <= 21:
        return False
    if day == _easter(day.year) - pd.Timedelta(days=2):
        return False
    return True


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        today = pd.Timestamp(ctx.date).normalize()
        index = prices.index.normalize()
        known = set(index)
        first_known = index.min() if len(index) else today

        def is_session(day: pd.Timestamp) -> bool:
            if first_known <= day <= today:
                return day in known
            return _calendar_session(day)

        def first_session_on_or_after(day: pd.Timestamp) -> pd.Timestamp:
            while not is_session(day):
                day = day + ONE_DAY
            return day

        next_session = first_session_on_or_after(today + ONE_DAY)

        in_window = False
        for d_str in LUNAR_NEW_YEAR:
            d = pd.Timestamp(d_str)
            day, found = d, 0
            while found < SESSIONS_BEFORE:
                day = day - ONE_DAY
                if is_session(day):
                    found += 1
            entry = day
            exit_ = first_session_on_or_after(d + pd.Timedelta(days=EXIT_CALENDAR_DAYS))
            if entry <= next_session < exit_:
                in_window = True
                break

        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if in_window:
            return {TICKER: None} if held else {TICKER: WEIGHT}
        return {TICKER: 0.0}
