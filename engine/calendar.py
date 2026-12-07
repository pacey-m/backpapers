"""Trading calendars: sessions, completed-session cutoff and Context flags.

Four calendars (config.CALENDARS):

* ``"nyse"``: NYSE trading days, from ``pandas_market_calendars`` (works offline).
  Used for everything listed on a US exchange (and index universes such as "SP500").
* ``"crypto"``: every UTC calendar day is a session that closes at 24:00 UTC.
  Used for strategies whose tickers are all crypto pairs (:func:`is_crypto`).
* ``"forex"``: every weekday (Monday to Friday) is a session, holidays included,
  because currencies trade around the clock on weekdays. Used for strategies whose
  tickers are all currency pairs such as ``"EUR_USD"`` (:func:`is_forex`). A daily
  session's price is the ECB reference rate (about 14:15 Frankfurt time), complete
  once the ECB has published it (config.ECB_PUBLISHED, Frankfurt time). Intraday
  forex sessions run from 17:00 to 17:00 New York time (engine/dukascopy.py).
* ``"futures"``: the NYSE sessions, for strategies whose tickers are all futures
  such as ``"ES=F"`` (:func:`is_future`). CME's holidays match NYSE's; a session
  without a settlement (rare) repeats the previous price. Futures have their own
  calendar for their settings (costs, no borrow rate) and data (the private vault).

Key ideas
---------
* A *session* is a tz-naive midnight ``pd.Timestamp`` (the same convention as
  the price index).
* ``last_completed_session(now, calendar)`` is the latest session whose close
  (NYSE: the official close, early closes included; crypto: 24:00 UTC; forex:
  the ECB's publication time) plus ``config.SESSION_SETTLE_MINUTES`` is at or
  before ``now``. Price rows after it are dropped, so a partial bar is never used
  as a close.
* ``calendar_frame`` precomputes the :class:`engine.interface.Context` flags for
  every session. It always extends ~45 days past the requested end, because
  "is this the last session of the month/week?" depends on the (published in
  advance) schedule after the date, not on prices.
"""
from __future__ import annotations

import re
from functools import lru_cache

import pandas as pd
import pandas_market_calendars as mcal

from engine import config
from engine.interface import Context

NYSE, CRYPTO, FOREX, FUTURES = "nyse", "crypto", "forex", "futures"
_FOREX_RE = re.compile(r"^[A-Z]{3}_[A-Z]{3}$")


@lru_cache(maxsize=1)
def _nyse():
    return mcal.get_calendar("NYSE")


def is_crypto(ticker: str) -> bool:
    """True for a crypto pair such as ``"BTC-USD"`` (Yahoo and Coinbase use the same names)."""
    return isinstance(ticker, str) and ticker.upper().endswith(config.CRYPTO_SUFFIX) and len(ticker) > 4


def is_forex(ticker: str) -> bool:
    """True for a currency pair written ``BASE_QUOTE`` such as ``"EUR_USD"``.

    Only the form is checked here; engine/forex.py says which pairs have data
    (config.FOREX_PAIRS). Yahoo FX rates (``"EURUSD=X"``) are not forex pairs.
    """
    return isinstance(ticker, str) and bool(_FOREX_RE.match(ticker))


def is_future(ticker: str) -> bool:
    """True for a futures ticker written like Yahoo's continuous ones: ``"ES=F"``, ``"ES2=F"``.

    Only the form is checked here; engine/futures.py says which markets have data
    (config.FUTURES_ROOTS).
    """
    suffix = config.FUTURES_SUFFIX
    return isinstance(ticker, str) and ticker.endswith(suffix) and len(ticker) > len(suffix)


def calendar_of_ticker(ticker: str) -> str:
    """The calendar one ticker trades on ("crypto", "forex", "futures" or "nyse")."""
    if is_crypto(ticker):
        return CRYPTO
    if is_forex(ticker):
        return FOREX
    return FUTURES if is_future(ticker) else NYSE


_CAL_WORDS = {NYSE: "exchange-listed tickers", CRYPTO: "crypto pairs", FOREX: "currency pairs", FUTURES: "futures"}


