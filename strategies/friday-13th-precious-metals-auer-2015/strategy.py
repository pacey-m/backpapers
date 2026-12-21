"""Friday the 13th short in precious metals futures.

Paper: Auer, B. R. (2015), "Superstitious seasonality in precious metals
markets? Evidence from GARCH models with time-varying skewness and kurtosis",
Applied Economics. doi:10.1080/00036846.2015.1011308

Rules (meta.json "rules"):
1. Universe: GC=F, SI=F, PL=F, PA=F, each with a weight magnitude of 0.25 when
   active.
2. Run on a daily rebalance. A 'target session' is a session whose calendar
   date is a Friday that falls on the 13th of the month.
3. On each decision date D, check whether the next trading session after D
   (call it D+1) is followed by a target session (D+2). If so, set weights to
   -0.25 for each of the four futures. Execution is at the D+1 close, so the
   position captures the D+1 close to D+2 close return, which is the
   Friday-the-13th return.
4. On the decision date that is itself the session before a target session
   (D+1 is the target session), set all weights to 0. Execution is at the
   target session's close, which closes the position.
5. On every other date, hold zero weight in all four futures. Cash earns
   nothing.
6. If the 13th Friday is not a trading session, skip that month. Expected
   exposure is about 1 to 2 days per year.

Implementation notes
* ``prices`` only reaches D, so the next two sessions are derived from the
  calendar: a session is a weekday that is not Good Friday (computed with the
  Gregorian Easter algorithm). Good Friday is the only regular NYSE holiday
  that can fall on a Friday the 13th, and no regular holiday falls on the
  Wednesday 11th or Thursday 12th before one, so this is exact for the regular
  NYSE schedule. Unscheduled closures (e.g. days of mourning) are ignored.
* Rules 4 and 5 both mean "weight 0", so every decision date other than the
  entry date returns zero weights; returning 0 while already flat trades
  nothing. This also closes any position on the decision after entry.
* lookback is minimal: the rule uses the calendar only, not prices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["GC=F", "SI=F", "PL=F", "PA=F"]
SHORT_WEIGHT = -0.25
TARGET_DAY = 13
FRIDAY = 4


def _good_friday(year: int) -> tuple[int, int]:
    """(month, day) of Good Friday in ``year`` (Gregorian calendar)."""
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
    n = h + l - 7 * m + 114
    easter = pd.Timestamp(year=year, month=n // 31, day=(n % 31) + 1)
    gf = easter - pd.Timedelta(days=2)
    return gf.month, gf.day


def _is_session(day: pd.Timestamp) -> bool:
    if day.day_of_week >= 5:
        return False
    return (day.month, day.day) != _good_friday(day.year)


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + pd.Timedelta(days=1)
    while not _is_session(nxt):
        nxt = nxt + pd.Timedelta(days=1)
    return nxt


def _is_target(day: pd.Timestamp) -> bool:
    return day.day_of_week == FRIDAY and day.day == TARGET_DAY


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(ctx.date).normalize()
        d1 = _next_session(today)
        d2 = _next_session(d1)
        w = SHORT_WEIGHT if _is_target(d2) else 0.0
        return {t: float(w) for t in self.universe}
