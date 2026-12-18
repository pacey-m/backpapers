"""Day-of-the-week effect in Indian equities (Monday exclusion).

Paper: Nageswari, P. (2011), "An Empirical Study on Seasonal Analysis in the
Indian Stock Market", SSRN Electronic Journal (SSRN 3681291).

Rules (meta.json "rules"):
1. Instrument: INDA only, long or flat, weight 0 or 1.
2. The position must be held over the close-to-close return of every session
   from Tuesday to Friday, and must be flat over the close-to-close return of
   the Monday session (the return from the previous Friday close, or the last
   session before it, to the Monday close).
3. Because trades fill at the next session's close, decide on each session's
   close as follows. After the Friday close (or the last session of the week),
   set weight 0, so that the position is flat over the following Monday's
   return. After the Monday close, set weight 1.0, so that the position is held
   over the Tuesday to Friday returns. Take the 'Monday' session to be the first
   NYSE session of each calendar week.
4. Expected time out of the market is about 20% of sessions. No other signal is
   used, there is no leverage, and cash earns nothing.

Implementation notes
* Rule 2 (which returns are held) is the objective and takes precedence over
  the timing in rule 3. In this engine a weight decided at the close of t fills
  at the close of t+1, so it earns the return of session t+2. Following rule 3
  literally (0 decided on Friday, 1 decided on Monday) would be flat over the
  Tuesday return instead of the Monday return. So, as the extraction notes ask
  ("shift it accordingly"), the weight decided on t is 0 exactly when session
  t+2 is the first NYSE session of its calendar week (the "Monday" session), and
  1.0 otherwise. In practice: go flat on the second-to-last session of the week
  (fill at the week's last close), go back in on the last session of the week
  (fill at the Monday close), hold Tuesday to Friday.
* Sessions t+1 and t+2 are not in ``prices``, so they are derived from the
  published NYSE holiday rules (New Year's, MLK, Presidents', Good Friday,
  Memorial, Juneteenth from 2022, Independence, Labor, Thanksgiving, Christmas).
  Unscheduled closures (e.g. national days of mourning) are not foreseen.
* When the desired position equals the current one, return None so nothing is
  traded.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
LONG = 1.0
FLAT = 0.0
ONE_DAY = pd.Timedelta(days=1)


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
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
    return pd.Timestamp(year, month, day)


def _observed(d: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if d.day_of_week == 5:
        return d - ONE_DAY
    if d.day_of_week == 6:
        return d + ONE_DAY
    return d


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """n-th given weekday (0 = Monday) of a month; n = -1 for the last one."""
    if n > 0:
        first = pd.Timestamp(year, month, 1)
        offset = (weekday - first.day_of_week) % 7
        return first + pd.Timedelta(days=offset + 7 * (n - 1))
    last = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)
    offset = (last.day_of_week - weekday) % 7
    return last - pd.Timedelta(days=offset)


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    new_year = pd.Timestamp(year, 1, 1)
    hols = {
        new_year + ONE_DAY if new_year.day_of_week == 6 else new_year,  # no Friday observance
        _nth_weekday(year, 1, 0, 3),     # Martin Luther King Jr. Day
        _nth_weekday(year, 2, 0, 3),     # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),  # Good Friday
        _nth_weekday(year, 5, 0, -1),    # Memorial Day
        _observed(pd.Timestamp(year, 7, 4)),
        _nth_weekday(year, 9, 0, 1),     # Labor Day
        _nth_weekday(year, 11, 3, 4),    # Thanksgiving
        _observed(pd.Timestamp(year, 12, 25)),
    }
    if year >= 2022:
        hols.add(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    return hols


def _next_session(d: pd.Timestamp) -> pd.Timestamp:
    nxt = d.normalize() + ONE_DAY
    while nxt.day_of_week >= 5 or nxt in _nyse_holidays(nxt.year):
        nxt = nxt + ONE_DAY
    return nxt


def _week_start(d: pd.Timestamp) -> pd.Timestamp:
    return d.normalize() - pd.Timedelta(days=int(d.day_of_week))


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        fill_session = _next_session(ctx.date)            # t+1: trade fills here
        earn_session = _next_session(fill_session)        # t+2: return earned
        is_monday_session = _week_start(earn_session) != _week_start(fill_session)
        target = FLAT if is_monday_session else LONG

        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if held == (target == LONG):
            return None
        return {TICKER: float(target)}
