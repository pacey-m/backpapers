"""Equity ETFs: long overnight, daytime reversal.

Paper: Wu, Z. and Pinsky, E. (2026), "Overnight and Daytime Returns in Commodity
ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing?",
Commodities 5, 26. doi:10.3390/commodities5040026

Rules (meta.json "rules"):
1. Trade SPY, QQQ and IWM, giving each a fixed slice of one third of NAV (our
   choice of market and weighting). The rule is applied to each ETF separately,
   using only that ETF's own prices. Sessions are regular hours, normally
   09:30-16:00 US Eastern, including early-close days.
2. Overnight leg: every session, decide one minute before the close
   ("close-1"), so the order fills at the close. Set each ETF's weight to +1/3
   (long), with no condition, and hold it until the next session's open.
3. Daytime leg: every session, decide at the close ("close"), so the order fills
   at the next session's open. For each ETF take the daily open and daily close
   of the session just ended (one bar per day) and compute the daytime return,
   close divided by open, minus 1. Set the weight for the next daytime session
   to -1/3 if that return is positive and +1/3 if it is negative. Hold it until
   the overnight order at that session's close.
4. If an ETF's previous daytime return is exactly zero, its weight for the next
   daytime session is 0 (cash). There are no other filters, stops or volatility
   scaling.

Implementation notes
* One bar per day with the open and close fields. ``ctx.is_close`` separates the
  "close" decision (daytime leg) from the "close-1" decision (overnight leg).
* At "close" the last bar is the session just ended. If that bar is not from the
  decision date, or an ETF's open or close is missing (or the open is not
  positive), that ETF's daytime weight is 0.
* Target weights are returned at every decision, even when the sign is
  unchanged, so exposure is restored to one third of NAV.
* No warm-up is needed beyond the current session, so lookback is 1 bar.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM"]
    rebalance = "I"
    decision_times = ["close-1", "close"]
    bar = "1Day"
    fields = ["open", "close"]
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if not ctx.is_close:
            return {t: SLICE for t in self.universe}

        target = {t: 0.0 for t in self.universe}
        if len(prices) == 0 or prices.index[-1].date() != ctx.time.date():
            return target

        opens = prices["open"].iloc[-1]
        closes = prices["close"].iloc[-1]
        for ticker in self.universe:
            day_open = float(opens[ticker])
            day_close = float(closes[ticker])
            if not (math.isfinite(day_open) and math.isfinite(day_close)) or day_open <= 0.0:
                continue
            daytime_return = day_close / day_open - 1.0
            if daytime_return > 0.0:
                target[ticker] = -SLICE
            elif daytime_return < 0.0:
                target[ticker] = SLICE
        return target
