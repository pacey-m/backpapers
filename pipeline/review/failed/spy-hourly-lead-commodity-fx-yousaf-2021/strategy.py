"""Hourly S&P 500 lead into oil, copper and the Australian dollar.

Paper: Yousaf, I. and Ali, S. (2021), "Linkages between Stock and
Cryptocurrency Markets during the COVID-19 Outbreak: An Intraday Analysis",
The Singapore Economic Review. doi:10.1142/s0217590821470019
(Trading oil, copper and the Australian dollar on this lead is an extension
that the paper did not test.)

Rules (meta.json "rules"):
1. Use 60-minute bars of regular US trading hours (09:30-16:00 Eastern). Decide
   at 10:30, 11:30, 12:30, 13:30, 14:30 and 15:30, and once more one minute
   before the close (close-1). Each order fills one minute after the decision.
2. Signal at each hourly decision: SPY's return over the hour just completed,
   equal to the latest completed bar's close divided by the previous bar's close
   on the same day, minus 1. At 10:30, the first decision of the day, it is the
   09:30-10:30 bar's close divided by that bar's open, minus 1, so the overnight
   gap is excluded.
3. If the signal is positive, set USO, CPER and FXA to +1/3 of NAV each. If it
   is negative, set each to -1/3. If it is exactly zero or cannot be computed,
   set all three to 0.
4. Hold the positions until the next decision, when they are set again from the
   new signal.
5. At close-1, set all weights to 0, so that nothing is held overnight. On
   shortened sessions, make no new positions after the early close and be flat
   at that day's close.
6. SPY's weight is always 0. Capital not used stays in cash.

Implementation notes
* The signal uses SPY bars only. The latest bar must be from the decision's
  session and end exactly at the decision time; otherwise it is missing or stale
  and the signal cannot be computed. After 10:30 the previous bar must be from
  the same session and end exactly 60 minutes earlier.
* Target weights are sent at every hourly decision ("set again"), so a position
  whose direction is unchanged is brought back to 1/3 of NAV.
* Any decision time other than the six hourly ones is the close-1 decision
  (15:59, or one minute before an early close) and targets zero weights. The
  engine skips clock times later than an early close.
* lookback = 8 bars covers all the bars of one session; only the last two are
  used. The "open" field is needed for the 10:30 signal.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
TRADED = ["USO", "CPER", "FXA"]
SLICE = 1.0 / 3.0
BAR_MINUTES = 60
FIRST_DECISION = 10 * 60 + 30  # 10:30, in minutes after midnight
HOURLY_DECISIONS = [FIRST_DECISION + BAR_MINUTES * i for i in range(6)]  # 10:30 ... 15:30


def _minute_of_day(stamp: pd.Timestamp) -> int:
    return stamp.hour * 60 + stamp.minute


def _signal_direction(prices: pd.DataFrame, decision: pd.Timestamp) -> float:
    """Sign of SPY's return over the hour just completed (0 if it cannot be computed)."""
    if len(prices) == 0:
        return 0.0
    last = prices.index[-1]
    if last.date() != decision.date() or _minute_of_day(last) != _minute_of_day(decision):
        return 0.0

    close = prices["close"][SIGNAL]
    if _minute_of_day(decision) == FIRST_DECISION:
        base = float(prices["open"][SIGNAL].iloc[-1])
    else:
        if len(prices) < 2:
            return 0.0
        previous = prices.index[-2]
        if (previous.date() != last.date()
                or _minute_of_day(last) - _minute_of_day(previous) != BAR_MINUTES):
            return 0.0
        base = float(close.iloc[-2])

    end = float(close.iloc[-1])
    if not (math.isfinite(base) and math.isfinite(end) and base > 0.0):
        return 0.0
    change = end / base - 1.0
    if change > 0.0:
        return 1.0
    if change < 0.0:
        return -1.0
    return 0.0


class Strategy(BaseStrategy):
    universe = ["SPY", "USO", "CPER", "FXA"]
    rebalance = "I"
    decision_times = ["10:30", "11:30", "12:30", "13:30", "14:30", "15:30", "close-1"]
    bar = "60Min"
    fields = ["open", "close"]
    lookback = 8

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        direction = 0.0
        if ctx.time is not None and _minute_of_day(ctx.time) in HOURLY_DECISIONS:
            direction = _signal_direction(prices, ctx.time)
        target = {ticker: direction * SLICE for ticker in TRADED}
        target[SIGNAL] = 0.0
        return target
