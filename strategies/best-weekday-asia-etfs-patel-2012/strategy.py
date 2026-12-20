"""Best weekday long in Asian country ETFs.

Paper: Patel, N., Radadia, N. and Dhawan, J. (2012), "Day of the Week Effect
of Asian Stock Markets", Researchers World - Journal of Arts Science &
Commerce. (Implemented from the abstract only.)

Rules (meta.json "rules"):
1. Best-day map taken from the abstract: INDA on Wednesday, EWH on Friday,
   EWJ on Thursday, FXI on Wednesday.
2. For each ETF, hold a weight of +0.5 only during the return of its best
   weekday. That means entering at the close of the previous session and
   exiting at the close of the best weekday.
3. Because trades fill at the next session's close, the code decides on the
   session two sessions before the target day. It sets the weight to 0.5 for
   each ETF whose best weekday is the weekday of the next session, and 0
   otherwise.
4. On days without a holding, all weights are 0 and the capital stays in cash
   with no interest.
5. If the target weekday is a US holiday, skip that holding. The strategy is
   long-only and is invested roughly 20-40% of the time. Gross exposure is at
   most 1.0.

Implementation notes
* "The next session" in rule 3 is read as the session whose return is
  captured: on decision date t the order fills at the close of t+1, so the
  position earns the close-to-close return of session t+2. The weight is 0.5
  for each ETF whose best weekday equals the weekday of session t+2, and 0
  otherwise (which also exits the previous day's holding).
* Sessions t+1 and t+2 are found from the NYSE calendar, which is published in
  advance: weekdays that are not NYSE holidays (New Year's Day, MLK Day,
  Presidents' Day, Good Friday, Memorial Day, Juneteenth from 2022,
  Independence Day, Labor Day, Thanksgiving, Christmas, with the NYSE
  weekend-observance rules) and not one of the special closures in the
  backtest period. A best weekday that falls on a holiday is never a session,
  so that holding is simply skipped (rule 5).
* Each ETF has one best weekday and two consecutive sessions never share a
  weekday, so a holding lasts exactly one session. If a position is still
  targeted it is kept as is (None); when nothing is held and nothing is
  targeted, the method returns None (no trade).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.5
# Monday=0 ... Friday=4
BEST_DAY = {"INDA": 2, "EWH": 4, "EWJ": 3, "FXI": 2}
# Unscheduled NYSE closures (national days of mourning) in the backtest period.
SPECIAL_CLOSURES = {pd.Timestamp(2018, 12, 5), pd.Timestamp(2025, 1, 9)}
ONE_DAY = pd.Timedelta(days=1)


def _easter(y: int) -> pd.Timestamp:
    a = y % 19
    b, c = divmod(y, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return pd.Timestamp(y, month, day)


def _observed(d: pd.Timestamp) -> pd.Timestamp:
    if d.day_of_week == 5:
        return d - ONE_DAY
    if d.day_of_week == 6:
        return d + ONE_DAY
    return d


def _nth_weekday(y: int, m: int, wd: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(y, m, 1)
    return first + pd.Timedelta(days=(wd - first.day_of_week) % 7 + 7 * (n - 1))


def _last_weekday(y: int, m: int, last_day: int, wd: int) -> pd.Timestamp:
    last = pd.Timestamp(y, m, last_day)
    return last - pd.Timedelta(days=(last.day_of_week - wd) % 7)


def _nyse_holidays(y: int) -> set[pd.Timestamp]:
    hols = set()
    new_year = pd.Timestamp(y, 1, 1)
    if new_year.day_of_week == 6:
        hols.add(new_year + ONE_DAY)
    elif new_year.day_of_week < 5:
        hols.add(new_year)
    hols.add(_nth_weekday(y, 1, 0, 3))          # MLK Day
    hols.add(_nth_weekday(y, 2, 0, 3))          # Presidents' Day
    hols.add(_easter(y) - pd.Timedelta(days=2))  # Good Friday
    hols.add(_last_weekday(y, 5, 31, 0))        # Memorial Day
    if y >= 2022:
        hols.add(_observed(pd.Timestamp(y, 6, 19)))  # Juneteenth
    hols.add(_observed(pd.Timestamp(y, 7, 4)))   # Independence Day
    hols.add(_nth_weekday(y, 9, 0, 1))          # Labor Day
    hols.add(_nth_weekday(y, 11, 3, 4))         # Thanksgiving
    hols.add(_observed(pd.Timestamp(y, 12, 25)))  # Christmas
    return hols | SPECIAL_CLOSURES


def _is_session(d: pd.Timestamp) -> bool:
    return d.day_of_week < 5 and d not in _nyse_holidays(d.year)


def _next_session(d: pd.Timestamp) -> pd.Timestamp:
    nxt = d + ONE_DAY
    while not _is_session(nxt):
        nxt = nxt + ONE_DAY
    return nxt


class Strategy(BaseStrategy):
    universe = ["INDA", "EWH", "EWJ", "FXI"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        today = pd.Timestamp(ctx.date).normalize()
        target = _next_session(_next_session(today))  # session t+2, whose return is earned
        targeted = {t for t in self.universe if BEST_DAY[t] == target.day_of_week}
        held = {t for t, w in ctx.holdings.items() if w != 0.0}
        if not targeted and not held:
            return None
        out: dict[str, float | None] = {}
        for t in self.universe:
            if t in targeted:
                out[t] = None if t in held else WEIGHT
            else:
                out[t] = 0.0
        return out
