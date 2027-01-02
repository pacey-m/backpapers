"""Bitcoin 5/20-day moving average crossover, long-short.

Paper: Day, M.-Y., Ni, Y., Hsu, C. and Huang, P. (2023), "Visualizing
profitability: A heatmap approach to evaluate Bitcoin futures trading using VMA
trading rules", Heliyon 9(11), e21376. doi:10.1016/j.heliyon.2023.e21376

Rules (meta.json "rules"):
1. Every calendar day, at the daily close (24:00 UTC), compute two averages of
   BTC-USD closes that include that day's close: the mean of the last 5 daily
   closes and the mean of the last 20 daily closes (equal-weighted simple
   averages, our choice). This is the paper's VMA(5, 20) rule, the first one it
   defines.
2. Golden cross: when the 5-day average moves above the 20-day average, close
   any short position and go long Bitcoin with 100% of NAV (full capital is our
   choice).
3. Dead cross: when the 5-day average moves below the 20-day average, close the
   long position and go short Bitcoin with 100% of NAV (reading the sell signal
   as a reversal into a short of equal size is our choice, based on the trade
   counts and durations the paper reports).
4. Between crosses, leave the position untouched, with no resizing, stops or
   other filters. If the two averages are exactly equal, keep the current
   position. On the first decision date, be long if the 5-day average is above
   the 20-day average and short if it is below (our choice). After that first
   position the strategy is always in the market, either long or short.

Implementation notes
* A cross is detected by comparing the side the averages are on with the side of
  the position held (ctx.holdings). A new target is sent only when they differ,
  so the position is never resized between crosses. With no position (the first
  decision), the current side of the averages is taken.
* "Exactly equal" is tested with a tiny relative tolerance, so that rounding in
  the two means cannot create a false cross.
* Nothing is done until 20 closes are available.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
FAST_DAYS = 5
SLOW_DAYS = 20
POSITION = 1.0
TIE_REL_TOL = 1e-12


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].iloc[-SLOW_DAYS:].dropna()
        if len(closes) < SLOW_DAYS:
            return None

        fast = float(closes.iloc[-FAST_DAYS:].mean())
        slow = float(closes.mean())
        if math.isclose(fast, slow, rel_tol=TIE_REL_TOL, abs_tol=0.0):
            return None

        target = POSITION if fast > slow else -POSITION
        held = ctx.holdings.get(TICKER, 0.0)
        if held * target > 0.0:
            return None
        return {TICKER: target}
