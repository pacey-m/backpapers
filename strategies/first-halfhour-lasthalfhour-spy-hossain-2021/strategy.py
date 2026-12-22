"""First half-hour return predicts last half-hour return (SPY).

Paper: Hossain, S., Gavurova, B., Yuan, X., Hasan, M. and Olah, J. (2021),
"The Impact of Intraday Momentum on Stock Returns: Evidence from S&P500 and
CSI300", E+M Ekonomie a Management 24(4), 124-141.
doi:10.15240/tul/001/2021-4-008

Rules (meta.json "rules"):
1. Use 30-minute bars of SPY during regular hours (09:30-16:00 US Eastern).
2. Decision 1 at 10:00: compute r1 = SPY close at 10:00 divided by the previous
   session's 16:00 close, minus 1. This includes the overnight gap, as in the
   paper's first half-hour return from the previous close.
3. Decision 2 at 15:30: if r1 > 0, set the SPY weight to +1.0; if r1 < 0, set
   the weight to -1.0; if r1 == 0, set it to 0.
4. Decision 3 at 'close-1' (one minute before the close): set the weight to 0,
   so the position is closed at the close and nothing is held overnight.
5. No stops or other filters. Expected to be flat overnight and for most of the
   day, invested only during the last half-hour.

Implementation notes
* The strategy keeps no state, so r1 is recomputed at the 15:30 decision from
  the window: the close of today's 30-minute bar ending 10:00 against the close
  of the previous session's last bar. This gives the same r1 as computing it at
  10:00. The 10:00 decision itself trades nothing (the book is flat then) and
  returns None.
* "Previous session's 16:00 close" is read as the previous session's last bar
  close (13:00 after an early close).
* If today's 10:00 bar or the previous session's bars are missing, or a price
  is NaN or not positive, the day is skipped (weight 0).
* On early-close days the 15:30 decision is skipped by the engine, so no
  position is opened; "close-1" still sends weight 0.
* The 15:30 order fills at 15:31 (one-minute execution lag); the "close-1"
  order fills at the close.
* lookback = 40 bars covers today's bars up to 15:30 plus the whole previous
  session (13 bars a full day).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
SIGNAL_HOUR, SIGNAL_MINUTE = 10, 0
ENTRY_HOUR, ENTRY_MINUTE = 15, 30
LONG, SHORT, FLAT = 1.0, -1.0, 0.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "I"
    decision_times = ["10:00", "15:30", "close-1"]
    bar = "30Min"
    fields = ["close"]
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.time
        if t is not None and t.hour == SIGNAL_HOUR and t.minute == SIGNAL_MINUTE:
            return None  # decision 1: r1 is known; nothing to trade yet
        if t is None or not (t.hour == ENTRY_HOUR and t.minute == ENTRY_MINUTE):
            return {TICKER: FLAT}  # decision 3 ("close-1"): flat overnight
        return {TICKER: self._entry_weight(prices)}

    @staticmethod
    def _entry_weight(prices: pd.DataFrame) -> float:
        if len(prices) == 0:
            return FLAT
        close = prices[TICKER]
        idx = prices.index
        days = idx.normalize()
        today = days[-1]

        prev = close[days < today]
        if len(prev) == 0:
            return FLAT
        prev_close = float(prev.iloc[-1])

        is_signal_bar = (days == today) & (idx.hour == SIGNAL_HOUR) & (idx.minute == SIGNAL_MINUTE)
        signal_bar = close[is_signal_bar]
        if len(signal_bar) == 0:
            return FLAT
        close_10 = float(signal_bar.iloc[-1])

        if not (math.isfinite(prev_close) and math.isfinite(close_10)) or prev_close <= 0.0:
            return FLAT
        r1 = close_10 / prev_close - 1.0
        if r1 > 0.0:
            return LONG
        if r1 < 0.0:
            return SHORT
        return FLAT
