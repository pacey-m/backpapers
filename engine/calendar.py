"""NYSE trading calendar: sessions, completed-session cutoff and Context flags.

Everything here comes from ``pandas_market_calendars`` and works offline.

Key ideas
---------
* A *session* is a NYSE trading day, represented as a tz-naive midnight
  ``pd.Timestamp`` (the same convention as the price index).
* ``last_completed_session(now)`` is the latest session whose official close
  (early closes included) plus ``config.SESSION_SETTLE_MINUTES`` is at or
  before ``now``. Price rows after it are dropped, so a partial intraday bar is
  never used as a close.
* ``calendar_frame`` precomputes the :class:`engine.interface.Context` flags for
  every session. It always extends ~45 days past the requested end, because
  "is this the last session of the month/week?" depends on the (published in
  advance) schedule after the date, not on prices.
"""
from __future__ import annotations

from functools import lru_cache

import pandas as pd
import pandas_market_calendars as mcal

from engine import config
from engine.interface import Context


@lru_cache(maxsize=1)
def _nyse():
    return mcal.get_calendar("NYSE")


def schedule(start, end) -> pd.DataFrame:
    """NYSE schedule between two dates (inclusive).

    Returns a DataFrame indexed by tz-naive session dates with a tz-aware UTC
    ``market_close`` column.
    """
    sched = _nyse().schedule(start_date=pd.Timestamp(start), end_date=pd.Timestamp(end))
    sched.index = pd.DatetimeIndex(sched.index).tz_localize(None).normalize()
    return sched[["market_open", "market_close"]]


def sessions(start, end) -> pd.DatetimeIndex:
    """All NYSE sessions between ``start`` and ``end`` (inclusive), tz-naive."""
    return schedule(start, end).index.rename(None)


def last_completed_session(now_utc: pd.Timestamp | None = None) -> pd.Timestamp:
    """Latest session whose close + SESSION_SETTLE_MINUTES is <= ``now_utc``.

    ``now_utc`` defaults to the current time. A naive timestamp is treated as UTC.
    """
    now = pd.Timestamp.now(tz="UTC") if now_utc is None else pd.Timestamp(now_utc)
    if now.tzinfo is None:
        now = now.tz_localize("UTC")
    now = now.tz_convert("UTC")
    sched = schedule(now.tz_localize(None).normalize() - pd.Timedelta(days=15), now.tz_localize(None).normalize())
    settle = pd.Timedelta(minutes=config.SESSION_SETTLE_MINUTES)
    done = sched[sched["market_close"] + settle <= now]
    if done.empty:  # pragma: no cover - impossible with a 15-day window
        raise RuntimeError(f"no completed NYSE session in the 15 days before {now}")
    return done.index[-1]


def next_session(date: pd.Timestamp) -> pd.Timestamp:
    """First NYSE session strictly after ``date``."""
    date = pd.Timestamp(date).normalize()
    return sessions(date + pd.Timedelta(days=1), date + pd.Timedelta(days=15))[0]


def calendar_frame(start, end) -> pd.DataFrame:
    """Context flags for every session from the month of ``start`` to ``end``.

    Columns: session_of_month, sessions_left_in_month, is_month_end, is_week_end.
    The schedule is extended 45 days beyond ``end`` (and back to the first day
    of ``start``'s month) so the flags are correct at both edges; only rows up
    to ``end`` are returned.
    """
    start = pd.Timestamp(start).normalize().replace(day=1)
    end = pd.Timestamp(end).normalize()
    idx = sessions(start, end + pd.Timedelta(days=45))
    s = pd.Series(idx, index=idx)
    month = idx.to_period("M")
    week = idx.to_period("W-SUN")  # Monday..Sunday weeks
    by_month = s.groupby(month)
    frame = pd.DataFrame(index=idx)
    frame["session_of_month"] = by_month.cumcount().to_numpy() + 1
    frame["sessions_left_in_month"] = (by_month.transform("size") - frame["session_of_month"]).to_numpy()
    frame["is_month_end"] = frame["sessions_left_in_month"] == 0
    frame["is_week_end"] = (s.groupby(week).transform("max") == s).to_numpy()
    return frame.loc[:end]


def context_at(frame: pd.DataFrame, date: pd.Timestamp) -> Context:
    """Build the :class:`Context` for session ``date`` from a calendar_frame."""
    row = frame.loc[pd.Timestamp(date)]
    return Context(
        date=pd.Timestamp(date),
        session_of_month=int(row["session_of_month"]),
        sessions_left_in_month=int(row["sessions_left_in_month"]),
        is_month_end=bool(row["is_month_end"]),
        is_week_end=bool(row["is_week_end"]),
    )