def calendar_of(tickers) -> str:
    """The calendar every ticker shares: "crypto", "forex", "futures" or "nyse" ("nyse" for an empty list).

    Raises ValueError for a universe that mixes calendars (a strategy runs on one).
    """
    groups: dict[str, list[str]] = {}
    for t in tickers:
        groups.setdefault(calendar_of_ticker(t), []).append(t)
    if len(groups) <= 1:
        return next(iter(groups), NYSE)
    parts = " with ".join(f"{_CAL_WORDS[k]} {v}" for k, v in groups.items())
    raise ValueError(f"universe mixes {parts}; a strategy runs on one calendar "
                     "(NYSE, 24/7 crypto, 24/5 forex or futures)")


def schedule(start, end) -> pd.DataFrame:
    """NYSE schedule between two dates (inclusive).

    Returns a DataFrame indexed by tz-naive session dates with tz-aware UTC
    ``market_open`` and ``market_close`` columns.
    """
    sched = _nyse().schedule(start_date=pd.Timestamp(start), end_date=pd.Timestamp(end))
    sched.index = pd.DatetimeIndex(sched.index).tz_localize(None).normalize()
    return sched[["market_open", "market_close"]]


def sessions(start, end, calendar: str = NYSE) -> pd.DatetimeIndex:
    """All sessions between ``start`` and ``end`` (inclusive), tz-naive."""
    if calendar == CRYPTO:
        return pd.date_range(pd.Timestamp(start).normalize(), pd.Timestamp(end).normalize(), freq="D")
    if calendar == FOREX:
        return pd.bdate_range(pd.Timestamp(start).normalize(), pd.Timestamp(end).normalize())
    return schedule(start, end).index.rename(None)


def _utc_now(now_utc) -> pd.Timestamp:
    now = pd.Timestamp.now(tz="UTC") if now_utc is None else pd.Timestamp(now_utc)
    if now.tzinfo is None:
        now = now.tz_localize("UTC")
    return now.tz_convert("UTC")


def last_completed_session(now_utc: pd.Timestamp | None = None, calendar: str = NYSE) -> pd.Timestamp:
    """Latest session whose close + SESSION_SETTLE_MINUTES is <= ``now_utc``.

    ``now_utc`` defaults to the current time. A naive timestamp is treated as UTC.
    A crypto day D closes at 24:00 UTC (00:00 of D + 1). A forex weekday closes when
    the ECB publishes its reference rates (config.ECB_PUBLISHED, Frankfurt time).
    Futures sessions are NYSE sessions and close with them (their settlement data
    arrives later, through the data vault; engine/data.py waits for it).
    """
    now = _utc_now(now_utc)
    settle = pd.Timedelta(minutes=config.SESSION_SETTLE_MINUTES)
    if calendar == CRYPTO:
        return (now - settle).tz_localize(None).normalize() - pd.Timedelta(days=1)
    if calendar == FOREX:
        local = (now - settle).tz_convert(config.ECB_TIMEZONE).tz_localize(None)
        day = local.normalize()
        hh, mm = (int(x) for x in config.ECB_PUBLISHED.split(":"))
        if local < day + pd.Timedelta(hours=hh, minutes=mm):
            day -= pd.Timedelta(days=1)
        days = sessions(day - pd.Timedelta(days=7), day, FOREX)
        return days[-1]
    sched = schedule(now.tz_localize(None).normalize() - pd.Timedelta(days=15), now.tz_localize(None).normalize())
    done = sched[sched["market_close"] + settle <= now]
    if done.empty:  # pragma: no cover - impossible with a 15-day window
        raise RuntimeError(f"no completed NYSE session in the 15 days before {now}")
    return done.index[-1]


def next_session(date: pd.Timestamp, calendar: str = NYSE) -> pd.Timestamp:
    """First session strictly after ``date``."""
    date = pd.Timestamp(date).normalize()
    if calendar == CRYPTO:
        return date + pd.Timedelta(days=1)
    return sessions(date + pd.Timedelta(days=1), date + pd.Timedelta(days=15), calendar)[0]


def calendar_frame(start, end, calendar: str = NYSE) -> pd.DataFrame:
    """Context flags for every session from the month of ``start`` to ``end``.

    Columns: session_of_month, sessions_left_in_month, is_month_end, is_week_end.
    The schedule is extended 45 days beyond ``end`` (and back to the first day
    of ``start``'s month) so the flags are correct at both edges; only rows up
    to ``end`` are returned. On the crypto calendar a week ends on Sunday and a
    month on its last calendar day; on the forex calendar on Friday and on the
    month's last weekday.
    """
    start = pd.Timestamp(start).normalize().replace(day=1)
    end = pd.Timestamp(end).normalize()
    idx = sessions(start, end + pd.Timedelta(days=45), calendar)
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
