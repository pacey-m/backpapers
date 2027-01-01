"""Williams volatility breakout on SPY.

Paper: Rane, S. (2026), "Legends Versus the Index: A Preregistered Backtest of
Famous Traders' Published Rules", Zenodo. doi:10.5281/zenodo.24966072

Rules (meta.json "rules"):
1. Instrument and levels: trade SPY only, long or flat. Each session, take the
   prior range as the previous session's regular-hours high minus low. The buy
   level is today's 09:30 opening price plus 0.5 times the prior range.
2. Entry: when flat, decide at 09:31, then every 5 minutes from 09:35 to 15:55,
   and at close-1. If the highest price of today's 1-minute bars so far has
   reached the buy level, buy SPY. This stands in for a resting buy stop, and
   the order fills one minute after the decision.
3. Protective stop: the stop level is the entry price minus one prior range,
   using the range of the session before the entry day. It stays fixed while the
   trade is open. At each later decision time, on the entry day and afterwards,
   sell everything if the lowest price since the previous decision has reached
   the stop level, counting only bars after the fill.
4. Profit exit: on each session after the entry day, at the 09:31 decision, sell
   everything if that session's opening price is above the entry price.
   Otherwise keep holding, subject to the stop. No other time limit or exit.
5. Size: a position is 100% of NAV in SPY, one position at a time with no
   adding. When flat the money stays in cash.
6. Order of events: at 09:31 apply the profit exit first, then the stop. After a
   profit exit a new breakout the same day may open a new trade. After a stop
   exit, do not buy again until the next session.

Implementation notes
* The session open is the open of the first regular-hours 1-minute bar.
* At 09:31 the stop looks at today's bars so far. The last minute of a session
  (after the close-1 decision) is therefore never checked.
* No state is kept between calls, so a stop exit earlier in the day is inferred:
  - If the buy level had already been reached by the previous decision (09:35
    or later) and the strategy is flat, that trade was stopped out (or an
    earlier stop blocked it). No new buy.
  - A position carried in from an earlier session can be stopped before the buy
    level is reached. To detect this, the rules are replayed over the earlier
    sessions in the window, taking the fill price as the close of the minute
    after the decision. The replay starts flat.
* The window holds about 60 sessions, to find the session before the entry day
  of a long-held trade. If that session has left the window, the stop cannot be
  computed and only the profit exit applies.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
RANGE_MULTIPLE = 0.5
WEIGHT = 1.0
STEP = 5
FIRST_MINUTE = 9 * 60 + 31    # 09:31, minutes after midnight
SECOND_MINUTE = 9 * 60 + 35   # 09:35
LAST_CLOCK_MINUTE = 15 * 60 + 55
LOOKBACK = 390 * 60           # 1-minute bars
DECISION_TIMES = (
    ["09:31"]
    + [f"{m // 60:02d}:{m % 60:02d}" for m in range(SECOND_MINUTE, LAST_CLOCK_MINUTE + 1, STEP)]
    + ["close-1"]
)


def _previous_decision(minute: int) -> int | None:
    """Minute of the decision before the one at ``minute`` on the same day."""
    if minute <= FIRST_MINUTE:
        return None
    return max(FIRST_MINUTE, (minute - 1) // STEP * STEP)


def _prior_range(times: pd.DatetimeIndex, high: np.ndarray, low: np.ndarray, end: int) -> float | None:
    """High minus low of the session whose last bar is row ``end - 1``."""
    if end <= 0:
        return None
    start = int(times.searchsorted(times[end - 1].normalize()))
    if start == 0 and len(times) >= LOOKBACK:
        return None  # the window may have cut this session short
    return float(np.nanmax(high[start:end]) - np.nanmin(low[start:end]))


def _replay_session(
    state: tuple[float, float] | None,
    prior: float,
    minutes: np.ndarray,
    session_open: float,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
) -> tuple[float, float] | None:
    """Apply the rules to one full session; state is (entry price, stop level) or None."""
    last_decision = int(minutes[-1]) - 1
    first_allowed = FIRST_MINUTE
    if state is not None:
        entry, stop = state
        if session_open <= entry:
            return None if bool((low[:-1] <= stop).any()) else state
        first_allowed = SECOND_MINUTE  # profit exit at 09:31, then free to re-enter

    reached = np.flatnonzero(high >= session_open + RANGE_MULTIPLE * prior)
    if reached.size == 0:
        return None
    seen = int(minutes[reached[0]])
    if seen > last_decision:
        return None
    decision = FIRST_MINUTE if seen <= FIRST_MINUTE else -(-seen // STEP) * STEP
    decision = min(max(decision, first_allowed), last_decision)
    fill = min(int(np.searchsorted(minutes, decision + 1)), len(minutes) - 1)
    entry = float(close[fill])
    stop = entry - prior
    if bool((low[fill + 1:-1] <= stop).any()):
        return None
    return entry, stop


def _replay_to(
    times: pd.DatetimeIndex,
    opens: np.ndarray,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    end: int,
) -> tuple[float, float] | None:
    """Position carried out of the session that ends at row ``end - 1``."""
    past = times[:end]
    days = past.normalize()
    starts = np.flatnonzero(np.r_[True, days[1:] != days[:-1]])
    ends = np.r_[starts[1:], end]
    minutes = np.asarray(past.hour * 60 + past.minute)
    # With a full window the first session may be partial, so its range is not used.
    first_session = 2 if len(times) >= LOOKBACK else 1
    state = None
    for k in range(first_session, len(starts)):
        before = slice(starts[k - 1], ends[k - 1])
        session = slice(starts[k], ends[k])
        prior = float(np.nanmax(high[before]) - np.nanmin(low[before]))
        state = _replay_session(
            state, prior, minutes[session], float(opens[starts[k]]),
            high[session], low[session], close[session],
        )
    return state


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "I"
    lookback = LOOKBACK
    decision_times = DECISION_TIMES
    bar = "1Min"
    fields = ["open", "high", "low", "close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        times = prices.index
        session_day = ctx.time.normalize()
        first = int(times.searchsorted(session_day))  # first bar of this session
        if first >= len(times):
            return None

        opens = prices["open"][TICKER].to_numpy()
        high = prices["high"][TICKER].to_numpy()
        low = prices["low"][TICKER].to_numpy()
        session_open = float(opens[first])

        minute = ctx.time.hour * 60 + ctx.time.minute
        previous = _previous_decision(minute)
        upto = first  # rows completed by the previous decision
        if previous is not None:
            previous_time = session_day + pd.Timedelta(minutes=previous)
            upto = max(first, int(times.searchsorted(previous_time, side="right")))

        if TICKER in ctx.holdings:
            entry_time = ctx.entry_date[TICKER]
            entry = ctx.entry_price[TICKER]
            entry_day = entry_time.normalize()
            # Profit exit comes before the stop.
            if minute == FIRST_MINUTE and entry_day < session_day and session_open > entry:
                return {TICKER: 0.0}
            prior = _prior_range(times, high, low, int(times.searchsorted(entry_day)))
            if prior is None:
                return None
            begin = max(upto, int(times.searchsorted(entry_time, side="right")))
            if bool((low[begin:] <= entry - prior).any()):
                return {TICKER: 0.0}
            return None

        prior = _prior_range(times, high, low, first)
        if prior is None:
            return None
        level = session_open + RANGE_MULTIPLE * prior
        if not bool((high[first:] >= level).any()):
            return None

        if previous is not None and upto > first:
            # Reached at an earlier decision, yet flat: stopped out today.
            if previous >= SECOND_MINUTE and bool((high[first:upto] >= level).any()):
                return None
            # A position carried into today may have been stopped before the breakout.
            close = prices["close"][TICKER].to_numpy()
            carried = _replay_to(times, opens, high, low, close, first)
            if carried is not None:
                entry, stop = carried
                if session_open <= entry and bool((low[first:upto] <= stop).any()):
                    return None

        return {TICKER: WEIGHT}
