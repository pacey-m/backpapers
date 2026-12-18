"""Pre-Christian-holiday drift in Indian equities (INDA).

Paper: Sing, N. B., Ropuii, L. and Singh, R. G. (2025), "Religious Holiday
Anomaly : Evidence from the Indian Equity Market", Indian Journal of Finance
19(3). doi:10.17010/ijf/2025/v19i3/174848

Rules (meta.json "rules"):
1. Instrument: INDA (traded long only). Rebalance daily; the weight is 0 unless
   a holiday window is active.
2. Holiday dates: for each year, Good Friday (compute Easter Sunday with the
   Gregorian computus, then subtract 2 days) and 25 December.
3. For each holiday date H, define P as the last INDA session strictly before
   H, and Q as the last INDA session strictly before P. Q is therefore the
   decision date one session before P.
4. On decision date Q, set the INDA weight to +1.0. The trade executes at the
   close of P.
5. On decision date P, set the weight to 0. The exit executes at the close of
   the next session, so the position earns the return from P's close to the
   next session's close, which spans the holiday.
6. On all other dates the weight is 0 (cash, no interest). Expected exposure is
   about 2 sessions per holiday, so the strategy is out of the market more than
   95% of the time.

Implementation notes
* Easter Sunday uses the anonymous Gregorian algorithm; no dates are hard-coded.
* P and Q lie in the future relative to some decision dates, and ``prices`` only
  reaches t, so they are found from the NYSE rules that matter near these
  holidays (the calendar is published in advance, so this is not look-ahead):
  a session is a weekday that is neither Good Friday nor Christmas Day as
  observed by the NYSE (Friday 24 December when the 25th is a Saturday,
  Monday 26 December when it is a Sunday). Unscheduled closures are ignored.
* The strategy returns +1.0 on Q and 0.0 on every other date (including P),
  never None: returning 0 when already flat trades nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
LONG_WEIGHT = 1.0


def _easter_sunday(year: int) -> pd.Timestamp:
    """Anonymous Gregorian computus."""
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
    return pd.Timestamp(year=year, month=month, day=day)


def _good_friday(year: int) -> pd.Timestamp:
    return _easter_sunday(year) - pd.Timedelta(days=2)


def _christmas_observed(year: int) -> pd.Timestamp:
    xmas = pd.Timestamp(year=year, month=12, day=25)
    dow = xmas.day_of_week
    if dow == 5:  # Saturday -> observed Friday
        return xmas - pd.Timedelta(days=1)
    if dow == 6:  # Sunday -> observed Monday
        return xmas + pd.Timedelta(days=1)
    return xmas


def _is_session(day: pd.Timestamp) -> bool:
    if day.day_of_week >= 5:
        return False
    return day != _good_friday(day.year) and day != _christmas_observed(day.year)


def _prev_session(day: pd.Timestamp) -> pd.Timestamp:
    d = day - pd.Timedelta(days=1)
    while not _is_session(d):
        d = d - pd.Timedelta(days=1)
    return d


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t = pd.Timestamp(ctx.date).normalize()
        holidays = [_good_friday(t.year), pd.Timestamp(year=t.year, month=12, day=25)]
        for h in holidays:
            p = _prev_session(h)
            q = _prev_session(p)
            if t == q:
                return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
