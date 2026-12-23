"""SIP-date effect on Indian equities (INDA).

Paper: Lalwani, A. (2026), "Scheduled Retail Flows and Index Returns: The
SIP-Date Effect on the NIFTY 50, 2016-2026", Zenodo (tietiy Working Paper
2026-01). doi:10.5281/zenodo.25542725

Rules (meta.json "rules"):
1. Target sessions: for each calendar month and each day-of-month in
   {1, 5, 10, 15}, the target session T is the first NYSE session on or after
   that date. This follows the paper's NSE rule, using the NYSE calendar
   because the engine trades on NYSE sessions.
2. The return to capture is INDA's close-to-close return on session T, i.e.
   from the close of session T-1 to the close of session T.
3. Because trades fill at the next session's close, the decision is made two
   sessions ahead: on a decision date d, set INDA weight = 1.0 if the session
   two sessions after d is a target session, otherwise weight = 0. The
   position is filled at the close of the session before T and exited at the
   close of T.
4. If target sessions are consecutive or overlapping, the union applies: stay
   at 1.0 across them and do not exit and re-enter.
5. Never short and never use leverage. Cash earns nothing.
6. Expected time in the market is roughly 15-20% of sessions.

Implementation notes
* ``prices`` ends at d, so the next two NYSE sessions (s1 = d+1, s2 = d+2) are
  computed from a rule-based NYSE holiday calendar: weekends, New Year's Day,
  MLK Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022),
  Independence Day, Labor Day, Thanksgiving and Christmas, with the usual
  Saturday->Friday / Sunday->Monday observance (no Friday closure when New
  Year's Day falls on a Saturday). The two one-off closures in the test window
  that were announced days in advance (2018-12-05 and 2025-01-09) are included;
  any future unscheduled closure is not known and so is not modelled.
* s2 is a target session exactly when some date with day-of-month in
  {1, 5, 10, 15} lies in (s1, s2]: s2 is then the first session on or after it.
* Union rule (4): when the desired state equals the current state the strategy
  returns None (keep), so a held position is not exited, re-entered or
  rebalanced across consecutive target sessions.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIP_DAYS = (1, 5, 10, 15)
WEIGHT = 1.0
SPECIAL_CLOSURES = (pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09"))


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
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    hol = set()
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != 5:  # Saturday New Year's is not observed
        hol.add(_observed(new_year))
    hol.add(_nth_weekday(year, 1, 0, 3))       # MLK Day
    hol.add(_nth_weekday(year, 2, 0, 3))       # Presidents' Day
    hol.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    hol.add(_last_weekday(year, 5, 0))         # Memorial Day
    if year >= 2022:
        hol.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    hol.add(_observed(pd.Timestamp(year=year, month=7, day=4)))
    hol.add(_nth_weekday(year, 9, 0, 1))       # Labor Day
    hol.add(_nth_weekday(year, 11, 3, 4))      # Thanksgiving
    hol.add(_observed(pd.Timestamp(year=year, month=12, day=25)))
    hol.update(s for s in SPECIAL_CLOSURES if s.year == year)
    return hol


def _is_session(day: pd.Timestamp) -> bool:
    if day.day_of_week >= 5:
        return False
    return day not in _nyse_holidays(day.year)


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + pd.Timedelta(days=1)
    while not _is_session(nxt):
        nxt = nxt + pd.Timedelta(days=1)
    return nxt


def _is_target(prev_session: pd.Timestamp, session: pd.Timestamp) -> bool:
    """True if a SIP date lies in (prev_session, session]."""
    day = prev_session + pd.Timedelta(days=1)
    while day <= session:
        if day.day in SIP_DAYS:
            return True
        day = day + pd.Timedelta(days=1)
    return False


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        d = pd.Timestamp(ctx.date).normalize()
        s1 = _next_session(d)
        s2 = _next_session(s1)
        want_long = _is_target(s1, s2)
        held = ctx.holdings.get("INDA", 0.0) != 0.0
        if want_long == held:
            return None
        return {"INDA": WEIGHT if want_long else 0.0}
