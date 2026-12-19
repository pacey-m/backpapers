"""Dividend-yield proxy value spread across country ETFs.

Paper: Engsted, T. and Pedersen, T. Q. (2010), "The dividend-price ratio does
predict dividend growth: International evidence", Journal of Empirical Finance.
doi:10.1016/j.jempfin.2010.01.003

Rules (meta.json "rules"):
1. Universe: SPY, EWU, EWD, EDEN, EWG, EWQ, using adjusted daily closes.
2. At each month-end (last NYSE session), compute for each ETF the valuation
   proxy v = ln(price_today) - ln(mean of the last 500 daily closes). A low v
   means a high dividend-price ratio proxy.
3. Rank the six ETFs by v. Go long the two with the lowest v at +0.25 each and
   short the two with the highest v at -0.25 each. Hold the other two at 0.
   Gross exposure is 1.0 and net exposure is 0.
4. Rebalance monthly; orders execute at the next session's close. Skip the
   month if fewer than 500 sessions of history are available for any ETF.

Implementation notes
* The 500-close mean includes today's close (the last row of ``prices``).
* "Skip the month" is read as "no change": the strategy returns None, so any
  existing positions are kept untouched until the next month-end.
* Ties in v are broken by alphabetical ticker order: for the longs the
  alphabetically first of tied tickers is chosen, and the same for the shorts.
* The engine's forced first decision (two sessions before OOS_START) is not a
  month-end; the latest close stands in for the month-end close there.
* Execution at the next session's close is handled by the engine.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
N_SIDE = 2
LEG_WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["SPY", "EWU", "EWD", "EDEN", "EWG", "EWQ"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW:
            return None
        window = prices[self.universe].iloc[-WINDOW:]
        if window.isna().to_numpy().any() or (window <= 0).to_numpy().any():
            return None

        v = {}
        for t in self.universe:
            col = window[t]
            v[t] = math.log(float(col.iloc[-1])) - math.log(float(col.mean()))

        tickers = sorted(self.universe)
        longs = sorted(tickers, key=lambda t: (v[t], t))[:N_SIDE]
        shorts = sorted(tickers, key=lambda t: (-v[t], t))[:N_SIDE]

        out = {t: 0.0 for t in self.universe}
        for t in longs:
            out[t] = LEG_WEIGHT
        for t in shorts:
            out[t] = -LEG_WEIGHT
        return out
