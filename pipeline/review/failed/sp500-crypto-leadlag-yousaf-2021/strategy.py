"""Hourly S&P 500 to Bitcoin lead-lag.

Paper: Yousaf, I. and Ali, S. (2021), "Linkages between Stock and Cryptocurrency
Markets during the COVID-19 Outbreak: An Intraday Analysis", The Singapore
Economic Review. doi:10.1142/s0217590821470019

Rules (meta.json "rules"):
1. Work on 60-minute bars of the regular US session. Decide at 10:30, 11:30,
   12:30, 13:30, 14:30 and 15:30 US Eastern time; each order fills one minute
   later.
2. At 10:30 the signal is SPY's return from the day's 09:30 opening price to the
   10:30 price. At each later decision time it is SPY's return over the 60
   minutes since the previous decision time. Overnight moves are never part of
   the signal.
3. If the signal is positive, set the BITO weight to +100% of NAV. If it is
   negative, set it to -100%. If it is exactly zero, or the SPY prices needed
   are missing, set it to 0.
4. SPY is never traded: its weight is always 0.
5. At one minute before the close (close-1), set the BITO weight to 0, so no
   position is held overnight.
6. On shortened sessions, use only the decision times that fall before the early
   close, and still go flat at close-1.

Implementation notes
* Bars are indexed by their end time. The bar ending 10:30 is the day's first,
  so its open is the 09:30 opening price. Later signals compare the close of the
  bar ending now with the close of the same day's bar ending 60 minutes earlier.
* Bars are matched by date and clock time, so a missing bar gives a zero weight
  rather than a return over a longer or overnight interval.
* The engine skips clock times after an early close. Any call that is not one of
  the six signal times (the "close-1" call, including on half days) goes flat.
* The target weight is re-submitted at every decision, also when the sign is
  unchanged.
* BITO is not traded while it has no price in the window (before its listing).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_ASSET = "SPY"
TRADED_ASSET = "BITO"
FIRST_SIGNAL_MINUTE = 10 * 60 + 30  # 10:30, in minutes after midnight
SIGNAL_MINUTES = (630, 690, 750, 810, 870, 930)  # 10:30, 11:30, ..., 15:30
BAR_MINUTES = 60
EXPOSURE = 1.0


class Strategy(BaseStrategy):
    universe = ["BITO", "SPY"]
    rebalance = "I"
    decision_times = ["10:30", "11:30", "12:30", "13:30", "14:30", "15:30", "close-1"]
    bar = "60Min"
    fields = ["open", "close"]
    lookback = 14

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {TRADED_ASSET: 0.0, SIGNAL_ASSET: 0.0}
        now = ctx.time
        now_minute = now.hour * 60 + now.minute
        if now_minute not in SIGNAL_MINUTES:
            return flat
        if prices["close"][TRADED_ASSET].isna().all():
            return flat

        signal = self._signal(prices, now, now_minute)
        if signal > 0.0:
            return {TRADED_ASSET: EXPOSURE, SIGNAL_ASSET: 0.0}
        if signal < 0.0:
            return {TRADED_ASSET: -EXPOSURE, SIGNAL_ASSET: 0.0}
        return flat

    def _signal(self, prices: pd.DataFrame, now: pd.Timestamp, now_minute: int) -> float:
        """SPY's return over the latest interval; NaN if a needed price is missing."""
        today = prices.loc[prices.index.normalize() == now.normalize()]
        minutes = today.index.hour * 60 + today.index.minute
        current = today.loc[minutes == now_minute]
        if current.empty:
            return math.nan

        if now_minute == FIRST_SIGNAL_MINUTE:
            start = float(current["open"][SIGNAL_ASSET].iloc[-1])
        else:
            previous = today.loc[minutes == now_minute - BAR_MINUTES]
            if previous.empty:
                return math.nan
            start = float(previous["close"][SIGNAL_ASSET].iloc[-1])

        end = float(current["close"][SIGNAL_ASSET].iloc[-1])
        if not (start > 0.0 and end > 0.0):
            return math.nan
        return end / start - 1.0
