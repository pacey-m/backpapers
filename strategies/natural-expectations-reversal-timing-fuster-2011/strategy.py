"""Long-horizon market reversal: fade strong years two to five years later.

Paper: Fuster, A., Hebert, B. M. and Laibson, D. (2012), "Natural Expectations,
Macroeconomic Dynamics, and Asset Pricing", NBER Macroeconomics Annual 26.
doi:10.1086/663989

The paper measures the pattern but tests no trade on it: the trading rule is ours.

Rules (meta.json "rules"):
1. Trade only the E-mini S&P 500 future (ES=F). Evaluate at the last session of
   each month. The target can change only at the turn of the calendar year, so
   the decision at the last session of December sets the position for the coming
   year and the other month-ends reapply the current year's target.
2. For each completed calendar year t, compute the stock market's annual excess
   return as the back-adjusted ES=F settlement on the last session of year t
   divided by the settlement on the last session of year t-1, minus 1. A futures
   return is already net of the risk-free rate, so nothing is subtracted.
3. Give each year t a direction: -1 (short) if its excess return is above 7.44%,
   the paper's 1929-2010 average annual equity premium; +1 (long) if it is below
   7.44%; 0 if exactly equal (splitting at this average is our choice).
4. The direction set by year t is held during calendar years t+2, t+3, t+4 and
   t+5, with year t+1 skipped. During year Y the active directions are therefore
   those of years Y-5, Y-4, Y-3 and Y-2.
5. The ES=F weight (notional as a fraction of NAV) is 0.25 times the sum of the
   four active directions, giving -1, -0.5, 0, +0.5 or +1. Each annual slice has
   an equal quarter of the capital (our choice). A net of zero means cash.
6. Hold cash until all four annual returns needed for the year are available
   (our choice).

Implementation notes
* The year being positioned for is Y = d.year + 1 for a decision date d in
  December and d.year otherwise. The latest return used (year Y-2) is therefore
  always from a completed year. The engine's forced initial decision, late in
  December but not a month-end, follows the same formula.
* A year-end price is the last settlement dated in that calendar year. A year has
  a return only if both it and the year before have a price, so the first year of
  the history never gets one.
* All history is used (expanding = True). lookback = 1500 sessions is about six
  calendar years: the base year-end, the four signal years and the skipped year
  needed for the first target.
* The target is returned on every month-end call, so the weight is reset to it
  each month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
PREMIUM = 0.0744           # simple annual excess return that splits long from short
LAGS = (5, 4, 3, 2)        # during year Y, the signal years are Y-5 ... Y-2
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "M"
    lookback = 1500
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        year_end = close.groupby(close.index.year).last()
        target_year = ctx.date.year + 1 if ctx.date.month == 12 else ctx.date.year

        total = 0.0
        for lag in LAGS:
            year = target_year - lag
            if year not in year_end.index or year - 1 not in year_end.index:
                return {TICKER: 0.0}
            annual_return = float(year_end[year]) / float(year_end[year - 1]) - 1.0
            total += float(np.sign(PREMIUM - annual_return))

        return {TICKER: SLICE * total}
