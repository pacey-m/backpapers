"""Five-ETF dual-momentum rotation.

Paper: Elangovan, S. (2026), "Predictable but Not Tradeable: A Pre-Registered
Test of Retail Trading Strategies on US Stocks, Futures and Options,
2016-2026", Zenodo. doi:10.5281/zenodo.25451118

Rules (meta.json "rules"):
1. Universe: SPY, EFA, IEF, VNQ, GLD.
2. At each month-end, compute each ETF's total return over the last 12 months,
   using adjusted closes at the current month-end and at 12 month-ends earlier.
3. Relative momentum: rank the five ETFs by that 12-month return and pick the
   highest.
4. Absolute momentum: if the selected ETF's 12-month return is greater than 0,
   hold 100% in it. Otherwise hold 100% cash (all weights 0).
5. Hold until the next month-end. Trades execute at the next session's close.
6. Cash earns nothing. The strategy is expected to be fully in cash only in a
   minority of months, mainly in broad bear markets.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the last row, so it is the "current month-end
  close". The engine's one forced initial decision (two sessions before
  OOS_START) is not a month-end; there the latest close stands in for it.
* 12-month return = close at the current month-end / close 12 month-ends
  earlier - 1, so 13 month-end rows are needed.
* If any ETF lacks 13 month-ends of priced history (or has a missing or
  non-positive price), the decision is all cash, as the extraction notes say.
* Ties are broken by the listed order of the universe (first ticker wins).
* lookback = 300 sessions (about 14 months) always contains at least 13
  month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS = 12
UNIVERSE = ["SPY", "EFA", "IEF", "VNQ", "GLD"]


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MONTHS + 1:
            return cash
        now = month_end.iloc[-1]
        then = month_end.iloc[-(MONTHS + 1)]

        best_ticker = None
        best_ret = -math.inf
        for t in self.universe:
            p_now = float(now[t])
            p_then = float(then[t])
            if not (math.isfinite(p_now) and math.isfinite(p_then)) or p_then <= 0.0:
                return cash
            ret = p_now / p_then - 1.0
            if ret > best_ret:  # strict: ties keep the earlier-listed ticker
                best_ret = ret
                best_ticker = t

        if best_ticker is None or not best_ret > 0.0:
            return cash
        cash[best_ticker] = 1.0
        return cash
